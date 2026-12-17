"""V2 (Bases, Tableau): the U-turn of the mother's age at birth while fertility falls, 1950-2021.

Connected scatter: x = fertility rate (children per woman), y = mean age of the mother at birth
(computed from births by 5-year age group of the mother, mid-points 12.5 ... 52.5)."""
import matplotlib.pyplot as plt

from common import INK, INK2, TAB, header, load, save, source, style
from tableau_twb import write_twb

COUNTRIES = ["South Korea", "France", "United States", "China", "Vietnam", "Nigeria"]
COLORS = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17"]

d = load()
s = d[d.country.isin(COUNTRIES)][["country", "year", "fertility_rate", "mean_age_mother",
                                   "share_births_under20", "share_births_35plus"]].round(3)
s.to_csv(TAB / "v2_mother_age.csv", index=False)
write_twb(TAB / "v2_mother_age.twb", "v2_mother_age.csv", s, "Mother age vs fertility",
          cols="fertility_rate", rows="mean_age_mother", mark="Line", color="country", detail=["year"],
          cols_agg="avg", rows_agg="avg",
          title="Mean age of the mother at birth against the fertility rate, 1950-2021 (put YEAR on Path)")

style()
fig, ax = plt.subplots(figsize=(7.2, 4.6))
for c, col in zip(COUNTRIES, COLORS):
    t = s[s.country == c].sort_values("year")
    ax.plot(t.fertility_rate, t.mean_age_mother, color=col, lw=1.8)
    for yr, mk in ((1950, "o"), (2021, "s")):
        r = t[t.year == yr].iloc[0]
        ax.plot(r.fertility_rate, r.mean_age_mother, mk, color=col, ms=6, mec="white", mew=1)
    r = t[t.year == 2021].iloc[0]
    ax.annotate(f"{c} 2021", (r.fertility_rate, r.mean_age_mother), xytext=(7, -10 if c == "China" else 3), textcoords="offset points",
                color=INK, fontsize=8)
ax.set_ylim(24.2, 34.2)
ax.axvspan(1.75, 2.15, color="#eeeeee", zorder=0)
ax.text(1.95, 34.1, "lowest mother age\nreached here (1.8-2.1)", ha="center", va="top", fontsize=7.5, color=INK2)
ax.invert_xaxis()  # time runs left to right for most countries: fertility falls
ax.set_xlabel("fertility rate (children per woman)  -  axis reversed")
ax.set_ylabel("mean age of the mother at birth (years)")
ax.plot([], [], "o", color=INK2, label="1950"); ax.plot([], [], "s", color=INK2, label="2021")
ax.legend(loc="lower left", fontsize=8)
header(ax, "As fertility falls, mothers first get younger, then older",
       "Mean age of the mother at birth vs. fertility rate, six countries, one point per year 1950-2021")
source(fig)
save(fig, "v2_mother_age")
print(s[s.year.isin([1950, 1990, 2021])].pivot(index="country", columns="year", values="mean_age_mother").round(1))
lo = s.loc[s.groupby("country").mean_age_mother.idxmin(), ["country", "year", "mean_age_mother", "fertility_rate"]]
print(lo.round(2).to_string(index=False))
