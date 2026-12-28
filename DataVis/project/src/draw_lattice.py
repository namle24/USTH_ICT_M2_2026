"""Draw a simplified Hasse diagram of a lattice computed by galactic_lattice.py (V7 and V8).

Usage: python src/draw_lattice.py NAME "title" "subtitle" [MIN_GAP]
Keeps the top and the concepts with one upper neighbour, and merges a concept with its parent when
they differ by fewer than MIN_GAP countries. Writes figures/NAME_lattice.png and galactic/NAME_drawn.csv.
"""
import shutil
import subprocess
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import FancyBboxPatch, PathPatch, Rectangle
from matplotlib.path import Path as Curve

from common import CONT_COLOR, CONTINENTS, INK, INK2, ROOT, save, style

# graphviz of the conda environment if it is not on the PATH
DOT = shutil.which("dot") or str(Path(sys.prefix) / "Library/bin/dot.exe")

MIN_GAP = 5

LABEL = {"median_age": "median age", "life_expectancy": "life exp.", "fertility_rate": "fertility",
         "share_births_under20": "% births <20", "share_births_35plus": "% births 35+",
         "mean_age_mother": "mother age"}


def pretty(intro):
    if not isinstance(intro, str) or "⊥" in intro:
        return ""
    out = []
    for p in intro.split("; "):
        for k, v in LABEL.items():
            p = p.replace(k, v)
        out.append(p)
    return "\n".join(out)


def main(name, title, subtitle, min_gap=MIN_GAP):
    G = ROOT / "galactic"
    con = pd.read_csv(G / f"{name}_concepts.csv")
    n_items = con["size"].max()
    d = pd.read_csv(ROOT / "data/processed/demography.csv", keep_default_na=False, na_values=[""])
    pop = d[d.year == 2021].set_index("country")["population"].to_dict()
    con = con[con["size"] > 0]  # drop the empty bottom concept
    cov = pd.read_csv(G / f"{name}_cover.csv")
    if len(con) > 25:
        # keep the top and the concepts with exactly one upper neighbour
        n_up = cov.groupby("lower").size()
        top = con.loc[con["size"].idxmax(), "concept"]
        con = con[(con.concept == top) | con.concept.map(n_up).eq(1)].copy()
        ext = {r.concept: set(r.countries.split("; ")) for r in con.itertuples()}

        def reduce(ext):
            below = {(a, b) for a in ext for b in ext if a != b and ext[a] < ext[b]}  # a strictly inside b
            return pd.DataFrame([(a, b) for a, b in below
                                 if not any((a, c) in below and (c, b) in below for c in ext)],
                                columns=["lower", "upper"])
        # merge a concept with its parent when they are almost the same
        cov = reduce(ext)
        while True:
            small = [(l, u) for l, u in zip(cov.lower, cov.upper) if len(ext[u]) - len(ext[l]) < int(min_gap)]
            if not small:
                break
            ext.pop(small[0][0])
            cov = reduce(ext)
        con = con[con.concept.isin(ext)].copy()
        # intervals that are new compared with the parents
        intents = {r.concept: set(r.intent.split("; ")) for r in con.itertuples()}
        parents = cov.groupby("lower").upper.apply(list).to_dict()
        con["introduced"] = [
            "; ".join(sorted(intents[c] - set().union(*(intents[p] for p in parents.get(c, []))))) for c in con.concept]
    keep = set(con.concept)
    cov = cov[cov.lower.isin(keep) & cov.upper.isin(keep)]

    # layout by graphviz (top concept at the top)
    dot = "digraph{rankdir=TB; ranksep=0.25; nodesep=0.3; edge[dir=none]; node[shape=box,width=2.3,height=1.15,fixedsize=true];" + \
          "".join(f"c{u}->c{l};" for l, u in zip(cov.lower, cov.upper)) + \
          "".join(f"c{c};" for c in con.concept) + "}"
    plain = subprocess.run([DOT, "-Tplain"], input=dot, capture_output=True, text=True, check=True).stdout
    pos, curves = {}, []
    for line in plain.splitlines():
        f = line.split()
        if f[0] == "graph":
            W, H = float(f[2]), float(f[3])
        if f[0] == "node":
            pos[int(f[1][1:])] = (float(f[2]), float(f[3]))
        if f[0] == "edge":  # Bezier control points
            xy = list(map(float, f[4:4 + 2 * int(f[3])]))
            curves.append(list(zip(xy[::2], xy[1::2])))

    style()
    S = 0.78  # inches per layout unit
    ys = [p[1] for p in pos.values()]
    y0, y1 = min(ys) - 0.65, max(ys) + 0.65
    fig, ax = plt.subplots(figsize=(W * S + 1.6, (y1 - y0) * S + 0.6))
    for pts in curves:
        codes = [Curve.MOVETO] + [Curve.CURVE4] * (len(pts) - 1)
        ax.add_patch(PathPatch(Curve(pts, codes), fc="none", ec="#a0a0a0", lw=0.9, zorder=1))
    bw, bh = 2.22, 1.1
    for _, r in con.iterrows():
        x, y = pos[r.concept]
        ax.add_patch(FancyBboxPatch((x - bw / 2, y - bh / 2), bw, bh, boxstyle="round,pad=0.02,rounding_size=0.05",
                                    fc="white", ec="#9a9a9a", lw=0.7, zorder=2))
        # bar of the continents, length = number of countries
        counts = dict(p.rsplit(" ", 1) for p in r.classes.split("; ")) if isinstance(r.classes, str) else {}
        x0, full = x - bw / 2 + 0.06, (bw - 0.12) * r["size"] / n_items
        for c in CONTINENTS:
            w = full * int(counts.get(c, 0)) / r["size"]
            if w > 0:
                ax.add_patch(Rectangle((x0, y + bh / 2 - 0.2), w, 0.12, fc=CONT_COLOR[c], ec="white", lw=0.4, zorder=3))
                x0 += w
        ax.text(x - bw / 2 + 0.06, y + bh / 2 - 0.3, f"{r['size']} countries", fontsize=7.5, color=INK,
                fontweight="bold", va="top", zorder=4)
        if r["size"] == n_items:
            txt = "all countries studied"
        else:
            txt = pretty(r.introduced) or "no new interval:\nintersection of the boxes above"
        if r["size"] < n_items:
            names = sorted(r.countries.split("; "), key=lambda c: -pop.get(c, 0))
            eg = names[0]
            for nm in names[1:3]:
                if len(eg) + len(nm) + 2 <= 25:
                    eg += ", " + nm
            txt += "\ne.g. " + eg
        ax.text(x - bw / 2 + 0.06, y + bh / 2 - 0.5, txt, fontsize=6.3, color=INK2, va="top", zorder=4,
                linespacing=1.15, wrap=True)
    ax.set_xlim(-0.2, W + 2.2)
    ax.set_ylim(y0, y1)
    fig.subplots_adjust(left=0, right=1, bottom=0, top=1)
    ax.axis("off")
    handles = [plt.Rectangle((0, 0), 1, 1, fc=CONT_COLOR[c]) for c in CONTINENTS]
    ax.legend(handles, CONTINENTS, loc="upper right", fontsize=6.5, ncol=1, title="continent", title_fontsize=6.5, borderaxespad=0)
    fig.text(0.02, 1.0 + 0.45 / fig.get_figheight(), title, fontsize=9.5, fontweight="bold", color=INK, va="top")
    fig.text(0.02, 1.0 + 0.2 / fig.get_figheight(), subtitle, fontsize=7, color=INK2, va="top")
    fig.text(0.02, -0.01, "Data: Population and Demography Dataset (course files).\nConcept lattice computed "
             "with Galactic (interval descriptions, quantile cuts chosen by class entropy, recursive).",
             fontsize=6, color=INK2, va="top")
    save(fig, name + "_lattice")
    out = con[["concept", "size", "introduced", "intent", "classes"]].copy()
    out["largest"] = [", ".join(sorted(c.split("; "), key=lambda x: -pop.get(x, 0))[:6]) for c in con.countries]
    out["countries"] = con.countries.values
    out.sort_values("size", ascending=False).to_csv(G / f"{name}_drawn.csv", index=False)


if __name__ == "__main__":
    main(*sys.argv[1:5])
