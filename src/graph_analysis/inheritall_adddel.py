# -*- coding: utf-8 -*-
"""
Created on Fri Aug 14 12:26:23 2026

@author: ben99

Meta-graph creation with the rules that daughter nodes inherit all the 
neighbours of the parent, edges can be added between a node and it's next 
nearest neighbour and any edge can be deleted. Each inter-order transition is 
directional from lower to higher order and the the intra-order transitions are
bidirectional.
The meta nodes are coloured by normelised degree variation score and their 
size is determined by density.
"""

import pandas as pd
from pathlib import Path
import networkx as nx
import matplotlib.pyplot as plt
import random
import math

root_folder = Path(__file__).resolve().parents[2]
data_dir = root_folder / "data"
figs_dir = root_folder / "figs"
data_dir.mkdir(parents=True, exist_ok=True)
figs_dir.mkdir(parents=True, exist_ok=True)

max_vertices = 6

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
"""
# Pre-populate cache with all catalogued graphs to make isomorphism checks 
faster.
"""
def find_isomorphic_graph(G):
    """Search the in-memory catalogue for a graph isomorphic to G."""
    n_vertices = G.order()
    candidates = df[df["nodes_count"] == n_vertices]
    
    for _, row in candidates.iterrows():
        g_id = str(row['graph_id'])
        candidate = get_graph(g_id) # Instantaneous in-memory lookup
        if nx.is_isomorphic(G, candidate):
            return g_id
    return None

"""
Adding transitions is broken into two functions for each transtion type. 
Finding the ways each node can new topologies and then finding all the new 
graphs this creates. All the functions are defined here and then you can choose
later what ruleset is implemented.
"""

def split_inherit_all_node(G, node):
    H = G.copy()
    neighbours = list(H.neighbors(node))
    H.remove_node(node)
    
    daughter_a = f"{node}_a"
    daughter_b = f"{node}_b"
    
    new_edges = [(daughter_a, nb) for nb in neighbours] + \
                [(daughter_b, nb) for nb in neighbours] + \
                [(daughter_a, daughter_b)]
    H.add_edges_from(new_edges)
    return H

def split_inherit_all_graph(graph):
    daughter_ids = []
    for node in graph.nodes():
        daughter = split_inherit_all_node(graph, node)
        d_id = find_isomorphic_graph(daughter)
        if d_id:
            daughter_ids.append(d_id)
    return daughter_ids

def split_weighted_inherit_node(G, node, boundary_1, boundary_2):
    H = G.copy()
    neighbours = list(H.neighbors(node))
    H.remove_node(node)
    
    daughter_a = f"{node}_a"
    daughter_b = f"{node}_b"
    
    H.add_edge(daughter_a, daughter_b)
    for node in neighbours:
        seed = random.random()
        if seed < boundary_1:
            H.add_edge(node, daughter_a)
        elif seed >= boundary_1 and seed <boundary_2:
            H.add_edge(node, daughter_a)
            H.add_edge(node, daughter_b)
        else:
            H.add_edge(node, daughter_b)
            
    return H

def split_weighted_inherit_graph(graph):
    daughter_ids = []
    for node in graph.nodes():
        daughter = split_weighted_inherit_node(graph, node, boundary_1, boundary_2)
        d_id = find_isomorphic_graph(daughter)
        if d_id:
            daughter_ids.append(d_id)
    return daughter_ids
    
def add_edge_node(graph, node):
    sister_ids = set([])
    lengths = nx.single_source_shortest_path_length(graph, source=node)

    distance_2_nodes = [node for node, dist in lengths.items() if dist == 2] 

    for node_2 in distance_2_nodes:
        L = graph.copy()
        L.add_edge(node, node_2)
        L_id = find_isomorphic_graph(L)
        sister_ids.add(L_id)
    return sister_ids


def add_edge_graph(graph):
    sister_ids = set([])
    for node in graph.nodes():
        sister_ids = sister_ids | add_edge_node(graph, node)
    return sister_ids


def del_edge_node(graph, node):
    sister_ids = set([])
    
    neighbours = graph.neighbors(node)

    for neighbour in neighbours:
        M = graph.copy()
        M.remove_edge(node, neighbour)
        if nx.is_connected(M):
            M_id = find_isomorphic_graph(M)
            sister_ids.add(M_id)
        
    return sister_ids
   
def del_edge_graph(graph):
    sister_ids = set([])
    for node in graph.nodes():
        sister_ids = sister_ids | del_edge_node(graph, node)
    return sister_ids


def intra_function(actionable_ids, function):
        for g_id in actionable_ids:

            current_graph = get_graph(g_id)
            sister_ids = function(current_graph)
            
            for sister_id in sister_ids:
                if sister_id:  # Ensure a valid match was found in catalog
                    meta_g.add_edge(g_id, sister_id)
                    meta_g.add_edge(sister_id, g_id)

def inter_function(actionable_ids, function):
        for g_id in actionable_ids:
            current_graph = get_graph(g_id)
            daughter_ids = function(current_graph)
            
            for daughter_id in daughter_ids:
                if daughter_id:  # Ensure a valid match was found in catalog
                    meta_g.add_edge(g_id, daughter_id)




### Main code 
meta_g = nx.DiGraph()
meta_g.add_node("1-0")

"""
Here you can choose what rules to apply. The meta is built up by applying all 
intra-order transitions for a given order then inter-order to the next order 
and repeat.
"""

intra_rules = [add_edge_graph, del_edge_graph]

#split_inherit_all_graph, split_weighted_inherit_graph
inter_rules = [split_inherit_all_graph]

#If applicable add the weigted splitting boundaries
boundary_1 = 0.3
boundary_2 = 0.7



for i in range(1, max_vertices + 1):
    nodes_to_add = True

    # 1. Intra-layer transitions (Edge generation within order i)
    while nodes_to_add:
        actionable_ids = [node for node in list(meta_g.nodes()) if int(str(node).split("-")[0]) == i]
        start_length = len(actionable_ids)
        
        for function in intra_rules:
            intra_function(actionable_ids, function)
    
        actionable_ids = [node for node in list(meta_g.nodes()) if int(str(node).split("-")[0]) == i]
        end_length = len(actionable_ids)
        
        # This repeats until no new graphs are found and the order is fully 
        # populated for a given ruleset.
        if start_length == end_length:
            nodes_to_add = False
            
    # 2. Inter-layer transitions (Splitting nodes to move from order i to i+1)
    if i < max_vertices:  # Only attempt to split if we haven't reached max_vertices
        actionable_ids = [node for node in list(meta_g.nodes()) if int(str(node).split("-")[0]) == i]

        
        for function in inter_rules:
            inter_function(actionable_ids, function)
            


def order_length(order, graph):
    
    nodes_in_order = [node for node in list(meta_g.nodes()) if int(str(node).split("-")[0]) == order]
    
    return len(nodes_in_order)


def meta_g_pos(meta_g):
    pos = {}
    order_lens = set([])
    x_center = max_vertices / 2
    
    for node in meta_g.nodes():
        order = int(str(node).split("-")[0]) 
        order_len = order_length(order, meta_g)
        order_lens.add(order_len)
        sum_order_len = sum(order_lens)
        
        if order == 1:
            
            r = 0
            sum_order_len = 0
        elif order == 2:
            r = 0
        else:
            """r = order_len/2
            """
            if int(str(node).split("-")[1]) % 2 == 0:
                r = order_len / 3
            else:
                r = order_len/2
            
        theta = int(str(node).split("-")[1])*2*math.pi/(order_len)
        delta_x = r*math.cos(theta)
        delta_y = r*math.sin(theta)
        
        x = x_center - delta_x
        y = -((sum_order_len-0.5*order_len+order*5) + delta_y)
        
        pos[node] = (x, y)
        
    return pos


"""
If max_vertices=4 then you can use this position dict to create a more 
intuative lower order meta.
pos = {
       "1-0": (2.5, 5),
       "2-0": (2.5, 4),
       "3-0": (1.7, 3),
       "3-1": (3.3, 3),
       "4-0": (0, 1.5),
       "4-1": (1, 1),
       "4-2": (2, 2),
       "4-3": (3, 1.5),
       "4-4": (4, 1.5),
       "4-5": (5, 1.5),
}
"""

node_colors = []
nodes_size = []

for node in meta_g.nodes():
    edges_count = get_edges_count(node)
    node_colors.append(edges_count)

### Size is given by a function of density equation that made sense for the 
### used in this instance. It may need to be changed for other nodes.
for node in meta_g.nodes():
    density = get_edges_count(node)
    order = int(str(node).split("-")[0]) 
    nodes_size.append(density**2*5000/order**2)
    



# Draw plot
plt.figure(figsize=(10, 16))
pos = meta_g_pos(meta_g)
svg_file_path = Path(figs_dir) / f"inhall_adddel{max_vertices}_ink.svg"
png_file_path = Path(figs_dir) / f"inhall_adddel{max_vertices}.png"
nx.draw(meta_g, pos, with_labels=True, node_size=nodes_size, font_size=22, node_color=node_colors, cmap=plt.cm.viridis, arrows=True)
plt.savefig(svg_file_path, format="SVG", dpi=300, bbox_inches="tight")
plt.savefig(png_file_path, format="PNG", dpi=300, bbox_inches="tight")
nx.write_graphml(meta_g, Path(figs_dir) / f"inhall_adddel{max_vertices}.graphml")


