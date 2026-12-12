# -*- coding: utf-8 -*-
"""
Created on Mon Sep 14 15:01:57 2026

@author: ben99

Finds the average shortest path from single node graph for each order for a 
given meta made from a given ruleset.
"""

import networkx as nx
import pandas as pd
from pathlib import Path

#Choose your root folder.
root_folder = Path(__file__).resolve().parents[3]
data_dir = root_folder / "data"
data_dir.mkdir(parents=True, exist_ok=True)
figs_dir = root_folder / "figs"
figs_dir.mkdir(parents=True, exist_ok=True)

### Pick which meta-graph to use
meta_graph_name = "XXXXXX"


metagraph_path = Path(data_dir) / f"{meta_graph_name}"


starter = "1-0"


# Load meta
meta_g = nx.read_graphml(metagraph_path)

print(f"Loaded metagraph with {meta_g.number_of_nodes()} nodes")
print(f"Loaded metagraph with {meta_g.number_of_edges()} edges")



shortest_paths = nx.single_source_shortest_path_length(
    meta_g,
    starter
)


### Finds all the shortest paths.

results = []

for graph_id, path_length in shortest_paths.items():

    graph_id = str(graph_id)

    # Extract order from graph ID
    # e.g. "6-15" -> 6
    order = int(graph_id.split("-")[0])

    results.append({
        "graph_id": graph_id,
        "order": order,
        "shortest_path_length": path_length
    })


results_df = pd.DataFrame(results)


### Gets averages.

order_averages = (
    results_df
    .groupby("order")["shortest_path_length"]
    .mean()
    .reset_index()
)

order_averages.columns = [
    "order",
    "average_shortest_path_length"
]




print("\nAverage shortest path length by order:")
print(order_averages.to_string(index=False))




output_path = Path(data_dir) / "average_shortest_path_by_order.csv"

order_averages.to_csv(output_path, index=False)

print("\nSaved results to:")
print(output_path)