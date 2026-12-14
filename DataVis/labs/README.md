# Data Visualization labs (BC2.04, week 1)

**Student:** LÊ Hoài Nam, student ID 2540079

The four lab notebooks of the course are completed and executed: every code cell has been run, and the
exercises, questions and homework are answered in the notebooks themselves.

| Notebook | Topic | What was done |
|---|---|---|
| `lab1.ipynb` | Visual perception and design principles | Anscombe's quartet, ranking of encodings, colour (sequential / diverging / categorical, colour-blind safety), decluttering and the data-ink ratio, honest axes, critique checklist; homework: critique and redesign of a published chart |
| `lab2.ipynb` | Exploratory data visualisation | bin width, KDE and ECDF, box vs violin vs raw points, overplotting and scales, pair plot, clustered correlation matrix, small multiples, grammar of graphics with Altair; mini-investigation with its conclusions |
| `lab3.ipynb` | Visualisation for machine learning | PCA vs t-SNE (and UMAP), confusion matrices (counts and normalised), ROC vs precision-recall, calibration and threshold choice, learning curves, permutation importance, PDP + ICE, SHAP |
| `lab4.ipynb` | Storytelling, interactivity and dashboards | explanatory vs exploratory charts, Plotly tooltips and animation, Altair linked views (brushing), dashboard design principles, Streamlit prototype |

## Streamlit dashboard (lab 4)

- `app.py`: the prototype written by the notebook (Gapminder data: year slider, continent filter, KPIs,
  bubble chart, trend lines, table).
- `app_improved.py`: the redesigned version after applying the lab's design principles:
  - the same colour for each continent in every chart;
  - a choice of indicator for the map;
  - a guard when no continent is selected;
  - a caption that recalls the active filters.

Run it with:

```bash
pip install streamlit plotly
streamlit run app_improved.py
```

## Environment

Python 3.11 with `numpy pandas matplotlib seaborn plotly altair scikit-learn umap-learn shap streamlit`.
The datasets are loaded from the libraries themselves (seaborn, plotly, scikit-learn), so no data
file is needed.
