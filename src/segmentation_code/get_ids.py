# -*- coding: utf-8 -*-
"""
Created on Sat Sep 12 17:09:26 2026

@author: ben99

Gets the graph id, as relating to the naming from the script "generate_graphs"
for any graphml file that has an isomorph in the csv graph_catalog_metadata.csv.
Pick the graph folder.
Narrows candidate search by constricting search to graphs of the same order and
size to speed up the search.
"""

import pandas as pd
from pathlib import Path
import networkx as nx


root_folder = Path(__file__).resolve().parents[2]
data_dir = root_folder / "data"
figs_dir = root_folder / "figs"
data_dir.mkdir(parents=True, exist_ok=True)
figs_dir.mkdir(parents=True, exist_ok=True)


### Choose graph file
graph_file = Path(r"XXXXXX")

# Load csv
df = pd.read_csv(data_dir / "graphs_catalog_metadata.csv")
# Ensure graph_id is consistently treated as a string to prevent match failures
df['graph_id'] = df['graph_id'].astype(str)

#Cache graphs in memory to avoid repeated reloads
GRAPH_CACHE = {}

def get_graph_path(g_id):
    g_id = str(g_id)
    # Using fast index/filtering lookup
    row_data = df[df['graph_id'] == g_id]
    if row_data.empty:
        raise ValueError(f"Graph ID {g_id} not found in catalogue.")
    
    n = row_data['nodes_count'].values[0]
    filename = row_data['filename'].values[0]
    return data_dir / f"order{n}" / str(filename)

def get_graph(g_id):
    """Retrieves graph from cache or loads it from disk if not cached."""
    g_id = str(g_id)
    if g_id not in GRAPH_CACHE:
        path = get_graph_path(g_id)
        GRAPH_CACHE[g_id] = nx.read_graphml(path)
    return GRAPH_CACHE[g_id]

def get_edges_count(g_id):
    g_id = str(g_id)
    # Using fast index/filtering lookup
    row_data = df[df['graph_id'] == g_id]
    if row_data.empty:
        raise ValueError(f"Graph ID {g_id} not found in catalogue.")
    
    edges_count = row_data['edges_count'].values[0]

    return edges_count

def get_density(g_id):
    g_id = str(g_id)
    # Using fast index/filtering lookup
    row_data = df[df['graph_id'] == g_id]
    if row_data.empty:
        raise ValueError(f"Graph ID {g_id} not found in catalogue.")
    
    density = row_data['density'].values[0]

    return density

    
def find_isomorphic_graph(G):
    """Search the in-memory catalogue for a graph isomorphic to G."""
    n_vertices = G.order()
    size = G.size()
    candidates = df[df["nodes_count"] == n_vertices & (df['edges_count'] == size)]
    
    for _, row in candidates.iterrows():
        g_id = str(row['graph_id'])
        candidate = get_graph(g_id) # Instantaneous in-memory lookup
        if nx.is_isomorphic(G, candidate):
            return g_id
    return None


G = nx.read_graphml(graph_file)

nx.draw(G)

print(find_isomorphic_graph(G))

print(nx.density(G))
    
    