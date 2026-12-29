from contingency import *
from itertools import combinations
import copy

out = ROOT / "results"
p = Problem()
assert (len(S), len(R), len(H), p.n, p.X.any(0).sum(), p.Y.any(0).sum()) == (
    8539,
    458,
    247,
    486,
    372,
    72,
)
v = []
for label, mask in [
    ("full", np.ones(len(R), bool)),
    ("authenticated", R.auth == "yes"),
    ("remove peak day", R.day != R.day.value_counts().index[0]),
    ("remove three peak days", ~R.day.isin(R.day.value_counts().index[:3])),
    (
        "same grid and day",
        ~pd.DataFrame(
            dict(day=R.day, x=np.floor(R.lon * 1084), y=np.floor(R.lat * 1112))
        ).duplicated(),
    ),
    ("before April", R.day < "2024-04-01"),
    ("omit RAJAJINAGARA", np.ones(len(R), bool)),
    ("uphc", np.ones(len(R), bool)),
    ("clinics", np.ones(len(R), bool)),
]:
    z = Problem(mask=mask)
    if label in ["uphc", "clinics"]:
        z.Y[:, ~H.id.str.contains(label).values] = False
    if label.startswith("omit"):
        z.Y[:, H.name.values == "RAJAJINAGARA"] = False
    a = z.optimal()[1]
    b = z.optimal(floor=5)[1]
    c = secure(z)
    d = assign(z)
    v.append(
        dict(
            subset=label,
            records=int(mask.sum()),
            free=a["reports"],
            union=b["reports"],
            secure=c["reports"],
            paired=d["reports"],
            ids=" ".join(map(str, c["stops"])),
        )
    )
print(pd.DataFrame(v).to_string(index=False))
pd.DataFrame(v).to_csv(out / "checks.csv", index=False)
rng = np.random.default_rng(1808)
for rep in range(20):
    z = copy.copy(p)
    sample = rng.choice(np.flatnonzero(p.Y.any(1)), 10, replace=False)
    z.index = p.index[sample]
    z.X = z.A = p.A[sample]
    z.Y = p.Y[sample]
    z.n = len(sample)
    for floor in (1, 2):

        def count(idx):
            return int(np.any(z.Y[list(idx)], axis=0).sum())

        options = [
            (int(z.A[list(ix)].any(0).sum()), count(ix))
            for ix in combinations(range(10), 3)
            if count(ix) >= 3 and min(count(tt) for tt in combinations(ix, 2)) >= floor
        ]
        res = secure(z, k=3, minimum=floor, base=3)
        assert max(options) == (res["reports"], res["centres"])
print("40 survival checks passed")
df = pd.read_csv(out / "sweep.csv")
print("binding", sum(df.union > df.secure), "matching gap", sum(df.secure > df.paired))
print(pd.read_csv(out / "validation_final.csv").sum(numeric_only=True))
for row in json.loads((out / "survival.json").read_text()).values():
    ids = row["stops"]
    ix = [np.flatnonzero(S.id.iloc[p.index].values == i)[0] for i in ids]
    remaining = [p.score([j for j in ix if j != i])["centres"] for i in ix]
    print(ids, remaining)
    assert min(remaining) == row["remaining"]
print("candidate neighbours", np.sort(DR.min(0))[-5:])
