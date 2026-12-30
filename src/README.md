# Analysis code

[run.sh](../run.sh) runs the study in order. The model starts with [core.py](core.py). To follow the 41 versus 39 comparison directly, see [check_revision.py](check_revision.py).

| File | Purpose |
| --- | --- |
| fetch_inputs.py | Fetch the bus stops and four KML files, checking every digest. |
| core.py | Compute distances, build catchments and solve the coverage problem with SciPy and HiGHS. |
| match.py | Pair visits with distinct clinics for the stricter baseline. |
| study.py | Compare starting plans, report totals and clinic targets. Build the map data. |
| audit.py | Check the baseline plans and compare radii, monthly splits and source filters. |
| contingency.py | Enforce the minimum clinic count after one missed visit and evaluate alternatives. |
| check.py | Check coverage counts, small exhaustive cases and input sensitivity. |
| stability.py | Exclude each selected platform in turn and solve again. |
| benchmark.py | Compare the extra-two-clinics rule and test distance thresholds. |
| routes.py | Identify the routed stops and clinics. An optional refresh is separate from the study. |
| wards.py | Assign stops to 2015 ward polygons and match ward names. |
| external.py | Compare the original plans with municipal data and random samples, then enumerate the walking shortlist. |
| check_revision.py | Independently recount reports, clinic minima and the Lalbagh example from coordinates and saved walking links. |
| underpasses.py | Identify both named underpasses, check terrain and count all five- and six-stop plans from 18 stops. |
| check_underpasses.py | Recompute the comparison from both route responses and the coordinates using the standard library. |
| figures.py | Draw the three vector figures in the paper. |
| visual.py, story.html and visual.html | Calculate the walkthrough counts and build the [demo](../docs/index.html) and [map](../docs/map.html) from their templates. |
| aggregate.py and terrain.py | Optional tools to rebuild ward counts and terrain summaries from the original exports. See the [data notes](../data/README.md). |
