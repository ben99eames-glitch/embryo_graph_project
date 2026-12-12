# -*- coding: utf-8 -*-
"""
Created on Mon Aug  3 15:04:36 2026

@author: ben99

Takes the ouput of all the unlabeled connected graphs produced by 
generate_graphs.py (maximum number of vertices is 8) and produces a meta-graph
with each set of graphs of the same order fully connected bi-directionally, 
and each each graph connected from it to each graph 1 order higher. 
This represents all possible transitions for the graphs of embryo cells
under cell splitting (mitosis) and reararngement. The sole constaint being 1 
cell splitting at a time.
"""

from pathlib import Path
import networkx as nx
import matplotlib.pyplot as plt
import pandas as pd
import math

#Choose your root folder.
root_folder = Path(__file__).resolve().parents[2]
data_dir = root_folder / "data"
#data_dir.mkdir(parents=True, exist_ok=True)
figs_dir = root_folder / "figs"
figs_dir.mkdir(parents=True, exist_ok=True)

#Choose the max number of vertices to load. (Limited to 9)
max_vertices = 5

catalog = {}

def degree_heterogeneity(G):
    degrees = [degree for _, degree in G.degree()]

    if len(degrees) <= 1:
        return 0

    return pd.Series(degrees).std()

# Loop through orders.
for i in range(1, max_vertices+1):
    order_key =  f"order{i}"
    order_folder = data_dir / order_key
    
    # Check if the folder exists.
    if order_folder.exists():
        print(f"Reading graphs from {order_folder.name}...")
        
        catalog[order_key] = []
        
        # Loop through every .graphml file inside this specific folder
        for file_path in sorted(order_folder.glob("*.graphml")):
            
            #graph_key = file_path.stem
            
            # Read the graph
            G = nx.read_graphml(file_path)
            
            # Re-add meta data.
            G = nx.relabel_nodes(G, int)
            if "total_edges" in G.graph:
                G.graph["total_edges"] = int(G.graph["total_edges"])
            if "total_nodes" in G.graph:
                G.graph["total_nodes"] = int(G.graph["total_nodes"])
            if "graph_id" in G.graph:
                G.graph["graph_id"] = str(G.graph["graph_id"])
            
            #Add to the catalog
            catalog[order_key].append(G)
            

        

"""
---Meta-graph creation---
Populates the meta-graph with all the graphs as nodes and then draws the 
edges between them.
"""
meta_g = nx.DiGraph() #Creates the empty meta-graph.
    
#Populates the meta-graph.
for i in range(1, max_vertices+1):
    subcat_len = len(catalog[f"order{i}"])
    for j in range(subcat_len):
      #  g6_index = i
      current_graph = catalog[f"order{i}"][j]
      heterogeneity = degree_heterogeneity(current_graph)

      meta_g.add_node(
          f"{i}-{j}",
          num_edges=current_graph.graph["total_edges"],
          degree_heterogeneity=heterogeneity,
          graph_id=current_graph.graph["graph_id"]
          )
            
#Adds edges between graphs of the same of order.
for i in range(1, max_vertices+1):
    subcat_len = len(catalog[f"order{i}"])
    for j in range(subcat_len):
        for k in range(subcat_len):
            if j != k:
                node_j = f"{i}-{j}"
                node_k = f"{i}-{k}"
                meta_g.add_edge(node_j, node_k)
                
                    
#Adds edges between graphs of n nodes to all graphs of n+1 nodes. 
for i in range(1, max_vertices):
    subcat_len = len(catalog[f"order{i}"])
    next_subcat_len = len(catalog[f"order{i+1}"])
    for j in range (subcat_len):
        for t in range(next_subcat_len):
            node_j = f"{i}-{j}"
            node_t = f"{i+1}-{t}"
            meta_g.add_edge(node_j, node_t)
     
#Creates values to colour the graphs by number of edges.
#node_colors = [meta_g.nodes[node]["num_edges"] for node in meta_g.nodes()]

data_file_path = Path(data_dir) / f"meta_graph{max_vertices}.graphml"
fig_file_path = Path(figs_dir) / f"meta_graph{max_vertices}.png"



#nx.write_graphml(meta_g, data_file_path)  
"""  
plt.figure(figsize=(12, 12))
pos = nx.spring_layout(meta_g, seed=42)





nx.draw(
    meta_g,
    pos,
    node_color=node_colors,
    cmap=plt.cm.viridis,
    node_size=150,
    edge_color="gray",
    alpha=0.8,
    arrows=True,
)

plt.savefig(fig_file_path, format="PNG", dpi=300, bbox_inches="tight")
#plt.show()

fig_file_path = Path(figs_dir) / f"meta_graph{max_vertices}.svg"
plt.savefig(fig_file_path, format="SVG", dpi=300, bbox_inches="tight")
plt.show()

"""

############################################################
############################################################

df = pd.read_csv(data_dir / "graphs_catalog_metadata.csv")
# Ensure graph_id is consistently treated as a string to prevent match failures
df['graph_id'] = df['graph_id'].astype(str)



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

def order_length(order, graph):
    
    da = [node for node in list(meta_g.nodes()) if int(str(node).split("-")[0]) == order]
    
    return len(da)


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
            r = order_len/2
            """
            if int(str(node).split("-")[1]) % 2 == 0:
                r = order_len / 3
            else:
                r = order_len/2
                """
            
        theta = int(str(node).split("-")[1])*2*math.pi/(order_len)
        delta_x = r*math.cos(theta)
        delta_y = r*math.sin(theta)
        
        x = x_center - delta_x
        y = -((sum_order_len-0.5*order_len+order*5) + delta_y)
        
        pos[node] = (x, y)
        
    return pos

#print(meta_g_pos(meta_g))
"""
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

#node_colors = []
nodes_size = []

node_colors = [
    meta_g.nodes[node]["degree_heterogeneity"]
    for node in meta_g.nodes()
]

"""
for node in meta_g.nodes():
    edges_count = get_edges_count(node)
    node_colors.append(edges_count)

for node in meta_g.nodes():
    dist = nx.shortest_path_length(meta_g, source="1-0", target=node)
    order = int(str(node).split("-")[0]) 
    nodes_size.append(order**3.5*5000/(dist**3.5+1))
    
for node in meta_g.nodes():
    density = get_edges_count(node)
    order = int(str(node).split("-")[0]) 
    nodes_size.append(density**2*5000/order**2)"""
    
for node in meta_g.nodes():
    graph_id = meta_g.nodes[node]["graph_id"]
    density = get_density(graph_id)
    nodes_size.append(density * 5000)
    
    

fig, ax = plt.subplots(figsize=(10, 16))

pos = meta_g_pos(meta_g)

norm = plt.Normalize(
    vmin=min(node_colors),
    vmax=max(node_colors)
)

nx.draw(
    meta_g,
    pos,
    with_labels=True,
    node_size=nodes_size,
    font_size=22,
    node_color=node_colors,
    cmap=plt.cm.viridis,
    vmin=norm.vmin,
    vmax=norm.vmax,
    arrows=True,
    ax=ax
)

sm = plt.cm.ScalarMappable(
    cmap=plt.cm.viridis,
    norm=norm
)

sm.set_array([])

cbar = fig.colorbar(sm, ax=ax)

cbar.set_label(
    "Degree Heterogeneity",
    fontsize=16
)

plt.show()


"""

# Draw with manual positions
plt.figure(figsize=(10, 16))
pos = meta_g_pos(meta_g)
svg_file_path = Path(figs_dir) / f"inhall_adddel{max_vertices}_ink.svg"
png_file_path = Path(figs_dir) / f"inhall_adddel{max_vertices}.png"
nx.draw(meta_g, pos, with_labels=True, node_size=nodes_size, font_size=22, node_color=node_colors, cmap=plt.cm.viridis, arrows=True)
plt.savefig(svg_file_path, format="SVG", dpi=300, bbox_inches="tight")
plt.savefig(png_file_path, format="PNG", dpi=300, bbox_inches="tight")
nx.write_graphml(meta_g, Path(figs_dir) / f"inhall_adddel{max_vertices}.graphml")

"""
