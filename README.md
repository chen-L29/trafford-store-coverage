# Expanding delivery coverage in Trafford

If a delivery pilot grows from three stores to four, how many residents would keep access? Across ten Co-op sites, the four-store plan with the widest reach drops 21 areas covered by the best three-store plan. Keeping every one of those areas reduces the maximum estimated reach by **885 residents**.

![Coverage gains and losses from the same three-store starting point](comparison.png)

## Two ways to expand

The starting plan covers 72,153 residents from Barton Road, Timperley and Washway Road. Each alternative below uses that same starting point to measure gains and losses.

| Four-store plan | Added | Lost | Total covered |
|---|---:|---:|---:|
| Add Ambleside Road and keep the three sites | 17,452 | 0 | 89,605 |
| Replace Washway Road with Coppice Avenue and Cross Street | 25,009 | 6,672 | 90,490 |

The **6,672** count measures losses from the three-store plan. Comparing the two four-store plans directly gives a larger change in who has access. The wider plan reaches 25,009 people outside the retention plan and leaves out 24,124 people inside it. The [area-level table](Coop_area_switch.csv) allows both comparisons.

## Optimisation and checks

The [distance matrix](distances.csv) contains 7,380 pedestrian network distances between [ten candidate sites](stores.csv) and [738 census output areas](demand_oa.csv). A store covers an area when its representative point is within 2,000 metres. The model counts the area's population once even when several stores reach it.

[optim.py](optim.py) uses binary variables for sites and covered areas. It fixes the site count, links each covered area to at least one selected site and maximises population. Exhaustive enumeration checks the integer solution for one through four sites. A second pass ranks all 210 four-store combinations by lost coverage and keeps the [plans that improve total reach](Coop_retention_frontier.csv). This checks the retention constraint across all combinations, including those that relocate a store.

## Reproduce the analysis

From the repository root with Python 3.12, run the following commands in a fresh environment.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python run.py
```

[run.py](run.py) works offline after installation. It writes new tables and a summary to `results/`, leaving the reference files intact.

Inspect `results/all_plans.csv` for the full enumeration. The calculation starts with archived walking distances. Area representative points approximate where residents live. Actual routes, demand and delivery capacity would require separate checks.

## Data and attribution

Independent study of Co-op locations. Population and geography come from the [ONS 2021 Census, TS007A](https://www.nomisweb.co.uk/sources/census_2021_bulk) and store locations from the [Food Standards Agency](https://ratings.food.gov.uk/open-data?lang=en-US). Contains OS data © Crown copyright and database right, under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). Walking network and derived distances © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), under the [ODbL](https://opendatacommons.org/licenses/odbl/).
