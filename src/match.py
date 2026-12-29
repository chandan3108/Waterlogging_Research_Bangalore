from core import *
from scipy.sparse.csgraph import maximum_bipartite_matching


def pairs(mat):
    return maximum_bipartite_matching(sparse.csr_matrix(mat), perm_type="column")


def assign(z, k=5, q=5):
    # One-to-one stop-facility links, an optional field visit design.
    n, m = z.A.shape
    p = z.Y.shape[1]
    i, j = np.nonzero(z.Y)
    L = len(i)
    a = sparse.csr_matrix((np.ones(L), (i, np.arange(L))), shape=(n, L))
    b = sparse.csr_matrix((np.ones(L), (j, np.arange(L))), shape=(p, L))
    t = n + m + p + L
    obj = np.zeros(t)
    obj[:n] = S.id.iloc[z.index].values / ((k + 1) * S.id.max())
    obj[n : n + m] = -(p + 1)
    obj[n + m : n + m + p] = -1
    C = sparse.bmat(
        [
            [
                -sparse.csr_matrix(np.hstack([z.A, z.Y]).astype(float).T),
                sparse.eye(m + p),
                None,
            ],
            [-sparse.eye(n), None, a],
            [None, None, b],
        ],
        format="csr",
    )
    select = np.zeros((2, t))
    select[0, :n] = 1
    select[1, n + m + p :] = 1
    fit = milp(
        obj,
        integrality=np.r_[np.ones(n), np.zeros(m + p + L)],
        bounds=Bounds(0, 1),
        constraints=[
            LinearConstraint(C, -np.inf, np.r_[np.zeros(m + p + n), np.ones(p)]),
            LinearConstraint(select, [k, q], [k, q]),
        ],
        options={"mip_rel_gap": 0},
    )
    assert fit.success, fit.message
    ix = np.flatnonzero(fit.x[:n] > 0.5)
    val = z.score(ix)
    assert len(ix) == k and sum(pairs(z.Y[ix]) >= 0) >= q
    return val


def inspect(z, res):
    ix = [np.flatnonzero(S.id.iloc[z.index].values == s)[0] for s in res["stops"]]
    m = pairs(z.Y[ix])
    res["pairing"] = [None if x < 0 else H.name.iloc[x] for x in m]
    res["matched"] = int(sum(m >= 0))
    res["remaining"] = min(z.score([j for j in ix if j != i])["centres"] for i in ix)
    return res


if __name__ == "__main__":
    import json

    p = Problem()
    for q in range(6):
        print(q, inspect(p, assign(p, q=q)))
    for label in ["floor5", "max"]:
        print(
            label, inspect(p, json.loads((ROOT / "results/strategies.json").read_text())[label])
        )
