"""Concept-lattice clustering of countries with Galactic (used by V7 and V8).

Each country is an item described by a few numerical variables (convex hulls = intervals) and a class.
Galactic splits the countries with quantile cuts on each variable, keeps the cut that lowers the entropy
of the class most (SelectiveStrategy), and repeats inside each group while it holds at least `support`
countries (RecursiveStrategy). The result is a lattice of concepts: a concept is a group of countries
(extent) and the intervals that describe all of them (intent).

Usage: python src/galactic_lattice.py NAME YEAR MIN_POP SUPPORT CLASS VAR [VAR ...] [--hasse]
Writes: galactic/NAME_items.csv, NAME_concepts.csv, NAME_cover.csv
(and NAME_hasse_galactic.dot with --hasse: Galactic's own drawing, slow on 100+ concepts)
"""
import sys
import time
from pathlib import Path

import pandas as pd

from galactic.algebras.concept.core import ExtensibleLattice, ItemUniverse
from galactic.algebras.concept.renderer import ConceptHasseDiagramDrawer, ConceptRenderer
from galactic.algebras.convex.characteristics.core import Component, Number, String
from galactic.algebras.convex.descriptions.core import Concept, Context, GaloisConnection, PredicateUniverse
from galactic.algebras.convex.descriptions.numerical.hull.core import NumericalDescription
from galactic.algebras.convex.measures.entropy.core import Entropy
from galactic.algebras.convex.strategies.core import CompositeStrategy, RecursiveStrategy, SelectiveStrategy
from galactic.algebras.convex.strategies.numerical.quantile.core import QuantileStrategy
from galactic.io.data.core import DataFileRegistry

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "galactic"


def run(name, year, min_pop, support, klass, variables, hasse=False):
    OUT.mkdir(exist_ok=True)
    d = pd.read_csv(ROOT / "data/processed/demography.csv").dropna(subset=["continent"])
    big = d.loc[(d.year == year) & (d.population >= min_pop), "code"]
    d = d[(d.year == year) & d.code.isin(big)].dropna(subset=variables + [klass])
    items = d[["code", "country", *variables, klass]].rename(columns={klass: "class"}).reset_index(drop=True)
    items[variables] = items[variables].round(2)
    path = OUT / f"{name}_items.csv"
    # Galactic reads every column; give it only the variables and the class (row number = item id)
    items[[*variables, "class"]].to_csv(path, index=False)
    print(f"{name}: {len(items)} countries, year {year}, variables {variables}, class {klass}", flush=True)

    universe = ItemUniverse(DataFileRegistry().load(path))
    numbers = [Number(components=(Component(expr=v),), name=v, cache=len(items) + 10) for v in variables]
    cls = String(components=(Component(expr="class"),), name="class")
    descriptions = [NumericalDescription(space=(n,)) for n in numbers]
    # the class is only used to score the cuts (entropy); it is not part of the descriptions,
    # so every concept is described by intervals of the demographic variables only
    context = Context(universe, PredicateUniverse(descriptions=tuple(descriptions)))
    top = Concept(GaloisConnection(context))
    cuts = CompositeStrategy(strategies=tuple(QuantileStrategy(description=x, cutoff="*", quantile="*")
                                              for x in descriptions))
    selective = SelectiveStrategy(strategies=(cuts,), measure=Entropy(category=cls), ratio=1)
    t0 = time.time()
    concepts = list(RecursiveStrategy(strategies=(selective,), support=support)(top))
    lattice = ExtensibleLattice([top])
    lattice.extend(concepts)
    print(f"{len(concepts)} concepts from the strategy, {len(lattice)} in the lattice, {time.time() - t0:.0f} s", flush=True)

    # table of concepts (item ids are the row numbers of items.csv) and the covering relation
    concepts = list(lattice)
    index = {c: i for i, c in enumerate(concepts)}
    rows = []
    for i, c in enumerate(concepts):
        members = sorted(int(str(x)) for x in c.extent)
        rows.append({
            "concept": i, "size": len(members),
            "introduced": "; ".join(sorted(str(a) for a in lattice.introduced_attrs(c))),
            "intent": "; ".join(sorted(str(a) for a in c.intent)),
            "classes": "; ".join(f"{k} {v}" for k, v in items.loc[members, "class"].value_counts().items()),
            "countries": "; ".join(items.loc[members, "country"]),
        })
    pd.DataFrame(rows).to_csv(OUT / f"{name}_concepts.csv", index=False)
    edges = pd.DataFrame([(index[x], index[y]) for x, y in lattice.cover], columns=["lower", "upper"])
    edges.to_csv(OUT / f"{name}_cover.csv", index=False)
    items.to_csv(path, index=False)  # rewrite with names for readers
    print("wrote", OUT / f"{name}_concepts.csv", f"{len(edges)} cover edges", flush=True)

    if hasse:  # Galactic's own Hasse diagram, as a reference (the figures use src/draw_lattice.py)
        graph = ConceptHasseDiagramDrawer(domain_renderer=ConceptRenderer(display_items=False)).draw(lattice)
        (OUT / f"{name}_hasse_galactic.dot").write_text(graph.digraph.source, encoding="utf-8")
        print("wrote", OUT / f"{name}_hasse_galactic.dot", flush=True)


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if x != "--hasse"]
    if len(a) < 6:
        sys.exit(__doc__)
    run(a[0], int(a[1]), float(a[2]), int(a[3]), a[4], a[5:], hasse="--hasse" in sys.argv)
