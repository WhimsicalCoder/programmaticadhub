"""Read the feeds, group stories about the same thing, rank them, write the front page."""
import calendar
import csv
import datetime as dt
import math
import re
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from email.utils import format_datetime
from html import escape as h, unescape
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

import feedparser
from dateutil import parser as dateparser

from . import adstxt
from .diff import digest
from . import claims
from .render import nice, plural, tell
from .shell import page, root as root_url, signup

KEEP_DAYS, FRONT_HOURS, SAME = 7, 96, 0.34
UTC = dt.timezone.utc
# General feeds are kept only when the headline or summary is about advertising.
ADS = re.compile(r"\b(ads?|adtech|advertis\w*|programmatic|ssps?|dsps?|ctv|connected tv|header bidding|prebid|openrtb|"
                 r"retail media|media buy\w*|ad[- ]?tech|attribution|third[- ]party cookies?|privacy sandbox|dooh|"
                 r"trade desk|magnite|pubmatic|criteo|taboola|outbrain|applovin|doubleverify|integral ad science|"
                 r"upfronts?|measurement|curation|identity graph|sell[- ]side|buy[- ]side|publishers?)\b", re.I)
# Stories about buying, selling and measuring ads through software. These rank above general ad news.
CORE = re.compile(r"\b(programmatic|ad[- ]?tech|ssps?|dsps?|dv360|openrtb|prebid|header bidding|ads\.txt|sellers\.json|openads|openpath|"
                  r"supply[- ]path|curation|ad servers?|ad exchanges?|trade desk|magnite|pubmatic|index exchange|openx|criteo|taboola|"
                  r"applovin|viant|doubleverify|integral ad science|ctv|connected tv|retail media|identity|third[- ]party cookies?|"
                  r"global privacy control|ad fraud|invalid traffic|viewability|iab tech lab|amazon ads|ad manager|p?dooh)\b", re.I)
# What belongs on the CTV page. Stories from outlets marked "ctv" in feeds.csv count too.
CTV = re.compile(r"\b(ctv|connected tvs?|streaming|streamers?|ott|fast channels?|smart tvs?|roku|netflix|hulu|tubi|peacock|paramount\+?|pluto tv|"
                 r"disney\+?|prime video|hbo max|youtube tv|vizio|samsung ads|lg ads|fubo|sling|xumo|freewheel|innovid|ispot|nielsen|tv ads?|app-ads\.txt)\b", re.I)
STOP = set("a an and are as at be been but by can could for from has have how in into is it its more new not of on or our out over "
           "says say said than that the their this to up us was we what when where which who why will with you your after amid about "
           "ad ads advertising advertisers marketing marketers media digital brand brands today week year 2026 2027".split())


def clean(s):
    return re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]*>", " ", unescape(s or "")))).strip()


def canonical_url(u):
    p = urlsplit((u or "").strip())
    if p.scheme not in ("http", "https") or not p.hostname:
        return None
    q = [(k, v) for k, v in parse_qsl(p.query) if not k.lower().startswith(("utm_", "mc_", "fbclid", "gclid"))]
    return urlunsplit(("https", p.netloc.lower(), p.path, urlencode(q), ""))


def about_ads(title, text):
    """In the headline, or at least twice in the summary: one passing mention is not enough."""
    return bool(ADS.search(title) or CORE.search(title)) or len({m.group(0).lower() for m in ADS.finditer(text)}) >= 2


def is_definition(title, text):
    """Glossary pages some outlets put in their feed: "Ad size" with the summary "Ad size is the ..."."""
    return len(title.split()) <= 7 and bool(re.match(rf"(?:an? |the )?{re.escape(title)} (?:is|are|was|counts?|means?|refers?|describes?|measures?|shows?)\b", text, re.I))


def story_date(e):
    t = e.get("published_parsed") or e.get("updated_parsed")
    if t:
        return dt.datetime.fromtimestamp(calendar.timegm(t), UTC)
    try:                                   # US trade sites that write dates their own way
        d = dateparser.parse(clean(e.get("published") or e.get("updated")), tzinfos={"ET": -18000, "EST": -18000, "EDT": -14400})
    except (ValueError, OverflowError, TypeError):
        return None
    return (d if d.tzinfo else d.replace(tzinfo=dt.timezone(dt.timedelta(hours=-5)))).astimezone(UTC)


def parse_feed(body, feed, now):
    out, undated = [], []
    for e in feedparser.parse(body).entries[:60]:
        url, title = canonical_url(e.get("link")), clean(e.get("title"))
        if not url or not title:
            continue
        text = clean(e.get("summary"))[:400]
        if feed["filter"] == "ads" and not about_ads(title, text):
            continue
        if is_definition(title, text):
            continue
        t = story_date(e)
        if not t:                          # without a date an old story would look new
            undated.append(e.get("published") or e.get("updated") or "none")
            continue
        when = min(t, now)
        out.append({"url": url, "title": title[:220], "text": text, "source": feed["name"],
                    "date": when.isoformat(timespec="seconds")})
    if undated:
        print(f"  {feed['name']}: {len(undated)} stories skipped, date not understood, for example {undated[0]!r}")
    return out


def collect(root, cfg, old, now):
    """Return (articles, number of feeds read)."""
    feeds = list(csv.DictReader((root / "feeds.csv").open(encoding="utf-8")))
    sess = adstxt.session(cfg["root_url"])
    with ThreadPoolExecutor(8) as ex:
        got = list(ex.map(lambda f: adstxt.get(sess, f["url"], 8_000_000), feeds))
    seen, ok = {a["url"]: a for a in old}, 0
    for f, (body, err) in zip(feeds, got):
        items = parse_feed(body, f, now) if body else []
        if body and not items and not feedparser.parse(body).entries:
            err = "no stories in feed"
        print(f"  {f['name']}: {err or plural(len(items), 'story', 'stories')}")
        ok += not err
        for a in items:
            prev = seen.get(a["url"])
            if prev:                       # keep the first date, so an edited story does not jump back up
                a["date"] = min(a["date"], prev["date"])
            seen[a["url"]] = a
    # Saved stories are checked again, so editing feeds.csv takes effect at once.
    rule = {f["name"]: f["filter"] for f in feeds}
    cut = (now - dt.timedelta(days=KEEP_DAYS)).isoformat()
    return sorted((a for a in seen.values() if a["date"] >= cut and a["source"] in rule and not is_definition(a["title"], a["text"])
                   and (rule[a["source"]] != "ads" or about_ads(a["title"], a["text"]))), key=lambda a: a["date"], reverse=True), ok


def words(s):
    out = []
    for w in re.findall(r"[a-z0-9][a-z0-9&'’.-]*", s.lower()):
        w = re.sub(r"['’]s$", "", w).strip(".'’-")
        if len(w) > 3 and w.endswith("s") and not w.endswith("ss"):
            w = w[:-1]
        if w and w not in STOP:
            out.append(w)
    return out


def vectors(arts):
    docs = []
    for a in arts:
        c = Counter()
        for w in set(words(a["title"])):
            c[w] += 1.0
        for w in set(words(a["text"])):
            c[w] += 0.35
        docs.append(c)
    df = Counter(w for d in docs for w in d)
    out = []
    for d in docs:
        v = {w: x * math.log(1 + len(docs) / df[w]) for w, x in d.items()}
        n = math.sqrt(sum(x * x for x in v.values())) or 1
        out.append({w: x / n for w, x in v.items()})
    return out


def group(arts):
    """Join stories to the group whose average similarity is highest, if it is high enough."""
    vs, groups = vectors(arts), []
    titles = [set(words(a["title"])) for a in arts]
    for i, v in enumerate(vs):
        best, score = None, SAME
        for g in groups:
            if any(len(titles[i] & titles[j]) >= 2 for j in g):
                s = sum(sum(x * vs[j].get(w, 0) for w, x in v.items()) for j in g) / len(g)
                if s >= score:
                    best, score = g, s
        if best is not None:
            best.append(i)
        else:
            groups.append([i])
    return [[arts[i] for i in g] for g in groups]


def rank(groups, weights, now):
    """More outlets and newer stories go up. The heaviest outlet leads each group."""
    out = []
    for g in groups:
        g = sorted(g, key=lambda a: a["date"])
        g = sorted(g, key=lambda a: -weights.get(a["source"], 1))
        age = (now - dt.datetime.fromisoformat(max(a["date"] for a in g))).total_seconds() / 3600
        w = sorted((weights.get(s, 1) for s in {a["source"] for a in g}), reverse=True)
        core = 2.2 if any(CORE.search(a["title"]) for a in g) else 1.4 if any(CORE.search(a["text"]) for a in g) else 1
        out.append((sum(w) * core * 0.5 ** (age / 20), g))
    out.sort(key=lambda x: -x[0])
    front, per = [], Counter()
    for _, g in out:                       # no outlet fills the page on its own
        if len(g) > 1 or per[g[0]["source"]] < 4:
            per[g[0]["source"]] += 1
            front.append(g)
    return front


CSS = """
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);margin:0}
.news{margin-top:14px}
.st{padding:0 0 20px}
.src{font-size:14px;color:var(--dim)}
.st h2{font-size:19px;line-height:1.32;margin:1px 0 0;font-weight:600;text-wrap:pretty}
.st:first-child h2{font-size:clamp(24px,3.5vw,31px);line-height:1.17;letter-spacing:-.015em}
.st h2 a,.new a{color:var(--ink);text-decoration:none}.st h2 a:visited,.new a:visited{color:var(--seen)}
.st h2 a:hover,.new a:hover{text-decoration:underline}
.also{font-size:14px;color:var(--dim);margin:4px 0 0}
.side>section{margin-bottom:38px}.side h2{padding-bottom:7px;border-bottom:1px solid var(--line)}
.mini{display:grid;grid-template-columns:18px 1fr;gap:6px;padding:5px 0;font-size:15px}
.new{list-style:none;margin:0;padding:0}.new li{padding:8px 0;font-size:15px;line-height:1.38}
.river{max-width:720px}.river .new li{padding:7px 0;font-size:16px}
.take{padding:12px 0 2px}.take h3{font-size:15px;line-height:1.35;font-weight:600;margin:0;border:0;padding:0}
.take h3 a{color:var(--ink);text-decoration:none}.take h3 a:hover{text-decoration:underline}.take p{margin:5px 0 4px;font-size:15px;line-height:1.5}
.st+.takes{margin:6px 0 30px;padding:14px 0 10px;border-top:1px solid var(--line);border-bottom:1px solid var(--line)}
.sp{display:block;color:var(--ink);text-decoration:none;font-size:15px}
"""
JS = """
{const k=document.getElementById('takes'),s=document.querySelectorAll('.st');if(k&&s[2]&&getComputedStyle(document.querySelector('.cols')).gridTemplateColumns.split(' ').length<2)s[2].after(k)}
document.querySelectorAll('time').forEach(t=>{const m=Math.max(0,(Date.now()-new Date(t.dateTime))/6e4);
t.textContent=m<60?Math.max(1,Math.round(m))+' min ago':m<1440?Math.round(m/60)+' hr ago':Math.round(m/1440)+(m<2160?' day ago':' days ago')})
"""


def link(a):
    return f'<a href="{h(a["url"])}">{h(a["title"])}</a>'


def when(iso):
    d = dt.datetime.fromisoformat(iso)
    return f'<time datetime="{iso}">{d.strftime("%b")} {d.day}</time>'


def row(a):
    return f'<li>{link(a)} <span class="src">{h(a["source"])}, {when(a["date"])}</span></li>'


def stories(front):
    out = ""
    for g in front:
        lead, others, used = g[0], [], {g[0]["source"]}
        for a in g[1:]:                    # one link per other outlet
            if a["source"] not in used:
                used.add(a["source"])
                others.append(f'<a href="{h(a["url"])}" title="{h(a["title"])}">{h(a["source"])}</a>')
        also = f'<p class="also">More: {", ".join(others)}</p>' if others else ""
        out += (f'<article class="st"><div class="src">{h(lead["source"])}, {when(lead["date"])}</div>'
                f"<h2>{link(lead)}</h2>{also}</article>")
    return out or '<p class="empty">No stories yet. The feeds are read every hour.</p>'


def take_items(takes):
    return "".join(f'<div class="take"><h3>{link(t)}</h3><p>{h(t["take"])}</p><div class="src">On {h(t["source"])}, {when(t["date"])}</div></div>' for t in takes)


def takes_box(cfg, takes, now):
    """The newest day's takes, for up to four days. Nothing is shown when there is none."""
    recent = [t for t in takes if t["date"][:10] >= (now.date() - dt.timedelta(days=4)).isoformat()]
    today = [t for t in recent if t["date"][:10] == recent[0]["date"][:10]][:4] if recent else []
    if not today:
        return ""
    return (f'<section class="takes" id="takes"><h2>Buyer\u2019s take</h2>{take_items(today)}'
            f'<p class="note"><a href="{h(root_url(cfg))}/buyers-take/">All takes</a></p></section>')


def takes_page(site, cfg, takes):
    if not takes:
        return
    by_day = {}
    for t in takes:
        by_day.setdefault(t["date"][:10], []).append(t)
    body = "".join(f'<section class="day"><h3>{nice(d)}</h3>{take_items(x)}</section>' for d, x in by_day.items())
    (site / "buyers-take").mkdir(parents=True, exist_ok=True)
    (site / "buyers-take" / "index.html").write_text(page(
        cfg, f"Buyer\u2019s take | {cfg['hub_name']}", "Short comments on the day's ad tech news, for people who buy media.", "/buyers-take/",
        f'<main class="river"><h1>Buyer\u2019s take</h1><p class="sub">What the day\u2019s ad tech news means if you buy media.</p>{body}</main><p style="margin:50px 0"></p>',
        active="buyers-take/", css=CSS, js=JS))


def changes_box(cfg, title, evs, pubs, noun, path, now, empty=""):
    if not cfg.get("show_tracker", True):
        return ""
    names = {p["domain"]: p["name"] for p in pubs}
    week = (now.date() - dt.timedelta(days=6)).isoformat()
    sign = {"new": ("+", "a"), "gone": ("&minus;", "r")}
    items = "".join('<div class="mini"><span class="g {1}">{0}</span><span>{2}</span></div>'.format(
        *sign.get(x["kind"], ("&plusmn;", "c")), h(tell(x, names, noun)))
        for x in digest([e for e in evs if e["date"] >= week])[:5]) or empty
    if not items:
        return ""
    return f'<section><h2>{title}</h2>{items}<p class="note"><a href="{h(root_url(cfg))}/{path}/">See the tracker</a></p></section>'


def write(site, cfg, arts, web, ctv, feeds, now, takes=(), direct=None):
    """web and ctv are (events, publishers) from the two trackers."""
    weights = {f["name"]: float(f["weight"]) for f in feeds}
    tv = {f["name"] for f in feeds if f.get("topic") == "ctv"}
    url = root_url(cfg)
    cut = (now - dt.timedelta(hours=FRONT_HOURS)).isoformat()
    front = rank(group([a for a in arts if a["date"] >= cut]), weights, now)[:25]
    shown = {a["url"] for g in front for a in g}
    ctv_arts = [a for a in arts if a["source"] in tv or CTV.search(a["title"])]

    side, per = [], Counter()
    for a in arts:
        if a["url"] not in shown and per[a["source"]] < 3:
            per[a["source"]] += 1
            side.append(a)
    newest = "".join(row(a) for a in side[:10])
    tv_side, per = [], Counter()
    for a in ctv_arts:
        if a["url"] not in shown and per[a["source"]] < 2:
            per[a["source"]] += 1
            tv_side.append(a)
    tv_box = (f'<section><h2>CTV</h2><ul class="new">{"".join(row(a) for a in tv_side[:5])}</ul>'
              f'<p class="note"><a href="{h(url)}/ctv/">All CTV news</a></p></section>') if tv_side else ""
    sp = cfg.get("sponsor")
    sponsor = (f'<section><h2>Sponsor</h2><a class="sp" rel="sponsored noopener" href="{h(sp["url"])}">'
               f'<b>{h(sp["name"])}</b><br>{h(sp["text"])}</a></section>') if sp else ""
    updated = f'<p class="note" style="margin-top:18px">Updated {when(now.isoformat(timespec="seconds"))}</p>'
    body = f"""<main><h1 class="sr">Top ad tech news</h1>{updated}
<div class="cols news"><div>{stories(front)}</div><aside class="side">{takes_box(cfg, takes, now)}{claims.box(cfg, direct)}{sponsor}
{changes_box(cfg, "Ads.txt changes", *web, "site", "ads-txt-tracker", now)}{tv_box}
{f'<section><h2>Latest</h2><ul class="new">{newest}</ul><p class="note"><a href="{h(url)}/latest/">All headlines</a></p></section>' if newest else ''}
<section><h2>Weekly email</h2><p class="note" style="margin:8px 0 10px">Which publishers added or dropped which ad partners.</p>{signup(cfg)}</section></aside></div></main>"""

    tv_front = rank(group(ctv_arts), weights, now)[:30]
    waiting = '<p class="note" style="margin-top:10px">No confirmed change in the last 7 days.</p>'
    tv_body = f"""<main><h1>CTV advertising news</h1><p class="sub">Connected TV and streaming ad stories from the last {KEEP_DAYS} days.</p>
<div class="cols news"><div>{stories(tv_front)}</div><aside class="side">{claims.box(cfg, direct, 8)}
{changes_box(cfg, "App-ads.txt changes", *ctv, "app publisher", "ctv/app-ads-txt", now, waiting)}</aside></div></main>"""
    takes_page(site, cfg, takes)
    (site / "ctv").mkdir(parents=True, exist_ok=True)
    (site / "ctv" / "index.html").write_text(page(
        cfg, f"CTV advertising news | {cfg['hub_name']}", "Connected TV and streaming ad stories, with daily app-ads.txt changes at CTV app publishers.",
        "/ctv/", tv_body, active="ctv/", css=CSS, js=JS))
    by_day = {}
    for a in arts:
        by_day.setdefault(a["date"][:10], []).append(a)
    river = "".join(f'<section class="day"><h3>{nice(d)}</h3><ul class="new">{"".join(row(a) for a in xs)}</ul></section>' for d, xs in by_day.items())
    (site / "latest").mkdir(parents=True, exist_ok=True)
    (site / "latest" / "index.html").write_text(page(
        cfg, f"Latest ad tech headlines | {cfg['hub_name']}", "Every ad tech headline from the last seven days, newest first.", "/latest/",
        f'<main class="river"><h1>Latest headlines</h1><p class="sub">Every story from the last {KEEP_DAYS} days, newest first.</p>{river}</main><p style="margin:50px 0"></p>',
        active="latest/", css=CSS, js=JS))
    site.mkdir(parents=True, exist_ok=True)
    (site / "index.html").write_text(page(
        cfg, f"{cfg['hub_name']}: top ad tech news",
        "The day's most important programmatic and ad tech stories, gathered from across the trade press.",
        "/", body, active="", css=CSS, js=JS))
    items = "".join(
        f"<item><title>{h(g[0]['title'])}</title><link>{h(g[0]['url'])}</link><guid>{h(g[0]['url'])}</guid>"
        f"<source url=\"{h(root_url(cfg))}/\">{h(g[0]['source'])}</source>"
        f"<pubDate>{format_datetime(dt.datetime.fromisoformat(g[0]['date']))}</pubDate></item>\n" for g in front)
    (site / "feed.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>{h(cfg["hub_name"])}</title>'
        f"<link>{h(root_url(cfg))}/</link><description>Ad tech headlines</description>\n{items}</channel></rss>\n")
