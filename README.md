# One Stop Short

**Planning waterlogging inspections in Bengaluru**

[Read the paper (PDF)](One-Stop-Short.pdf) · [Try the demo](https://chandan3108.github.io/Flood_Management_research/) · [Data sources](data/README.md)

Suppose a team has time to inspect five places in Bengaluru after heavy rain. If it misses one visit, how many public clinics will still be within a 500 m walk of the other four stops?

[![Choose which of five Bengaluru inspection stops to skip and see how many clinics remain nearby](assets/demo.png)](https://chandan3108.github.io/Flood_Management_research/)

I used bus stops as meeting points and 458 historical waterlogging reports to decide where to look. The aim was to cover as many reports as possible within 250 m of the stops, while keeping at least five clinics nearby at the start and at least four after any one missed visit.

## What changed when I checked the walking routes

On a map, the clinic in Chamarajapet is 485 m from Binny Mill. Following the street network puts it about 668 m away. That difference matters when the team has only four visits left.

| Five-stop plan | Reports near all five stops combined | Fewest clinics left using a 500 m radius | Fewest clinics left using a 500 m walk |
| --- | ---: | ---: | ---: |
| Original (Binny Mill) | 41 | 4 | 2 |
| Revised | 39 | 4 | 4 |

I checked all [792 combinations](results/shortlist.csv) of five stops from the 12 with walking routes. Eight met both clinic targets. Replacing Binny Mill and MS Building with Vinayaka Talkies and JP Nagara 15th Cross restored the minimum to four. The two plans share 32 reports.

The revised plan is one of two tied choices within that shortlist. The study uses mapped routes under ordinary conditions. No one checked the paths during a flood. Later water-stagnation complaints in the original plan’s wards were close to the random median (91 versus 93), so the evidence for predicting future flooding is weak.

## Try the Lalbagh example

1. [Start the walkthrough](https://chandan3108.github.io/Flood_Management_research/) to see why the team checks streets near clinics and how one stop is counted.
2. Pick the visit you think would cost the team the most nearby clinics. Try a different guess or continue with Lalbagh.
3. Measure the walks, then swap two stops. See how many clinics remain nearby and what happens to the report count.

The [Research tab](https://chandan3108.github.io/Flood_Management_research/#research) explains the counts and links to the paper and data. To choose your own missed stop, [open the map](https://chandan3108.github.io/Flood_Management_research/map.html).

## Repository guide

| Path | Contents |
| --- | --- |
| [One-Stop-Short.pdf](One-Stop-Short.pdf) | Five-page paper. Table V compares the plans on page 5. |
| [assets/demo.png](assets/demo.png) | Screenshot of the five-stop exercise shown above. |
| [docs/](docs/) | GitHub Pages serves the walkthrough and research tab from `index.html` and the interactive map from `map.html`. The scenery is in `monsoon.png`. The `fonts/` folder contains Jersey 10 and its license. `.nojekyll` skips site generation. |
| [paper/](paper/) | LaTeX manuscript and the three figures showing the stop swap, monthly tests and walking distances. |
| [data/](data/) | Study inputs, source links, checksums and notes on how the records were processed. |
| [src/](src/) | Python model, checks, figure generation and the HTML template. The folder guide explains each script. |
| [results/](results/) | Saved plans, distances, comparisons and a guide to the output files. |
| [run.sh](run.sh) and [requirements.txt](requirements.txt) | Run order and pinned Python dependencies. |
| [.gitignore](.gitignore) and [.gitattributes](.gitattributes) | Exclude temporary files and downloaded inputs, and treat PDFs as binary files. |

## Reproduce the analysis

The demo runs in a browser without installing anything. To rerun the study, use Python 3.13, curl and a POSIX shell. From the repository root, run

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
sh run.sh
```

The first run downloads the stop list and four municipal map layers from pinned revisions and verifies their checksums. Later runs can work offline. The scripts regenerate the results, figures and demo in place. For a quick check of the table above, run `python3 src/fetch_inputs.py` followed by `python3 src/check_revision.py` using the saved results.

To typeset the paper, run `pdflatex One-Stop-Short.tex` twice inside [paper/](paper/) with IEEEtran installed. The published PDF was built with Tectonic and Times New Roman on macOS.

Chandan N. · PES University, Bengaluru
