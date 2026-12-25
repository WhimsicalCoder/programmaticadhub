"""Find the sites Americans visit most that sell programmatic ads: see .github/workflows/discover.yml

Candidates are sites in Google's public Chrome usage list (CrUX), most visited group first and
ordered by Tranco rank inside each group. A site counts when its ads.txt lists at least 5 ad
partners, 3 of them known exchanges. Writes data/top_sites_us.csv."""
import argparse
import csv
import datetime
import gzip
import io
import json
import os
import re
import time
import zipfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from urllib.parse import urlparse

import requests
import tldextract

from . import adstxt
from .systems import NAMES, canonical

# US list: sites ranked by page loads from Chrome users in the United States, one file per month.
CRUX = "https://raw.githubusercontent.com/InternetHealthReport/crux-top-lists-country/main/data/country/us/{}.csv.gz"
TRANCO = "https://tranco-list.eu/top-1m.csv.zip"
ADULT = re.compile(r"porn|xxx|xvid|xnxx|hentai|sex|nude|escort|camgirl|xhamster|redtube|onlyfans|milf|erotic|rule34|casino|betting", re.I)
# Country endings of sites aimed at other countries. Endings such as .co, .io or .tv are used worldwide.
WORLDWIDE = set("co io tv me gg us fm to ly im ai cc sh is la so uk ca".split())
KNOWN = set(NAMES.values())
root = tldextract.TLDExtract(suffix_list_urls=())


def candidates():
    tr = {}
    z = zipfile.ZipFile(io.BytesIO(requests.get(TRANCO, timeout=120).content))
    for line in z.read(z.namelist()[0]).decode().splitlines():
        r, d = line.strip().split(",")
        tr[d] = int(r)
    month = datetime.date.today().replace(day=1)
    for _ in range(4):                     # newest month that has been published
        body = requests.get(CRUX.format(month.strftime("%Y%m")), timeout=120)
        if body.ok:
            print("US list for", month.strftime("%B %Y"))
            break
        month = (month - datetime.timedelta(days=1)).replace(day=1)
    body.raise_for_status()
    best = {}
    for row in csv.DictReader(io.StringIO(gzip.decompress(body.content).decode())):
        e = root(urlparse(row["origin"]).hostname or "")
        d = f"{e.domain}.{e.suffix}"
        if e.domain and e.suffix:
            best[d] = min(best.get(d, 10**9), int(row["rank"]))
    print(len(tr), "Tranco domains,", len(best), "Chrome-visited sites")
    return sorted(((b, tr.get(d, 10**7), d) for d, b in best.items() if not ADULT.search(d)
                   and (len(d.rsplit(".", 1)[1]) > 2 or d.rsplit(".", 1)[1] in WORLDWIDE)))


def fetch(sess, domain):
    """Like adstxt.fetch_ads_txt, but gives up on a site after 15 seconds in all."""
    end = time.time() + 15
    err = None
    for host in (domain, "www." + domain):
        if time.time() > end:
            break
        try:
            with sess.get(f"https://{host}/ads.txt", timeout=(5, 6), stream=True) as r:
                if r.status_code != 200:
                    err = err or f"HTTP {r.status_code}"
                    continue
                buf = bytearray()
                for chunk in r.iter_content(8192):
                    buf += chunk
                    if len(buf) > 3_000_000 or time.time() > end:
                        break
        except Exception as e:             # one odd server must not stop the search
            err = err or type(e).__name__
            continue
        text = bytes(buf).decode("utf-8", "replace")
        if text.lstrip("\ufeff \r\n\t")[:1] == "<":
            err = err or "web page instead of a text file"
            continue
        recs = adstxt.parse(text)
        if recs:
            return recs, None
        err = err or "no seller lines"
    return None, err


def search(shard, of, top, minutes, out):
    end = time.time() + minutes * 60
    sess = adstxt.session("https://programmaticadhub.com")
    sess.mount("https://", requests.adapters.HTTPAdapter(pool_connections=200, pool_maxsize=200))
    cand = candidates()[:top][shard::of]
    found, why, done = [], Counter(), 0
    ex = ThreadPoolExecutor(90)
    jobs = {ex.submit(fetch, sess, c[2]): c for c in cand}
    try:
        for f in as_completed(jobs, timeout=max(1, end - time.time())):
            c, (recs, err) = jobs[f], f.result()
            done += 1
            if not recs:
                why[err] += 1
                continue
            partners = {canonical(r[0]) for r in recs}
            if len(partners) < 5 or len(partners & KNOWN) < 3:
                why["too few ad partners"] += 1
                continue
            found.append([c[2], c[0], c[1] if c[1] < 10**7 else "", len(partners), len(recs), sum(r[2] == "DIRECT" for r in recs)])
    except TimeoutError:
        print("time is up")
    Path(out).write_text(json.dumps({"found": found, "why": why, "done": done, "of": len(cand)}))
    print(f"checked {done} of {len(cand)}, found {len(found)}", why.most_common(8), flush=True)
    os._exit(0)                            # do not wait for stragglers


def merge(folder, want):
    found, why, done, of = [], Counter(), 0, 0
    for p in Path(folder).rglob("*.json"):
        d = json.loads(p.read_text())
        found += d["found"]
        why.update(d["why"])
        done += d["done"]
        of += d["of"]
    found.sort(key=lambda x: (x[1], x[2] or 10**7))
    print(f"checked {done} of {of}, found {len(found)}, not used: {why.most_common(12)}")
    if len(found) < want * 0.8:
        raise SystemExit("Too few sites found. The saved list is unchanged.")
    found = found[:want]
    with (Path(__file__).resolve().parent.parent / "data" / "top_sites_us.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["domain", "us_top", "partners", "lines", "direct_lines"])
        w.writerows([x[0], x[1], *x[3:]] for x in found)
    print("kept", len(found), "total lines", sum(x[4] for x in found), "groups", sorted(Counter(x[1] for x in found).items()))
    print("endings", Counter(x[0].rsplit(".", 1)[1] for x in found).most_common(15))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--shard", type=int, default=0)
    ap.add_argument("--of", type=int, default=1)
    ap.add_argument("--top", type=int, default=72000)
    ap.add_argument("--minutes", type=float, default=20)
    ap.add_argument("--out", default="part.json")
    ap.add_argument("--merge")
    ap.add_argument("--want", type=int, default=5000)
    a = ap.parse_args()
    if a.merge:
        merge(a.merge, a.want)
    else:
        search(a.shard, a.of, a.top, a.minutes, a.out)
