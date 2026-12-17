# Data Visualization – Advanced: practical works (BC2.04b)

**Course:** BC2.04b Data Visualization – Advanced, K. Bertet (La Rochelle University), Master 2 ICT, USTH 2026-2027
**Students (pair work):** Lê Hoài Nam (2540079) – Đào Quý Tùng (2540109)

The practical works of the week, as executed Jupyter notebooks, and the report that gathers them
(`report/pw_report.pdf`, the file handed in on Moodle for the final deposit).

| PW | Notebook | Topic | Main results |
|----|----------|-------|--------------|
| PW1 | [`pw1_network_graphs.ipynb`](pw1_network_graphs.ipynb) | Graphviz (DOT, engines, attributes), NetworkX, graph of divisors, BFS/DFS trees, graph of the Paris metro | BFS/DFS written by hand and identical to NetworkX; metro read with its 16 lines recovered from the data |
| PW2 | [`pw2_paths_communities.ipynb`](pw2_paths_communities.ipynb) | Metro coloured by line, degree and graph colouring; Dijkstra; Louvain communities and modularity | 5 colours (optimal: 5-cliques at Châtelet and République); fastest routes with transfers; `my_modularity` = NetworkX = reference 0.6175491898148149; Louvain vs ground truth: groups found up to p_out ≈ 0.35, mean ARI below 0.5 from 0.45 |
| PW3 | [`pw3_galactic_clustering.ipynb`](pw3_galactic_clustering.ipynb) | GALACTIC 0.5 tutorial: categorical (planets), numerical (starwars), Boolean (numbers) descriptions and strategies; iris and lenses | paper exercises checked with GALACTIC; concept lattices; rules *description ⇒ class* checked on the data: iris (2D hulls: 7 exact rules of at least 10 flowers, 143 of 150 flowers), lenses (9 rules, 24 of 24 patients) |

## Layout

```
practical_works/
├── README.md
├── metro.py                       reading and drawing helpers for the Paris metro (PW1, PW2)
├── pw1_network_graphs.ipynb
├── pw2_paths_communities.ipynb
├── pw3_galactic_clustering.ipynb
├── graph.dot                      written by PW1 exercise 2, read again in exercise 4
├── data/
│   ├── metro, metro.gif           Paris metro (resources of PW1)
│   ├── iris.csv, lenses.csv       datasets of PW3
│   └── daily-actions.yaml         given with the PW3 resources (not used by the statement)
├── figures/                       every figure, written by the notebooks
├── report/
│   ├── pw_report                  the final report, PW1 to PW3 (.tex, .pdf; PW3 in pw3_section.tex)
│   └── pw1_report, pw2_report, pw3_report   the same content, one report per PW
└── course_material/               statements and slides downloaded from Moodle (not versioned)
```

## Environment

Python 3.11 (the conda environment used for the whole course), with:

```bash
pip install networkx==3.6.1 matplotlib pandas numpy scikit-learn graphviz pydot python-louvain jupyter
pip install galactic galactic-algebra-convex galactic-description-category-basic \
    galactic-description-numerical-hull galactic-description-logical-clause \
    galactic-strategy-numerical-quantile galactic-measure-entropy \
    "galactic-algebra-concept[docs]" "galactic-algebra-kernel[docs]" \
    --extra-index-url https://www.thegalactic.org/pypi/simple/
```

and the Graphviz programs (`dot`, `neato`, …): `conda install -c conda-forge graphviz`.
The two `[docs]` packages contain the drawing of the lattices and of the binary tables (`...renderer`) used by PW3.
Versions used: `galactic` 0.5.0.2, `galactic-algebra-convex` 0.5.2.0, `galactic-algebra-concept` 0.5.1.3,
`galactic-algebra-kernel` 0.5.0.2. To check the installation: `dot -V`, then
`python -c "from galactic.algebras.concept.renderer import ConceptRenderer"`.

Run every notebook from this folder:

```bash
jupyter nbconvert --to notebook --execute --inplace pw1_network_graphs.ipynb
jupyter nbconvert --to notebook --execute --inplace pw2_paths_communities.ipynb
jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=5400 pw3_galactic_clustering.ipynb
cd report && latexmk -pdf pw_report.tex pw1_report.tex pw2_report.tex pw3_report.tex
```

## Notes

* **Versions.** The statements were written for older versions of some packages; the differences are
  explained where they matter: `import networkx as nx` instead of `from networkx import nx`; a small
  `gv_layout` function replaces `nx_pydot.graphviz_layout` (which looks for `dot.bat` with conda on Windows);
  the GALACTIC 0.5.2 API takes one description per `NaiveStrategy` / `QuantileStrategy`.
* **Lines of the metro.** The file gives stations, coordinates and travel times but not the lines. Removing
  the walking transfers (120 s) leaves 16 connected components, which are the 16 lines; each is named from
  a station that only this line serves.
* **Seed of PW2.** The statement gives no seed for the planted partition graph but gives its modularity.
  Seed 31816 reproduces it exactly, so the results can be compared with the reference.
* **PW3 run time.** About 25 minutes, of which 15 for the iris convex hulls. `SelectiveStrategy` does not finish on
  them; `greedy_lattice` in the notebook applies the same selection rule and is checked against it.
* **PW3 tutorial.** A few values of the tutorial's corrections are inconsistent with its own tables
  (e.g. Type(Earth), the upper age bound of C2, Square for {0, 4}) or with version 0.5.2 (meaning of `lower` in `QuantileStrategy`); the notebook gives the value computed
  by GALACTIC and says so.
