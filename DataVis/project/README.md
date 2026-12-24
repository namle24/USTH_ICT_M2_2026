# Data Visualization project: Population and Demography

**Course:** BC2.04 Data Visualization (USTH, Master 2 ICT, 2026), N. Sidere and K. Bertet
**Student:** Lê Hoài Nam, student ID 2540079

The goal is to produce eight visualizations of the *Population and Demography* dataset
(countries, 1950–2021, age groups, births by age of the mother). Each visualization is delivered as a
**2-page PDF** in `report/`:

- an **information page**: the figure, a precise description of the data shown, and the information
  that can be read from it;
- a **technical page**: the processing done to get the figure (selection, computations, algorithm,
  parameters, tools, design choices, limits).

## The eight visualizations

| # | PDF | Course part (requirement) | Technique | Question | Main finding |
|---|-----|---------------------------|-----------|----------|--------------|
| V1 | [`report/v1.pdf`](report/v1.pdf) | Bases: Tableau | line chart | How fast has each continent aged since 1950? | The share of people aged 65+ went from 7.9 % to 19.4 % in Europe but barely moved in Africa (3.3 % to 3.5 %). |
| V2 | [`report/v2.pdf`](report/v2.pdf) | Bases: Tableau | connected scatter plot | How does the age of mothers change when fertility falls? | In the five countries whose fertility fell below 2.2 children per woman, mothers first got *younger*, then older. The lowest point comes near replacement level. Nigeria has not turned yet. |
| V3 | [`report/v3.pdf`](report/v3.pdf) | Bases: dimensionality reduction + Tableau | PCA (12 variables, 160 countries, 2021) | What are the main dimensions of demographic profiles? | One "demographic transition" axis explains 72 % of the variance. The second axis is the *timing* of births: late versus early motherhood. |
| V4 | [`report/v4.pdf`](report/v4.pdf) | Bases: classical clustering + Tableau | k-means (k = 5) + world map | Which groups of countries share a profile? | Five groups. North Africa and the Middle East (Iran, Algeria, Morocco, Saudi Arabia…) form a group of their own. |
| V5 | [`report/v5.pdf`](report/v5.pdf) | Advanced: network graph | land-border network (networkx) | Do neighbouring countries have similar profiles? Where are the frontiers? | 63 % of borders link two countries of the same V4 group, against 21 % expected by chance. The sharpest frontiers are Afghanistan–China, Morocco–Spain and Laos–Thailand. |
| V6 | [`report/v6.pdf`](report/v6.pdf) | Advanced: clustering + Tableau | hierarchical (Ward) clustering of time series | Which paths has the mean age of mothers followed since 1950? | Four paths: flat; falling until about 2010; long low then rising; early U-turn with a strong rise. |
| V7 | [`report/v7.pdf`](report/v7.pdf) | Advanced: clustering with Galactic | concept lattice (median age, life expectancy, fertility) | Are continents demographically homogeneous? | Only at the extremes (young Africa, old Europe). The middle of the lattice mixes Asia, the Americas and North Africa. |
| V8 | [`report/v8.pdf`](report/v8.pdf) | Advanced: clustering with Galactic | concept lattice (timing of births) | Which countries share the same timing of births? | Early births group Africa with Latin America. Late births group Europe with the Maghreb and Iran. |

The specification asks for at least 4 visualizations from the *Bases* course and at least 4 from the
*Advanced* course:

- **Bases:**
  - ≥ 2 with Tableau: V1, V2;
  - ≥ 1 dimensionality reduction + Tableau: V3;
  - classical clustering + Tableau: V4.
- **Advanced:**
  - ≥ 1 network graph: V5;
  - ≥ 1 clustering with Tableau: V6 (V4 also uses one);
  - ≥ 2 clusterings with Galactic: V7, V8.

## Repository layout

```
DataVis/project/
├── BC2.04c-Project.pdf      project specification (from the course)
├── README.md
├── requirements.txt         Python packages, pinned
├── data/
│   ├── course/              the dataset given with the course (7 CSV files), unchanged
│   ├── geo/                 additional data: continents, land borders, centroids, country outlines
│   └── processed/
│       ├── demography.csv   one row per country and year, with derived variables
│       └── borders.csv      pairs of countries sharing a land border
├── src/
│   ├── download_data.py     downloads data/geo (optional, the files are already here)
│   ├── prepare_data.py      builds data/processed/ from the course dataset
│   ├── common.py            paths, palette, loading, figure helpers, world map
│   ├── tableau_twb.py       writes the Tableau workbooks (.twbx)
│   ├── v1_ageing.py         V1
│   ├── v2_mother_age.py     V2
│   ├── v3_pca.py            V3
│   ├── v4_kmeans.py         V4
│   ├── v5_network.py        V5 (uses the groups of V4)
│   ├── v6_trajectories.py   V6
│   ├── galactic_lattice.py  V7, V8: runs Galactic and exports the lattice
│   └── draw_lattice.py      V7, V8: simplifies and draws the lattice
├── figures/                 PNG figures included in the PDFs
├── tableau/                 data extracts (CSV) and Tableau workbooks (.twbx), network export (.gexf)
├── galactic/                Galactic inputs and outputs (items, concepts, cover relation, drawn concepts, logs)
└── report/
    ├── preamble.tex         shared LaTeX layout (header with the student name, page numbering)
    ├── v1.tex … v8.tex      sources of the 8 PDFs
    └── v1.pdf … v8.pdf      the deliverables
```

## Data

All the demographic data comes from the **Population_and_Demography_Dataset** given with the course,
kept unchanged in `data/course/` (254 countries and regions, 1950–2021):

| File `population-and-demography_….csv` | Content | Used |
|---|---|---|
| `population_both` | population by age group | all the visualizations |
| `population_female` | women by age group | fertility rate |
| `births` | births by age of the mother | V2, V3, V4, V6, V8 |
| `deaths` | deaths by age group | life expectancy |
| `density` | population density | added to the table, not used in the figures |
| `population_male`, `deaths_female` | same groups, by sex | not used |

Additional data, in `data/geo/`:

- continent and ISO-3 code of each country (Our World in Data, `countries_continents.csv`);
- land borders between countries (GeoDataSource, `country_borders.csv`), used by V5;
- country centroids (Google DSPL, parsed into `country_centroids.csv`), used to place the nodes of V5;
- country outlines (Natural Earth 1:110m, `ne_110m_admin_0_countries.geojson`), used for the maps.

`src/prepare_data.py` merges these files into `data/processed/demography.csv` (16,920 rows,
235 countries and territories). It drops the regions ("World", "Africa (UN)", "High-income
countries"…), so that nobody is counted twice, and Kosovo, which has no official ISO-3 code.

### Calculated variables

- **Age structure**: the age groups of the file overlap (under 5, under 15, under 25, 15 to 64…), so five
  separate groups (0–4, 5–14, 15–24, 25–64, 65+) are obtained by differences, then turned into shares.
- **Births**: shares of births to mothers under 20, 20–34 and 35+, and mean age of mothers at birth
  (mean of the age-group mid-points 12.5 … 52.5 weighted by the births).
- **Fertility rate**: sum over the age groups of births / women × width of the group. Women aged 30–39 and
  40–49 are only given by 10-year groups.
- **Life expectancy at birth**: period life table on the death rates by age group (0, 1–4, 5–9, 10–14, 15–19,
  then 10-year groups up to 90+).
- **Median age**: linear interpolation inside the age group that contains half of the population.

The last three are not in the dataset. They are slightly approximate because of the 10-year groups.

Each visualization then selects its own part of the data: a year, the countries above a population
threshold, or a time period. Its technical page says which.

## How to rebuild everything

### 1. Environment

Python 3.11. A clean conda environment is the simplest:

```bash
conda create -n dataviz python=3.11
conda activate dataviz
conda install -c conda-forge graphviz          # the `dot` program, used by draw_lattice.py
pip install -r requirements.txt                # includes Galactic's package index
```

A LaTeX distribution with `latexmk` (TeX Live or MiKTeX) is needed to rebuild the PDFs. Tableau Desktop
or Tableau Public is needed only to open the workbooks.

### 2. Commands

Run every command from `DataVis/project/`:

```bash
python src/download_data.py      # optional: data/geo is already there
python src/prepare_data.py       # -> data/processed/

python src/v1_ageing.py          # each script writes figures/*.png and its extract in tableau/
python src/v2_mother_age.py
python src/v3_pca.py
python src/v4_kmeans.py
python src/v5_network.py         # after v4 (it reads the k-means groups)
python src/v6_trajectories.py

# V7 and V8: about 20 minutes each (they can run in parallel)
python src/galactic_lattice.py g1_structure 2021 1e7 12 continent median_age life_expectancy fertility_rate
python src/galactic_lattice.py g2_mothers 2021 1e7 12 continent share_births_under20 share_births_35plus mean_age_mother
python src/draw_lattice.py g1_structure "Continents are pure only at the extremes: young Africa, old Europe" "92 countries (10M+, 2021) described by median age, life expectancy, fertility; simplified lattice (12 of 93 concepts)"
python src/draw_lattice.py g2_mothers "Early births join Africa and South America; late births join Europe and the Maghreb" "92 countries (10M+, 2021) described by the age of mothers at birth; simplified lattice (13 of 635 concepts)" 8

cd report
latexmk -pdf v1.tex v2.tex v3.tex v4.tex v5.tex v6.tex v7.tex v8.tex
latexmk -c                       # remove the LaTeX build files
```

On Windows, set `PYTHONIOENCODING=utf-8` if the console fails on characters such as `≥`.

Each script prints the numbers quoted in the PDFs: the shares of V1, the explained variance of V3, the
silhouette scores of V4 and V6, the network statistics of V5. The computations are deterministic: the
random seeds are fixed, so the figures are rebuilt identically.

### Galactic parameters (V7, V8)

`galactic_lattice.py NAME YEAR MIN_POP SUPPORT CLASS VAR...` has the following parameters:

- it keeps the countries with at least `MIN_POP` inhabitants in `YEAR` (here 92 countries);
- it describes each country by intervals of the variables `VAR...`;
- it splits the countries with quantile cuts, keeping the cut that lowers the entropy of `CLASS` most;
- it repeats the splitting inside each group that has at least `SUPPORT` countries.

The `--hasse` option also exports Galactic's own Hasse diagram (`.dot`). This export is slow on
lattices of more than 100 concepts and is not needed for the figures. `draw_lattice.py` keeps the
meet-irreducible concepts (the groups produced by the splits) and draws them. The technical pages of
V7 and V8 explain this simplification.

## Tableau

For each Tableau visualization (V1, V2, V3, V4, V6), `tableau/` holds:

- a packaged workbook (`*.twbx`), with its data inside as a Tableau extract, so it opens alone;
- the same data as CSV (`*.csv`), produced by the Python script.

Open the `.twbx` with Tableau Desktop or Tableau Public; the last tab (V1, V2...) is the dashboard shown in the
PDF. The workbooks were opened and captured with Tableau Public 2025.1. The map of V4 needs an internet connection
for its grey background.

The PDFs use the Tableau captures (`figures/tableau_v*.png`). The scripts also draw each chart with matplotlib
(`figures/v*.png`), from the same data, as a check that does not need Tableau. After a change of the data, the
captures must be taken again by hand.

`tableau/v5_borders_network.gexf` is the border network of V5. It can be opened in Gephi.

## Reading the figures

All figures use the same validated colour-blind-safe palette:

- **Continents** always have the same colour in V1, V3, V7 and V8.
- **Ordered groups** (the V4 groups, from youngest to oldest) use a single-hue blue ramp.

Every figure has a title that states its message, a subtitle that describes the data, and a source line.
