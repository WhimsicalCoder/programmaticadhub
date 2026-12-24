"""Build the whole site: python -m hub.site

Reads the news feeds every time and the ads.txt files once a day, then writes site/."""
import argparse
import csv
import datetime as dt
import shutil
from html import escape as h
from pathlib import Path
from urllib.parse import urlparse

from . import news, tracker
from .shell import page

def small_pages(site, cfg):
    form = (f'<form class="form" method="post" action="https://api.web3forms.com/submit"><input type="hidden" name="access_key" value="{h(cfg["contact_key"])}">'
            '<input type="checkbox" name="botcheck" hidden tabindex="-1">'
            '<label>Name<input name="name" required autocomplete="name"></label>'
            '<label>Email<input name="email" type="email" required autocomplete="email"></label>'
            '<label>Message<textarea name="message" rows="6" required></textarea></label>'
            '<button>Send</button><p class="note" id="msg" role="status" style="margin:0"></p></form>')
    (site / "contact").mkdir()
    (site / "contact" / "index.html").write_text(page(
        cfg, f"Contact | {cfg['hub_name']}", "Send a tip, a correction or a sponsorship question.", "/contact/",
        f'<main><h1>Contact</h1><p class="sub">Send a tip, a correction or a sponsorship question.</p>{form}</main>', active="contact/"))
    (site / "404.html").write_text(page(
        cfg, f"Page not found | {cfg['hub_name']}", "This page does not exist.", "/404.html",
        f'<main><h1>Page not found</h1><p class="sub"><a href="{h(cfg["root_url"])}/">Go to today\'s top news</a></p></main>', active=None))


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
    small_pages(site, cfg)

    evs, pubs = tracker.run(root, {**cfg, "site_url": cfg["root_url"] + "/ads-txt-tracker"}, now.date().isoformat(), not a.offline)

    saved = root / "data" / "news.json"
    arts = tracker.load(saved, [])
    if not a.offline:
        arts, ok = news.collect(root, cfg, arts, now)
        print(f"{ok} feeds read, {len(arts)} stories from the last {news.KEEP_DAYS} days")
        tracker.save(saved, arts)
    weights = {f["name"]: float(f["weight"]) for f in csv.DictReader((root / "feeds.csv").open(encoding="utf-8"))}
    news.write(site, cfg, arts, evs, pubs, weights, now)

    paths = ["", "latest/", "ads-txt-tracker/", "contact/",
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
