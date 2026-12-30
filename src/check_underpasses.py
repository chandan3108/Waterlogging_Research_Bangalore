"""Independent recount from saved OSRM responses and coordinates, using only stdlib."""
import csv
import json
import math
from itertools import combinations
from pathlib import Path

root = Path(__file__).resolve().parents[1]


def rows(file):
    with (root / file).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def within(stop, point, radius):
    a, b, x, y = map(
        math.radians, map(float, [stop["stop_lat"], stop["stop_lon"], point["lat"], point["lon"]])
    )
    z = math.sin((x - a) / 2)**2 + math.cos(a) * math.cos(x) * math.sin((y - b) / 2)**2
    return 12742000 * math.asin(math.sqrt(z)) <= radius


walks = {}
for file in ("foot.json", "underpass_foot.json"):
    data = json.loads((root / "data/external" / file).read_text())
    r = data["response"]
    for i, stop in enumerate(data["stops"]):
        walks[stop] = {
            site for j, site in enumerate(data["clinics"])
            if r["distances"][i][j] + r["sources"][i]["distance"]
            + r["destinations"][j]["distance"] <= 500
        }
assert len(walks) == 18
stops = {int(s["stop_id"]): s for s in rows("data/stops.csv")}
pins = rows("results/underpasses.csv")
records = rows("data/reports.csv")
assert [int(p["reports"]) for p in pins] == [9, 1]
assert {s for s, v in stops.items() if any(within(v, p, 250) for p in pins)} == set(data["stops"])
nearby = {s: {r["id"] for r in records if within(stops[s], r, 250)} for s in walks}


def metrics(plan):
    sites = set.union(*(walks[s] for s in plan))
    # The worst cancellation loses the largest number of exclusive links.
    lost = max(sum(sum(h in walks[t] for t in plan) == 1 for h in walks[s]) for s in plan)
    return len(set.union(*(nearby[s] for s in plan))), len(sites), len(sites) - lost


pool = {}
for n in (5, 6):
    pool[n] = {p: metrics(p) for p in combinations(sorted(walks), n)}
    assert len(pool[n]) == math.comb(18, n)
for row in rows("results/underpass_plans.csv"):
    n, radius = int(row["visits"]), int(row["radius_m"])
    required = {"Neither required": [], "KR Circle": [pins[0]],
                "Shivananda Circle": [pins[1]], "Both": pins}[row["required"]]
    groups = [{s for s in walks if within(stops[s], p, radius)} for p in required]
    options = {p: v for p, v in pool[n].items() if v[1] >= 5 and all(g.intersection(p) for g in groups)}
    passing = [v for v in options.values() if v[2] >= 4]
    assert len(passing) == int(row["feasible"])
    plan = tuple(map(int, row["stops"].split()))
    assert options[plan] == tuple(int(row[k]) for k in ("reports", "initial", "minimum"))
    if passing:
        assert options[plan] in passing and options[plan][0] == max(v[0] for v in passing)
    else:
        assert max(v[2] for v in options.values()) == options[plan][2] == 3
        assert len(set.union(*(walks[s] for s in plan if s != 20967))) == 3
print("Verified both budgets, all 27,132 plans and three underpass distances.")
