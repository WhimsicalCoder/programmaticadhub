"""Turn daily files into confirmed changes.

A difference must be present in two successful checks on different days before it counts.
A failed check changes nothing."""
from collections import defaultdict

from .systems import canonical

OVERHAUL = 25   # more partner-level changes than this in one day become a single event


def step(confirmed, pending, current, today):
    """Return (new_confirmed, new_pending, added, removed).

    pending maps (op, record) -> date first seen."""
    diff = {("+", r) for r in current - confirmed} | {("-", r) for r in confirmed - current}
    added, removed, keep = {}, {}, {}
    for op, rec in diff:
        first = pending.get((op, rec))
        if first and first < today:
            (added if op == "+" else removed)[rec] = first
        else:
            keep[(op, rec)] = first or today
    return (confirmed | set(added)) - set(removed), keep, added, removed


def events(domain, before, after, added, removed, today):
    """Group confirmed line changes into one event per partner."""
    if not added and not removed:
        return []
    had = {canonical(r[0]) for r in before}
    has = {canonical(r[0]) for r in after}
    groups = defaultdict(lambda: ([], []))
    for r in added:
        groups[canonical(r[0])][0].append(r)
    for r in removed:
        groups[canonical(r[0])][1].append(r)
    if len(groups) > OVERHAUL:
        return [{"date": today, "seen": min([*added.values(), *removed.values()]),
                 "pub": domain, "kind": "overhaul", "partner": None,
                 "new": sorted(has - had), "gone": sorted(had - has),
                 "n_add": len(added), "n_rem": len(removed), "add": [], "rem": [], "direct": False}]
    out = []
    for partner, (add, rem) in groups.items():
        flipped = {(d, i) for d, i, _ in add} & {(d, i) for d, i, _ in rem}
        if partner not in had:
            kind = "new"
        elif partner not in has:
            kind = "gone"
        elif len(flipped) == len(add) == len(rem):
            kind = "relationship"
        else:
            kind = "lines"
        side = rem if kind == "gone" else add
        out.append({"date": today,
                    "seen": min([added[r] for r in add] + [removed[r] for r in rem]),
                    "pub": domain, "kind": kind, "partner": partner,
                    "n_add": len(add), "n_rem": len(rem),
                    "add": [list(r) for r in sorted(add)[:12]],
                    "rem": [list(r) for r in sorted(rem)[:12]],
                    "direct": any(r[2] == "DIRECT" for r in side)})
    return out


RANK = {"overhaul": 5, "new": 4, "gone": 4, "relationship": 3, "lines": 1}


def importance(e):
    return (RANK[e["kind"]] + (2 if e["direct"] and e["kind"] in ("new", "gone") else 0),
            e["n_add"] + e["n_rem"])


def partner_moves(evs):
    """{partner: [publishers gained, publishers lost]}"""
    m = defaultdict(lambda: [set(), set()])
    for e in evs:
        if e["kind"] == "new":
            m[e["partner"]][0].add(e["pub"])
        elif e["kind"] == "gone":
            m[e["partner"]][1].add(e["pub"])
        elif e["kind"] == "overhaul":
            for p in e["new"]:
                m[p][0].add(e["pub"])
            for p in e["gone"]:
                m[p][1].add(e["pub"])
    return m
