"""Offline tests, including a full multi-day run: python tests/test_tracker.py"""
import json
import sys
import tempfile
import xml.dom.minidom
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from hub import adstxt, diff, tracker  # noqa: E402

G, M, S = ("google.com", "pub-1", "DIRECT"), ("rubiconproject.com", "11", "RESELLER"), ("spotx.tv", "9", "DIRECT")
T = ("triplelift.com", "7", "DIRECT")


def test_parse():
    t = "\ufeff# hi\nGoogle.com, pub-1, direct, f08c # x\nbad line\nOWNERDOMAIN=a.com\nrubiconproject.com,11,RESELLER;\nx.com, , DIRECT\n"
    assert adstxt.parse(t) == {G, M}


def test_two_day_rule():
    c, p, a, r = diff.step({G}, {}, {G, T}, "2026-01-02")
    assert c == {G} and not a and p == {("+", T): "2026-01-02"}
    assert diff.step({G}, p, {G, T}, "2026-01-02")[2] == {}, "same-day rerun must not confirm"
    c2, p2, a, r = diff.step({G}, p, {G, T}, "2026-01-03")
    assert c2 == {G, T} and a == {T: "2026-01-02"} and not p2
    assert diff.step({G}, p, {G}, "2026-01-03")[1] == {}, "reverted change is forgotten"


def test_kinds():
    def one(before, after):
        add, rem = {r: "d" for r in after - before}, {r: "d" for r in before - after}
        return [(e["kind"], e["partner"]) for e in diff.events("p", before, after, add, rem, "d")]
    assert one({G}, {G, T}) == [("new", "TripleLift")]
    assert one({G, T}, {G}) == [("gone", "TripleLift")]
    assert one({G, S}, {G, M}) == [("lines", "Magnite")], "same owner is not a partner change"
    assert one({T}, {("triplelift.com", "7", "RESELLER")}) == [("relationship", "TripleLift")]
    assert one({G}, {G} | {(f"x{i}.com", "1", "DIRECT") for i in range(30)}) == [("overhaul", None)]


def test_full_run():
    days = {  # None = fetch failed
        "2026-01-05": {"a.com": {G, M}, "b.com": {G}, "c.com": {G, T}},
        "2026-01-06": {"a.com": {G, M, T}, "b.com": {G, T}, "c.com": None},
        "2026-01-07": {"a.com": {G, M, T}, "b.com": {G, T}, "c.com": {G}},
        "2026-01-08": {"a.com": {G, M, T}, "b.com": None, "c.com": {G}},
        "2026-01-12": {"a.com": {G, M, T}, "b.com": {G, T}, "c.com": {G}},
    }
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        (root / "data/snapshots").mkdir(parents=True)
        (root / "data/posts").mkdir()
        cfg = {**json.loads((ROOT / "config.json").read_text()), "root_url": "https://x.test", "site_url": "https://x.test/ads-txt-tracker"}
        (root / "publishers.csv").write_text("domain,name\na.com,<A & Co>\nb.com,B\nc.com,C\n")
        today = {}
        adstxt.fetch_ads_txt = lambda s, dom, file: (today["f"][dom], None if today["f"][dom] else "HTTP 403")
        adstxt.seller_names = lambda s, dom, ids: {i.lower(): "Some <Seller>" for i in ids}
        go = lambda day: tracker.run(root, cfg, tracker.WEB, tracker.web_list(root), day)
        for day, files in days.items():
            today["f"] = files
            go(day)
            assert go(day) is not None     # a second run on the same day changes nothing
        evs = json.loads((root / "data/events.json").read_text())
        assert [(e["date"], e["pub"], e["kind"]) for e in evs] == [
            ("2026-01-07", "a.com", "new"), ("2026-01-07", "b.com", "new"), ("2026-01-08", "c.com", "gone")]
        page = (root / "site/ads-txt-tracker/index.html").read_text()
        assert "<A & Co>" not in page and "&lt;A &amp; Co&gt;" in page and "Some <Seller>" not in page
        feed = (root / "site/ads-txt-tracker/feed.xml").read_text()
        xml.dom.minidom.parseString(feed)
        assert "added TripleLift" in feed
        assert (root / "site/ads-txt-tracker/week/2026-W02/index.html").exists()
        assert "last week" in (root / "data/posts/2026-W02.txt").read_text()

        today["f"] = {"a.com": None, "b.com": None, "c.com": None}
        before = (root / "data/state.json").read_text()
        go("2026-01-13")
        assert (root / "data/state.json").read_text() == before, "a mostly failed check must save nothing"


def test_digest():
    ev = lambda pub, size=0: {"kind": "new", "partner": "X", "pub": pub, "size": size, "direct": False, "n_add": 1, "n_rem": 0, "date": "2026-01-07"}
    assert len(diff.digest([ev("a"), ev("b")])) == 2
    joined = diff.digest([ev(f"s{i}") for i in range(7)] + [ev("big", 3)])
    assert len(joined) == 1 and joined[0]["pubs"][0] == "big" and len(joined[0]["pubs"]) == 8


def test_direct():
    from hub import direct
    book = {"1": ("PUBLISHER", "a.com", "A", False), "2": ("INTERMEDIARY", "net.com", "Net", False),
            "3": ("PUBLISHER", "z.com", "Z", False), "4": ("PUBLISHER", None, "", True), "5": ("INTERMEDIARY", "own.com", "A", False)}
    ask = lambda i: direct.judge(("ssp.com", i, "DIRECT"), book, {"a.com", "own.com"}, {"alpha"})[0]
    assert [ask(i) for i in "123456"] == ["match", "intermediary", "other", "confidential", "match", "unknown"]
    assert direct.judge(("x.com", "1", "DIRECT"), None, set(), set())[0] == "unchecked"
    assert adstxt.variables("OWNERDOMAIN=a.com\nownerdomain = B.com # x\n#MANAGERDOMAIN=c.com") == {"OWNERDOMAIN": ["a.com", "b.com"]}


def test_clear_cases():
    from hub import claims, direct
    line = lambda i, dom, name: ["intermediary", "openx.com", i, "INTERMEDIARY", dom, name]
    lines = [line("1", "net.com", "Net <b>"), line("2", "google.com", "X"), line("3", "lgads.tv", "LG"), line("4", "openx.com", "OpenX"),
             line("5", "pub.com", "Pub (via Google EB)"), ["other", "openx.com", "6", "PUBLISHER", "z.com", "Z"]]
    pub = lambda d: {"domain": d, "name": d, "apps": 1, "owner": [d], "manager": [], "counts": {"match": 30, "intermediary": 5, "other": 1}, "lines": lines, "accounts": 36}
    usable, pubs = direct.clear_cases([pub("lgchannels.com"), pub("lg.com")], {"openx.com": dict.fromkeys("123456"), "bad.com": None}, {"openx.com": set("123456"), "bad.com": {"1"}})
    assert usable == {"openx.com"} and len(pubs) == 1 and pubs[0]["same"] == ["lg.com"], pubs
    assert [r[1] for r in pubs[0]["rows"]] == ["1"], "only the outside intermediary counts"
    assert "&lt;b&gt;" in claims.company(pubs[0]) and "1 of 36" in claims.company(pubs[0])


def test_lists():
    assert len(tracker.web_list(ROOT)) > 1000 and len(tracker.ctv_list(ROOT)) > 100, "a site list was emptied"


if __name__ == "__main__":
    for k, f in list(globals().items()):
        if k.startswith("test_"):
            f()
            print("ok", k)
