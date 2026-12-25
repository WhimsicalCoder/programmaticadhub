"""Fetch and parse ads.txt, and look up seller names in sellers.json."""
import json
import re
import time

import requests

TIMEOUT = 20
MAX_TXT = 5_000_000
MAX_SELLERS = 60_000_000   # Google's file is larger than this, so its names are not looked up
DOMAIN_RE = re.compile(r"^(?=.{1,253}$)([a-z0-9_-]{1,63}\.)+[a-z]{2,63}$")


def session(site_url):
    s = requests.Session()
    s.headers["User-Agent"] = f"SupplyShiftBot/1.0 (+{site_url})"
    return s


def get(sess, url, limit):
    """Return (body, error). Never raises for network trouble."""
    try:
        with sess.get(url, timeout=TIMEOUT, stream=True) as r:
            if r.status_code != 200:
                return None, f"HTTP {r.status_code}"
            buf = bytearray()
            for chunk in r.iter_content(65536):
                buf += chunk
                if len(buf) > limit:
                    return None, "file too large"
            return bytes(buf), None
    except requests.RequestException as e:
        return None, type(e).__name__


def parse(text):
    """Return a set of (ad system domain, seller id, DIRECT|RESELLER)."""
    out = set()
    for raw in text.lstrip("\ufeff").splitlines():
        f = [x.strip() for x in raw.split("#", 1)[0].split(",")]
        if len(f) < 3:
            continue
        rel = re.match(r"[A-Za-z]*", f[2]).group(0).upper()
        dom = f[0].lower()
        if DOMAIN_RE.match(dom) and f[1] and " " not in f[1] and rel in ("DIRECT", "RESELLER"):
            out.add((dom, f[1], rel))
    return out


def variables(text):
    """OWNERDOMAIN and MANAGERDOMAIN lines."""
    out = {}
    for k, v in re.findall(r"^[ \t]*(OWNERDOMAIN|MANAGERDOMAIN|INVENTORYPARTNERDOMAIN)[ \t]*=[ \t]*([^\s,#]+)", text, re.I | re.M):
        out.setdefault(k.upper(), []).append(v.lower())
    return out


def fetch_ads_txt(sess, domain, file="ads.txt", scheme="https", meta=None):
    """Return (records, error). An empty or HTML file is an error, never 'everything removed'."""
    end, err = time.time() + 25, None
    for host in (domain, "www." + domain):
        if time.time() > end:
            break
        try:
            with sess.get(f"{scheme}://{host}/{file}", timeout=(8, 10), stream=True) as r:
                if r.status_code != 200:
                    err = err or f"HTTP {r.status_code}"
                    continue
                buf = bytearray()
                for chunk in r.iter_content(8192):
                    buf += chunk
                    if len(buf) > MAX_TXT or time.time() > end:
                        break
                else:
                    text = bytes(buf).decode("utf-8", "replace")
                    if text.lstrip("\ufeff \r\n\t")[:1] == "<":
                        err = err or "web page instead of a text file"
                        continue
                    recs = parse(text)
                    if recs:
                        if meta is not None:
                            meta.update(variables(text))
                        return recs, None
                    err = err or "no seller lines in file"
                    continue
                err = err or "too slow or too large"   # a cut-off file must never count as removals
        except Exception as e:             # one odd server must not stop the check
            err = err or type(e).__name__
    return None, err


def seller_names(sess, domain, ids, scheme="https"):
    """Names for the given seller ids from the ad system's sellers.json. {} if unavailable."""
    if domain == "google.com":
        return {}
    body, _ = get(sess, f"{scheme}://{domain}/sellers.json", MAX_SELLERS)
    if not body:
        return {}
    try:
        sellers = json.loads(body).get("sellers") or []
    except (ValueError, AttributeError):
        return {}
    want = {i.lower() for i in ids}
    out = {}
    for s in sellers:
        if isinstance(s, dict) and str(s.get("seller_id", "")).strip().lower() in want:
            name = s.get("name") or s.get("domain")
            if name and not s.get("is_confidential"):
                out[str(s["seller_id"]).strip().lower()] = str(name)[:80]
    return out
