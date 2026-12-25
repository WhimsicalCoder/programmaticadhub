"""Write the ads.txt tracker pages, the weekly feed and a draft post for each finished week."""
import csv
import datetime as dt
from collections import defaultdict
from email.utils import format_datetime
from html import escape as h

from .diff import digest, partner_moves
from .shell import page, signup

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


def tell(x, names, noun="site"):
    """One digest item as a sentence."""
    if "pubs" in x:
        return f"{plural(len(x['pubs']), noun)} {'added' if x['kind'] == 'new' else 'removed'} {x['partner']}"
    return say(x, names)


def lead(items, names, noun):
    return tell(items[0], names, noun) if items else None


def item_html(x, names, noun):
    if "pubs" not in x:
        return event_html(x, names)
    glyph, cls = ("+", "a") if x["kind"] == "new" else ("&minus;", "r")
    shown = [names.get(p, p) for p in x["pubs"][:80]]
    rest = len(x["pubs"]) - len(shown)
    tag = f"{x['n_direct']} DIRECT" if x["n_direct"] else "RESELLER"
    key = h(" ".join([x["partner"], *shown, *x["pubs"]]).lower())
    return (f'<details class="ev" data-k="{key}"><summary><span class="g {cls}">{glyph}</span><span class="say">{h(tell(x, names, noun))}</span>'
            f'<span class="tag">{tag}</span></summary><p class="who">{h(", ".join(shown))}{f" and {rest:,} more" if rest else ""}</p></details>')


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


def feed_html(evs, names, noun, cap=60):
    days = defaultdict(list)
    for e in evs:
        days[e["date"]].append(e)
    out = ""
    for d in sorted(days, reverse=True):
        items = digest(days[d])
        more = f'<p class="note">And {plural(len(items) - cap, "smaller change")} in the CSV file.</p>' if len(items) > cap else ""
        out += f'<section class="day"><h3>{nice(d)}</h3>{"".join(item_html(x, names, noun) for x in items[:cap])}{more}</section>'
    return out


def post_text(cfg, track, week, w, names):
    """A draft to edit and post by hand."""
    items = [x for x in w["items"] if x["kind"] != "lines"]
    lines = [tell((items or w["items"])[0], names, track["noun"]) + " last week.", "",
             f"What else changed in the {track['file']} files we track ({plural(w['pubs'], track['noun'])} made changes):", ""]
    lines += [f"- {tell(x, names, track['noun'])}{' (DIRECT)' if x.get('direct') and x['kind'] in ('new', 'gone') else ''}" for x in items[1:6]]
    lines += ["", f"Every line: {cfg['site_url']}/week/{week}/"]
    return "\n".join(lines) + "\n"


def build(docs, posts, cfg, track, pubs, cover, state, evs, weeks, today, extra=""):
    url, noun, file = cfg["site_url"], track["noun"], track["file"]
    names = {p["domain"]: p["name"] for p in pubs}
    web = file == "ads.txt"
    docs.mkdir(parents=True, exist_ok=True)
    posts.mkdir(parents=True, exist_ok=True)

    since = (dt.date.fromisoformat(today) - dt.timedelta(days=29)).isoformat()
    moves, n, rows = partner_moves([e for e in evs if e["date"] >= since]), cover["n"], ""
    for who, c, direct in cover["top"]:
        net = len(moves[who][0]) - len(moves[who][1]) if who in moves else 0
        chg = f'<span class="up">+{net:,}</span>' if net > 0 else f'<span class="dn">&minus;{-net:,}</span>' if net else "0"
        rows += (f'<tr><td>{h(who)}<span class="bar" style="width:{c / n * 100:.0f}%"></span></td>'
                 f"<td>{c:,}</td><td>{direct:,}</td><td>{chg}</td></tr>")

    recent = [e for e in evs if e["date"] >= (dt.date.fromisoformat(today) - dt.timedelta(days=6)).isoformat()]
    headline = lead(digest(recent), names, noun)
    if headline:
        headline += " this week"
    elif cover["top"]:
        headline = f"{cover['top'][0][0]} is in {cover['top'][0][1]:,} of the {n:,} {file} files we read"
    headline = headline or "Who publishers let sell their ads"
    if recent:
        feed = ('<input id="q" type="search" placeholder="Filter by publisher or ad partner" aria-label="Filter changes">'
                + feed_html(recent, names, noun) + '<p class="empty" id="none" hidden>No change in the last 7 days matches that.</p>')
    else:
        feed = ('<p class="empty">No confirmed changes in the last 7 days. A change shows up here once two checks '
                "on different days agree, so the first ones can appear on the third day of tracking.</p>")
    past = sorted(weeks, reverse=True)
    links = "".join(f'<li><a href="{h(url)}/week/{w}/">Week of {nice(week_range(w)[0])}</a>, {plural(weeks[w]["changes"], "change")}</li>' for w in past[:12])
    failing = [p for p in pubs if state.get(p["domain"], {}).get("error")]
    big = sorted(failing, key=lambda p: -p["size"])[:40]
    fail = "".join(f"<li>{h(p['name'])}: {h(state[p['domain']]['error'])}</li>" for p in big)
    if len(failing) > len(big):
        fail += f"<li>and {len(failing) - len(big):,} more</li>"
    root = h(cfg["root_url"])
    what = (f"We read the ads.txt files of {len(pubs):,} sites that people in the US visit most"
            if web else f"We read the app-ads.txt files of {len(pubs):,} companies with CTV apps")
    other = (f'<a href="{root}/ctv/app-ads-txt/">See CTV apps instead</a>' if web else f'<a href="{root}/ads-txt-tracker/">See websites instead</a>')
    mixed = "" if web else "<p>One app-ads.txt file can cover many apps, on phones as well as TVs, so a change is not always about CTV.</p>"
    body = f"""<main><h1>{h(headline)}</h1>
<p class="sub">{what}, every day, and report which ad partners were added, removed or relabelled. Last check: {nice(today)}. {other}.</p>
{signup(cfg) if web else ''}
<div class="cols"><section><h2>Latest changes</h2>{feed}{f'<h2 style="margin-top:44px">Past weeks</h2><ul>{links}</ul>' if links else ''}</section>
<section><h2>Most listed partners</h2><p class="note" style="margin:0">Out of {n:,} files read.</p>
<table><thead><tr><th>Partner</th><th>All</th><th>Direct</th><th>30 days</th></tr></thead><tbody>{rows}</tbody></table>{extra}</section></div>
<section class="how"><h2>How to read this</h2>
<p>A line in {file} says a publisher authorizes that account to sell its ads. It does not prove that ads are running through it, or that a deal started or ended.</p>{mixed}
<p>A change counts only after two successful checks on different days show it. If a file cannot be read, we keep the last good copy and report nothing. Domains owned by one company, such as Magnite's, count as one partner.</p>
<p>Seller names come from each partner's sellers.json where it can be read. <a href="{h(url)}/changes.csv">Download the last 45 days as CSV</a> or <a href="{h(url)}/feed.xml">follow the weekly RSS feed</a>.</p>
{f'<details><summary>{plural(len(failing), "file")} could not be read in the last check</summary><ul>{fail}</ul></details>' if failing else ''}
</section></main>"""
    title = f"Daily ads.txt changes at {len(pubs):,} US sites" if web else f"Daily app-ads.txt changes at {len(pubs):,} CTV app publishers"
    (docs / "index.html").write_text(page(
        cfg, f"{title} | {cfg['hub_name']}", f"Which SSPs and resellers were added to or removed from {file}, checked every day.",
        "/", body, active=track["active"]))

    entries = ""
    for w in past:
        d, (mon, sun) = weeks[w], week_range(w)
        head = lead(d["items"], names, noun)
        text = f"{plural(d['changes'], 'change')} at {plural(d['pubs'], noun)}, {nice(mon)} to {nice(sun)}."
        out = docs / "week" / w
        out.mkdir(parents=True, exist_ok=True)
        more = f'<p class="note">And {plural(d["more"], "smaller change")}.</p>' if d["more"] else ""
        (out / "index.html").write_text(page(
            cfg, f"{head} | {cfg['hub_name']}", text, f"/week/{w}/",
            f'<main><h1>{h(head)}</h1><p class="sub">{text}</p>{signup(cfg)}<section style="margin:44px 0;max-width:680px"><h2>All changes</h2>'
            f'{"".join(item_html(x, names, noun) for x in d["items"])}{more}</section></main>', active=track["active"]))
        draft = posts / f"{w}.txt"
        if not draft.exists():
            draft.write_text(post_text(cfg, track, w, d, names))
        if w in past[:20]:
            inner = f"<p>{text}</p><ul>" + "".join(f"<li>{h(tell(x, names, noun))}</li>" for x in d["items"][:15]) + f'</ul><p><a href="{h(url)}/week/{w}/">See every line</a></p>'
            when = format_datetime(dt.datetime.combine(sun + dt.timedelta(days=1), dt.time(12), dt.timezone.utc))
            entries += f"<item><title>{h(head)}</title><link>{h(url)}/week/{w}/</link><guid>{h(url)}/week/{w}/</guid><pubDate>{when}</pubDate><description>{h(inner)}</description></item>\n"
    (docs / "feed.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>{h(cfg["hub_name"])}: weekly {file} changes</title><link>{h(url)}/</link>'
        f"<description>Weekly {file} changes</description>\n{entries}</channel></rss>\n")
    with (docs / "changes.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["date", "first_seen", "publisher", "kind", "partner", "lines_added", "lines_removed", "summary"])
        for e in reversed(evs):
            w.writerow([e["date"], e["seen"], e["pub"], e["kind"], e["partner"] or "", e["n_add"], e["n_rem"], say(e, names)])
