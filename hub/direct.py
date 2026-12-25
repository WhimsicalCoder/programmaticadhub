"""Check DIRECT claims: does the SSP's own sellers.json agree? python -m hub.direct ctv --out direct.json

For every DIRECT line the SSP's file gives one of these answers:
  match          the account belongs to this publisher (same owner domain, or the same company name)
  other          the account is registered to a different company, as a publisher
  intermediary   the SSP says the account is an intermediary, not a publisher
  confidential   the SSP hides who owns the account
  unknown        the SSP does not list the account
  unchecked      the SSP has no readable sellers.json"""
import argparse
import base64
import json
import re
import zlib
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
    ap.add_argument("what", choices=["ctv", "web"])
    ap.add_argument("--out", default="direct.json")
    a = ap.parse_args()
    base = Path(__file__).resolve().parent.parent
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
        c, lines = Counter(), []
        for r in sorted(recs):
            if r[2] == "DIRECT":
                v, s = judge(r, books[r[0]], owners, names)
                c[v] += 1
                if v in ("intermediary", "other", "unknown"):
                    lines.append([v, r[0], r[1], *(s[:3] if s else (None, None, None))])
        total.update(c)
        out.append({"domain": p["domain"], "name": p["name"], "apps": p.get("apps"), "owner": sorted(owners),
                    "manager": meta.get("MANAGERDOMAIN", []), "counts": c, "lines": lines})
    Path(a.out).write_text(json.dumps({"pubs": out, "total": total, "unreadable": bad}, ensure_ascii=False))
    print(total)
    usable, pubs2, rows = clear_cases(out, books, want)
    print("USABLE", len(usable), "of", len(want), "ad systems")
    pack = base64.b64encode(zlib.compress(json.dumps([pubs2, rows], ensure_ascii=False).encode(), 9)).decode()
    for i in range(0, len(pack), 3000):
        print("PACK", pack[i:i + 3000])


def google_bidding(s):
    """Accounts an SSP opens for Google's Open Bidding or Exchange Bidding. They are always intermediaries, by design."""
    return s[1] == "google.com" or bool(re.search(r"\b(EB|OB|open bidding|exchange bidding|EBDA)\b", s[2] or ""))


def clear_cases(out, books, want):
    """Only the plain contradiction: the publisher says DIRECT, the SSP says intermediary.

    Left out: SSPs whose two files do not use the same account numbers, Google bidding accounts, and
    accounts of other publishers, which CTV services list for good reasons (channels sell their own share)."""
    usable = {x for x, b in books.items() if b and len(b) >= 0.4 * len(want[x])}
    rows, pubs = [], []
    seen_files = {}
    for p in out:
        mine = {}
        for v, system, account, kind, domain, name in p["lines"]:
            if v == "intermediary" and system in usable and not google_bidding((kind, domain, name)):
                mine.setdefault((canonical(system), account.lower()), [system, account, name, domain])
        total = sum(p["counts"].values())
        key = tuple(sorted(map(tuple, (x[:2] for x in p["lines"])))), total
        twin = seen_files.setdefault(key, p["domain"]) if p["lines"] else p["domain"]
        pubs.append([p["domain"], p["name"], int(p["apps"] or 0), total, len(mine), "" if twin == p["domain"] else twin])
        rows += [[p["domain"], *x] for x in mine.values()]
    return usable, pubs, rows


if __name__ == "__main__":
    main()
