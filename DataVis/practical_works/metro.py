"""Loading and drawing the graph of the Paris metro (file data/metro).

The file has three sections:
  * "noms sommets":  <id> <station name>      (one node per station and per line)
  * "coord sommets": <id> <x> <y>             (map position, 1 unit ~ 25.7 m, y pointing north)
  * "arcs values":   <id1> <id2> <seconds>    (directed arc; 120 s = walking transfer)

The file does not give the line of each node. The lines are recovered as the connected
components of the graph once the walking transfers are removed: this gives exactly the
16 lines of the network (1 to 14, 3bis and 7bis).
"""

from pathlib import Path

import matplotlib.pyplot as plt
import networkx as nx

DATA = Path(__file__).resolve().parent / "data" / "metro"
WALK_TIME = 120.0

# One station served by a single line is enough to name each component.
LINE_BY_STATION = {
    "Grande Arche de la Défense": "1",
    "Porte Dauphine": "2",
    "Pont de Levallois, Bécon": "3",
    "Saint-Fargeau": "3bis",
    "Porte de Clignancourt": "4",
    "Bobigny, Pablo Picasso": "5",
    "Dupleix": "6",
    "La Courneuve, 8 Mai 1945": "7",
    "Botzaris": "7bis",
    "Créteil-Préfecture": "8",
    "Pont de Sèvres": "9",
    "Mirabeau": "10",
    "Mairie des Lilas": "11",
    "Mairie d'Issy": "12",
    "Châtillon-Montrouge": "13",
    "Bibliothèque François Mitterand": "14",
}

# Usual colours of the lines on the RATP map.
LINE_COLOR = {
    "1": "#FFCD00", "2": "#003CA6", "3": "#837902", "3bis": "#6EC4E8",
    "4": "#CF009E", "5": "#FF7E2E", "6": "#6ECA97", "7": "#FA9ABA",
    "7bis": "#6ECA97", "8": "#E19BDF", "9": "#B6BD00", "10": "#C9910D",
    "11": "#704B1C", "12": "#007852", "13": "#6EC4E8", "14": "#62259D",
}
WALK_COLOR = "#9a9a9a"


def load_metro(path=DATA):
    """Return the metro as a DiGraph.

    Node attributes: name (str), pos (x, y), line (str).
    Edge attributes: time (seconds), line (str, or "walk" for a transfer).
    """
    lines = Path(path).read_text(encoding="latin-1").splitlines()
    i_names = lines.index("noms sommets")
    i_coords = lines.index("coord sommets")
    i_arcs = lines.index("arcs values")

    G = nx.DiGraph()
    for row in lines[i_names + 1:i_coords]:
        G.add_node(int(row[:4]), name=row[5:])
    for row in lines[i_coords + 1:i_arcs]:
        node, x, y = row.split()
        G.nodes[int(node)]["pos"] = (int(x), int(y))
    for row in lines[i_arcs + 1:]:
        if row.strip():
            u, v, t = row.split()
            G.add_edge(int(u), int(v), time=float(t))

    # lines = connected components without the walking transfers
    rails = nx.Graph()
    rails.add_nodes_from(G)
    rails.add_edges_from((u, v) for u, v, t in G.edges(data="time") if t != WALK_TIME)
    for component in nx.connected_components(rails):
        names = {G.nodes[n]["name"] for n in component}
        found = [LINE_BY_STATION[s] for s in LINE_BY_STATION if s in names]
        assert len(found) == 1, f"component not identified: {sorted(names)[:3]}..."
        line = found[0]
        for n in component:
            G.nodes[n]["line"] = line
    for u, v, d in G.edges(data=True):
        d["line"] = "walk" if d["time"] == WALK_TIME else G.nodes[u]["line"]
    return G


def node_ids(G, station):
    """All the nodes (one per line) of a station given by its name."""
    return [n for n, name in G.nodes(data="name") if name == station]


def base_axes(figsize=(10, 9)):
    fig, ax = plt.subplots(figsize=figsize)
    ax.set_aspect("equal")
    ax.axis("off")
    return fig, ax
