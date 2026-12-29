from core import *
import json, itertools

out = ROOT / "results"
out.mkdir(exist_ok=True)


def save(f, v):
    (out / f).write_text(
        json.dumps(v, indent=1, ensure_ascii=False, default=lambda x: x.item()) + "\n"
    )


p = Problem()
front = {k: p.frontier(k) for k in [3, 5, 7]}
save("frontiers.json", front)
check = []
for k in front:
    for q in front[k]:
        ix = S.index[S.id.isin(q["stops"])]
        # Recount independently with scalar haversine, including overlapping sites only once.
        from math import radians, cos, sin, sqrt, asin

        def haversine(a, b):
            x1, x2 = map(radians, [a.lat, b.lat])
            return 12742000 * asin(
                sqrt(
                    sin((x1 - x2) / 2) ** 2
                    + cos(x1) * cos(x2) * sin(radians(a.lon - b.lon) / 2) ** 2
                )
            )

        for key, tab, rad in [("reports", R, 250), ("centres", H, 500)]:
            pts = list(S.loc[ix].itertuples())
            assert q[key] == sum(
                any(haversine(x, y) <= rad for x in pts) for y in tab.itertuples()
            )
        check.append((q["reports"], q["centres"]))
    assert all(
        a["reports"] > b["reports"] and a["centres"] < b["centres"]
        for a, b in zip(front[k], front[k][1:])
    )
print(len(check), "frontier plans verified")
sensitivity = []


def experiment(label, z):
    a = z.optimal()[1]
    b = z.optimal(floor=5)[1]
    sensitivity.append(
        dict(
            setting=label,
            eligible=z.n,
            reachable=int(z.A.any(0).sum()),
            unconstrained=a,
            at_least_five=b,
        )
    )
    print(label, [(q["reports"], q["centres"], q["worst"]) for q in (a, b)])


for r, h in itertools.product([150, 250, 350], [300, 500, 700]):
    experiment(f"{r}/{h}", Problem(r, h))
for label, mask in [
    ("authenticated", R.auth == "yes"),
    ("remove peak day", R.day != R.day.value_counts().index[0]),
    ("remove three peak days", ~R.day.isin(R.day.value_counts().index[:3])),
    (
        "same 100m grid and day",
        ~pd.DataFrame(
            dict(day=R.day, x=np.floor(R.lon * 1084), y=np.floor(R.lat * 1112))
        ).duplicated(),
    ),
]:
    experiment(label, Problem(mask=mask))
save("sensitivity.json", sensitivity)
strategies = {
    "rank": p.rank(),
    "greedy": p.rank(greedy=True),
    "max": front[5][0],
    "floor5": p.optimal(floor=5)[1],
    "maximin": p.optimal(mode="worst")[1],
    "maximin5": p.optimal(mode="worst", floor=5)[1],
}
for k in [23706, 23705]:
    strategies[str(k)] = p.optimal(force=np.flatnonzero(S.id.iloc[p.index].values == k)[0])[1]
print(strategies)
save("strategies.json", strategies)
folds = []


def validate(label, mask, kind):
    pr = Problem(mask=mask)
    d = {
        "split": label,
        "design": kind,
        "train": int(mask.sum()),
        "holdout": int((~mask).sum()),
        "eligible": pr.n,
    }
    for key, res in [
        ("rank", pr.rank()),
        ("greedy", pr.rank(greedy=True)),
        ("exact", pr.optimal()[1]),
        ("floor5", pr.optimal(floor=5)[1]),
        ("robust5", pr.optimal(floor=5, mode="worst")[1]),
    ]:
        d[key] = res["test"]
        d[key + "_ids"] = " ".join(map(str, res["stops"]))
    folds.append(d)


months = R.day.str[:7]
for m in sorted(months.unique()):
    validate(m, months != m, "leave-month-out")
    if m >= "2024-02":
        validate(m, months < m, "expanding")
df = pd.DataFrame(folds)
df.to_csv(out / "validation.csv", index=False)
print(df.drop(columns=[c for c in df if c.endswith("_ids")]).to_string(index=False))


# A common panel for rebuilding and auditing all primary portfolios without raw records.
def point(r):
    return [float(r.lat), float(r.lon)]


def stop(i):
    s = S.iloc[p.index[i]]
    return dict(
        id=int(s.id),
        name=s["name"],
        xy=point(s),
        r=np.flatnonzero(p.X[i]).tolist(),
        h=np.flatnonzero(p.Y[i]).tolist(),
    )


panel = dict(
    stops=[stop(i) for i in range(p.n)],
    facilities=[[r.name, *point(r)] for r in H.itertuples()],
    reports=[[round(r.lat, 4), round(r.lon, 4)] for r in R.itertuples()],
    days=pd.factorize(R.day, sort=True)[0].tolist(),
)
save("panel.json", panel)
# Catchment boundary margins and local negative controls.
for i in [23706, 23705, 29634, 35628, 21037, 20967, 23577, 22202, 21232, 38026, 28104]:
    z = S.index[S.id == i][0]
    print(
        i,
        S.name[z],
        int(DR[z].min()),
        int((DR[z] <= 250).sum()),
        int(DH[z].min()),
        H.name[DH[z].argmin()],
        [(H.name[j], round(DH[z, j])) for j in np.flatnonzero(DH[z] <= 500)],
    )
