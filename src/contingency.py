from match import *
import itertools, json


def secure(z, k=5, minimum=4, base=5):
    """After deletion of any one stop, at least minimum distinct facilities must remain."""
    n, m = z.A.shape
    Y = z.Y[:, z.Y.any(0)]
    p = Y.shape[1]
    t = n + m + p
    obj = np.zeros(t)
    obj[:n] = S.id.iloc[z.index].values / ((k + 1) * S.id.max())
    obj[n : n + m] = -(p + 1)
    obj[n + m :] = -1
    C = sparse.hstack(
        [-sparse.csr_matrix(np.hstack([z.A, Y]).T.astype(float)), sparse.eye(m + p)]
    )
    rows = [np.r_[np.ones(n), np.zeros(m + p)], np.r_[np.zeros(n + m), np.ones(p)]]
    # For any subset T near i, count all covered sites outside T plus
    # a sum of incidences inside T from other stops. This upper bounds
    # surviving sites. Tight for T equal to i's exclusive facilities.
    for i in range(n):
        U = np.flatnonzero(Y[i])
        for l in range(base - minimum + 1, len(U) + 1):
            for T in itertools.combinations(U, l):
                row = rows[1].copy()
                row[n + m + np.array(T)] = 0
                row[:n] = Y[:, T].sum(1)
                row[i] = 0
                rows.append(row)
    L = len(rows) - 2
    fit = milp(
        obj,
        integrality=np.r_[np.ones(n), np.zeros(m + p)],
        bounds=Bounds(0, 1),
        constraints=[
            LinearConstraint(C, -np.inf, 0),
            LinearConstraint(
                np.array(rows), [k, base] + [minimum] * L, [k] + [np.inf] * (1 + L)
            ),
        ],
        options={"mip_rel_gap": 0},
    )
    assert fit.success
    ix = np.flatnonzero(fit.x[:n] > 0.5)
    r = inspect(z, z.score(ix))
    assert len(ix) == k and r["centres"] >= base and r["remaining"] >= minimum
    return r


if __name__ == "__main__":
    out = ROOT / "results"
    p = Problem()
    saved = {i: secure(p, minimum=i) for i in [2, 3, 4, 5]}
    print(saved)
    (out / "survival.json").write_text(json.dumps(saved, indent=1) + "\n")
    table = pd.read_csv(out / "radius.csv").drop(columns=["backup"], errors="ignore")
    col = []
    for row in table.itertuples():
        q = secure(Problem(row.r, row.h), row.k, row.k - 1, row.k)["reports"]
        assert row.paired <= q <= row.union
        col.append(q)
    table["secure"] = col
    table.to_csv(out / "sweep.csv", index=False)
    print(table[["k", "r", "h", "union", "secure", "paired"]].to_string(index=False))
    mo = pd.read_csv(out / "months.csv").drop(columns=["backup"], errors="ignore")
    mo["secure"] = [secure(Problem(mask=R.day.str[:7] != m))["test"] for m in mo.month]
    mo.to_csv(out / "validation_final.csv", index=False)
    print(mo.secure.tolist())
