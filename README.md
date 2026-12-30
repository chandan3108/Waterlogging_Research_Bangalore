# One Stop Short

**How a Missed Visit Changes Waterlogging Inspection Priorities in Bengaluru**

[Try the demo](https://chandan3108.github.io/Waterlogging_Research_Bangalore/) · [Read the paper (PDF)](One-Stop-Short.pdf) · [See the data sources](data/README.md)

Imagine walking to a public clinic after a downpour. The crossing you usually take is under water. The clinic is still open, but getting there now means a long detour.

Now imagine you’re on the team deciding where to check for problems like this. You have **458 past reports of waterlogging** across Bengaluru and time to inspect **five areas**. You could start with the streets that appear most often in the reports. But that could leave out a quieter street that people use to get to a clinic.

There’s one more problem. If the team runs out of time, it might miss a visit.

**Can we choose five areas near as many past reports as possible and still have public clinics within walking distance of the remaining stops if any one visit is cancelled?**

## Try it yourself

[Open the walkthrough](https://chandan3108.github.io/Waterlogging_Research_Bangalore/) and pick the stop you think the team can least afford to miss. You can try every choice in your browser.

[![Five inspection stops with the number of reports and clinics near each one. Click to try the demo.](assets/demo.png)](https://chandan3108.github.io/Waterlogging_Research_Bangalore/)

## What counts as one visit?

The team needs a place to meet before checking nearby streets. I used bus stops because they’re easy to find. Take **Lalbagh Main Gate** as an example.

- **Where has water collected before?** Four reports came from within 250 m of the stop. A street can appear in the records more than once.
- **Which paths might matter to patients?** Three public clinics appear within 500 m of the stop on the map. Their approaches are worth checking.

I chose those distances for this study. The program searched for five stops near the most reports, counting each report once. I gave it two requirements. At least five clinics had to be nearby at the start, and at least four had to remain nearby after any one missed visit.

## What happens if the team skips Lalbagh?

The first plan put **41 reports and seven clinics** near the five stops. Three of those clinics were close only to Lalbagh. Skip that visit and the other four stops still appear to meet the goal.

Then I checked the walking routes. From Binny Mill, the Chamarajapet clinic is 485 m away in a straight line, but the walk is about 668 m. Near MS Building, a second clinic is 206 m away on the map and 637 m away on foot. Both walks exceed 500 m.

| With Lalbagh skipped | Past reports near the four stops | Clinics within 500 m |
| --- | ---: | ---: |
| Original stops, measured in a straight line | 37 | 4 |
| Same stops, measured along walking routes | 37 | 2 |
| Revised stops, measured along walking routes | 35 | 4 |

The report count stays at 37 in the first two rows because only the way we measure distance to clinics changes. The last row replaces Binny Mill and MS Building with Vinayaka Talkies and JP Nagara 15th Cross.

## Would the new plan work if a different visit fell through?

**Yes, in the model.** I skipped each visit in turn. The revised plan always kept at least four clinics within a 500 m walk of a remaining stop. With all five visits back on the schedule, the trade-off was **39 nearby reports instead of 41**.

I tested [all 792 ways to choose five stops](results/shortlist.csv) from the 12 for which I had walking routes. Eight plans met both clinic requirements. Two tied at 39 reports. The revised plan is one of those two. Other stops elsewhere in Bengaluru could give a better result.

This study helps decide where to send a team. Whether people can reach a clinic during a storm still needs to be checked on foot. The original plan’s wards recorded 91 waterlogging complaints from 9 April 2024 to 19 June 2025, close to the median of 93 for randomly chosen plans. That gives little evidence that the plan predicts future flooding.

[Explore other missed visits on the map](https://chandan3108.github.io/Waterlogging_Research_Bangalore/map.html) · [See the full comparison and sources](https://chandan3108.github.io/Waterlogging_Research_Bangalore/#research)

## Why check underpasses too?

The revised plan keeps four clinics nearby after a missed visit. But its closest stop to the KR Circle underpass is 1.38 km away. For the Shivananda Circle railway underpass it’s 2.77 km. **The plan misses both.**

Rain runs off paved streets. If the drain at the bottom of an underpass is blocked, water can collect there. Bengaluru’s [stormwater audit](https://www.cag.gov.in/ag1/karnataka/en/audit-report/details/114419) documents blocked drains and lost connections between drains and lakes. At [KR Circle](https://www.newindianexpress.com/cities/bengaluru/2023/May/31/bbmp-toclose-kr-circle-underpass-2580375.html), engineers later [reported a pipe blocked by silt and debris and a new diversion](https://www.newindianexpress.com/cities/bengaluru/2026/Oct/17/bengaluru-central-city-corporation-ends-water-stagnation-at-kr-circle-underpass). At [Shivananda Circle](https://tv9kannada.com/videos/bengaluru-heavy-rain-car-stranded-in-shivananda-circle-underpass-amid-severe-waterlogging-1192614.html), footage shows a car stranded in water. The cause there is unclear.

I checked the two places explicitly named as underpasses on the municipal flood-prone map. There were nine nearby traffic reports for KR Circle and just one for Shivananda Circle. None of the six bus stops within 250 m of those sites had low-lying ground marked within 250 m on the experimental NRSC map. Using that map as a filter would have ruled out every one of those stops.

**Can we schedule both checks and still keep four clinics nearby if we miss a visit?** I added the six stops to the original 12 and tried every five- and six-stop plan. Each required underpass needs a meeting point within 250 m on the full schedule.

A feasible plan keeps five or more clinics within a 500 m walk initially and at least four after any single cancellation. Unrestricted means either underpass can be included. A dash means no plan qualifies.

| Visits | Required underpasses | Feasible plans | Max. reports covered |
| ---: | --- | ---: | ---: |
| 5 | Unrestricted | 14 | 39 |
| 5 | KR Circle | 4 | 34 |
| 5 | Shivananda Circle | 2 | 30 |
| 5 | Both | 0 | — |
| 6 | Unrestricted | 91 | 49 |
| 6 | KR Circle | 46 | 46 |
| 6 | Shivananda Circle | 25 | 42 |
| 6 | Both | 8 | 37 |

None of the six added stops has a clinic within a 500 m mapped walk. Reserve two of five visits and only three stops are left to cover clinics. In the best case, a cancellation can leave just three clinics nearby. **A sixth visit makes both checks possible** in this shortlist. At that budget, reserving both visits costs 12 nearby reports compared with choosing freely.

The clinic rule still applies after a cancellation. An underpass visit itself could be cancelled. These are historical examples. A nearby report may refer to another road, and only an inspection could establish the condition of a drain today.

[Try the underpass challenge](https://chandan3108.github.io/Waterlogging_Research_Bangalore/#underpasses) · [Compare every scenario](results/underpass_plans.csv) · [Check the six stops](results/underpass_stops.csv)

## Repository guide

| Path | Contents |
| --- | --- |
| [One-Stop-Short.pdf](One-Stop-Short.pdf) | Six-page paper. Table V compares walking routes and Table VI covers the underpasses. |
| [assets/demo.png](assets/demo.png) | Screenshot of the five-stop exercise shown above. |
| [docs/](docs/) | GitHub Pages serves the walkthrough and research tab from `index.html` and the interactive map from `map.html`. The pixel illustrations are monsoon.png and underpass.png. The `fonts/` folder contains Jersey 10 and its license. `.nojekyll` skips site generation. |
| [paper/](paper/) | LaTeX manuscript, two illustrations and three research figures showing the stop swap, monthly tests and walking distances. |
| [data/](data/) | Study inputs, source links, checksums and notes on how the records were processed. |
| [src/](src/) | Python model, checks, figure generation and the HTML template. The folder guide explains each script. |
| [results/](results/) | Saved plans, distances, comparisons and a guide to the output files. |
| [run.sh](run.sh) and [requirements.txt](requirements.txt) | Run order and pinned Python dependencies. |
| [.gitignore](.gitignore) and [.gitattributes](.gitattributes) | Exclude temporary files and downloaded inputs, and treat PDFs as binary files. |

<details>
<summary><strong>Run the analysis and rebuild the paper</strong></summary>


The demo runs in a browser without installing anything. To rerun the study, use Python 3.13, curl and a POSIX shell. From the repository root, run

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
sh run.sh
```

The first run downloads the stop list and four municipal map layers from pinned revisions and verifies their checksums. Later runs can work offline. The scripts regenerate the results, figures and demo in place. For a quick check of the table above, run `python3 src/fetch_inputs.py` followed by `python3 src/check_revision.py` using the saved results. Run `python3 src/check_underpasses.py` to verify the underpass comparison.

To typeset the paper, run `pdflatex One-Stop-Short.tex` twice inside [paper/](paper/) with IEEEtran installed. The published PDF was built with Tectonic and Times New Roman on macOS.

</details>

Chandan N.<br>
Department of Computer Science and Engineering (Artificial Intelligence and Machine Learning)<br>
PES University, Bengaluru, India<br>
*Sole-authored preprint*

## Acknowledgment

The author acknowledges the use of OpenAI Codex for assistance with manuscript drafting, language refinement, editing, and interactive demo development. The author retains ownership of the original intellectual contributions, has reviewed and verified the manuscript, and takes full responsibility for its methodology, results, interpretations, and conclusions.
