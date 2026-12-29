"""Compare fixed plans against external records, then search the routed shortlist."""

from wards import *
import hashlib, random

res = ROOT / "results"
for line in (out / "frozen.sha256").read_text().splitlines():
    expected, path = line.split()
    assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == expected, path
p = Problem()
layers = {}
for file in ("flood_vulnerable", "flood_prone", "low_lying"):
    a = np.array([coords(r.find(".//{*}coordinates"))[0] for r in parse(file)])
    points = pd.DataFrame(a, columns=["lon", "lat"]).dropna().drop_duplicates()
    assert points.lat.between(12, 14).all() and points.lon.between(76, 79).all()
    layers[file] = distance(S, points)
    print(file, len(a), len(points))
q = json.loads((out / "foot.json").read_text())
assert q["stops"] == list(S.id.iloc[indices]) and q["clinics"] == list(H.id.iloc[clinics])
response = q["response"]


def offsets(key):
    a = response[key]
    v = np.array([e["distance"] for e in a])
    pos = pd.DataFrame([e["location"] for e in a], columns=["lon", "lat"])
    target = S.iloc[indices] if key == "sources" else H.iloc[clinics]
    assert np.max(abs(distance(target, pos).diagonal() - v)) < 1
    return v


ds, dh = offsets("sources"), offsets("destinations")
foot = np.array(response["distances"], float)
assert np.isfinite(foot).all()
proxy = foot + ds[:, None] + dh[None, :]
rows = []
for i, j in enumerate(indices):
    for a, b in enumerate(clinics):
        if DH[j, b] > 750:
            continue
        rows.append(
            dict(
                id=S.id[j],
                stop=S.name[j],
                clinic=H.name[b],
                direct_m=DH[j, b],
                routed_m=foot[i, a],
                origin_snap=ds[i],
                destination_snap=dh[a],
                adjusted_m=proxy[i, a],
                duration_s=response["durations"][i][a],
            )
        )
pd.DataFrame(rows).to_csv(res / "walking.csv", index=False, float_format="%.2f")


def metric(mat, ids, h):
    B = mat[ids] <= h
    return int(B.any(0).sum()), int(min(np.delete(B, u, axis=0).any(0).sum() for u in range(5)))


aliases = pd.read_csv(out / "aliases.csv").set_index("id").complaint.to_dict()
linked = {j: aliases.get(j, lookup.get(norm(v))) for j, v in names.items()}
linked = {i: k for i, k in linked.items() if k}
assert len(linked) == len(set(linked.values())) and set(linked.values()) <= set(lookup.values())
agg = g.groupby("Ward Name").sum(numeric_only=True)
wt = {j: agg.loc[key].to_numpy() for j, key in linked.items()}
pd.DataFrame(
    [
        dict(ward=j, name=names[j], complaint=linked[j], **agg.loc[linked[j]].to_dict())
        for j in linked
    ]
).to_csv(res / "ward_totals.csv", index=False)
print("mapped", len(wt), sum(x[1] for x in wt.values()), "all", agg.sum().to_dict())
idx = {k: [int(S.index[S.id == s][0]) for s in ids] for k, ids in plans.items()}


def zones(a):
    zones = set(ward[a])
    assert zones <= set(wt)
    n, w, o, oct15, may19 = sum(wt[j] for j in zones)
    return dict(
        wards=len(zones),
        complaints=w,
        oct15=oct15,
        may19=may19,
        all_categories=n,
        per1000=1000 * w / n,
    )


def gis(a):
    return {
        f"{k}_{r}": int((v[a] <= r).any(0).sum())
        for k, v in layers.items()
        for r in [250, 500, 750]
    }


def counts(a):
    return dict(reports=int((DR[a] <= 250).any(0).sum()), **gis(a))


def walk(a):
    ix = [list(indices).index(i) for i in a]
    result = {}
    for k, d in [("line", DH[indices][:, clinics]), ("foot", foot), ("adjusted", proxy)]:
        for h in [400, 500, 600, 750]:
            c, l = metric(d, ix, h)
            result[f"{k}_{h}"] = c
            result[f"{k}_{h}_min"] = l
    return result


table = pd.DataFrame([dict(plan=k, **counts(a), **zones(a), **walk(a)) for k, a in idx.items()])
table.to_csv(res / "external.csv", index=False, float_format="%.3f")
print(table.iloc[:, :17].to_string(index=False))
print(
    table[
        [
            "plan",
            "line_500",
            "line_500_min",
            "foot_500",
            "foot_500_min",
            "adjusted_500_min",
            "adjusted_600_min",
            "adjusted_750_min",
        ]
    ].to_string(index=False)
)
detail = pd.DataFrame(
    [
        dict(
            id=S.id[i],
            stop=S.name[i],
            zone=names[ward[i]],
            **zones([i]),
            **{k: round(v[i].min(), 1) for k, v in layers.items()},
        )
        for i in indices
    ]
)
detail.to_csv(res / "locations.csv", index=False)
print(detail.drop(columns=["all_categories", "per1000"]).to_string(index=False))
# Uniform without replacement within a draw. No clinic constraint imposed.
bench = []
for tag, pool, fn in [
    ("spatial", list(p.index), counts),
    ("ward", [i for i in p.index if ward[i] in wt], zones),
]:
    rng = random.Random(20261229)
    draws = pd.DataFrame([fn(rng.sample(pool, 5)) for _ in range(10000)])
    for col in draws:
        x = draws[col]
        bench.append(
            dict(
                group=tag,
                metric=col,
                pool=len(pool),
                mean=x.mean(),
                median=x.median(),
                q05=x.quantile(0.05),
                q95=x.quantile(0.95),
                **{k: (x >= table.loc[table.plan == k, col].iloc[0]).mean() for k in plans},
            )
        )
    print(tag, len(pool), draws.median().to_dict())
pd.DataFrame(bench).to_csv(res / "reference.csv", index=False, float_format="%.4f")
# Aggregate only, no inferences about individual addresses.
daily = pd.read_csv(out / "daily.csv", index_col="day")
assert daily.to_numpy().sum() == g.wet.sum()
area = pd.read_csv(out / "terrain.csv").set_index("id")
assert set(area.index) == set(S.id.iloc[p.index])
area["fraction"] = area.pink / area.pixels
print("terrain and episode checks")
eventrows = []
for k, ix in list(idx.items()) + [("city", None)]:
    series = (
        daily.sum(axis=1)
        if ix is None
        else daily[[linked[i] for i in set(ward[ix])]].sum(axis=1)
    )
    windows = series.rolling(3).sum().dropna()
    record = dict(
        plan=k, windows=len(windows), median=windows.median(), p95=windows.quantile(0.95)
    )
    for day in ["2024-10-17", "2025-05-21"]:
        record[day] = int(windows[day])
        record[day + "_ge"] = int((windows >= windows[day]).sum())
    if ix is not None:
        record.update(
            pink_stops=int(area.loc[S.id.iloc[ix]].at_stop.sum()),
            mean_fraction=area.loc[S.id.iloc[ix]].fraction.mean(),
        )
    eventrows.append(record)
ev = pd.DataFrame(eventrows)
print(ev.to_string(index=False))
ev.to_csv(res / "episodes.csv", index=False)
print(area.loc[S.id.iloc[indices]])
# Separate post hoc search over the already routed shortlist, never counted as a held-out test.
from itertools import combinations

v = []
for comb in combinations(indices, 5):
    a = list(comb)
    w = walk(a)
    v.append(
        dict(
            stops=" ".join(map(str, S.id.iloc[a])),
            reports=int((DR[a] <= 250).any(0).sum()),
            C=w["adjusted_500"],
            L=w["adjusted_500_min"],
            Craw=w["foot_500"],
            Lraw=w["foot_500_min"],
        )
    )
vv = pd.DataFrame(v)
vv.to_csv(res / "shortlist.csv", index=False)
feasible = vv.query("C>=5 and L>=4")
print("feasible", len(feasible), len(vv))
print(feasible.sort_values("reports", ascending=False).head())
print("raw", vv.query("Craw>=5 and Lraw>=4").reports.max())
# Independent checks and machine-readable records for the demo.
assert len(vv) == 792 and len(feasible) == 8 and feasible.reports.max() == 39
best = feasible.sort_values(["reports", "stops"], ascending=[False, True]).iloc[0]
choice = list(map(int, best.stops.split()))
idx["revised"] = [int(S.index[S.id == i][0]) for i in choice]
matrix = {}
for j, s in enumerate(indices):
    matrix[int(S.id[s])] = [
        dict(clinic=int(clinics[b]), raw=round(foot[j, b], 1), total=round(proxy[j, b], 1))
        for b in range(len(clinics))
        if proxy[j, b] <= 500
    ]
for name, a in idx.items():
    ids = S.id.iloc[a].tolist()

    def union(sub):
        return len({h["clinic"] for sid in sub for h in matrix[sid]})

    m = walk(a)
    assert m["adjusted_500"] == union(ids)
    assert m["adjusted_500_min"] == min(union(ids[:i] + ids[i + 1 :]) for i in range(5))
    assert m["adjusted_500_min"] == m["foot_500_min"]
print("selected", choice, walk(idx["revised"]))
(res / "walk_plans.json").write_text(
    json.dumps(dict(revised=choice, matrix=matrix), indent=1) + "\n"
)
