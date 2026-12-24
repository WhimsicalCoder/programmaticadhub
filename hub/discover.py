"""Find the most visited sites that sell programmatic ads: python -m hub.discover --want 5000

Candidates are sites in Google's public Chrome usage list (CrUX), most visited group first and
ordered by Tranco rank inside each group. A site counts when its ads.txt lists at least 5 ad
partners, 3 of them known exchanges. Writes data/top_sites.csv."""
import argparse
import csv
import gzip
import io
import re
import zipfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlparse

import requests
import tldextract

from . import adstxt
from .systems import NAMES, canonical

CRUX = "https://raw.githubusercontent.com/zakird/crux-top-lists/main/data/global/current.csv.gz"
TRANCO = "https://tranco-list.eu/top-1m.csv.zip"
ADULT = re.compile(r"porn|xxx|xvid|xnxx|hentai|sex|nude|escort|camgirl|xhamster|redtube|onlyfans|milf|erotic|rule34|casino|betting", re.I)
KNOWN = set(NAMES.values())
root = tldextract.TLDExtract(suffix_list_urls=())


def candidates():
    tr = {}
    z = zipfile.ZipFile(io.BytesIO(requests.get(TRANCO, timeout=120).content))
    for line in z.read(z.namelist()[0]).decode().splitlines():
        r, d = line.strip().split(",")
        tr[d] = int(r)
    body = requests.get(CRUX, timeout=120)
    body.raise_for_status()
    best = {}
    for row in csv.DictReader(io.StringIO(gzip.decompress(body.content).decode())):
        e = root(urlparse(row["origin"]).hostname or "")
        d = f"{e.domain}.{e.suffix}"
        if e.domain and e.suffix:
            best[d] = min(best.get(d, 10**9), int(row["rank"]))
    print(len(tr), "Tranco domains,", len(best), "Chrome-visited sites")
    return sorted(((b, tr.get(d, 10**7), d) for d, b in best.items() if not ADULT.search(d)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--want", type=int, default=5000)
    ap.add_argument("--max", type=int, default=90000)
    a = ap.parse_args()
    adstxt.TIMEOUT = 8
    base = Path(__file__).resolve().parent.parent
    sess = adstxt.session("https://programmaticadhub.com")
    ad = requests.adapters.HTTPAdapter(pool_connections=300, pool_maxsize=300)
    sess.mount("https://", ad)
    cand = candidates()[:a.max]

    def check(c):
        try:
            recs, err = adstxt.fetch_ads_txt(sess, c[2])
        except Exception as e:             # one odd server must not stop the search
            return c, None, type(e).__name__
        return c, recs, err

    found, why, seen, lines = [], Counter(), 0, 0
    with ThreadPoolExecutor(120) as ex:
        for i in range(0, len(cand), 2000):
            for c, recs, err in ex.map(check, cand[i:i + 2000]):
                seen += 1
                if not recs:
                    why[err] += 1
                    continue
                partners = {canonical(r[0]) for r in recs}
                if len(partners) < 5 or len(partners & KNOWN) < 3:
                    why["too few ad partners"] += 1
                    continue
                if len(found) < a.want:
                    lines += len(recs)
                    direct = sum(r[2] == "DIRECT" for r in recs)
                    found.append([c[2], c[0], c[1] if c[1] < 10**7 else "", len(partners), len(recs), direct])
            print(f"checked {seen}, found {len(found)}, last group top {cand[min(i + 1999, len(cand) - 1)][0]:,}", flush=True)
            if len(found) >= a.want:
                break
    with (base / "data" / "top_sites.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["domain", "chrome_top", "tranco_rank", "partners", "lines", "direct_lines"])
        w.writerows(found)
    print("not used:", why.most_common(12))
    print("total lines", lines, "groups", Counter(x[1] for x in found))
    print("endings", Counter(x[0].rsplit(".", 1)[1] for x in found).most_common(15))


if __name__ == "__main__":
    main()
