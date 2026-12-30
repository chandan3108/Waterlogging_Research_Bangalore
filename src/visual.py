from core import *
import json


def read(f):
    return json.loads((ROOT / f).read_text())


z = read("results/panel.json")
a = read("results/plans.json")
stops = [22202, 20967, 38026, 28104, 21232]
z["plans"] = {
    "max": [22202, 23577, 38026, 28104, 21232],
    "floor5": stops,
    "secure": [22202, 20967, 38026, 20673, 21232],
}
for k, ids in z["plans"].items():
    assert set(ids) == set(
        (a[k] if k != "secure" else read("results/survival.json")["4"])["stops"]
    )
foot = read("results/walk_plans.json")
z["plans"]["revised"] = [22202, 20967, 30456, 35396, 21232]
z["plans"]["alternative"] = [22202, 20967, 38026, 35396, 21232]
assert set(foot["revised"]) == set(z["plans"]["revised"])
z["walk"] = foot["matrix"]
z["stops"] = [s for s in z["stops"] if any(s["id"] in q for q in z["plans"].values())]
z["wards"] = read("data/wards.json")
z["east"] = []
for j in [23705, 23706, 29634]:
    i = S.index[S.id == j][0]
    z["east"].append(
        dict(
            name=S.name[i],
            id=j,
            xy=[S.lat[i], S.lon[i]],
            r=np.flatnonzero(DR[i] <= 250).tolist(),
        )
    )
assert set(z["plans"]["secure"]) == set(
    map(
        int,
        pd.read_csv(ROOT / "results/extra.csv")
        .query("r==250 and h==500 and k==5")
        .iloc[0]
        .ids.split(),
    )
)
z.pop("days")
template = (ROOT / "src/visual.html").read_text()
(ROOT / "docs/map.html").write_text(
    template.replace(
        "__DATA__", json.dumps(z, separators=(",", ":"), ensure_ascii=False)
    )
)


# Use the same catchments and routes as the interactive map.
def totals(plan, skip, walking):
    ids = set(z["plans"][plan]) - {skip}
    active = [s for s in z["stops"] if s["id"] in ids]
    reports = {r for s in active for r in s["r"]}
    clinics = (
        {h["clinic"] for i in ids for h in z["walk"][str(i)]}
        if walking
        else {h for s in active for h in s["h"]}
    )
    return [len(reports), len(clinics)]


story = [
    totals("secure", None, False),
    totals("secure", 20967, False),
    totals("secure", 20967, True),
    totals("revised", 20967, True),
]
assert story == [[41, 7], [37, 4], [37, 2], [35, 4]]
for key, expected in [("secure", 2), ("revised", 4)]:
    assert min(totals(key, i, True)[1] for i in z["plans"][key]) == expected


# These two plans have no shared reports or clinics between their own stops.
# Verify this before showing per-stop sums in the walkthrough.
def visit_rows(key):
    rows = []
    for stop_id in z["plans"][key]:
        stop = next(s for s in z["stops"] if s["id"] == stop_id)
        rows.append(
            [
                stop["name"].replace("MIll", "Mill"),
                len(stop["r"]),
                len(stop["h"]),
                len(z["walk"][str(stop_id)]),
            ]
        )
    for walking in [False, True]:
        assert [sum(row[i] for row in rows) for i in (1, 2 + walking)] == totals(
            key, None, walking
        )
    return rows


plans = [visit_rows(key) for key in ("secure", "revised")]
assert plans[0][1] == plans[1][1] == ["Lalbagh Main Gate", 4, 3, 3]
page = (ROOT / "src/story.html").read_text()
trials = pd.read_csv(ROOT / "results/underpass_plans.csv")
trials = trials[trials.radius_m == 250]
assert len(trials) == 8
page = page.replace("__UNDERPASSES__", trials.to_json(orient="records"))
(ROOT / "docs/index.html").write_text(page.replace("__PLANS__", json.dumps(plans)))
