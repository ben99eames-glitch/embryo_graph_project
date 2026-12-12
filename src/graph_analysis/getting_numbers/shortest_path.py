# -*- coding: utf-8 -*-
"""
Created on Mon Sep 14 14:38:51 2026

@author: ben99

Finds the shortest path from single node to target node.
"""


from pathlib import Path
import networkx as nx

#Choose your root folder.
root_folder = Path(__file__).resolve().parents[3]
data_dir = root_folder / "data"
data_dir.mkdir(parents=True, exist_ok=True)
figs_dir = root_folder / "figs"
figs_dir.mkdir(parents=True, exist_ok=True)

target_node = "5-19"

### Choose your meta_graph
meta_graph_name = "XXXXXXX"

path = Path(data_dir) / f"{meta_graph_name}"

g = nx.read_graphml(path)

metapath = nx.shortest_path(g, source="1-0", target=target_node)

print(metapath)