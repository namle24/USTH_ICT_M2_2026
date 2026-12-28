"""V4 (Bases, classical clustering + Tableau): k-means on the 2021 demographic profile, shown on a world map.

Same 12 standardised variables as V3. k = 5: the silhouette is highest for k = 2 (a trivial split
young / old), and has a second, local maximum at k = 5 (see the side panel).
Clusters are renumbered by increasing median age, so the colour (one hue, light -> dark) reads as
an order: stage 1 = youngest populations."""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score, silhouette_score
from sklearn.preprocessing import StandardScaler

from common import INK, INK2, PROFILE, TAB, header, load, save, source, style, world_map
from tableau_twb import Sheet, Source, write_twbx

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
group = '[cluster_name] + " (" + STR({FIXED [cluster_name] : COUNTD([country])}) + ")"'
src = Source("v4_kmeans_2021.csv", out, calcs={"group": ("string", group)}, geo={"code": "[Country].[ISO3166_3]"},
             colors={"group": {f"group {c} ({n})": RAMP[c - 1] for c, n in prof.countries.items()}})
sh = Sheet("k-means map", src, "Five demographic groups; North Africa and the Middle East form one of their own",
           "k-means (k = 5) on 12 standardised variables, 160 countries with 1M+ inhabitants, 2021 (light grey: not clustered)")
sh.map = True
sh.cols, sh.rows = f"[{src.id}].[Longitude (generated)]", f"[{src.id}].[Latitude (generated)]"
sh.pane("Multipolygon", [("color", sh.f("group")), ("lod", sh.f("code")), ("lod", sh.f("country")),
                         ("geometry", f"[{src.id}].[Geometry (generated)]")],
        style=[("has-stroke", "true"), ("stroke-color", "#ffffff"), ("mark-transparency", "255")])
sp = Sheet("Group profiles", src, "Mean profile of each group (number of countries)", title_size=15)
g_ = sp.f("group")
shown = {"median_age": "median age", "fertility_rate": "children / woman", "life_expectancy": "life expectancy",
         "share_pop_65plus": "% aged 65+", "share_births_under20": "% births, mother < 20"}
refs = {sp.f(m, "avg"): t for m, t in shown.items()}
sp.rows, sp.cols = g_, "(" + " + ".join(refs) + ")"
for r, t in refs.items():
    sp.axis_opt(r, "cols", t)
sp.formats = dict.fromkeys(refs, "n0.0")
sp.pane("Bar", [("color", g_)], labels={"mark-labels-cull": "false"})
sil = pd.DataFrame({"k": list(scores), "silhouette": [round(v, 3) for v in scores.values()]})
sil.to_csv(TAB / "v4_silhouette.csv", index=False)
sk = Sheet("Silhouette", Source("v4_silhouette.csv", sil), "Silhouette by k", title_size=15)
kx, ky = sk.f("k"), sk.f("silhouette", "avg")
sk.cols, sk.rows = kx, ky
sk.axis_opt(kx, "cols", "number of groups k")
sk.axis_opt(ky, "rows", "")
sk.pane("Line", style=[("mark-color", INK2), ("mark-markers-mode", "all")])
write_twbx(TAB / "v4_kmeans_2021.twbx", [sh, sp, sk],
           dict(name="V4", size=(1400, 900), zones=[(sh.name, "", 0, 0, 100000, 66000),
                (sp.name, "", 0, 66000, 80000, 34000), (sk.name, "", 80000, 66000, 20000, 34000)]))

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

# robustness: other random seeds, and the same method on 2019 (before COVID-19)
for k in (3, K):
    ref = KMeans(k, n_init=50, random_state=0).fit_predict(X)
    ari = [adjusted_rand_score(ref, KMeans(k, n_init=50, random_state=s).fit_predict(X)) for s in range(1, 21)]
    print(f"k = {k}: same groups for {sum(a > 0.9999 for a in ari)} of 20 other seeds, lowest adjusted Rand index {min(ari):.2f}")
e = load(min_pop=1e6, year=2019).dropna(subset=PROFILE).reset_index(drop=True)
lab = KMeans(K, n_init=50, random_state=0).fit_predict(StandardScaler().fit_transform(e[PROFILE]))
order = e.groupby(lab)["median_age"].mean().sort_values().index
e["cluster"] = [list(order).index(x) + 1 for x in lab]
both = d[["country", "cluster"]].merge(e[["country", "cluster"]], on="country", suffixes=("_2021", "_2019"))
moved = both[both.cluster_2021 != both.cluster_2019]
print(f"2019 against 2021: adjusted Rand index {adjusted_rand_score(both.cluster_2019, both.cluster_2021):.2f}, "
      f"{len(moved)} of {len(both)} countries in another group")
print(moved.to_string(index=False))
