"""Offline tests for the headline page. The headlines are invented: python tests/test_news.py"""
import datetime as dt
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from hub import news  # noqa: E402

NOW = dt.datetime(2026, 12, 24, 12, tzinfo=dt.timezone.utc)
STORIES = [  # story id, outlet, hours old, headline, summary
    ("a", "AdExchanger", 5, "Northwind SSP Buys Curation Startup Pebble For $140 Million", "Northwind said Tuesday it will acquire Pebble, a curation platform."),
    ("a", "Digiday", 3, "Why Northwind is betting $140 million on Pebble's curation tech", "The SSP's acquisition of Pebble shows how curation is moving to the sell side."),
    ("a", "ExchangeWire", 7, "Northwind Acquires Pebble", "Supply-side platform Northwind has announced the acquisition of curation firm Pebble."),
    ("b", "AdExchanger", 9, "CTV Buyers Want Show-Level Data. Streamers Still Say No", "Buyers are pushing streaming services for show-level transparency."),
    ("b2", "Digiday", 11, "Streaming services court small advertisers with self-serve CTV tools", "Self-serve platforms are opening connected TV to smaller budgets."),
    ("c", "Adweek", 2, "Google Ad Tech Remedies Ruling Expected in January", "A federal judge is set to rule on remedies in the ad tech antitrust case."),
    ("c", "MediaPost", 4, "Judge To Rule On Google Ad Tech Remedies Next Month", "The remedies decision in the Google antitrust case is due in January."),
    ("d", "Digiday", 20, "Google opens AI Mode ads to more retailers", "Google is expanding ads in AI Mode to more retail advertisers."),
    ("e", "PPC Land", 14, "IAB Tech Lab releases ads.txt 1.2 for public comment", "The new version adds two variables to the specification."),
    ("e", "IAB Tech Lab", 26, "Ads.txt 1.2 Now Open for Public Comment", "IAB Tech Lab today released ads.txt version 1.2 for public comment."),
    ("f", "OOH Today", 30, "Transit screens in Chicago move to programmatic guaranteed", "The transit agency will sell its screens through programmatic guaranteed deals."),
    ("g", "AdMonsters", 40, "Five questions to ask before you turn on a new bidder", "An ops checklist for header bidding partners."),
]


def arts():
    return [{"id": i, "source": s, "title": t, "text": x, "url": f"https://example.com/{n}",
             "date": (NOW - dt.timedelta(hours=o)).isoformat()} for n, (i, s, o, t, x) in enumerate(STORIES)]


def test_group():
    got = sorted(sorted(a["id"] for a in g) for g in news.group(arts()))
    assert got == [["a"] * 3, ["b"], ["b2"], ["c"] * 2, ["d"], ["e"] * 2, ["f"], ["g"]], got


def test_rank():
    front = news.rank(news.group(arts()), {"Digiday": 1.2}, NOW)
    assert front[0][0]["id"] == "a" and front[0][0]["source"] == "Digiday" and front[1][0]["id"] == "c"
    pair = [[{**arts()[0], "title": t, "text": "", "url": t}] for t in ("Best holiday ads of the year", "DV360 blocks a new DSP feature")]
    assert "DV360" in news.rank(pair, {}, NOW)[0][0]["title"], "ad tech stories outrank general ad news"
    many = [[{**arts()[0], "url": str(i)}] for i in range(9)]
    assert len(news.rank(many, {}, NOW)) == 4


def test_feed():
    xml = b"""<rss><channel>
<item><title>Ads &amp;amp; &lt;b&gt;data&lt;/b&gt;</title><link>http://Example.com/x?utm_source=rss&amp;id=2</link><pubDate>Thu, 24 Dec 2026 10:00:00 +0000</pubDate></item>
<item><title>Bad link</title><link>javascript:alert(1)</link></item>
<item><title>A phone review</title><link>https://example.com/phone</link><pubDate>Thu, 24 Dec 2026 09:00:00 +0000</pubDate></item>
<item><title>From the future: programmatic</title><link>https://example.com/f</link><pubDate>Thu, 31 Dec 2026 10:00:00 +0000</pubDate></item>
<item><title>Programmatic, own date style</title><link>https://example.com/o</link><pubDate>Dec 21, 2026 3:55pm</pubDate></item>
<item><title>Programmatic, no date</title><link>https://example.com/n</link></item></channel></rss>"""
    got = news.parse_feed(xml, {"name": "T", "filter": "ads"}, NOW)
    assert [(a["title"], a["url"]) for a in got] == [("Ads & data", "https://example.com/x?id=2"), ("From the future: programmatic", "https://example.com/f"), ("Programmatic, own date style", "https://example.com/o")], got
    assert got[2]["date"].startswith("2026-12-21T20:55")
    assert got[1]["date"].startswith("2026-12-24T12:00"), "future dates are pulled back to now"
    assert len(news.parse_feed(xml, {"name": "T", "filter": ""}, NOW)) == 4


def test_definitions():
    assert news.is_definition("Ad requests", "Ad requests count the times Amazon served an ad") and news.is_definition("Yield manager", "A yield manager is the person")
    assert not news.is_definition("Google bars AI agents from DV360", "Google will ban unauthorised AI agents") and not news.is_definition("Ad fraud", "Ad fraud losses rose again")


def test_takes():
    cfg = {"root_url": "https://x.test"}
    t = lambda d, n: {"date": d + "T10:00:00+00:00", "url": "https://e.com/" + n, "title": n, "source": "S", "take": "<b>" + n}
    box = news.takes_box(cfg, [t("2026-12-24", "one"), t("2026-12-23", "two")], NOW)
    assert "one" in box and "two" not in box and "&lt;b&gt;" in box, "only the newest day, and always escaped"
    assert news.takes_box(cfg, [], NOW) == "" and news.takes_box(cfg, [t("2026-12-10", "old")], NOW) == ""


if __name__ == "__main__":
    for k, f in list(globals().items()):
        if k.startswith("test_"):
            f()
            print("ok", k)
