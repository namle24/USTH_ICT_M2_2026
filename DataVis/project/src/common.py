"""Shared helpers: data loading, feature set, colours, figure style."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/processed/demography.csv"
FIG = ROOT / "figures"
TAB = ROOT / "tableau"
FIG.mkdir(exist_ok=True)
TAB.mkdir(exist_ok=True)

# fixed order, one colour per continent (validated for colour-vision deficiency, light background)
CONTINENTS = ["Africa", "Asia", "Europe", "North America", "Oceania", "South America"]
CONT_COLOR = dict(zip(CONTINENTS, ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17"]))
INK, INK2, GRID = "#222222", "#666666", "#e6e6e6"

POP_AGES = ["0_4", "5_14", "15_24", "25_64", "65plus"]
BIRTH_AGES = ["10_14", "15_19", "20_24", "25_29", "30_34", "35_39", "40_44", "45_49", "50_54"]

# demographic profile of a country in one year, used by PCA, k-means and Galactic
PROFILE = ([f"share_pop_{a}" for a in POP_AGES]
           + ["share_births_under20", "share_births_20_34", "share_births_35plus", "mean_age_mother",
              "fertility_rate", "life_expectancy", "median_age"])
LABELS = {
    "share_pop_0_4": "% aged 0-4", "share_pop_5_14": "% aged 5-14", "share_pop_15_24": "% aged 15-24",
    "share_pop_25_64": "% aged 25-64", "share_pop_65plus": "% aged 65+",
    "share_births_under20": "% births, mother < 20", "share_births_20_34": "% births, mother 20-34",
    "share_births_35plus": "% births, mother 35+", "mean_age_mother": "mean age of mother",
    "fertility_rate": "fertility rate", "life_expectancy": "life expectancy", "median_age": "median age",
}


def load(min_pop=None, year=None):
    """Countries with a continent; optionally one year and a minimum population (in that year)."""
    # only empty cells are missing: "NA" is the ISO-2 code of Namibia
    d = pd.read_csv(DATA, keep_default_na=False, na_values=[""]).dropna(subset=["continent"])
    if year is not None:
        d = d[d["year"] == year]
    if min_pop is not None:
        big = d.loc[(d["year"] == (year or 2021)) & (d["population"] >= min_pop), "code"]
        d = d[d["code"].isin(big)]
    return d


def style():
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": INK2, "axes.labelcolor": INK,
        "xtick.color": INK2, "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False,
        "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.axisbelow": True,
        "legend.frameon": False, "figure.dpi": 110, "savefig.dpi": 220, "savefig.bbox": "tight",
    })


def save(fig, name):
    fig.savefig(FIG / f"{name}.png")
    plt.close(fig)
    print("wrote", FIG / f"{name}.png")


def header(ax, title, subtitle):
    """Title (the finding) and subtitle (what is plotted), left-aligned above the plot area."""
    ax.text(0, 1.11, title, transform=ax.transAxes, color=INK, fontsize=11, fontweight="bold", va="bottom")
    ax.text(0, 1.03, subtitle, transform=ax.transAxes, color=INK2, fontsize=8.5, va="bottom")


def source(fig, extra="", y=-0.03):
    fig.text(0.01, y, "Data: UN World Population Prospects 2024, via Our World in Data. " + extra,
             color=INK2, fontsize=7)


def world_map(ax, values, colors, edge="white", missing="#ececec"):
    """Draw the Natural Earth 1:110m countries; `values` maps ISO-3 code -> key of `colors`."""
    import json
    from matplotlib.patches import Polygon
    geo = json.load(open(ROOT / "data/geo/ne_110m_admin_0_countries.geojson", encoding="utf-8"))
    for f in geo["features"]:
        code = f["properties"]["ISO_A3_EH"]
        if f["properties"]["NAME"] == "Antarctica":
            continue
        g = f["geometry"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        fc = colors.get(values.get(code), missing)
        for p in polys:
            ax.add_patch(Polygon(p[0], closed=True, fc=fc, ec=edge, lw=0.3))
    ax.set_xlim(-170, 190)
    ax.set_ylim(-58, 84)
    ax.set_aspect(1.15)
    ax.axis("off")
