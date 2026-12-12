# -*- coding: utf-8 -*-
"""
Created on Mon Sep 14 11:53:50 2026

@author: ben99

Finds average values for each order for max degree, degree heterogeneity, 
density, clustering and assortativity with standard deviation.  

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



# Root folder containing order1, order2, ..., order8
graph_root = Path(data_dir)

max_order = 5



def normalised_degree_variance(G):


    n = G.number_of_nodes()

    if n < 3:
        return np.nan

    degrees = np.array(
        [degree for _, degree in G.degree()],
        dtype=float
    )

    mean_degree = degrees.mean()

    numerator = n**2 * np.sum((degrees - mean_degree)**2)
    denominator = (n - 1) * (n - 2)**2

    return numerator / denominator





def calculate_graph_metrics(G):
    # Calculate metrics for each graph
    
    # Number of nodes
    n = G.number_of_nodes()

    # Maximum degree
    max_degree = max(dict(G.degree()).values())

    # Degree heterogeneity
    ndv = normalised_degree_variance(G)

    # Density
    density = nx.density(G)

    # Average clustering coefficient
    clustering = nx.average_clustering(G)

    # Assortativity
    # Undefined for some graphs, so convert problematic cases to NaN
    try:
        assortativity = nx.degree_assortativity_coefficient(G)

        if not np.isfinite(assortativity):
            assortativity = np.nan

    except Exception:
        assortativity = np.nan

    return {
        "nodes": n,
        "max_degree": max_degree,
        "normalised_degree_variance": ndv,
        "density": density,
        "clustering": clustering,
        "assortativity": assortativity
    }


### Main run

order_results = []

for order in range(1, max_order + 1):

    order_folder = graph_root / f"order{order}"

    graph_files = sorted(order_folder.glob("*.graphml"))

    print(f"Order {order}: {len(graph_files)} graphs")

    # Skip orders with no graph files
    if len(graph_files) == 0:
        print(f"WARNING: No graphml files found in {order_folder}")
        continue

    metrics = []

    for graph_file in graph_files:

        G = nx.read_graphml(graph_file)

        # Make sure the graph is simple and undirected
        G = nx.Graph(G)

        graph_metrics = calculate_graph_metrics(G)

        metrics.append(graph_metrics)


    # Put graph metrics into a DataFrame


    metrics_df = pd.DataFrame(metrics)



    order_results.append({

        "order": order,

        "number_of_graphs": len(graph_files),


        "average_max_degree":
            metrics_df["max_degree"].mean(),

        "std_max_degree":
            metrics_df["max_degree"].std(),


        "average_normalised_degree_variance":
            metrics_df["normalised_degree_variance"].mean(),

        "std_normalised_degree_variance":
            metrics_df["normalised_degree_variance"].std(),


        "average_density":
            metrics_df["density"].mean(),

        "std_density":
            metrics_df["density"].std(),


        "average_clustering":
            metrics_df["clustering"].mean(),

        "std_clustering":
            metrics_df["clustering"].std(),


        "average_assortativity":
            metrics_df["assortativity"].mean(),

        "std_assortativity":
            metrics_df["assortativity"].std()
    })




results_df = pd.DataFrame(order_results)


### Make a copy with rounded values

results_display = results_df.copy()

numeric_columns = [
    "average_max_degree",
    "std_max_degree",
    "average_normalised_degree_variance",
    "std_normalised_degree_variance",
    "average_density",
    "std_density",
    "average_clustering",
    "std_clustering",
    "average_assortativity",
    "std_assortativity"
]

results_display[numeric_columns] = (
    results_display[numeric_columns].round(4)
)




print("\nAverage graph properties by order:")
print(results_display.to_string(index=False))




output_file = graph_root / "average_graph_properties_by_order.csv"

results_df.to_csv(output_file, index=False)

print("\nSaved results to:")
print(output_file)