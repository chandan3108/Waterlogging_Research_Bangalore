from pathlib import Path
import pandas as pd
import numpy as np
from scipy import sparse
from scipy.optimize import milp, Bounds, LinearConstraint

ROOT = Path(__file__).resolve().parents[1]


def load(file):
    return pd.read_csv(ROOT / "data" / file).rename(
        columns={"stop_name": "name", "stop_id": "id", "stop_lat": "lat", "stop_lon": "lon"}
    )


S, H, R = map(load, ["stops.csv", "facilities.csv", "reports.csv"])
R["day"] = (
    pd.to_datetime(R.start, format="mixed", utc=True)
    .dt.tz_convert("Asia/Kolkata")
    .dt.strftime("%Y-%m-%d")
)


def distance(x, y):
    a, b = np.deg2rad(x[["lat", "lon"]].to_numpy()).T
    c, d = np.deg2rad(y[["lat", "lon"]].to_numpy()).T
    f = (
        np.sin((a[:, None] - c) / 2) ** 2
        + np.cos(a[:, None]) * np.cos(c) * np.sin((b[:, None] - d) / 2) ** 2
    )
    return 12742000 * np.arcsin(np.sqrt(f))


DR = distance(S, R)
DH = distance(S, H)
# Treat co-located records as one point.
unique = ~H.duplicated(["lat", "lon"])
H = H.loc[unique].reset_index(drop=True)
DH = DH[:, unique]


class Problem:
    def __init__(self, r=250, h=500, mask=None):
        if mask is None:
            mask = np.ones(len(R), bool)
        self.mask = np.array(mask)
        self.index = np.flatnonzero((DR[:, self.mask] <= r).any(1))
        self.r, self.h = r, h
        self.X = DR[self.index] <= r
        self.Y = DH[self.index] <= h
        self.A = self.X[:, self.mask]
        self.days = R.day[self.mask].values
        self.n = len(self.index)

    def score(self, j):
        ids = self.index[list(j)]
        cover = self.X[list(j)].any(0)
        hosp = self.Y[list(j)].any(0)
        hits = R[cover & self.mask]
        return dict(
            stops=S.id.iloc[ids].tolist(),
            names=S.name.iloc[ids].tolist(),
            reports=int(len(hits)),
            days=int(hits.day.nunique()),
            centres=int(hosp.sum()),
            test=int((cover & ~self.mask).sum()),
            worst=int(len(hits) - hits.day.value_counts().max()) if len(hits) else 0,
        )

    def optimal(self, k=5, floor=0, mode="reports", force=None, ban=None):
        # x = selected stops, y and z = covered reports and clinics, w = worst retained count
        n = self.n
        m, p = self.A.shape[1], self.Y.shape[1]
        size = n + m + p + 1
        obj = np.zeros(size)
        x, y, z = slice(0, n), slice(n, n + m), slice(n + m, -1)
        upper = np.ones(size)
        upper[-1] = m
        lower = np.zeros(size)
        if force is not None:
            lower[force] = 1
        if ban is not None:
            upper[ban] = 0
        # integer priorities followed by a sub-unit cost to prefer smaller stop ID sums
        obj[x] = S.id.iloc[self.index].values / ((k + 1) * S.id.max())
        obj[y] = -(p + 1)
        obj[z] = -1
        if mode == "clinic":
            obj[y], obj[z] = -1, -(m + 1)
        if mode == "worst":
            obj[-1] = -(m + 1) * (p + 1)
        C = sparse.hstack(
            [
                -sparse.csr_matrix(np.hstack([self.A, self.Y]).T.astype(float)),
                sparse.eye(m + p),
                sparse.csr_matrix((m + p, 1)),
            ]
        )
        rows = []
        lb = []
        ub = []

        def add(ix, val, lo, hi, tail=0):
            row = np.zeros(size)
            row[ix] = val
            row[-1] = tail
            rows.append(row)
            lb.append(lo)
            ub.append(hi)

        add(x, 1, k, k)
        add(z, 1, floor, np.inf)
        if mode == "worst":
            for day in np.unique(self.days):
                add(y, (self.days != day).astype(float), 0, np.inf, -1)
        res = milp(
            obj,
            integrality=np.r_[np.ones(n), np.zeros(m + p + 1)],
            bounds=Bounds(lower, upper),
            constraints=[
                LinearConstraint(C, -np.inf, 0),
                LinearConstraint(np.stack(rows), lb, ub),
            ],
            options={"mip_rel_gap": 0},
        )
        if not res.success:
            raise ValueError(res.message)
        j = np.flatnonzero(res.x[x] > 0.5)
        val = self.score(j)
        assert (
            len(j) == k
            and val["centres"] >= floor
            and round(res.x[y].sum()) == val["reports"]
            and round(res.x[z].sum()) == val["centres"]
        )
        if mode == "worst":
            assert round(res.x[-1]) == val["worst"]
        return j, val

    def rank(self, k=5, greedy=False):
        v = self.A.copy()
        take = []
        for _ in range(k):
            scores = v.sum(1)
            scores[take] = -1
            j = min(
                np.flatnonzero(scores == scores.max()), key=lambda j: S.id.iloc[self.index[j]]
            )
            take.append(j)
            if greedy:
                v[:, v[j].copy()] = False
        return self.score(take)

    def frontier(self, k=5):
        out = []
        last = self.optimal(k, mode="clinic")[1]
        while True:
            row = self.optimal(k, 0 if not out else out[-1]["centres"] + 1)[1]
            out.append(row)
            if row["centres"] == last["centres"]:
                return out
