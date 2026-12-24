"""Build the whole site: python -m hub.site

Reads the news feeds every time and the ads.txt files once a day, then writes site/."""
import argparse
import csv
import datetime as dt
import re
import shutil
import sys
from pathlib import Path
from urllib.parse import urlparse

from . import news, tracker
from .shell import consent, head, nav

APP_PAGES = {
    "directory": ("Ad tech publications, newsletters and job boards", "A searchable directory of programmatic, martech, marketing and DOOH publications, newsletters and job boards.", "directory/"),
    "contact": ("Contact", "Send a question, a suggestion or a partnership request to ProgrammaticAd Hub.", "contact/"),
    "tools/calculators": ("CPM, budget and pacing calculators", "Free calculators for CPM, CPC, budget, pacing and UTM links.", "tools/calculators/"),
    "tools/creative-resizer": ("Ad creative resizer for IAB sizes", "Resize a display ad creative to standard IAB sizes in your browser.", "tools/calculators/"),
    "tools/openrtb": ("OpenRTB auction simulator", "See how an OpenRTB auction runs, from bid request to winning bid.", "tools/calculators/"),
    "tools/supply-path": ("Supply path inspector", "Enter a domain to see the SSPs and resellers in its ads.txt file.", "tools/calculators/"),
}


def app_pages(root, site, cfg):
    """One real HTML file per tool page, so each has its own address, title and description."""
    dist = root / "app" / "dist"
    if not dist.exists():
        sys.exit("Build the app first: cd app && npm ci && npm run build")
    shutil.copytree(dist, site, dirs_exist_ok=True)
    base = (dist / "index.html").read_text()
    url = cfg["root_url"].rstrip("/")

    def fill(title, desc, path, active):
        s = re.sub(r"<!--HEAD-->.*?<!--/HEAD-->", lambda _: head(cfg, f"{title} | {cfg['hub_name']}", desc, f"{url}/{path}"), base, flags=re.S)
        return s.replace("<!--NAV-->", nav(cfg, active)).replace("</body>", consent(cfg) + "</body>")

    for path, (title, desc, active) in APP_PAGES.items():
        (site / path).mkdir(parents=True, exist_ok=True)
        (site / path / "index.html").write_text(fill(title, desc, path + "/", active))
    (site / "404.html").write_text(fill("Page not found", "This page does not exist.", "", None))
    (site / "tools" / "index.html").write_text(
        f'<!doctype html><meta charset="utf-8"><title>Tools</title><meta http-equiv="refresh" content="0;url={url}/tools/calculators/">'
        f'<link rel="canonical" href="{url}/tools/calculators/"><a href="{url}/tools/calculators/">Tools</a>\n')


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", default=str(Path(__file__).resolve().parent.parent))
    ap.add_argument("--now", default=None, help="for tests")
    ap.add_argument("--offline", action="store_true", help="rebuild pages from saved data only")
    a = ap.parse_args(argv)
    root = Path(a.root)
    now = dt.datetime.fromisoformat(a.now) if a.now else dt.datetime.now(dt.timezone.utc)
    cfg = tracker.load(root / "config.json", {})
    cfg["root_url"] = cfg["site_url"] = cfg["site_url"].rstrip("/")
    site = root / "site"
    shutil.rmtree(site, ignore_errors=True)
    site.mkdir()
    app_pages(root, site, cfg)

    evs, pubs = tracker.run(root, {**cfg, "site_url": cfg["root_url"] + "/ads-txt-tracker"}, now.date().isoformat(), not a.offline)

    saved = root / "data" / "news.json"
    arts = tracker.load(saved, [])
    if not a.offline:
        arts, ok = news.collect(root, cfg, arts, now)
        print(f"{ok} feeds read, {len(arts)} stories from the last {news.KEEP_DAYS} days")
        tracker.save(saved, arts)
    weights = {f["name"]: float(f["weight"]) for f in csv.DictReader((root / "feeds.csv").open(encoding="utf-8"))}
    news.write(site, cfg, arts, evs, pubs, weights, now)

    paths = ["", "ads-txt-tracker/", *(p + "/" for p in APP_PAGES),
             *(f"ads-txt-tracker/week/{p.name}/" for p in sorted((site / "ads-txt-tracker" / "week").glob("*")))]
    (site / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"<url><loc>{cfg['root_url']}/{p}</loc></url>\n" for p in paths) + "</urlset>\n")
    (site / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {cfg['root_url']}/sitemap.xml\n")
    (site / ".nojekyll").write_text("")
    host = urlparse(cfg["root_url"]).hostname
    if not host.endswith("github.io"):
        (site / "CNAME").write_text(host + "\n")


if __name__ == "__main__":
    main()
