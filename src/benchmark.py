"""Compare an extra two initial clinics with directly guarding against one loss.
Also audit the geometry of links in the two tied fifth visits."""

from contingency import *

out = ROOT / "results"
sweep = pd.read_csv(out / "sweep.csv")
records = []
for row in sweep.itertuples():
    z = Problem(row.r, row.h)
    k = row.k
    v = inspect(z, z.optimal(k, floor=k + 2)[1])
    ok = v["remaining"] >= k - 1
    if ok:
        assert v["reports"] <= row.secure
    records.append(
        dict(
            k=k,
            r=row.r,
            h=row.h,
            extra_reports=v["reports"],
            initial=v["centres"],
            left=v["remaining"],
            required=k - 1,
            direct=row.secure,
            result=("miss" if not ok else "tie" if v["reports"] == row.secure else "cost"),
            ids=" ".join(map(str, v["stops"])),
        )
    )
df = pd.DataFrame(records)
df.to_csv(out / "extra.csv", index=False)
print(df.drop(columns="ids").to_string(index=False), df.result.value_counts())
D = distance(H, R)
L = []
for sid in [22202, 20967, 38026, 21232, 20673, 28104, 35396]:
    j = S.index[S.id == sid][0]
    hits = DR[j] <= 250
    for h in np.flatnonzero(DH[j] <= 500):
        L.append(
            dict(
                stop=sid,
                site=S.name[j],
                facility=H.name[h],
                stop_to_clinic_m=round(DH[j, h], 1),
                nearest_local_report_m=round(D[h, hits].min(), 1),
                within250=int((D[h, hits] <= 250).sum()),
                within500=int((D[h, hits] <= 500).sum()),
            )
        )
links = pd.DataFrame(L)
links.to_csv(out / "links.csv", index=False)
print(links)
z = Problem()
for sid in [20673, 35396]:
    sel = [22202, 20967, 38026, 21232, sid]
    ids = [S.index[S.id == s][0] for s in sel]
    print(sid, np.sort(DR[ids].min(0)[DR[ids].min(0) <= 250])[-5:])
    print(
        "tightest clinic radius at fixed stops for 4 survivors",
        max(np.sort(DH[[j for j in ids if j != i]].min(0))[3] for i in ids),
    )
# Post-hoc sensitivity certificate. Smaller h only removes edges, so the
# maximum report count is monotone in h for fixed k, q, b and report radius.
p = Problem()
d = np.unique(DH[p.index])
d = d[d <= 500]
lo = -1
hi = len(d) - 1
trials = {}


def test(i):
    if i not in trials:
        t = Problem(h=float(d[i]))
        try:
            a = secure(t)
            trials[i] = dict(
                radius=float(d[i]),
                reports=a["reports"],
                remaining=a["remaining"],
                initial=a["centres"],
                stops=a["stops"],
            )
        except AssertionError:
            raise RuntimeError(
                "Uncertified radius. Inspect optimization status before interpreting."
            )
    return trials[i]["reports"]


while hi - lo > 1:
    mid = (hi + lo) // 2
    if test(mid) >= 41:
        hi = mid
    else:
        lo = mid
assert lo >= 0 and test(lo) < 41 and test(hi) == 41
print("threshold", trials[hi], trials[lo])
sets = {}
for sid in [20673, 35396]:
    ids = [S.index[S.id == s][0] for s in [22202, 20967, 38026, 21232, sid]]
    sets[sid] = dict(
        reports=set(np.where(DR[ids].min(0) <= 250)[0]),
        clinics=set(np.where(DH[ids].min(0) <= 500)[0]),
    )
    for h in [500, 400, 350]:
        print(
            "fixed",
            sid,
            h,
            min((DH[[j for j in ids if j != i]].min(0) <= h).sum() for i in ids),
        )
for k in sets[20673]:
    print(k, "overlap", len(sets[20673][k] & sets[35396][k]))
(out / "threshold.json").write_text(
    json.dumps([trials[j] for j in sorted(trials)], indent=2) + "\n"
)
assert sets[20673] == sets[35396]
fixed = []
for sid in [20673, 35396]:
    ids = [S.index[S.id == s][0] for s in [22202, 20967, 38026, 21232, sid]]
    for h in [300, 350, 400, 450, 500]:
        per_loss = [DH[[j for j in ids if j != i]].min(0) for i in ids]
        fixed.append(
            dict(
                stop=sid,
                h=h,
                initial=int((DH[ids].min(0) <= h).sum()),
                left=int(min((v <= h).sum() for v in per_loss)),
                threshold=max(np.sort(v)[3] for v in per_loss),
            )
        )
pd.DataFrame(fixed).to_csv(out / "fixed.csv", index=False)
assert all(
    (q["reports"], q["centres"]) == (41, 7)
    for q in [
        p.score(np.flatnonzero(S.id.iloc[p.index].isin([22202, 20967, 38026, 21232, sid])))
        for sid in [20673, 35396]
    ]
)
