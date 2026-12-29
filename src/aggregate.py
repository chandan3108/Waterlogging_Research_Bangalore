"""Optional regeneration from two local, unmodified civic exports. Only aggregate data leave this script."""

import pandas as pd, sys
from pathlib import Path
import hashlib

folder = Path(sys.argv[1])
files = [folder / f"griev_{year}.csv" for year in (2024, 2025)]
for f in files:
    print(f.name, hashlib.sha256(f.read_bytes()).hexdigest())
g = pd.concat([pd.read_csv(f, usecols=[0, 1, 2, 3, 4], dtype=str) for f in files])
g["day"] = g["Grievance Date"].str[:10]
g = g[g.day.between("2024-04-09", "2025-06-19")].copy()
print(
    "N rows / distinct id / missing ward / earliest latest: ",
    len(g),
    g["Complaint ID"].nunique(),
    g["Ward Name"].isna().sum(),
    g.day.min(),
    g.day.max(),
)
print("dates", g.day.nunique())
g["wet"] = (g.Category == "Road Maintenance(Engg)") & (g["Sub Category"] == "water stagnation")
g["other"] = g["Sub Category"] == "Stagnation of water on road/ Water logging"
print(g.groupby([g.day.str[:4]])[["wet", "other"]].sum())
g["month"] = g.day.str[:7]
# Independent documented episodes, inclusive of the following two dates for filing lag.
g["oct15"] = g.wet & g.day.between("2024-10-15", "2024-10-17")
g["may19"] = g.wet & g.day.between("2025-05-19", "2025-05-21")
print(g[["oct15", "may19"]].sum())
t = (
    g.groupby(["Ward Name", "month"], dropna=False)
    .agg(
        n=("day", "size"),
        wet=("wet", "sum"),
        other=("other", "sum"),
        oct15=("oct15", "sum"),
        may19=("may19", "sum"),
    )
    .reset_index()
)
t.to_csv(Path(__file__).resolve().parents[1] / "data/external/grievances.csv", index=False)
daily = (
    g.groupby(["day", "Ward Name"])
    .wet.sum()
    .unstack(fill_value=0)
    .reindex(pd.date_range(g.day.min(), g.day.max()).strftime("%Y-%m-%d"), fill_value=0)
)
daily.to_csv(Path(__file__).resolve().parents[1] / "data/external/daily.csv", index_label="day")
