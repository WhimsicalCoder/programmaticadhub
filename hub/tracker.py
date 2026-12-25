"""The daily check of ads.txt (websites) and app-ads.txt (CTV apps)."""
import csv
import datetime as dt
import json
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

from . import adstxt, diff, render
from .systems import canonical

KEEP_DAYS = 45      # full events are kept this long; finished weeks are saved in short form
WEB = {"dir": "data", "file": "ads.txt", "path": "ads-txt-tracker", "noun": "site", "active": "ads-txt-tracker/"}
CTV = {"dir": "data/ctv", "file": "app-ads.txt", "path": "ctv/app-ads-txt", "noun": "app publisher", "active": "ctv/"}


def load(p, default):
    return json.loads(p.read_text()) if p.exists() else default


def save(p, obj):
    """One entry per line, so daily changes stay small in git."""
    dump = lambda x: json.dumps(x, sort_keys=True, ensure_ascii=False)
    if isinstance(obj, dict):
        body = ",\n".join(f"{dump(k)}: {dump(obj[k])}" for k in sorted(obj))
        p.write_text("{\n" + body + "\n}\n")
    else:
        p.write_text("[\n" + ",\n".join(dump(x) for x in obj) + "\n]\n")


def read_snapshot(p):
    return {tuple(l.split(",")) for l in p.read_text().splitlines() if l} if p.exists() else None


def rows(p):
    return list(csv.DictReader(p.open(encoding="utf-8"))) if p.exists() else []


def web_list(root):
    """The hand-picked publishers, then the other sites Americans visit most."""
    out = {r["domain"]: {**r, "size": 3} for r in rows(root / "publishers.csv")}
    for r in rows(root / "data" / "top_sites_us.csv"):
        out.setdefault(r["domain"], {"domain": r["domain"], "name": r["domain"],
                                     "size": {"1000": 3, "5000": 2, "10000": 1}.get(r["us_top"], 0)})
    return list(out.values())


def ctv_list(root):
    out = rows(root / "ctv_publishers.csv")
    for r in out:
        n = int(r["apps"])
        r["size"] = 3 if n >= 20 else 2 if n >= 5 else 1 if n >= 2 else 0
    return out


def check_files(cfg, track, pubs, snaps, state, today):
    """Compare every file with its last confirmed copy. Saves nothing if most files cannot be read."""
    sess = adstxt.session(cfg["root_url"])
    fresh, texts, states, why = [], {}, {}, Counter()
    with ThreadPoolExecutor(48) as ex:
        for p, (cur, err) in zip(pubs, ex.map(lambda p: adstxt.fetch_ads_txt(sess, p["domain"], track["file"]), pubs)):
            d = p["domain"]
            st = {"baseline": None, "last_ok": None, "pending": [], **state.get(d, {}), "error": err, "tried": today}
            states[d] = st
            if cur is None:
                why[err] += 1
                continue
            old = read_snapshot(snaps / f"{d}.txt")
            if old is None:
                new, pend = cur, {}
                st["baseline"] = today
            else:
                pending = {(x[0], tuple(x[1:4])): x[4] for x in st["pending"]}
                new, pend, add, rem = diff.step(old, pending, cur, today)
                fresh += diff.events(d, old, new, add, rem, today, p["size"])
            st["last_ok"] = today
            st["pending"] = sorted([op, *rec, day] for (op, rec), day in pend.items())
            if new != old:
                texts[d] = "".join(",".join(r) + "\n" for r in sorted(new))
    ok = len(pubs) - sum(why.values())
    print(f"{track['file']}: {ok} of {len(pubs)} files read, {len(fresh)} confirmed changes. Not read: {why.most_common(8)}")
    if ok < len(pubs) * 0.3:
        print("Most files could not be read, so this check is skipped. The next run tries again.")
        return None
    for d, text in texts.items():
        (snaps / f"{d}.txt").write_text(text)
    state.update(states)

    # Seller names, only for the changes people are most likely to open.
    want = Counter()
    show = sorted(fresh, key=diff.importance, reverse=True)[:300]
    ids = {}
    for e in show:
        for r in e["add"] + e["rem"]:
            want[r[0]] += 1
            ids.setdefault(r[0], set()).add(r[1])
    top = [d for d, _ in want.most_common(60)]
    with ThreadPoolExecutor(4) as ex:
        names = dict(zip(top, ex.map(lambda d: adstxt.seller_names(sess, d, ids[d]), top)))
    for e in show:
        for r in e["add"] + e["rem"]:
            r.append(names.get(r[0], {}).get(r[1].lower()))
    return fresh


def coverage(pubs, snaps):
    """How many publishers list each partner."""
    every, direct, n = Counter(), Counter(), 0
    for p in pubs:
        recs = read_snapshot(snaps / f"{p['domain']}.txt")
        if recs:
            n += 1
            every.update({canonical(r[0]) for r in recs})
            direct.update({canonical(r[0]) for r in recs if r[2] == "DIRECT"})
    top = sorted(every, key=lambda x: (-every[x], x.lower()))[:25]
    return {"n": n, "top": [[x, every[x], direct[x]] for x in top]}


def close_weeks(data, evs, today):
    """Save each finished week: its totals and its 200 most important changes."""
    (data / "weeks").mkdir(exist_ok=True)
    weeks = {}
    for e in evs:
        weeks.setdefault(render.week_of(e["date"]), []).append(e)
    for w, es in weeks.items():
        path = data / "weeks" / f"{w}.json"
        if w < render.week_of(today) and not path.exists():
            items = diff.digest(es)
            path.write_text(json.dumps({"changes": len(es), "pubs": len({e["pub"] for e in es}), "items": items[:200],
                                        "more": max(0, len(items) - 200)}, ensure_ascii=False))
    return {p.stem: load(p, {}) for p in sorted((data / "weeks").glob("*.json"))}


def run(root, cfg, track, pubs, today, check=True, extra=""):
    """Check each file once a day, then write the pages. Returns the recent changes."""
    data = root / track["dir"]
    snaps = data / "snapshots"
    snaps.mkdir(parents=True, exist_ok=True)
    state, evs = load(data / "state.json", {}), load(data / "events.json", [])
    last = state.pop("_checked", None)     # written by the first version
    todo = [p for p in pubs if state.get(p["domain"], {}).get("tried") != today] if check else []
    if todo:
        fresh = check_files(cfg, track, todo, snaps, state, today)
        if fresh is not None:
            cut = (dt.date.fromisoformat(today) - dt.timedelta(days=KEEP_DAYS)).isoformat()
            evs = [e for e in evs + fresh if e["date"] >= cut]
            state = {p["domain"]: state[p["domain"]] for p in pubs if p["domain"] in state}
            save(data / "state.json", state)
            save(data / "events.json", evs)
            save(data / "coverage.json", coverage(pubs, snaps))
    cover = load(data / "coverage.json", None) or coverage(pubs, snaps)
    day = max([s.get("tried") or s.get("last_ok") or "" for s in state.values()] + [last or ""]) or today
    render.build(root / "site" / track["path"], data / "posts", {**cfg, "site_url": f"{cfg['root_url']}/{track['path']}"},
                 track, pubs, cover, state, evs, close_weeks(data, evs, today), day, extra)
    return evs
