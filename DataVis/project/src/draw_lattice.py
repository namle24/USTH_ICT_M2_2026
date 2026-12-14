"""Draw a Galactic concept lattice (V7, V8) as a readable Hasse diagram.

Reads galactic/NAME_concepts.csv and NAME_cover.csv written by galactic_lattice.py. Graphviz computes
the layout only (dot -Tplain); the drawing is done with matplotlib so that every box shows:
  - the number of countries in the concept (width of the bar = share of the 93 countries),
  - the intervals it introduces (the new constraints compared with the concepts above it),
  - its composition by continent (stacked bar, same colours as V1/V3),
  - for small concepts (<= 8 countries), the names.
Usage: python src/draw_lattice.py NAME "title" "subtitle"
"""
import shutil
import subprocess
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import FancyBboxPatch, Rectangle

from common import CONT_COLOR, CONTINENTS, INK, INK2, ROOT, save, style

# graphviz from the conda environment when it is not on the PATH
DOT = shutil.which("dot") or str(Path(sys.prefix) / "Library/bin/dot.exe")

LABEL = {"median_age": "median age", "life_expectancy": "life exp.", "fertility_rate": "fertility",
         "share_births_under20": "% births mother<20", "share_births_35plus": "% births mother 35+",
         "mean_age_mother": "mother's mean age"}


def pretty(intro):
    if not isinstance(intro, str) or "⊥" in intro:
        return ""
    out = []
    for p in intro.split("; "):
        for k, v in LABEL.items():
            p = p.replace(k, v)
        out.append(p)
    return "\n".join(out)


def main(name, title, subtitle):
    G = ROOT / "galactic"
    con = pd.read_csv(G / f"{name}_concepts.csv")
    cov = pd.read_csv(G / f"{name}_cover.csv")
    n_items = con["size"].max()
    con = con[con["size"] > 0]  # drop the empty bottom concept
    keep = set(con.concept)
    cov = cov[cov.lower.isin(keep) & cov.upper.isin(keep)]

    # layout by graphviz (top concept at the top)
    dot = "digraph{rankdir=TB; node[shape=box,width=1.9,height=0.9,fixedsize=true];" + \
          "".join(f"c{u}->c{l};" for l, u in zip(cov.lower, cov.upper)) + \
          "".join(f"c{c};" for c in con.concept) + "}"
    plain = subprocess.run([DOT, "-Tplain"], input=dot, capture_output=True, text=True, check=True).stdout
    pos = {}
    for line in plain.splitlines():
        f = line.split()
        if f[0] == "graph":
            W, H = float(f[2]), float(f[3])
        if f[0] == "node":
            pos[int(f[1][1:])] = (float(f[2]), float(f[3]))

    style()
    fig, ax = plt.subplots(figsize=(max(8, W * 0.95), max(5, H * 0.95)))
    for l, u in zip(cov.lower, cov.upper):
        (x1, y1), (x2, y2) = pos[l], pos[u]
        ax.plot([x1, x2], [y1 + 0.45, y2 - 0.45], color="#b0b0b0", lw=0.8, zorder=1)
    bw, bh = 1.8, 0.85
    for _, r in con.iterrows():
        x, y = pos[r.concept]
        ax.add_patch(FancyBboxPatch((x - bw / 2, y - bh / 2), bw, bh, boxstyle="round,pad=0.02,rounding_size=0.05",
                                    fc="white", ec="#9a9a9a", lw=0.7, zorder=2))
        # composition by continent: stacked bar whose length is proportional to the size
        counts = dict(p.rsplit(" ", 1) for p in r.classes.split("; ")) if isinstance(r.classes, str) else {}
        x0, full = x - bw / 2 + 0.06, (bw - 0.12) * r["size"] / n_items
        for c in CONTINENTS:
            w = full * int(counts.get(c, 0)) / r["size"]
            if w > 0:
                ax.add_patch(Rectangle((x0, y + bh / 2 - 0.2), w, 0.12, fc=CONT_COLOR[c], ec="white", lw=0.4, zorder=3))
                x0 += w
        ax.text(x - bw / 2 + 0.06, y + bh / 2 - 0.27, f"{r['size']} countries", fontsize=6.6, color=INK,
                fontweight="bold", va="top", zorder=4)
        if r["size"] == n_items:
            txt = "all countries studied"
        else:
            txt = pretty(r.introduced) or "no new interval:\nintersection of the boxes above"
        if r["size"] <= 8:
            names = r.countries.split("; ")
            txt = (txt + "\n" if txt else "") + ", ".join(names[:3]) + (f" +{len(names) - 3}" if len(names) > 3 else "")
        ax.text(x - bw / 2 + 0.06, y + bh / 2 - 0.42, txt, fontsize=5.6, color=INK2, va="top", zorder=4,
                linespacing=1.15, wrap=True)
    ax.set_xlim(-0.2, W + 0.2)
    ax.set_ylim(-0.2, H + 0.9)
    ax.axis("off")
    handles = [plt.Rectangle((0, 0), 1, 1, fc=CONT_COLOR[c]) for c in CONTINENTS]
    ax.legend(handles, CONTINENTS, loc="upper right", fontsize=7, ncol=1, title="continent", title_fontsize=7)
    fig.text(0.02, 0.985, title, fontsize=11, fontweight="bold", color=INK, va="top")
    fig.text(0.02, 0.985 - 0.32 / fig.get_figheight(), subtitle, fontsize=8.5, color=INK2, va="top")
    fig.text(0.02, 0.01, "Data: UN World Population Prospects 2024, via Our World in Data. Concept lattice computed "
             "with Galactic (interval descriptions, quantile cuts chosen by class entropy, recursive).",
             fontsize=7, color=INK2)
    save(fig, name + "_lattice")


if __name__ == "__main__":
    main(*sys.argv[1:4])
