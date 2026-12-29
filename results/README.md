# Reading the results

For the main finding, compare [external.csv](external.csv) with [shortlist.csv](shortlist.csv). In the first file, `secure` is the Binny Mill plan, `line_500_min` uses a circle and `adjusted_500_min` uses a mapped walk including endpoint gaps. In the shortlist, filter for `C >= 5` initially and `L >= 4` after any single skip. Sort by `reports` in descending order. The first two rows tie at 39.

| Files | What they contain |
| --- | --- |
| strategies.json, plans.json, survival.json | Candidate plans, selected stops and cancellation targets. Entry 4 in survival.json gives the Binny Mill plan. |
| panel.json | Stop coordinates and lists of the report and clinic points near each stop for the demo. |
| frontiers.json, sensitivity.json, radius.csv | Trade-offs as clinic requirements, visit budgets and radii change. |
| sweep.csv, extra.csv | The 27 planning settings and the test of requiring two extra clinics at the outset. |
| checks.csv, additional.json | Results after filtering reports or changing which clinics count. |
| months.csv, validation.csv, validation_final.csv | Monthly comparisons and exploratory tests. The paper uses validation_final.csv for its six held-out months. |
| stability.csv | Plans rebuilt after excluding a stop before departure. |
| fixed.csv, links.csv, threshold.json | Fixed itineraries, distances to clinics and the minimum radius found when replanning. |
| external.csv, locations.csv, ward_totals.csv | Municipal comparisons, individual stops and ward counts. |
| reference.csv, episodes.csv | Random comparison sets and three-day complaint windows. |
| walking.csv, walk_plans.json | Stop-to-clinic distances and the walking links used by the demo. |
| shortlist.csv | All 792 five-stop combinations. Craw and Lraw omit the endpoint gaps. |

In the comparison tables, free maximizes reports, union sets an initial clinic target, secure adds a cancellation constraint and paired requires a distinct clinic for each stop.
