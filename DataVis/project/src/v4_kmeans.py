"""V4 (Bases, classical clustering + Tableau): k-means on the 2021 demographic profile, shown on a world map.

Same 12 standardised variables as V3. k = 5: the silhouette is highest for k = 2 (a trivial split
young / old), and has a second, local maximum at k = 5 (see the side panel).
Clusters are renumbered by increasing median age, so the colour (one hue, light -> dark) reads as
an order: stage 1 = youngest populations."""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

from common import INK, INK2, PROFILE, TAB, header, load, save, source, style, world_map
from tableau_twb import write_twb

K = 5
RAMP = ["#b6d5f8", "#6aabf1", "#257de0", "#1757ac", "#0e3d7e"]  # sequential blue, light = young

d = load(min_pop=1e6, year=2021).dropna(subset=PROFILE).reset_index(drop=True)
X = StandardScaler().fit_transform(d[PROFILE])
scores = {k: silhouette_score(X, KMeans(k, n_init=50, random_state=0).fit_predict(X)) for k in range(2, 9)}
km = KMeans(K, n_init=50, random_state=0).fit(X)
order = d.groupby(km.labels_)["median_age"].mean().sort_values().index
rank = {old: new + 1 for new, old in enumerate(order)}
d["cluster"] = [rank[x] for x in km.labels_]
d["cluster_name"] = "group " + d["cluster"].astype(str)

prof = d.groupby("cluster")[["median_age", "fertility_rate", "life_expectancy", "mean_age_mother",
                             "share_births_under20", "share_pop_65plus"]].mean().round(1)
prof["countries"] = d.groupby("cluster").size()
prof["examples"] = [", ".join(d[d.cluster == c].nlargest(3, "population").country) for c in prof.index]
prof.to_csv(TAB / "v4_kmeans_profiles.csv")

out = d[["country", "code", "continent", "latitude", "longitude", "population", "cluster", "cluster_name", *PROFILE]]
out.to_csv(TAB / "v4_kmeans_2021.csv", index=False, float_format="%.4g")
write_twb(TAB / "v4_kmeans_2021.twb", "v4_kmeans_2021.csv", out, "k-means map", cols="longitude", rows="latitude",
          mark="Circle", color="cluster_name", detail=["country"], cols_agg="avg", rows_agg="avg",
          title="k-means (k = 5) on the 2021 demographic profile: one dot per country at its centroid")

style()
fig = plt.figure(figsize=(10, 5.6))
ax = fig.add_axes([0.0, 0.25, 0.74, 0.66])
world_map(ax, dict(zip(d.code, d.cluster)), dict(zip(range(1, K + 1), RAMP)))
header(ax, "Five demographic groups; North Africa and the Middle East form one of their own",
       "k-means (k = 5) on 12 standardised variables, 160 countries with 1M+ inhabitants, 2021; "
       "groups numbered by median age (grey: not clustered)")
# legend = the profile of each group
for i, (c, r) in enumerate(prof.iterrows()):
    y = 0.19 - i * 0.042
    fig.patches.append(plt.Rectangle((0.02, y), 0.018, 0.028, color=RAMP[c - 1], transform=fig.transFigure))
    fig.text(0.045, y + 0.014, f"group {c} ({r.countries})", va="center", fontsize=8, color=INK, fontweight="bold")
    fig.text(0.16, y + 0.014, f"median age {r.median_age:.0f}  |  {r.fertility_rate:.1f} children  |  life exp. "
             f"{r.life_expectancy:.0f}  |  65+: {r.share_pop_65plus:.0f}%  |  mother < 20: {r.share_births_under20:.0f}%"
             f"   e.g. {r.examples}", va="center", fontsize=7.5, color=INK2)
axs = fig.add_axes([0.80, 0.42, 0.18, 0.38])
ks = list(scores)
axs.plot(ks, [scores[k] for k in ks], "-o", color=INK2, ms=4, lw=1.2)
axs.plot([K], [scores[K]], "o", color="#257de0", ms=7)
axs.set_xlabel("k", fontsize=8)
axs.set_title("silhouette by k", fontsize=8.5, loc="left", color=INK)
axs.tick_params(labelsize=7)
source(fig, "Map: Natural Earth 1:110m.", y=-0.01)
save(fig, "v4_kmeans_2021")
print({k: round(v, 3) for k, v in scores.items()})
print(prof.to_string())
