from match import *
import itertools, json

out = ROOT / "results"


def store(filename, data):
    (out / filename).write_text(
        json.dumps(data, ensure_ascii=False, indent=1, default=lambda v: v.item()) + "\n"
    )


def compare(p, k=5):
    ans = [p.optimal(k)[1], p.optimal(k=k, floor=k)[1], assign(p, k, k)]
    for row in ans:
        inspect(p, row)
    assert ans[0]["reports"] >= ans[1]["reports"] >= ans[2]["reports"]
    return ans


p = Problem()
base = compare(p)
sets = {
    name: inspect(p, s) for name, s in json.loads((out / "strategies.json").read_text()).items()
}
sets["paired"] = base[-1]
store("plans.json", sets)
fore = []
for k, r, h in itertools.product([3, 5, 7], [150, 250, 350], [300, 500, 700]):
    z = Problem(r, h)
    a, b, c = compare(z, k)
    fore.append(
        dict(
            k=k,
            r=r,
            h=h,
            free=a["reports"],
            union=b["reports"],
            union_matches=b["matched"],
            paired=c["reports"],
            cost=b["reports"] - c["reports"],
            union_left=b["remaining"],
            paired_left=c["remaining"],
        )
    )
df = pd.DataFrame(fore)
df.to_csv(out / "radius.csv", index=False)
print(df.to_string(index=False))
print("zero", sum(df.cost == 0), "pos", sum(df.cost > 0))
v = []
for m in sorted(R.day.str[:7].unique()):
    g = Problem(mask=R.day.str[:7] != m)
    a, b, c = compare(g)
    v.append(
        dict(
            month=m,
            holdout=int((~g.mask).sum()),
            rank=g.rank()["test"],
            greedy=g.rank(greedy=True)["test"],
            free=a["test"],
            union=b["test"],
            paired=c["test"],
            pairs=" ".join(map(str, c["stops"])),
        )
    )
print(pd.DataFrame(v).to_string(index=False))
pd.DataFrame(v).to_csv(out / "months.csv", index=False)
extra = {}
for label, mask in [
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
]:
    z = Problem(mask=mask)
    ans = compare(z)
    extra[label] = ans
    print(label, int(mask.sum()), [(r["reports"], r["test"]) for r in ans])
for subset in ["uphc", "clinics"]:
    z = Problem()
    z.Y[:, ~H.id.str.contains(subset).values] = False
    ans = compare(z)
    extra[subset] = ans
    print(subset, [r["reports"] for r in ans])
# Simulate removing the unverified MS Building match only.
z = Problem()
z.Y[:, H.name.values == "RAJAJINAGARA"] = False
extra["omit RAJAJINAGARA"] = compare(z)
print("exclude", [r["reports"] for r in extra["omit RAJAJINAGARA"]])
store("additional.json", extra)
# Exact brute-force verification on small instances using enumeration and bipartite matching.
import copy

rng = np.random.default_rng(1807)
for i in range(12):
    z = copy.copy(p)
    sample = rng.choice(np.flatnonzero(p.Y.any(1)), 10, replace=False)
    z.index = p.index[sample]
    z.X = z.A = p.A[sample]
    z.Y = p.Y[sample]
    z.n = len(sample)
    for q in [0, 2, 3]:
        options = [
            (z.A[list(ix)].any(0).sum(), z.Y[list(ix)].any(0).sum())
            for ix in itertools.combinations(range(10), 3)
            if (pairs(z.Y[list(ix)]) >= 0).sum() >= q
        ]
        val = assign(z, k=3, q=q)
        assert max(options) == (val["reports"], val["centres"])
print("36 enumeration tests passed")
