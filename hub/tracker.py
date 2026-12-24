"""The daily ads.txt check."""
import csv
import json
from concurrent.futures import ThreadPoolExecutor

from . import adstxt, diff, render


def load(p, default):
    return json.loads(p.read_text()) if p.exists() else default


def save(p, obj):
    p.write_text(json.dumps(obj, indent=1, sort_keys=True, ensure_ascii=False) + "\n")


def read_snapshot(p):
    return {tuple(l.split(",")) for l in p.read_text().splitlines() if l} if p.exists() else None


def check_files(cfg, pubs, snaps, state, today):
    sess = adstxt.session(cfg["site_url"])
    with ThreadPoolExecutor(12) as ex:
        got = list(ex.map(lambda p: adstxt.fetch_ads_txt(sess, p["domain"]), pubs))
    ok = sum(r is not None for r, _ in got)
    print(f"{ok} of {len(pubs)} files read")
    for p, (r, e) in zip(pubs, got):
        if r is None:
            print(f"  {p['domain']}: {e}")
    if ok < len(pubs) * 0.3:
        print("Most files could not be read, so this check is skipped. The next run tries again.")
        return None

    fresh = []
    for p, (cur, err) in zip(pubs, got):
        d = p["domain"]
        st = state.setdefault(d, {"baseline": None, "last_ok": None, "error": None, "pending": []})
        st["error"] = err
        if cur is None:
            continue
        path = snaps / f"{d}.txt"
        old = read_snapshot(path)
        if old is None:
            new, pend = cur, {}
            st["baseline"] = today
        else:
            pending = {(x[0], tuple(x[1:4])): x[4] for x in st["pending"]}
            new, pend, add, rem = diff.step(old, pending, cur, today)
            fresh += diff.events(d, old, new, add, rem, today)
        st["last_ok"] = today
        st["pending"] = sorted([op, *rec, day] for (op, rec), day in pend.items())
        path.write_text("".join(",".join(r) + "\n" for r in sorted(new)))

    # Seller names, only for the lines we are about to show.
    want = {}
    for e in fresh:
        for r in e["add"] + e["rem"]:
            want.setdefault(r[0], set()).add(r[1])
    with ThreadPoolExecutor(4) as ex:
        names = dict(zip(want, ex.map(lambda d: adstxt.seller_names(sess, d, want[d]), want)))
    for e in fresh:
        for r in e["add"] + e["rem"]:
            r.append(names[r[0]].get(r[1].lower()))
    print(f"{len(fresh)} confirmed changes")
    return fresh


def run(root, cfg, today, check=True):
    """Check every file once a day, then write the tracker pages. Returns all confirmed changes."""
    pubs = list(csv.DictReader((root / "publishers.csv").open(encoding="utf-8")))
    data, snaps = root / "data", root / "data" / "snapshots"
    state, evs = load(data / "state.json", {}), load(data / "events.json", [])
    if check and state.get("_checked") != today:
        fresh = check_files(cfg, pubs, snaps, state, today)
        if fresh is not None:
            evs += fresh
            state["_checked"] = today
            save(data / "state.json", state)
            save(data / "events.json", evs)
    snapshots = {p["domain"]: s for p in pubs if (s := read_snapshot(snaps / f"{p['domain']}.txt"))}
    render.build(root / "site" / "ads-txt-tracker", data / "posts", cfg, pubs, snapshots, state, evs,
                 state.get("_checked") or today)
    return evs, pubs
