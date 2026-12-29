from contingency import *
import copy

p = Problem()


def fit(z, mode):
    if mode == "secure":
        return secure(z)
    return inspect(z, z.optimal(floor=5)[1])


rows = []
for mode in ["union", "secure"]:
    v = fit(p, mode)
    for sid in v["stops"]:
        z = copy.copy(p)
        keep = S.id.iloc[p.index].values != sid
        z.index = p.index[keep]
        z.A = z.X = p.X[keep]
        z.Y = p.Y[keep]
        z.n = len(z.index)
        a = fit(z, mode)
        rows.append(
            dict(
                plan=mode,
                excluded=sid,
                name=S.name[S.id == sid].iloc[0],
                reports=a["reports"],
                points=a["centres"],
                remaining=a["remaining"],
                lost=v["reports"] - a["reports"],
                newids=" ".join(map(str, a["stops"])),
            )
        )
df = pd.DataFrame(rows)
print(df.to_string(index=False))
df.to_csv(ROOT / "results/stability.csv", index=False)
