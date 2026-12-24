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

from . import adstxt
from .diff import importance
from .render import plural, say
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
                  r"applovin|doubleverify|integral ad science|ctv|connected tv|retail media|identity|third[- ]party cookies?|"
                  r"global privacy control|ad fraud|invalid traffic|viewability|iab tech lab|amazon ads|ad manager|agentic|ai agents|p?dooh)\b", re.I)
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


def parse_feed(body, feed, now):
    out = []
    for e in feedparser.parse(body).entries[:60]:
        url, title = canonical_url(e.get("link")), clean(e.get("title"))
        if not url or not title:
            continue
        text = clean(e.get("summary"))[:400]
        if feed["filter"] == "ads" and not ADS.search(f"{title} {text}"):
            continue
        t = e.get("published_parsed") or e.get("updated_parsed")
        when = min(dt.datetime.fromtimestamp(calendar.timegm(t), UTC), now) if t else now
        out.append({"url": url, "title": title[:220], "text": text, "source": feed["name"],
                    "date": when.isoformat(timespec="seconds")})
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
    cut = (now - dt.timedelta(days=KEEP_DAYS)).isoformat()
    return sorted((a for a in seen.values() if a["date"] >= cut), key=lambda a: a["date"], reverse=True), ok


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
h1.front{font-size:22px;letter-spacing:0;margin:34px 0 2px;max-width:none}
.news{margin-top:30px}
.st{padding:18px 0;border-bottom:1px solid var(--line)}
.st h2{font-size:19px;line-height:1.35;margin:3px 0 0;text-wrap:pretty}
.st:first-of-type h2{font-size:clamp(25px,3.6vw,34px);line-height:1.18;letter-spacing:-.015em}
.st h2 a,.new a,.also a{color:var(--ink);text-decoration:none}
.st h2 a:hover,.new a:hover,.also a:hover{text-decoration:underline;text-decoration-color:var(--violet)}
.src{font-size:14px;color:var(--dim)}.src b{font-weight:500;color:var(--violet)}
.also{list-style:none;margin:9px 0 0;padding:0 0 0 14px;border-left:2px solid var(--line);font-size:15px}
.also li{padding:3px 0}.also a{color:hsl(210 30% 86%)}
.side>section{margin-bottom:46px}.side h2{font-size:18px}
.mini{display:grid;grid-template-columns:20px 1fr;gap:8px;padding:9px 0;border-bottom:1px solid var(--line);font-size:15px}
.new{list-style:none;margin:8px 0 0;padding:0}.new li{padding:9px 0;border-bottom:1px solid var(--line);font-size:15px;line-height:1.4}
.sp{border:1px solid var(--line);border-radius:10px;padding:16px;display:block;color:var(--ink);text-decoration:none}
"""
JS = """
document.querySelectorAll('time').forEach(t=>{const m=Math.max(0,(Date.now()-new Date(t.dateTime))/6e4);
t.textContent=m<60?Math.max(1,Math.round(m))+' min ago':m<1440?Math.round(m/60)+' hr ago':Math.round(m/1440)+(m<2160?' day ago':' days ago')})
"""


def link(a):
    return f'<a href="{h(a["url"])}">{h(a["title"])}</a>'


def when(iso):
    d = dt.datetime.fromisoformat(iso)
    return f'<time datetime="{iso}">{d.strftime("%b")} {d.day}</time>'


def write(site, cfg, arts, evs, pubs, weights, now):
    cut = (now - dt.timedelta(hours=FRONT_HOURS)).isoformat()
    front = rank(group([a for a in arts if a["date"] >= cut]), weights, now)[:25]
    shown = {a["url"] for g in front for a in g}
    main = ""
    for g in front:
        lead, rest, used = g[0], [], {g[0]["source"]}
        for a in g[1:]:                    # one line per other outlet
            if a["source"] not in used:
                used.add(a["source"])
                rest.append(a)
        also = "".join(f'<li>{link(a)} <span class="src">{h(a["source"])}</span></li>' for a in rest[:6])
        main += (f'<article class="st"><div class="src"><b>{h(lead["source"])}</b>, {when(lead["date"])}</div><h2>{link(lead)}</h2>'
                 + (f'<ul class="also">{also}</ul>' if also else "") + "</article>")
    main = main or '<p class="empty">No stories yet. The feeds are read every two hours.</p>'

    names = {p["domain"]: p["name"] for p in pubs}
    week = (now.date() - dt.timedelta(days=6)).isoformat()
    top = sorted((e for e in evs if e["date"] >= week), key=importance, reverse=True)[:6]
    sign = {"new": ("+", "a"), "gone": ("&minus;", "r")}
    moves = "".join('<div class="mini"><span class="g {1}">{0}</span><span>{2}</span></div>'.format(
        *sign.get(e["kind"], ("&plusmn;", "c")), h(say(e, names))) for e in top)
    moves = moves or f'<p class="note">We check {len(pubs)} publishers every day. No confirmed change in the last 7 days.</p>'
    newest = "".join(f'<li>{link(a)}<div class="src">{h(a["source"])}, {when(a["date"])}</div></li>'
                     for a in [a for a in arts if a["url"] not in shown][:12])
    sp = cfg.get("sponsor")
    sponsor = (f'<section><p class="note" style="margin:0 0 6px">Sponsor</p><a class="sp" rel="sponsored noopener" href="{h(sp["url"])}">'
               f'<b>{h(sp["name"])}</b><br>{h(sp["text"])}</a></section>') if sp else ""
    body = f"""<main><h1 class="front">Ad tech headlines</h1><p class="note" style="margin:0">From {len({a['source'] for a in arts})} publications, grouped by story. Updated {when(now.isoformat(timespec="seconds"))}.</p>
<div class="cols news"><div>{main}</div><aside class="side">{sponsor}
<section><h2>Ads.txt changes this week</h2>{moves}<p class="note"><a href="{h(root_url(cfg))}/ads-txt-tracker/">See every change</a></p></section>
<section><h2>Weekly email</h2><p class="note" style="margin:2px 0 12px">Which publishers added or dropped which ad partners.</p>{signup(cfg)}</section>
{f'<section><h2>More headlines</h2><ul class="new">{newest}</ul></section>' if newest else ''}</aside></div></main>"""
    site.mkdir(parents=True, exist_ok=True)
    (site / "index.html").write_text(page(
        cfg, f"Ad tech headlines and ads.txt changes | {cfg['hub_name']}",
        "The day's programmatic and ad tech stories, grouped across publications, with daily ads.txt changes at large publishers.",
        "/", body, active="", css=CSS, js=JS))
    items = "".join(
        f"<item><title>{h(g[0]['title'])}</title><link>{h(g[0]['url'])}</link><guid>{h(g[0]['url'])}</guid>"
        f"<source url=\"{h(root_url(cfg))}/\">{h(g[0]['source'])}</source>"
        f"<pubDate>{format_datetime(dt.datetime.fromisoformat(g[0]['date']))}</pubDate></item>\n" for g in front)
    (site / "feed.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>{h(cfg["hub_name"])}</title>'
        f"<link>{h(root_url(cfg))}/</link><description>Ad tech headlines</description>\n{items}</channel></rss>\n")
