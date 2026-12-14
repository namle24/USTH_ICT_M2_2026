# Data Visualization project: Population and Demography

Eight visualizations of the population and demography data (countries, 1950-2021, age groups, births by
age of the mother), each with a 2-page PDF (information page + technical page) in `report/`.

| # | File | Course part | Technique | Question |
|---|------|-------------|-----------|----------|
| V1 | `report/v1.pdf` | Bases | Tableau, line chart | How fast has each continent aged? |
| V2 | `report/v2.pdf` | Bases | Tableau, connected scatter | How does the age of mothers change when fertility falls? |
| V3 | `report/v3.pdf` | Bases | PCA + Tableau | What are the main dimensions of demographic profiles in 2021? |
| V4 | `report/v4.pdf` | Bases | k-means + Tableau (map) | Which groups of countries share a profile? |
| V5 | `report/v5.pdf` | Advanced | network graph (networkx) | Do neighbouring countries have similar profiles? Where are the frontiers? |
| V6 | `report/v6.pdf` | Advanced | hierarchical clustering of time series + Tableau | Which trajectories has the age of mothers followed since 1950? |
| V7 | `report/v7.pdf` | Advanced | Galactic concept lattice | Groups of countries by age structure and health |
| V8 | `report/v8.pdf` | Advanced | Galactic concept lattice | Groups of countries by the age of mothers at birth |

## Data

The dataset given for the course was not in the repository, so the same variables were taken from their
source: **UN World Population Prospects 2024** (estimates), as published by **Our World in Data** (OWID).
Figures may differ slightly from the course CSV files if those come from an older WPP revision.

- `data/owid/`: OWID grapher exports (CSV + metadata): population, population by age group (0-4, 5-14,
  15-24, 25-64, 65+), births by 5-year age group of the mother (10-14 ... 50-54), life expectancy,
  fertility rate, median age, continent of each country.
- `data/geo/`: land borders (GeoDataSource), country centroids (Google DSPL), country outlines
  (Natural Earth 1:110m).
- `data/processed/demography.csv`: one row per country and year (1950-2021, 238 countries and
  territories, aggregates removed) with derived variables (shares, mean age of mothers, dependency ratio).

## Reproduce

Python 3.11 with pandas, numpy, scikit-learn, scipy, matplotlib, networkx, pycountry, beautifulsoup4,
galactic, and Graphviz (`dot`) on the PATH. LaTeX (latexmk) for the PDFs.

```bash
python src/download_data.py      # optional: the raw data is already in data/
python src/prepare_data.py
cd src
python v1_ageing.py
python v2_mother_age.py
python v3_pca.py
python v4_kmeans.py
python v5_network.py             # needs the output of v4
python v6_trajectories.py
cd ..
python src/galactic_lattice.py g1_structure 2021 1e7 12 continent median_age life_expectancy fertility_rate
python src/galactic_lattice.py g2_mothers 2021 1e7 12 continent share_births_under20 share_births_35plus mean_age_mother
cd src
python draw_lattice.py g1_structure "Continents are pure only at the extremes: young Africa, old Europe" "93 countries (10M+, 2021) described by median age, life expectancy, fertility; simplified lattice (14 of 121 concepts)"
python draw_lattice.py g2_mothers "Early births join Africa and Latin America; late births join Europe and the Maghreb" "93 countries (10M+, 2021) described by the age of mothers at birth; simplified lattice (13 of 156 concepts)"
cd ../report && latexmk -pdf v*.tex
```

The two Galactic runs take a while each (recursive splitting over 93 countries).

## Tableau

`tableau/` holds, for each Tableau visualization, the data extract (CSV) and a workbook (`.twb`)
connected to it by a relative path: keep the CSV next to the workbook. The workbooks are written by
`src/tableau_twb.py` (Columns, Rows, mark type, Color, Detail); the remaining formatting steps are listed
on the technical page of each PDF. The figures in the PDFs are rendered with matplotlib from the same
extracts.

## Layout

```
src/        scripts (one per visualization + shared helpers)
data/       raw and processed data
figures/    PNG figures used in the PDFs
tableau/    CSV extracts, .twb workbooks, network export (.gexf)
galactic/   Galactic inputs and outputs (items, concepts, cover relation, concepts kept in the drawing); each run takes about 20 minutes
report/     LaTeX sources and the 8 PDFs
```
