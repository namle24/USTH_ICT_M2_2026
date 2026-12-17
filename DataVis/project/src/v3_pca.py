"""V3 (Bases, dimensionality reduction + Tableau): PCA of the 2021 demographic profile of 160 countries.

12 standardised variables (age structure, age of mothers, fertility, life expectancy, median age),
projected on the first two principal components."""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler

from common import CONT_COLOR, CONTINENTS, INK, INK2, LABELS, PROFILE, TAB, header, load, save, source, style
from tableau_twb import write_twb

YEAR, MIN_POP = 2021, 1e6
LABEL_POS = {"United Arab Emirates": (-4, -7), "Qatar": (-4, -7), "Niger": (-4, -8), "United States": (7, 4)}  # avoid overlaps
d = load(min_pop=MIN_POP, year=YEAR).dropna(subset=PROFILE).reset_index(drop=True)
X = StandardScaler().fit_transform(d[PROFILE])
pca = PCA(n_components=4, random_state=0).fit(X)
Z = pca.transform(X)
# the sign of a component is arbitrary: orient PC1 so that older populations are on the right
sign = np.sign(pca.components_[0][PROFILE.index("median_age")])
Z[:, 0] *= sign
pca.components_[0] *= sign
d["PC1"], d["PC2"] = Z[:, 0].round(4), Z[:, 1].round(4)
var = pca.explained_variance_ratio_
load_ = pd.DataFrame(pca.components_[:2].T, index=PROFILE, columns=["PC1", "PC2"])

out = d[["country", "code", "continent", "population", "PC1", "PC2", *PROFILE]]
out.to_csv(TAB / "v3_pca_2021.csv", index=False, float_format="%.4g")
load_.round(3).to_csv(TAB / "v3_pca_loadings.csv")
write_twb(TAB / "v3_pca_2021.twb", "v3_pca_2021.csv", out, "PCA 2021", cols="PC1", rows="PC2",
          mark="Circle", color="continent", detail=["country"], cols_agg="avg", rows_agg="avg",
          title=f"PCA of the 2021 demographic profile (PC1 {var[0]:.0%}, PC2 {var[1]:.0%} of the variance)")

style()
fig, (ax, axl) = plt.subplots(1, 2, figsize=(10, 4.9), gridspec_kw={"width_ratios": [2.3, 1], "wspace": 0.55})
for c in CONTINENTS:
    s = d[d.continent == c]
    ax.scatter(s.PC1, s.PC2, s=np.sqrt(s.population) / 120 + 8, color=CONT_COLOR[c], alpha=0.85,
               edgecolor="white", linewidth=0.6, label=c)
for name in ["Japan", "Niger", "South Korea", "Vietnam", "Nigeria", "India", "China", "United States",
             "Brazil", "Germany", "Qatar", "United Arab Emirates", "Bangladesh", "Ukraine"]:
    r = d[d.country == name]
    if len(r):
        ax.annotate(name, (r.PC1.iloc[0], r.PC2.iloc[0]), xytext=LABEL_POS.get(name, (4, 3)), textcoords="offset points",
                    ha="right" if LABEL_POS.get(name, (4, 3))[0] < 0 else "left", fontsize=7, color=INK)
ax.set_xlabel(f"PC1  ({var[0]:.0%} of the variance)  -  younger, more fertile  <->  older")
ax.set_ylabel(f"PC2  ({var[1]:.0%})")
handles = [plt.Line2D([], [], marker="o", ls="", color=CONT_COLOR[c], ms=6, label=c) for c in CONTINENTS]
ax.legend(handles=handles, fontsize=7.5, loc="upper center", bbox_to_anchor=(0.5, -0.13), ncol=6)
header(ax, "One axis summarises most of the demographic diversity of the world",
       f"PCA of 12 standardised demographic variables, {len(d)} countries with 1M+ inhabitants, {YEAR} (size = population)")

# loadings: what each axis means
order = load_["PC1"].sort_values().index
yy = np.arange(len(order))
axl.barh(yy - 0.2, load_.loc[order, "PC1"], height=0.4, color="#257de0", label="PC1")
axl.barh(yy + 0.2, load_.loc[order, "PC2"], height=0.4, color="#f47230", label="PC2")
axl.set_yticks(yy, [LABELS[o] for o in order], fontsize=7.5)
axl.axvline(0, color=INK2, lw=0.8)
axl.set_xlabel("loading  (what each axis measures)")
axl.legend(fontsize=7.5, loc="lower right")
source(fig, y=-0.08)
save(fig, "v3_pca_2021")
print("explained variance", var.round(3), "cumulated 2:", var[:2].sum().round(3))
print(load_.round(2).sort_values("PC1"))
print(d.nlargest(3, "PC2")[["country", "PC2"]], d.nsmallest(3, "PC2")[["country", "PC2"]])
