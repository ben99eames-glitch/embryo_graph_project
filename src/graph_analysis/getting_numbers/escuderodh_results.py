# -*- coding: utf-8 -*-
"""
Created on Wed Sep 16 20:13:17 2026

@author: ben99

Calculations for the Escudero-Smith version of normalised degree variance. 
"""

from pathlib import Path

import networkx as nx
import numpy as np
import pandas as pd

#Choose your root folder.
root_folder = Path(__file__).resolve().parents[3]
data_dir = root_folder / "data"
data_dir.mkdir(parents=True, exist_ok=True)
figs_dir = root_folder / "figs"
figs_dir.mkdir(parents=True, exist_ok=True)

# Root folder containing order1, order2, ..., orderN
graph_root = Path(data_dir)

max_order = 5


### How this method is calculated
def normalised_degree_variance(G):
    """

    v_bar(G) = [(n - 1) / (n*m*(1-d))] * v(G)

    where:

        n = number of nodes
        m = number of edges
        d = graph density = 2m / [n(n-1)]
        v(G) = ordinary degree variance
    """

    n = G.number_of_nodes()
    m = G.number_of_edges()

    # Undefined for graphs with fewer than 2 nodes
    if n < 2:
        return np.nan

    # Empty graph
    if m == 0:
        return 0.0

    # Complete graph
    max_edges = n * (n - 1) / 2

    if m == max_edges:
        return 0.0

    # Graph density
    d = 2 * m / (n * (n - 1))

    # Degree sequence
    degrees = np.array(
        [degree for _, degree in G.degree()],
        dtype=float
    )

    # Mean degree
    mean_degree = degrees.mean()

    # Ordinary degree variance
    degree_variance = np.mean(
        (degrees - mean_degree) ** 2
    )


    normalised_variance = (
        (n - 1)
        / (n * m * (1 - d))
        * degree_variance
    )

    return normalised_variance




order_results = []

for order in range(1, max_order + 1):

    order_folder = graph_root / f"order{order}"

    graph_files = sorted(order_folder.glob("*.graphml"))

    print(f"Order {order}: {len(graph_files)} graphs")

    if len(graph_files) == 0:
        print(f"WARNING: No graphml files found in {order_folder}")
        continue

    values = []

    for graph_file in graph_files:

        G = nx.read_graphml(graph_file)

        ndv = normalised_degree_variance(G)

        values.append(ndv)

    # Convert to NumPy array
    values = np.array(values, dtype=float)

    # Mean
    mean_ndv = np.nanmean(values)

    # Standard deviation
    std_ndv = np.nanstd(values, ddof=1)

    order_results.append({
        "order": order,
        "number_of_graphs": len(graph_files),
        "average_normalised_degree_variance": mean_ndv,
        "std_normalised_degree_variance": std_ndv
    })




results_df = pd.DataFrame(order_results)




results_display = results_df.copy()

results_display[
    "average_normalised_degree_variance"
] = results_display[
    "average_normalised_degree_variance"
].round(6)

results_display[
    "std_normalised_degree_variance"
] = results_display[
    "std_normalised_degree_variance"
].round(6)


print("\nSmith & Escudero normalised degree variance:")
print(results_display.to_string(index=False))



output_file = (
    graph_root /
    "smith_escudero_ndv.csv"
)

results_df.to_csv(output_file, index=False)

print("\nSaved results to:")
print(output_file)