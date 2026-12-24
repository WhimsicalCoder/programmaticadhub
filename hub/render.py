"""Write the ads.txt tracker pages, the weekly feed and a draft post for each finished week."""
import csv
import datetime as dt
from collections import Counter, defaultdict
from email.utils import format_datetime
from html import escape as h

from .diff import importance, partner_moves
from .shell import page, signup
from .systems import canonical

def plural(n, one, many=None):
    return f"{n:,} {one if n == 1 else many or one + 's'}"


def week_of(day):
    y, w, _ = dt.date.fromisoformat(day).isocalendar()
    return f"{y}-W{w:02d}"


def week_range(week):
    y, w = week.split("-W")
    return dt.date.fromisocalendar(int(y), int(w), 1), dt.date.fromisocalendar(int(y), int(w), 7)


def nice(d):
    d = dt.date.fromisoformat(d) if isinstance(d, str) else d
    return f"{d.strftime('%B')} {d.day}, {d.year}"


def say(e, names):
    pub, who = names.get(e["pub"], e["pub"]), e["partner"]
    k = e["kind"]
    if k == "new":
        return f"{pub} added {who}"
    if k == "gone":
        return f"{pub} removed {who}"
    if k == "relationship":
        to = e["add"][0][2]
        if all(r[2] == to for r in e["add"]):
            return f"{pub} changed {who} to {to}"
        return f"{pub} changed DIRECT and RESELLER labels for {who}"
    if k == "overhaul":
        return f"{pub} rewrote its file: {plural(len(e['new']), 'partner')} in, {len(e['gone'])} out"
    bits = ([f"added {e['n_add']}"] if e["n_add"] else []) + ([f"removed {e['n_rem']}"] if e["n_rem"] else [])
    n = e["n_rem"] or e["n_add"]
    return f"{pub} {' and '.join(bits)} {who} {'line' if n == 1 else 'lines'}"


def lead(evs, names):
    """The most newsworthy fact in a set of events, as a sentence without a full stop."""
    best = None
    for who, (gain, loss) in sorted(partner_moves(evs).items()):
        for n, verb in ((len(gain), "added"), (len(loss), "removed")):
            if n >= 2 and (best is None or n > best[0]):
                best = (n, f"{n} publishers {verb} {who} this week")
    if best:
        return best[1]
    return say(max(evs, key=importance), names) if evs else None


def event_html(e, names):
    glyph, cls = {"new": ("+", "a"), "gone": ("&minus;", "r")}.get(e["kind"], ("&plusmn;", "c"))
    tag = ""
    if e["kind"] in ("new", "gone"):
        rels = {r[2] for r in (e["add"] if e["kind"] == "new" else e["rem"])}
        tag = "DIRECT" if e["direct"] else "RESELLER" if rels else ""
    elif e["kind"] == "overhaul":
        tag = f"+{e['n_add']} &minus;{e['n_rem']}"
    head = (f'<span class="g {cls}">{glyph}</span><span class="say">{h(say(e, names))}</span>'
            f'<span class="tag">{tag}</span>')
    key = h(" ".join([names.get(e["pub"], ""), e["pub"], e["partner"] or "", *e.get("new", []),
                      *e.get("gone", []), *(r[0] for r in e["add"] + e["rem"])]).lower())
    rows = []
    for c, sign, recs, total in (("a", "+", e["add"], e["n_add"]), ("r", "−", e["rem"], e["n_rem"])):
        for r in recs:
            name = f'  <span class="n"># {h(r[3])}</span>' if len(r) > 3 and r[3] else ""
            rows.append(f'<span class="{c}">{sign} {h(", ".join(r[:3]))}</span>{name}')
        if recs and total > len(recs):
            rows.append(f'<span class="n">  and {total - len(recs)} more</span>')
    if e["kind"] == "overhaul":
        rows += [f'<span class="a">+ {h(x)}</span>' for x in e["new"]]
        rows += [f'<span class="r">− {h(x)}</span>' for x in e["gone"]]
    if not rows:
        return f'<div class="ev" data-k="{key}"><div class="flat">{head}</div></div>'
    return f'<details class="ev" data-k="{key}"><summary>{head}</summary><pre>{chr(10).join(rows)}</pre></details>'


def feed_html(evs, names):
    days = defaultdict(list)
    for e in evs:
        days[e["date"]].append(e)
    return "".join(
        f'<section class="day"><h3>{nice(d)}</h3>'
        + "".join(event_html(e, names) for e in sorted(days[d], key=importance, reverse=True))
        + "</section>" for d in sorted(days, reverse=True))


def post_text(cfg, week, evs, names):
    """A draft to edit and post by hand."""
    n_pubs = len({e["pub"] for e in evs})
    top = sorted((e for e in evs if e["kind"] != "lines"), key=importance, reverse=True)
    first = lead(evs, names).replace(" this week", " last week")
    top = [e for e in top if say(e, names) != first][:5]
    lines = [first + ".", "", f"What else changed in the ads.txt files we track ({plural(n_pubs, 'publisher')} made changes):", ""]
    lines += [f"- {say(e, names)}{' (DIRECT)' if e['direct'] and e['kind'] in ('new', 'gone') else ''}" for e in top]
    lines += ["", f"Every line: {cfg['site_url'].rstrip('/')}/week/{week}/"]
    return "\n".join(lines) + "\n"


def build(docs, posts, cfg, pubs, snapshots, state, evs, today):
    url = cfg["site_url"].rstrip("/")
    names = {p["domain"]: p["name"] for p in pubs}
    docs.mkdir(parents=True, exist_ok=True)
    this_week = week_of(today)
    by_week = defaultdict(list)
    for e in evs:
        by_week[week_of(e["date"])].append(e)

    cover, direct = Counter(), Counter()
    for recs in snapshots.values():
        cover.update({canonical(r[0]) for r in recs})
        direct.update({canonical(r[0]) for r in recs if r[2] == "DIRECT"})
    since = (dt.date.fromisoformat(today) - dt.timedelta(days=29)).isoformat()
    moves = partner_moves([e for e in evs if e["date"] >= since])
    n = len(snapshots)
    rows = ""
    for who, c in sorted(cover.items(), key=lambda x: (-x[1], x[0].lower()))[:25]:
        net = len(moves[who][0]) - len(moves[who][1]) if who in moves else 0
        chg = f'<span class="up">+{net}</span>' if net > 0 else f'<span class="dn">&minus;{-net}</span>' if net else "0"
        rows += (f'<tr><td>{h(who)}<span class="bar" style="width:{c / n * 100:.0f}%"></span></td>'
                 f"<td>{c}</td><td>{direct[who]}</td><td>{chg}</td></tr>")

    recent = [e for e in evs if e["date"] >= (dt.date.fromisoformat(today) - dt.timedelta(days=13)).isoformat()]
    headline = lead(by_week.get(this_week, []), names)
    if not headline and cover:
        who, c = min(cover.items(), key=lambda x: (-x[1], x[0]))
        headline = f"{who} is in {c} of the {n} ads.txt files we read"
    headline = headline or "Who publishers let sell their ads"
    if recent:
        feed = ('<input id="q" type="search" placeholder="Filter by publisher or ad partner" aria-label="Filter changes">'
                + feed_html(recent, names) + '<p class="empty" id="none" hidden>No change in the last 14 days matches that.</p>')
    else:
        feed = ('<p class="empty">No confirmed changes in the last 14 days. A change shows up here once two checks '
                "on different days agree, so the first ones can appear on the third day of tracking.</p>")
    past = [w for w in sorted(by_week, reverse=True) if w < this_week]
    weeks = "".join(f'<li><a href="{h(url)}/week/{w}/">Week of {nice(week_range(w)[0])}</a>, {plural(len(by_week[w]), "change")}</li>' for w in past[:12])
    failing = [p for p in pubs if state.get(p["domain"], {}).get("error")]
    fail = "".join(f"<li>{h(p['name'])}: {h(state[p['domain']]['error'])}</li>" for p in failing)
    body = f"""<main><h1>{h(headline)}</h1>
<p class="sub">We read the ads.txt files of {len(pubs)} large publishers every day and report which ad partners were added, removed or relabelled. Last check: {nice(today)}.</p>
{signup(cfg)}
<div class="cols"><section><h2>Latest changes</h2>{feed}{f'<h2 style="margin-top:44px">Past weeks</h2><ul>{weeks}</ul>' if weeks else ''}</section>
<section><h2>Most listed partners</h2><p class="note" style="margin:0">Publishers listing each partner, out of {n} files read.</p>
<table><thead><tr><th>Partner</th><th>All</th><th>Direct</th><th>30 days</th></tr></thead><tbody>{rows}</tbody></table></section></div>
<section class="how"><h2>How to read this</h2>
<p>An ads.txt line says a publisher authorizes that account to sell its ads. It does not prove that ads are running through it, or that a deal started or ended.</p>
<p>A change counts only after two successful checks on different days show it. If a file cannot be read, we keep the last good copy and report nothing. Domains owned by one company, such as Magnite's, count as one partner.</p>
<p>Seller names come from each partner's sellers.json where it can be read. <a href="{h(url)}/changes.csv">Download every change as CSV</a> or <a href="{h(url)}/feed.xml">follow the weekly RSS feed</a>.</p>
{f'<details><summary>{plural(len(failing), "file")} could not be read in the last check</summary><ul>{fail}</ul></details>' if failing else ''}
</section></main>"""
    (docs / "index.html").write_text(page(
        cfg, f"{cfg['site_name']}: daily ads.txt changes at {len(pubs)} publishers",
        f"Which SSPs and resellers {len(pubs)} large publishers added to or removed from ads.txt, checked every day.", "/", body))

    items = ""
    for w in past:
        es, (mon, sun) = by_week[w], week_range(w)
        title = lead(es, names).replace(" this week", "")
        out = docs / "week" / w
        out.mkdir(parents=True, exist_ok=True)
        text = f"{plural(len(es), 'change')} at {plural(len({e['pub'] for e in es}), 'publisher')}, {nice(mon)} to {nice(sun)}."
        (out / "index.html").write_text(page(
            cfg, f"{title} | {cfg['site_name']}", text, f"/week/{w}/",
            f'<main><h1>{h(title)}</h1><p class="sub">{text}</p>{signup(cfg)}'
            f'<section style="margin:52px 0;max-width:680px"><h2>All changes</h2>{feed_html(es, names)}</section></main>'))
        draft = posts / f"{w}.txt"
        if not draft.exists():
            draft.write_text(post_text(cfg, w, es, names))
        if w in past[:20]:
            top = sorted(es, key=importance, reverse=True)[:15]
            inner = f"<p>{text}</p><ul>" + "".join(f"<li>{h(say(e, names))}</li>" for e in top) + f'</ul><p><a href="{h(url)}/week/{w}/">See every line</a></p>'
            when = format_datetime(dt.datetime.combine(sun + dt.timedelta(days=1), dt.time(12), dt.timezone.utc))
            items += f"<item><title>{h(title)}</title><link>{h(url)}/week/{w}/</link><guid>{h(url)}/week/{w}/</guid><pubDate>{when}</pubDate><description>{h(inner)}</description></item>\n"
    (docs / "feed.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>{h(cfg["site_name"])}</title><link>{h(url)}/</link>'
        f"<description>Weekly ads.txt changes at large publishers</description>\n{items}</channel></rss>\n")
    with (docs / "changes.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["date", "first_seen", "publisher", "kind", "partner", "lines_added", "lines_removed", "summary"])
        for e in reversed(evs):
            w.writerow([e["date"], e["seen"], e["pub"], e["kind"], e["partner"] or "", e["n_add"], e["n_rem"], say(e, names)])
