"""V5 (Adv, network graph): countries linked by a land border, coloured by their k-means group (V4).

Nodes: 160 countries (1M+ inhabitants) placed at their centroid, size = population.
Edges: land borders (GeoDataSource list), width/colour = gap in median age between the two neighbours.
Reads tableau/v4_kmeans_2021.csv, so run v4_kmeans.py first."""
import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
import pandas as pd
from matplotlib.collections import LineCollection

from common import INK, INK2, ROOT, TAB, header, load, save, source, style, world_map

RAMP = ["#b6d5f8", "#6aabf1", "#257de0", "#1757ac", "#0e3d7e"]  # same groups and colours as V4
GAP_RAMP = plt.matplotlib.colors.LinearSegmentedColormap.from_list("gap", ["#d9d9d9", "#f4a582", "#b2182b"])

d = load(min_pop=1e6, year=2021).merge(pd.read_csv(TAB / "v4_kmeans_2021.csv")[["code", "cluster"]], on="code")
d = d.set_index("iso2")
b = pd.read_csv(ROOT / "data/processed/borders.csv", keep_default_na=False)

G = nx.Graph()
for iso, r in d.iterrows():
    G.add_node(iso, country=r.country, cluster=int(r.cluster), median_age=float(r.median_age),
               population=float(r.population), lon=float(r.longitude), lat=float(r.latitude))
for a, c in zip(b.iso2_a, b.iso2_b):
    if a in G and c in G:
        G.add_edge(a, c, gap=round(abs(d.median_age[a] - d.median_age[c]), 2))
nx.write_gexf(G, TAB / "v5_borders_network.gexf")  # for Gephi
edges = pd.DataFrame([(G.nodes[a]["country"], G.nodes[c]["country"], e["gap"]) for a, c, e in G.edges(data=True)],
                     columns=["country_a", "country_b", "median_age_gap"]).sort_values("median_age_gap", ascending=False)
edges.to_csv(TAB / "v5_border_gaps.csv", index=False)

# how much more often than chance do neighbours share a group? (500 random relabellings)
same = np.mean([G.nodes[a]["cluster"] == G.nodes[c]["cluster"] for a, c in G.edges()])
rng = np.random.default_rng(0)
nodes = list(G.nodes)
labels = np.array([G.nodes[n]["cluster"] for n in nodes])
pos_of = {n: i for i, n in enumerate(nodes)}
ea = np.array([pos_of[a] for a, _ in G.edges()]); ec = np.array([pos_of[c] for _, c in G.edges()])
null = [np.mean(p[ea] == p[ec]) for p in (rng.permutation(labels) for _ in range(500))]
assort = nx.numeric_assortativity_coefficient(G, "median_age")

style()
fig, ax = plt.subplots(figsize=(10, 5.6))
world_map(ax, {}, {}, edge="#f4f4f4", missing="#f4f4f4")
pos = {n: (G.nodes[n]["lon"], G.nodes[n]["lat"]) for n in G}
gaps = np.array([G.edges[e]["gap"] for e in G.edges()])
order = np.argsort(gaps)  # draw the large gaps last, on top
segs = [[pos[a], pos[c]] for a, c in G.edges()]
lc = LineCollection([segs[i] for i in order], colors=GAP_RAMP(gaps[order] / gaps.max()),
                    linewidths=0.6 + 2.6 * gaps[order] / gaps.max(), zorder=2)
ax.add_collection(lc)
for k in range(1, 6):
    ns = [n for n in G if G.nodes[n]["cluster"] == k]
    ax.scatter([pos[n][0] for n in ns], [pos[n][1] for n in ns], s=[np.sqrt(G.nodes[n]["population"]) / 90 + 6 for n in ns],
               color=RAMP[k - 1], edgecolor="white", linewidth=0.7, zorder=3, label=f"group {k}")
# a few of the largest gaps, one per region (China's other gaps are drawn but not labelled)
LABELLED = {("Afghanistan", "China"): (25, 48), ("Morocco", "Spain"): (-60, -22), ("Laos", "Thailand"): (45, -22),
            ("Iraq", "Kuwait"): (-15, -38), ("Greece", "Turkey"): (-95, 62)}
for (ca, cb_), off in LABELLED.items():
    a = d.index[d.country == ca][0]; c = d.index[d.country == cb_][0]
    xy = ((pos[a][0] + pos[c][0]) / 2, (pos[a][1] + pos[c][1]) / 2)
    ax.annotate(f"{ca} - {cb_}: {G.edges[a, c]['gap']:.0f} years", xy, xytext=off, textcoords="offset points",
                ha="center", fontsize=7, color=INK, zorder=5,
                bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="#bbbbbb", lw=0.5),
                arrowprops=dict(arrowstyle="-", color=INK2, lw=0.6))
handles = [plt.Line2D([], [], marker="o", ls="", color=RAMP[k - 1], ms=7, label=f"group {k}") for k in range(1, 6)]
ax.legend(handles=handles, loc="lower left", fontsize=7.5, title="k-means group (V4)\n1 = youngest", title_fontsize=7.5)
sm = plt.cm.ScalarMappable(cmap=GAP_RAMP, norm=plt.Normalize(0, gaps.max()))
cb = fig.colorbar(sm, ax=ax, orientation="horizontal", fraction=0.03, pad=0.01, aspect=40, shrink=0.45)
cb.set_label("gap in median age between the two neighbours (years)", fontsize=7.5, color=INK2)
cb.ax.tick_params(labelsize=7)
header(ax, f"Neighbours look alike: {same:.0%} of land borders join two countries of the same group",
       f"Land borders between 160 countries, 2021. By chance: {np.mean(null):.0%}. "
       f"Assortativity of median age: {assort:.2f}")
source(fig, f"Borders: GeoDataSource. {G.number_of_edges()} borders; islands have none.", y=0.02)
save(fig, "v5_borders_network")
print(f"nodes {G.number_of_nodes()} edges {G.number_of_edges()} same {same:.3f} null {np.mean(null):.3f} "
      f"(99th pct {np.percentile(null, 99):.3f}) assortativity {assort:.3f} components {nx.number_connected_components(G)}")
print(edges.head(10).to_string(index=False))
