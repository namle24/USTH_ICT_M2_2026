# Data Visualization – Advanced: practical works (BC2.04b)

**Course:** BC2.04b Data Visualization – Advanced, K. Bertet (La Rochelle University), Master 2 ICT, USTH 2026-2027
**Students (pair work):** Lê Hoài Nam (2540079) – Đào Quý Tùng (2540109)

The practical works of the week, as executed Jupyter notebooks, and their report. PW1 and PW2 are complete;
**PW3 (GALACTIC) is in progress** and will be added with the report that gathers the three PWs.

| PW | Notebook | Topic | Main results |
|----|----------|-------|--------------|
| PW1 | [`pw1_network_graphs.ipynb`](pw1_network_graphs.ipynb) | Graphviz (DOT, engines, attributes), NetworkX, graph of divisors, BFS/DFS trees, graph of the Paris metro | BFS/DFS written by hand and identical to NetworkX; metro read with its 16 lines recovered from the data |
| PW2 | [`pw2_paths_communities.ipynb`](pw2_paths_communities.ipynb) | Metro coloured by line, degree and graph colouring; Dijkstra; Louvain communities and modularity | 5 colours (optimal: 5-cliques at Châtelet and République); fastest routes with transfers; `my_modularity` = NetworkX = reference 0.6175491898148149; Louvain vs ground truth up to the detectability threshold |
| PW3 | *in progress* | GALACTIC 0.5 tutorial: concept lattices on small datasets, iris and lenses | – |

## Layout

```
practical_works/
├── README.md
├── metro.py                       reading and drawing helpers for the Paris metro (PW1, PW2)
├── pw1_network_graphs.ipynb
├── pw2_paths_communities.ipynb
├── graph.dot                      written by PW1 exercise 2, read again in exercise 4
├── data/
│   └── metro, metro.gif           Paris metro (resources of PW1)
├── figures/                       every figure, written by the notebooks
├── report/
│   └── pw1_report, pw2_report     reports of PW1 and PW2 (.tex, .pdf)
└── course_material/               statements and slides downloaded from Moodle (not versioned)
```

## Environment

Python 3.11 (the conda environment used for the whole course), with:

```bash
pip install networkx==3.6.1 matplotlib pandas numpy scikit-learn graphviz pydot python-louvain jupyter
```

and the Graphviz programs (`dot`, `neato`, …): `conda install -c conda-forge graphviz`.

Run every notebook from this folder:

```bash
jupyter nbconvert --to notebook --execute --inplace pw1_network_graphs.ipynb
jupyter nbconvert --to notebook --execute --inplace pw2_paths_communities.ipynb
cd report && latexmk -pdf pw1_report.tex pw2_report.tex
```

## Notes

* **Versions.** The statements were written for older versions of some packages; the differences are
  explained where they matter: `import networkx as nx` instead of `from networkx import nx`; a small
  `gv_layout` function replaces `nx_pydot.graphviz_layout` (which looks for `dot.bat` with conda on Windows).
* **Lines of the metro.** The file gives stations, coordinates and travel times but not the lines. Removing
  the walking transfers (120 s) leaves 16 connected components, which are the 16 lines; each is named from
  a station that only this line serves.
* **Seed of PW2.** The statement gives no seed for the planted partition graph but gives its modularity.
  Seed 31816 reproduces it exactly, so the results can be compared with the reference.
