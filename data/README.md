# Data and sources

[Back to the paper](../One-Stop-Short.pdf) · [Result files](../results/README.md)

| File | Use |
| --- | --- |
| reports.csv | 458 historical waterlogging reports with coordinates, timestamps and status fields. |
| facilities.csv | 248 clinic records. Two share coordinates, giving 247 distinct points. |
| wards.json | Simplified 2022 map outlines for display. |
| inputs.sha256 | Checksums for stops.csv and four KML files downloaded by the [input script](../src/fetch_inputs.py). |
| external/aliases.csv | Spelling differences between municipal sources. |
| external/grievances.csv and daily.csv | Monthly and daily counts by ward. Individual complaint records are excluded. |
| external/underpass_foot.json | Saved foot routes for the six additional stops. |
| external/foot.json | Saved pedestrian distance matrix, including endpoint offsets. |
| external/terrain.csv and terrain_source.json | Low-lying cell counts near stops and the original raster request. |
| external/frozen.sha256 | Checksums of the plans and map data used for the external comparisons. |
| external/flood_prone.kml, flood_vulnerable.kml, low_lying.kml and wards_2015.kml | Municipal point layers and ward polygons fetched on the first run. |

## Sources and transformations

1. [ASTraM event data mirror](https://github.com/daksh1706/namma_flow/tree/03a92f06af0fcc073cca936f9d5afa7efc0043c7). File “Astram event data_anonymized - Astram event data_anonymizedb40ac87.csv”, git blob 3ad6c3c574073663999ccc393d5fe3e1b993579c. Of 8,173 valid 46-field records, retain event_cause equal to water_logging. Project zero-based fields 0, 2, 3, 10, 9, 13, 12 to id, lat, lon, start, flag (requires road closure), auth (authenticated), status. Preserve source order. The original timestamp completeness check needs the upstream export. Only the analysis projection is included.
2. [Bengawalk GTFS](https://github.com/bengawalk/gtfs-blr/blob/7dd6232b578a855e48f67afcf73e6c144f8e37ff/bmtc/stops.txt), blob 20c58184e454bfa46a860179d037b3c4b8dfde66. Keep stop_name, stop_id, stop_lat and stop_lon from feed 20240719. The stop feed postdates the traffic reports.
3. [Bengaluru health layer](https://github.com/SiddharthMadhavan/vredefort/blob/faa557e4c9a62ad811ce58c12e0185b4aeb9992f/data/bengaluru-hospitals.geojson), blob edb892ae9df99e44e987ac17105865ebae4b984b. Use the UPHC and Namma Clinic KML-derived entries, retaining ID, name and point geometry as latitude and longitude. Exclude referrals. The analysis drops one exact coordinate duplicate. [Municipal data catalogue](https://data.opencity.in/dataset/bengaluru-urban-public-health-centres).
4. [DataMeet and KSRSAC](https://github.com/datameet/Municipal_Spatial_Data/tree/master/Bangalore), BBMP.geojson, blob 392908c9edd0f2909df27dfc861270b92a4bf0b8. The adapted map uses simplified 2022 ward outer rings with tolerance 0.00085 degrees and five decimal places under [CC BY-SA 2.5 India](https://creativecommons.org/licenses/by-sa/2.5/in/). Only for orientation. Report markers use four decimal places. Optimization uses full supplied coordinate precision.

## External evidence and reproduction

The original plan files and incidence panel were hashed before evaluating the new datasets. The analysis checks these hashes in data/external/frozen.sha256 and never selects sites using later complaints. After fetching the inputs, run `python3 src/external.py` from the repository root to repeat this step. A different solver or serialization can alter a file digest. If this happens use a fresh copy of the archived plans for the external analysis and compare which IDs changed.

### Municipal data

[OpenCity flood layers](https://data.opencity.in/dataset/flooding-locations-in-bengaluru-urban), [grievances](https://data.opencity.in/dataset/bbmp-grievances-data) and [2015 ward boundaries](https://data.opencity.in/dataset/bbmp-ward-information) were obtained via the [WaterLoggingLog archive at d581ccb](https://github.com/nishachari-here/WaterLoggingLog/tree/d581ccba9ec289bb028a7b2bc95e853d2a94b248/data/opencity). The archive README identifies OpenCity resource URLs. The study uses the data files only. No hazard scores, trained models or synthetic incidents were imported. The municipal KMLs are credited to BBMP and KSRSAC via OpenCity. These are secondary copies. Agreement between the files and an actual flood at an address is unknown.

- The KML points contain 200 vulnerable entries, 70 flood-prone entries and 129 low-lying entries. Six exact repeats were dropped in the first layer, one invalid pair and one repeat in the third. Count coordinate pairs once per layer. Do not add layer totals together. The geographical overlap analysis uses separate 250, 500 and 750 m circles.
- To regenerate the complaint aggregates, obtain griev_2024.csv and griev_2025.csv at the pinned revision. Run python3 src/aggregate.py /path/to/directory. SHA-256 for 2024 is ced2692be968796c1d39cab59cfa899e4a10dde0e7a453a00bb492907fb19e7a and for 2025 is dd1d6858ad9128500adb2dce70a67df7437255f6c1960b8085826ab4ba52ca7a. The package contains only aggregate counts. Of 295,512 unique grievance IDs from 9 April 2024 to 19 June 2025, 3,319 have category Road Maintenance(Engg) and subcategory water stagnation. Ten records with a different Projects Central label were kept separate. An administrative complaint can have several causes. It is neither a confirmed flood nor a distinct storm.
- Ward assignment uses polygon containment in 198 legacy wards. The demo's 2022 lines are for orientation only. Normalized names and manual spelling aliases in aliases.csv link 196 wards. Atturu and Kadu Malleshwar Ward were left unresolved. Of 486 original candidates, eight fall outside the polygons and three more lack a matched ward. No selected stop was dropped. The linked count is 3,231. Ward-level sums count each ward once. Later timestamps refer to source records, which can reflect reporting delay or anonymization.
- The two three-day windows use [15 October 2024](https://indianexpress.com/article/cities/bangalore/bengaluru-rains-school-children-rescued-stranded-buses-cm-siddaramaiah-9622519/) and [19 May 2025](https://www.thenewsminute.com/amp/story/karnataka/bengaluru-waterlogged-after-heavy-rains-commuters-face-traffic-disruptions) plus the next two dates for possible reporting lag. The May account cites KSNDMC rainfall. No station measurement was assigned to a stop. Continuous street-depth measurements were unavailable. Four dates with no entries across categories are treated as zero recorded complaints in the descriptive rolling series. The windows were chosen retrospectively.
- results/external.csv contains the original plan comparisons. locations.csv gives nearest point distances in metres and later ward totals. ward_totals.csv shows the crosswalk. episodes.csv gives descriptive three-day totals and counts of windows with as many or more records. reference.csv gives 10,000 draws per population, using Python Random seed 20261229. Plan columns are the fraction of draws at or above each observed metric. The draws sample five distinct platform IDs uniformly from the 486 candidates for spatial comparisons or 475 linked candidates for ward comparisons. These random plans have no clinic floor. Fractions are descriptive and uncorrected for multiple comparisons.

### Terrain

The [ISRO NRSC Bhuvan experimental map](https://bhuvan-app1.nrsc.gov.in/disaster/usrtasks/flood/flood.php?uname=empty) marks low-lying ground near natural drainage. The WMS request, legend link, color and input digest are in terrain_source.json. To regenerate the derived statistics, download that request and run python3 src/terrain.py /path/to/layer.png with Pillow 11.3.0. The source raster is available separately. Cell centers are spaced 0.0002 degrees apart. terrain.csv holds each candidate's numerator and denominator inside 250 m. Plan means weight each visit equally. A transparent cell is an absence of a mapped pink classification, not evidence that a place is safe. The layer does not measure water depth or show a dated flood.

### Pedestrian check and follow-up design

[OSRM on FOSSGIS](https://routing.openstreetmap.de/about.html), © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. [Fix the map](https://www.openstreetmap.org/fixthemap). See [OSRM table service](https://project-osrm.org/docs/v26.6.1/http.html). The original clinic comparison uses a single stored foot-profile request with 12 origins and 10 destinations. The archived response in foot.json is the reproducible input. A fresh query may change as the network changes. The distances describe the routes chosen by the service. They may not be the shortest possible paths.

We added both endpoint offsets to route length to account for snapping. Offsets do not verify a traversable connection. All clinics within a direct 750 m of any shortlisted stop entered the matrix. A clinic outside that screen cannot fit the adjusted 500 m walking budget. The screen and resulting service response are restricted to these 12 stops. Reports are still counted by 250 m direct distance. results/walking.csv reports paired distances for nearby points. foot_ columns in external.csv use raw routes and adjusted_ columns add offsets. The 500 m minima agree with and without offsets. Route lengths do not indicate whether a street was open during flooding.

The revised plan is exploratory. shortlist.csv contains all 792 five-of-twelve subsets. Eight pass the five-initial and four-remaining conditions. Two tied at 39 reports. We display KR Pura Extension 22202 to retain the existing platform. The best plan loses its four-clinic minimum at 400 m. It has no independent field test, and no citywide optimality is claimed.

### Underpass case study

The case study selects names matching "underpass" or "under pass" without regard to case in the archived flood_prone.kml. This identifies two points among 70 distinct locations. It is an incomplete inventory. Reports within 250 m of each point are counted separately from reports near meeting points. Dates use Asia/Kolkata and may be anonymized. Filtering on the source authentication flag removes the only nearby Shivananda record.

The six additional stops use a second saved FOSSGIS pedestrian request in underpass_foot.json, including the URL and response. Only one clinic passed the 750 m screen for the group. The same endpoint corrections and OpenStreetMap attribution apply. For terrain, a stop passes the illustrative screen if its terrain.csv pink count is positive. A zero records no mapped cell in the selected class within 250 m. It does not establish the state of a drain or the elevation of the road surface.

- [CAG, Karnataka Report 2 of 2021](https://www.cag.gov.in/ag1/karnataka/en/audit-report/details/114419), Chapters III and V. Runoff, links between drains and lakes, and maintenance.
- [The New Indian Express, 31 May 2023](https://www.newindianexpress.com/cities/bengaluru/2023/May/31/bbmp-toclose-kr-circle-underpass-2580375.html). KR Circle flooding and drain work.
- [The New Indian Express, 17 October 2026](https://www.newindianexpress.com/cities/bengaluru/2026/Oct/17/bengaluru-central-city-corporation-ends-water-stagnation-at-kr-circle-underpass). Engineers describe a silt blockage and diversion at KR Circle.
- [TV9 Kannada, 29 May 2026](https://tv9kannada.com/videos/bengaluru-heavy-rain-car-stranded-in-shivananda-circle-underpass-amid-severe-waterlogging-1192614.html). Footage of waterlogging at the Shivananda Circle railway underpass.

These accounts provide local context outside the traffic record period. They were not added to the 458 records or used to diagnose a blockage.
