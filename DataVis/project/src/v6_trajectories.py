"""V6 (Adv, clustering + Tableau): hierarchical clustering of the 1950-2021 trajectories of the mean age
of mothers at birth, 160 countries.

Each country = a series of 72 values. Each series is centred on its own mean, so the clustering groups
countries by the *shape* of their trajectory, not by their level. Ward linkage, Euclidean distance, k = 4."""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import fcluster, linkage
from sklearn.metrics import silhouette_score

from common import CONT_COLOR, INK, INK2, TAB, load, save, source, style
from tableau_twb import Sheet, Source, write_twbx

K = 4
d = load(min_pop=1e6)
wide = d.pivot(index="country", columns="year", values="mean_age_mother").dropna()
X = wide.values - wide.values.mean(axis=1, keepdims=True)
Z = linkage(X, "ward")
lab = fcluster(Z, K, "maxclust")
sil = {k: silhouette_score(X, fcluster(Z, k, "maxclust")) for k in range(2, 8)}

# name the groups from their mean curve: the flattest one, the one whose minimum comes last,
# then the two U-turns told apart by how far they have risen by 2021
means = {c: wide[lab == c].mean() for c in range(1, K + 1)}
rng_ = {c: m.max() - m.min() for c, m in means.items()}
flat = min(rng_, key=rng_.get)
rest = [c for c in means if c != flat]
late = max(rest, key=lambda c: means[c].idxmin())
u1, u2 = sorted([c for c in rest if c != late], key=lambda c: -means[c][2021])
names = {flat: "flat", late: "falling until ~2010", u1: "early U-turn, strong rise",
         u2: "long low, then rising"}
ORDER = ["flat", "falling until ~2010", "long low, then rising", "early U-turn, strong rise"]
COLORS = dict(zip(ORDER, ["#257de0", "#f47230", "#00b894", "#6a4ce2"]))

meta = d.drop_duplicates("country").set_index("country")[["code", "continent"]]
long = d[d.country.isin(wide.index)][["country", "year", "mean_age_mother", "fertility_rate"]].copy()
long["trajectory"] = long.country.map(dict(zip(wide.index, (names[c] for c in lab))))
long = long.merge(meta, left_on="country", right_index=True)
long.to_csv(TAB / "v6_trajectories.csv", index=False, float_format="%.4g")
counts = {f"{t} ({(lab == c).sum()})": COLORS[t] for t in ORDER for c, n in names.items() if n == t}
src = Source("v6_trajectories.csv", long, colors={"cluster": counts}, calcs={"cluster": ("string",
             '[trajectory] + " (" + STR({FIXED [trajectory] : COUNTD([country])}) + ")"')})
sh = Sheet("Trajectories", src, "Four ways the age of mothers has moved since 1950",
           "Hierarchical clustering (Ward) of the shape of 160 national trajectories; grey: each country, colour: group mean")
cl, x, y = sh.f("cluster"), sh.f("year"), sh.f("mean_age_mother", "avg")
sh.cols, sh.rows = f"({cl} / {x})", f"({y} + {y})"  # two layers on a dual, synchronised axis
sh.sort_manual(cl, list(counts))
sh.axis_opt(x, "cols", "year", 1950, 2021)
sh.axis_opt(y, "rows", "mean age of the mother at birth (years)", 22, 36, dual=True)
sh.pane("Line", [("lod", sh.f("country"))], style=[("mark-color", "#cfcfcf")], size=0.3,
        attrs=f" id='1' y-axis-name='{y}'")
sh.pane("Line", [("color", cl)], size=1.5, attrs=f" id='2' y-axis-name='{y}' y-index='1'")
write_twbx(TAB / "v6_trajectories.twbx", [sh],
           dict(name="V6", size=(1400, 700), zones=[(sh.name, "", 0, 0, 100000, 100000)]))

style()
fig, axes = plt.subplots(1, 4, figsize=(11, 3.9), sharey=True)
summary = []
for ax, nm in zip(axes, ORDER):
    c = [k for k, v in names.items() if v == nm][0]
    members = wide[lab == c]
    for _, s in members.iterrows():
        ax.plot(s.index, s.values, color="#cfcfcf", lw=0.6)
    m = members.mean()
    ax.plot(m.index, m.values, color=COLORS[nm], lw=2.4)
    big = d[(d.year == 2021) & d.country.isin(members.index)].nlargest(3, "population").country.tolist()
    cont = meta.loc[members.index, "continent"].value_counts()
    ax.set_title(f"{nm}  ({len(members)})", loc="left", fontsize=9.5, color=INK, fontweight="bold")
    ax.text(0.02, 0.03, "e.g. " + ", ".join(big) + "\n" + ", ".join(f"{k} {v}" for k, v in cont.head(3).items()),
            transform=ax.transAxes, fontsize=6.8, color=INK2, va="bottom")
    ax.set_xticks([1950, 1970, 1990, 2010])
    summary.append((nm, len(members), m[1950], m.min(), int(m.idxmin()), m[2021], big))
axes[0].set_ylabel("mean age of the mother at birth (years)")
axes[0].set_ylim(22, 35.5)
fig.text(0.07, 1.06, "Four ways the age of mothers has moved since 1950", fontsize=11, fontweight="bold", color=INK)
fig.text(0.07, 1.0, "Hierarchical clustering (Ward) of the shape of 160 national trajectories 1950-2021; "
         "grey: each country, colour: group mean", fontsize=8.5, color=INK2)
source(fig, f"Silhouette by k: " + ", ".join(f"{k}: {v:.2f}" for k, v in sil.items()) + ".", y=-0.05)
save(fig, "v6_trajectories")
pd.DataFrame(summary, columns=["trajectory", "countries", "mean_1950", "minimum", "year_of_minimum", "mean_2021",
                               "largest"]).round(1).to_csv(TAB / "v6_trajectory_groups.csv", index=False)
print(pd.read_csv(TAB / "v6_trajectory_groups.csv").to_string(index=False))
print({k: round(v, 3) for k, v in sil.items()})
