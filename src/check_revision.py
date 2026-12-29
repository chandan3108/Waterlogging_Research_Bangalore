"""Recount the walking comparison from the saved links and original coordinates."""

import csv
import json
import math
from pathlib import Path
from itertools import combinations

root = Path(__file__).resolve().parents[1]


def rows(path):
    with (root / path).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def near(stop, report):
    x, y, u, v = map(
        math.radians,
        map(float, [stop["stop_lat"], stop["stop_lon"], report["lat"], report["lon"]]),
    )
    h = math.sin((x - u) / 2) ** 2 + math.cos(x) * math.cos(u) * math.sin((y - v) / 2) ** 2
    return 2 * 6371000 * math.asin(math.sqrt(h)) <= 250


def union(stops, points):
    return set().union(*(points[i] for i in stops))


walk = json.loads((root / "results/walk_plans.json").read_text())
clinics = {int(k): {link["clinic"] for link in links} for k, links in walk["matrix"].items()}
records = rows("data/reports.csv")
reports = {
    int(s["stop_id"]): {r["id"] for r in records if near(s, r)}
    for s in rows("data/stops.csv")
    if int(s["stop_id"]) in clinics
}
plans = {
    frozenset(map(int, row["stops"].split())): row for row in rows("results/shortlist.csv")
}
assert len(plans) == 792
feasible = []
for subset in combinations(clinics, 5):
    stops = frozenset(subset)
    r = len(union(stops, reports))
    c = len(union(stops, clinics))
    low = min(len(union(stops - {i}, clinics)) for i in stops)
    assert (r, c, low) == tuple(int(plans[stops][k]) for k in ("reports", "C", "L"))
    if c >= 5 and low >= 4:
        feasible.append(r)
assert len(feasible) == 8 and max(feasible) == 39 and feasible.count(39) == 2
before = {20673, 38026, 20967, 22202, 21232}
after = set(walk["revised"])
a, b = union(before, reports), union(after, reports)
assert (len(a & b), len(a - b), len(b - a)) == (32, 9, 7)
for plan, expected in [(before, (37, 2)), (after, (35, 4))]:
    skipped = plan - {20967}  # Lalbagh Main Gate
    assert (len(union(skipped, reports)), len(union(skipped, clinics))) == expected
print("Verified 792 combinations, 8 feasible plans, 2 tied winners and the Lalbagh example.")
