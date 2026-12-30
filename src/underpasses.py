"""Can we schedule visits near both named underpasses and keep the clinic targets?"""
from itertools import combinations
import json
import re
from xml.etree import ElementTree

import numpy as np
import pandas as pd

from core import ROOT, S, R, H, DR, DH, distance

external = ROOT / "data/external"
results = ROOT / "results"
walk = json.loads((results / "walk_plans.json").read_text())
original = json.loads((results / "survival.json").read_text())["4"]["stops"]
clinics = {int(k): {v["clinic"] for v in links} for k, links in walk["matrix"].items()}

# Select the sites independently of the report count. Keep original spellings.
sites = []
for entry in ElementTree.parse(external / "flood_prone.kml").findall(".//{*}Placemark"):
    name = entry.findtext("{*}name", "").strip()
    if re.search(r"under\s*pass", name, re.I):
        lon, lat, *_ = map(float, entry.findtext(".//{*}coordinates").split(","))
        sites.append(dict(name=name, lat=lat, lon=lon))
pins = pd.DataFrame(sites).sort_values("name").reset_index(drop=True)
assert len(pins) == 2 and pins.name.str.startswith(("KR", "Shivananda")).all()
ds, dr = distance(pins, S), distance(pins, R)
details = []
for i, pin in pins.iterrows():
    nearby = dr[i] <= 250
    row = dict(pin, reports=int(nearby.sum()), dates=R.day[nearby].nunique(),
               authenticated=int((R.auth[nearby] == "yes").sum()))
    for tag, plan in [("original", original), ("revised", walk["revised"])]:
        selected = S.id.isin(plan).to_numpy()
        row[tag + "_m"] = round(ds[i, selected].min(), 1)
        row[tag + "_overlap"] = int((nearby & (DR[selected] <= 250).any(axis=0)).sum())
    details.append(row)
pd.DataFrame(details).to_csv(results / "underpasses.csv", index=False)

# All additional stops near a pin. Check the frozen route table against the full
# 750 m clinic screen before extending the original twelve-stop walk matrix.
extra = (ds <= 250).any(axis=0) & ~S.id.isin(clinics).to_numpy()
dest = np.flatnonzero((DH[extra] <= 750).any(axis=0))
table = json.loads((external / "underpass_foot.json").read_text())
assert S.id[extra].tolist() == table["stops"] and H.id.iloc[dest].tolist() == table["clinics"]
routes = table["response"]
assert routes["code"] == "Ok"
for i, stop in enumerate(table["stops"]):
    clinics[stop] = set()
    for j, h in enumerate(dest):
        length = routes["distances"][i][j]
        assert length is not None
        adjusted = length + routes["sources"][i]["distance"] + routes["destinations"][j]["distance"]
        if adjusted <= 500:
            clinics[stop].add(int(h))

index = {int(s): i for i, s in enumerate(S.id) if s in clinics}
reports = {s: set(np.flatnonzero(DR[i] <= 250)) for s, i in index.items()}
# Would a terrain-only filter retain any meeting point near either underpass?
terrain = pd.read_csv(external / "terrain.csv").set_index("id")
assert set(terrain.index) == set(S.id[(DR <= 250).any(axis=1)])
positions = S.loc[extra, ["id", "name"]].join(terrain, on="id")
positions["site"] = pins.name.to_numpy()[ds[:, extra].argmin(axis=0)]
positions["distance_m"] = ds[:, extra].min(axis=0).round(1)
positions["walk_clinics"] = positions.id.map(lambda s: len(clinics[s]))
positions.to_csv(results / "underpass_stops.csv", index=False)
print("No mapped low-lying cells within 250 m:", (terrain.pink == 0).sum(), "of", len(terrain))

rules = {"Neither required": (), "KR Circle": (0,), "Shivananda Circle": (1,), "Both": (0, 1)}


def count(plan, links):
    return len(set().union(*(links[s] for s in plan)))


def compare(n, radius):
    near = [{s for s, i in index.items() if row[i] <= radius} for row in ds]
    # Fallback when the target is impossible: retain five initially, maximize
    # the worst surviving count, then the report total. Never call this feasible.
    choices = {rule: [] for rule in rules}
    for plan in combinations(sorted(index), n):
        initial = count(plan, clinics)
        if initial < 5:
            continue
        low = min(count(set(plan) - {s}, clinics) for s in plan)
        total = count(plan, reports)
        for rule, required in rules.items():
            if all(near[k].intersection(plan) for k in required):
                gap = sum(min(ds[k, index[s]] for s in plan) for k in required)
                choices[rule].append((min(low, 4), total, initial, low, -gap, plan))
    for rule, records in choices.items():
        feasible = sum(v[3] >= 4 for v in records)
        _, total, initial, low, _, plan = max(records, key=lambda v: v[:5])
        yield dict(radius_m=radius, visits=n, required=rule, feasible=feasible, reports=total,
                   initial=initial, minimum=low, stops=" ".join(map(str, plan)),
                   names=" | ".join(S.name[index[s]] for s in plan))


out = pd.DataFrame(row for radius in (250, 150, 300) for n in (5, 6)
                   for row in compare(n, radius) if radius == 250 or row["required"] == "Both")
out.to_csv(results / "underpass_plans.csv", index=False)
print(out[["radius_m", "visits", "required", "feasible", "reports", "initial", "minimum"]].to_string(index=False))
