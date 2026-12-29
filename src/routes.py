"""Optional one-query refresh. Never invoked by the offline reproduction."""

from core import *
import json, sys, subprocess

out = ROOT / "data/external"


def selected():
    p = json.loads((ROOT / "results/plans.json").read_text())
    plans = {k: p[k]["stops"] for k in ["rank", "greedy", "max", "floor5", "paired"]}
    plans["secure"] = json.loads((ROOT / "results/survival.json").read_text())["4"]["stops"]
    plans["alternative"] = [35396 if i == 20673 else i for i in plans["secure"]]
    return plans


plans = selected()
indices = S.index[S.id.isin(set(sum(plans.values(), [])))].to_numpy()
clinics = np.flatnonzero((DH[indices] <= 750).any(0))
points = pd.concat([S.iloc[indices], H.iloc[clinics]])


def query():
    url = "https://routing.openstreetmap.de/routed-foot/table/v1/foot/"
    url += ";".join(f"{v.lon},{v.lat}" for v in points.itertuples())
    url += (
        "?sources="
        + ";".join(map(str, range(len(indices))))
        + "&destinations="
        + ";".join(map(str, range(len(indices), len(points))))
        + "&annotations=distance,duration"
    )
    raw = subprocess.check_output(
        [
            "curl",
            "-sSL",
            "--max-time",
            "55",
            "-A",
            "OneStopShort-Bengaluru/1.0 (academic pedestrian comparison)",
            url,
        ]
    )
    a = json.loads(raw)
    assert a["code"] == "Ok", str(a)[:140]
    return dict(
        url=url,
        stops=S.id.iloc[indices].tolist(),
        clinics=H.id.iloc[clinics].tolist(),
        response=a,
    )


if __name__ == "__main__" and "--refresh" in sys.argv:
    f = out / "foot.json"
    assert not f.exists(), "Keep the archived response. Move it first for a new snapshot."
    f.write_text(json.dumps(query(), indent=2))
