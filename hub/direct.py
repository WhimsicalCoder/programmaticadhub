"""Check DIRECT claims: does the SSP's own sellers.json agree? python -m hub.direct ctv

For every DIRECT line the SSP's file gives one of these answers:
  match          the account belongs to this publisher (same owner domain, or the same company name)
  other          the account is registered to a different company, as a publisher
  intermediary   the SSP says the account is an intermediary, not a publisher
  confidential   the SSP hides who owns the account
  unknown        the SSP does not list the account
  unchecked      the SSP has no readable sellers.json"""
import argparse
import datetime as dt
import json
import re
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlparse

import tldextract

from . import adstxt, tracker
from .systems import canonical

URLS = {"google.com": "https://realtimebidding.google.com/sellers.json"}
_tld = tldextract.TLDExtract(suffix_list_urls=())


def root(x):
    x = (x or "").strip().lower()
    e = _tld(urlparse(x if "://" in x else "http://" + x).hostname or "")
    return f"{e.domain}.{e.suffix}" if e.domain and e.suffix else None


def brand(x):
    return re.sub(r"[^a-z0-9]", "", re.sub(r"\b(inc|llc|ltd|corp|co|company|media|group|holdings|networks?|the)\b", " ", (x or "").lower()))


def sellers(sess, system, want):
    """{account id: (type, domain, name, confidential)} for the wanted ids, or None if there is no readable file."""
    body, err = adstxt.get(sess, URLS.get(system, f"https://{system}/sellers.json"), 600_000_000)
    if not body:
        return None, err
    try:
        rows = json.loads(body.decode("utf-8-sig", "replace"), strict=False).get("sellers")
        assert isinstance(rows, list)
    except (ValueError, AttributeError, AssertionError):
        return None, "not valid"
    out = {}
    for s in rows:
        if isinstance(s, dict) and (i := str(s.get("seller_id", "")).strip().lower()) in want:
            out[i] = (str(s.get("seller_type", "")).upper(), root(s.get("domain")), str(s.get("name") or "")[:80], bool(s.get("is_confidential")))
    return out, None


def judge(rec, book, owners, names):
    if book is None:
        return "unchecked", None
    s = book.get(rec[1].lower())
    if s is None:
        return "unknown", None
    kind, domain, name, hidden = s
    if domain in owners or (brand(name) and brand(name) in names):
        return "match", s                  # its own account, whatever type the SSP gave it
    if hidden:
        return "confidential", s
    return ("intermediary" if kind == "INTERMEDIARY" else "other"), s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["ctv", "web", "due"])
    ap.add_argument("--out", default="data/ctv/direct.json")
    a = ap.parse_args()
    base = Path(__file__).resolve().parent.parent
    if a.what == "due":                    # exit code 0 when this week has no check yet
        day = dt.datetime.now(dt.timezone.utc).date()
        monday = (day - dt.timedelta(days=day.weekday())).isoformat()
        raise SystemExit(0 if tracker.load(Path(a.out), {}).get("date", "") < monday else 1)
    track, pubs = (tracker.CTV, tracker.ctv_list(base)) if a.what == "ctv" else (tracker.WEB, tracker.web_list(base))
    sess = adstxt.session("https://programmaticadhub.com")

    def one(p):
        meta = {}
        recs, err = adstxt.fetch_ads_txt(sess, p["domain"], track["file"], meta=meta)
        return p, recs, meta
    with ThreadPoolExecutor(32) as ex:
        got = [x for x in ex.map(one, pubs) if x[1]]
    want = defaultdict(set)
    for _, recs, _ in got:
        for r in recs:
            if r[2] == "DIRECT":
                want[r[0]].add(r[1].lower())
    print(len(got), "files,", len(want), "ad systems,", sum(map(len, want.values())), "DIRECT accounts")
    books, bad = {}, {}
    small = [s for s in want if s not in URLS]
    with ThreadPoolExecutor(6) as ex:
        for s, (b, err) in zip(small, ex.map(lambda s: sellers(sess, s, want[s]), small)):
            books[s] = b
            if b is None:
                bad[s] = err
    for s in URLS:
        if s in want:
            books[s], err = sellers(sess, s, want[s])
            print(s, "accounts found:", len(books[s] or []), err or "")
    out, total = [], Counter()
    for p, recs, meta in got:
        owners = {root(p["domain"]), *(root(x) for x in meta.get("OWNERDOMAIN", []))} - {None}
        names = {brand(p["name"]), brand(root(p["domain"]).split(".")[0])} - {""}
        c, lines, accounts = Counter(), [], set()
        both = {(canonical(r[0]), r[1].lower()) for r in recs if r[2] == "RESELLER"}   # allowed: one account used both ways
        for r in sorted(recs):
            if r[2] == "DIRECT":
                accounts.add((canonical(r[0]), r[1].lower()))
                v, s = judge(r, books[r[0]], owners, names)
                c[v] += 1
                if v == "intermediary" and (canonical(r[0]), r[1].lower()) in both:
                    v = "both"
                if v in ("intermediary", "other", "unknown"):
                    lines.append([v, r[0], r[1], *(s[:3] if s else (None, None, None))])
        total.update(c)
        out.append({"domain": p["domain"], "name": p["name"], "apps": p.get("apps"), "owner": sorted(owners),
                    "manager": meta.get("MANAGERDOMAIN", []) + meta.get("INVENTORYPARTNERDOMAIN", []), "counts": c, "lines": lines, "accounts": len(accounts)})
    print(total)
    usable, pubs = clear_cases(out, books, want)
    old = tracker.load(Path(a.out), {})
    if len(out) < 0.7 * old.get("files", 0) or len(usable) < 0.7 * old.get("systems", 0):
        raise SystemExit(f"Not saved: only {len(out)} files and {len(usable)} ad systems could be read, last time {old['files']} and {old['systems']}")
    flagged = sum(len(p["rows"]) for p in pubs)
    today = dt.datetime.now(dt.timezone.utc).date().isoformat()
    now = {"date": today, "files": len(out), "different": len(pubs), "with": sum(bool(p["rows"]) for p in pubs),
           "accounts": sum(p["accounts"] for p in pubs), "flagged": flagged}
    print(now, len(usable), "of", len(want), "ad systems usable")
    for p in sorted(pubs, key=lambda p: -len(p["rows"]))[:12]:
        print("  ", p["domain"], len(p["rows"]), "of", p["accounts"])
    history = [h for h in old.get("history", []) if h["date"] != today] + [now]
    tracker.save(Path(a.out), {**now, "systems": len(usable), "systems_all": len(want), "pubs": pubs, "history": history[-60:]})


# Companies with one owner. An account of a sister company is not a middleman.
FAMILIES = [x.split() for x in (
    "lgchannels.com lgads.tv lg.com",
    "samsungtvplus.com samsung.com samsungads.com",
    "scripps.com courttv.com scrippsnews.com 10news.com wrtv.com tablotv.com ionplus.com",
    "disney.com disneyplus.com espn.com hulu.com abc7.com 6abc.com abcnews.com go.com abc.com",
    "nbcuni.com nbc.com nbcnews.com nbcsports.com bravotv.com peacocktv.com telemundo.com cnbc.com oxygen.com xfinity.com comcast.com freewheel.tv sky.com xumo.com msnbc.com",
    "wbd.com warnermedia.com cnn.com tbs.com adultswim.com foodnetwork.com hgtv.com discovery.com hbomax.com max.com",
    "fox.com foxnews.com foxbusiness.com foxsports.com foxlocal.com tubitv.com tubi.tv",
    "paramount.com paramountplus.com pluto.tv cbsnews.com cbssports.com cbs.com",
    "aetv.com mylifetime.com history.com aenetworks.com",
    "vix.com univision.com univisionnow.com televisaunivision.com",
    "vizio.com walmart.com vibe.co",
    "sling.com dish.com dishnetwork.com",
    "nexstar.tv abc27.com newsnationnow.com cwtv.com wvnstv.com lkqd.net lkqd.com",
    "sinclair.com sbgi.net tennischannel.com newson.us compulse.com",
    "streamtwc.com weather.com localnow.com entertainmentstudios.com allenmedia.tv",
    "bell.ca tsn.ca crave.ca bellmedia.ca", "rogers.com sportsnet.ca rogerssportsandmedia.com",
    "victoryplus.com aparentmedia.com", "tmbi.com failarmy.tv thepetcollective.tv familyhandyman.tv",
    "iheart.com iheartmedia.com tritondigital.com", "rakuten.tv rakuten.com",
    "atresplayer.com atresmedia.com smartclip.net smartclipspain.com", "plus.rtl.de rtl.de ad-alliance.de ip.at",
    "yahoo.com aol.com", "magnite.com springserve.com telaria.com tremorhub.com rubiconproject.com spotx.tv",
    "amazon.com aps.amazon.com", "sovrn.com lijit.com", "sharethrough.com districtm.io smartadserver.com equativ.com",
    "verve.com pubnative.net smaato.com", "xandr.com appnexus.com microsoft.com")]
FAMILY = {root(d): i for i, x in enumerate(FAMILIES) for d in x}


def family(domain):
    return FAMILY.get(root(domain), root(domain))


def house_bidding(domain, name):
    """Accounts an SSP opens for Google's or Amazon's own bidding services. They are always intermediaries, by design."""
    return domain in ("google.com", "amazon.com") or bool(re.search(r"\b(EB|OB|open bidding|exchange bidding|EBDA|TAM|UAM)\b", name or ""))


def clear_cases(out, books, want):
    """Only the plain contradiction: the publisher says DIRECT, the SSP says intermediary.

    Left out: SSPs whose two files do not use the same account numbers, Google and Amazon bidding accounts,
    accounts of a sister company, of the SSP itself or of a manager or inventory partner named in the file,
    accounts the file also lists as RESELLER, and accounts of other publishers, which CTV services
    list for good reasons (channels sell their own share). Companies with the same file are shown once."""
    usable = {x for x, b in books.items() if b and len(b) >= 0.4 * len(want[x])}
    pubs, seen = [], {}
    for p in out:
        own, mine = {family(x) for x in (p["domain"], *p["owner"], *p["manager"])}, {}
        for v, system, account, kind, domain, name in p["lines"]:
            if (v == "intermediary" and system in usable and not house_bidding(domain, name)
                    and family(domain) not in own and family(domain) != family(system)):
                mine.setdefault((canonical(system), account.lower()), [system, account, name or domain or "Name not given", domain or ""])
        key = (tuple((x[1], x[2]) for x in p["lines"]), p["accounts"])
        if p["lines"] and key in seen:
            seen[key]["same"].append(p["domain"])
            continue
        checked = sum(n for v, n in p["counts"].items() if v in ("match", "other", "intermediary"))
        entry = {"domain": p["domain"], "same": [], "accounts": p["accounts"], "checked": checked, "rows": list(mine.values())}
        seen[key] = entry
        if p["accounts"]:
            pubs.append(entry)
    return usable, pubs


if __name__ == "__main__":
    main()
