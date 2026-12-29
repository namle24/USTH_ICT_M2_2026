# USTH ICT Master 2 (2026): coursework

**Student:** Lê Hoài Nam, student ID 2540079
**Programme:** Master 2 ICT / Data Science, University of Science and Technology of Hanoi (USTH)

This repository is my fork of the course repository
[nsidere/USTH_ICT_M2_2026](https://github.com/nsidere/USTH_ICT_M2_2026). It holds the course
material for two courses and my work for them:

| Course | Teachers | My work | Where |
|--------|----------|---------|-------|
| **BC2.04 Data Visualization** | N. Sidere, K. Bertet | 4 lab notebooks + Streamlit dashboard; project of 8 visualizations (8 two-page PDFs) | in this repository, [`DataVis/`](DataVis/) |
| **MLOps (ML_DL)** | N. Sidere | lab sessions 1–2 (churn baseline); project: MLOps chain for BBC news classification | separate repositories (see [below](#mlops-ml_dl)); the course material stays in [`ML_DL/`](ML_DL/) |

## Repository layout

```
USTH_ICT_M2_2026/
├── README.md                     this file
├── DataVis/
│   ├── labs/                     labs 1-4, completed and executed      -> DataVis/labs/README.md
│   │   ├── lab1.ipynb ... lab4.ipynb
│   │   ├── app.py                Streamlit prototype (lab 4)
│   │   └── app_improved.py       redesigned dashboard
│   └── project/                  project "Population and Demography"   -> DataVis/project/README.md
│       ├── BC2.04c-Project.pdf   specification (course material)
│       ├── data/                 course dataset, borders, processed tables
│       ├── src/                  data preparation and one script per visualization
│       ├── figures/              generated figures
│       ├── tableau/              Tableau workbooks (.twb) and their CSV extracts
│       ├── galactic/             Galactic inputs and outputs (concept lattices)
│       ├── report/               LaTeX sources and the 8 PDFs (v1.pdf ... v8.pdf)
│       └── requirements.txt
└── ML_DL/                        MLOps course material (unchanged from the course repository)
    ├── labs/lab_session1.md      lab 1-2 statement
    ├── notebooks/                starter notebook
    ├── project/                  project statement, Main_ML.py, Main_DL.py, bbc-text.csv
    ├── tutorial/                 MLOps tutorial and starter kit
    └── resources/
```

## Data Visualization (BC2.04)

### Labs: [`DataVis/labs/`](DataVis/labs/)

| Notebook | Topic |
|----------|-------|
| `lab1.ipynb` | visual perception, encodings, colour, decluttering, honest axes; homework: critique and redesign of a published chart |
| `lab2.ipynb` | exploratory visualisation: distributions, overplotting, pair plots, correlation, small multiples, Altair |
| `lab3.ipynb` | visualisation for machine learning: PCA / t-SNE / UMAP, confusion matrix, ROC and PR, calibration, learning curves, PDP, ICE, SHAP |
| `lab4.ipynb` | storytelling, interactivity (Plotly, Altair linked views), dashboard design, Streamlit |

Every cell has been run and the questions are answered in the notebooks. The Streamlit dashboard starts with
`streamlit run app_improved.py` (details in [`DataVis/labs/README.md`](DataVis/labs/README.md)).

### Project: [`DataVis/project/`](DataVis/project/)

Eight visualizations of the *Population and Demography* dataset (given with the course: countries,
1950–2021). Each one is a 2-page PDF: an information page (figure, data shown, what can be read from it)
and a technical page (processing, algorithm, parameters, tools, limits).

| # | PDF | Requirement covered | Technique |
|---|-----|---------------------|-----------|
| V1 | [`v1.pdf`](DataVis/project/report/v1.pdf) | Bases: Tableau | line chart: ageing of each continent |
| V2 | [`v2.pdf`](DataVis/project/report/v2.pdf) | Bases: Tableau | connected scatter plot: fertility vs age of mothers |
| V3 | [`v3.pdf`](DataVis/project/report/v3.pdf) | Bases: dimensionality reduction + Tableau | PCA, 12 variables, 160 countries |
| V4 | [`v4.pdf`](DataVis/project/report/v4.pdf) | Bases: classical clustering + Tableau | k-means (k = 5) + world map |
| V5 | [`v5.pdf`](DataVis/project/report/v5.pdf) | Advanced: network graph | land-border network coloured by cluster |
| V6 | [`v6.pdf`](DataVis/project/report/v6.pdf) | Advanced: clustering + Tableau | Ward clustering of time series (age of mothers) |
| V7 | [`v7.pdf`](DataVis/project/report/v7.pdf) | Advanced: clustering with Galactic | concept lattice: median age, life expectancy, fertility |
| V8 | [`v8.pdf`](DataVis/project/report/v8.pdf) | Advanced: clustering with Galactic | concept lattice: timing of births |

This covers the specification: at least 4 visualizations from the *Bases* course (V1–V4) and at
least 4 from the *Advanced* course (V5–V8). The questions, main findings, data processing and the
commands to rebuild every figure and PDF are in [`DataVis/project/README.md`](DataVis/project/README.md).

Quick rebuild (Python 3.11, from `DataVis/project/`):

```bash
pip install -r requirements.txt          # Graphviz is also needed for V7-V8
python src/prepare_data.py               # data/processed/
python src/v1_ageing.py                  # ... one script per visualization, see the project README
cd report && latexmk -pdf v1.tex         # ... one LaTeX file per PDF
```

## MLOps (ML_DL)

The `ML_DL/` folder is kept exactly as in the course repository: it holds the statements, the
starter code and the dataset. My work is in two repositories of their own, as asked by the course
(the project is handed in as a `.zip` of the Git repository, with its history):

| Work | Repository | Content |
|------|------------|---------|
| **Lab sessions 1–2**: customer churn baseline (`ML_DL/labs/lab_session1.md`) | `customer-churn-mlops` (handed in as a `.zip`) | exploration notebook, logistic-regression pipeline in `src/`, saved model, tests, one-page report |
| **Project**: MLOps chain for BBC news classification (`ML_DL/project/`) | [namle24/USTH-MLOPS-M2-2026-LE-Hoai-Nam](https://github.com/namle24/USTH-MLOPS-M2-2026-LE-Hoai-Nam) (private) | Git + Hydra + DVC + MLflow + Pandera pipeline, 5 models, quality gate, tests, 11-page report |

### Main results

**Churn baseline** (test set of 400 customers): logistic regression, ROC-AUC 0.77. With the
threshold lowered to 0.3, F1 for churners goes from 0.07 to 0.48. Accuracy alone is misleading here:
predicting "nobody churns" already gives 0.81.

**BBC news classification** (data v2, test set of 532 articles):

| Model | Accuracy | Macro F1 | Reference (course) |
|-------|---------:|---------:|-------------------:|
| Linear SVC | **0.9868** | **0.9864** | - |
| Logistic regression | 0.9831 | 0.9827 | 0.9658 |
| Multinomial Naive Bayes | 0.9737 | 0.9725 | 0.9497 |
| LSTM | 0.9173 | 0.9132 | 0.9922 |
| BERT | 0.9831 | 0.9827 | 0.9960 |

The whole chain is rebuilt with `dvc repro`. Every run is logged in MLflow, and the data versions and
milestones are Git tags (`data-v1`, `data-v2`, `baseline`, `v1-last`, `final`). The report also
explains the gap between our LSTM and the course reference.

## Keeping the fork up to date

```bash
git remote add upstream https://github.com/nsidere/USTH_ICT_M2_2026.git   # once
git fetch upstream
git merge upstream/main
```
