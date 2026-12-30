# One Stop Short

**Which streets in Bengaluru should a team inspect before the next heavy rain?**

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

This study helps decide where to send a team. Whether people can reach a clinic during a storm still needs to be checked on foot. The original plan’s wards recorded 91 later waterlogging complaints, close to the median of 93 for randomly chosen plans. That gives little evidence that the plan predicts future flooding.

[Explore other missed visits on the map](https://chandan3108.github.io/Waterlogging_Research_Bangalore/map.html) · [See the full comparison and sources](https://chandan3108.github.io/Waterlogging_Research_Bangalore/#research)

## Repository guide

| Path | Contents |
| --- | --- |
| [One-Stop-Short.pdf](One-Stop-Short.pdf) | Five-page paper. Table V compares the plans on page 5. |
| [assets/demo.png](assets/demo.png) | Screenshot of the five-stop exercise shown above. |
| [docs/](docs/) | GitHub Pages serves the walkthrough and research tab from `index.html` and the interactive map from `map.html`. The scenery is in `monsoon.png`. The `fonts/` folder contains Jersey 10 and its license. `.nojekyll` skips site generation. |
| [paper/](paper/) | LaTeX manuscript, title illustration and three research figures showing the stop swap, monthly tests and walking distances. |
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

The first run downloads the stop list and four municipal map layers from pinned revisions and verifies their checksums. Later runs can work offline. The scripts regenerate the results, figures and demo in place. For a quick check of the table above, run `python3 src/fetch_inputs.py` followed by `python3 src/check_revision.py` using the saved results.

To typeset the paper, run `pdflatex One-Stop-Short.tex` twice inside [paper/](paper/) with IEEEtran installed. The published PDF was built with Tectonic and Times New Roman on macOS.

</details>

Chandan N. · PES University, Bengaluru
