# -*- coding: utf-8 -*-
"""
Created on Sat Aug  1 14:19:38 2026

@author: ben99

This code generates and saves all the unlabeled simple connected graphs up to 
n vertices. It uses the C program geng from nauty to produce them and then 
parses them into python. A CSV for future use in other scripts is also created.
It also creates and saves a figure of all the graphs with a preset max of 4 
vertices.

To run this code you need to have geng from Nauty installed on your computer. 
To do so, go to https://pallini.di.uniroma1.it/ and download nauty and Traces
as per the instructions. 


"""

import subprocess
import networkx as nx
from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd

#Choose your root folder.
root_folder = Path(__file__).resolve().parents[2]
data_dir = root_folder / "data"
data_dir.mkdir(parents=True, exist_ok=True)
figs_dir = root_folder / "figs"
figs_dir.mkdir(parents=True, exist_ok=True)

#Path to geng.exe, change the address for ypur device.
GENG_PATH = r"xxxxxxxxx"


def generate_unlabeled_graphs(n, options=""):
    """
    Calls Nauty's geng binary to generate all unlabeled graphs of size n.
    Parses the graph6 output directly into NetworkX Graph objects.
    """

    command = f"{GENG_PATH} {options} {n}"
    
    graphs = []
    
    # Run geng as a subprocess and capture stdout line-by-line
    process = subprocess.Popen(
        command, 
        shell=True, 
        stdout=subprocess.PIPE, 
        stderr=subprocess.PIPE, 
        text=True
    )
    
    # Read each graph6 string emitted by geng
    for line in process.stdout:
        g6_string = line.strip()
        if g6_string:                                                                                                                                                                                                                                                                                                                                                                           
            # NetworkX natively parses graph6 strings into Graph objects
            G = nx.from_graph6_bytes(g6_string.encode('ascii'))
            #Add meta-data, number of edges and number of nodes to each graph.
            G.graph["total_edges"] = G.number_of_edges()
            G.graph["total_nodes"] = G.number_of_nodes()
            graphs.append(G)
            
    # Check for any execution errors
    stderr_output = process.stderr.read()
    if process.wait() != 0 and stderr_output:
        print(f"Error running geng: {stderr_output}")
        
    return graphs

# ---Run of code---
"""Creates the graphs up to max_vertices and stores them in a nested dictionary
called catalog with sub-dictionaries called ordern, where n is the 
number of nodes the graphs in that catalog have. Nodes are labeled graph_i as
as unique identifiers. 
Parameters max_vertices and options can be changed if desired.
"""

max_vertices = 4
options = "-c" #Ensures all graphs are connected graphs.
    
catalog = {}
num_edges = {}
total_graphs = 0

        
for i in range(1, max_vertices+1):
    all_graphs = generate_unlabeled_graphs(i, options)

    order_key = f"order{i}"
        
    catalog[order_key] = {}
        
    for j, g in enumerate(all_graphs):
        graph_key = f"graph_{j}"
        
        unique_code = f"{i}-{j}"
        g.graph["graph_id"] = unique_code
        
        catalog[order_key][graph_key] = g
        
            
            
    total_graphs += len(catalog[f"order{i}"])

    
print(f"✅ Successfully generated {total_graphs} graphs.")
    
    

# --- Exporting Graphs as GraphML Data ---

# Loop through each order 
for order_name, graph_dict in catalog.items():
    # Extract just the digit from "order1", "order2", etc.
    order_number = "".join(filter(str.isdigit, order_name))
    # Create a specific subfolder for this node count
    order_dir = data_dir / order_name
    order_dir.mkdir(parents=True, exist_ok=True)
        
    # Use enumerate to get a running ID starting from 0
    for running_id, (graph_name, G) in enumerate(graph_dict.items()):
        # Define the new file path format (e.g., data/order4/4-0.graphml)
        file_path = order_dir / f"{order_number}-{running_id}.graphml"
           
        # NetworkX writes the file and preserves your metadata
        nx.write_graphml(G, file_path)
        
print("✅ All graph data saved successfully.")


### Save as a CSV for use in future scripts.

filename = f"try_graphs_catalog_metadata_{max_vertices}"
headers = ["graph_id", 
           "order_folder", 
           "filename", 
           "absolute_path", 
           "node_count",
           "edges_count",
           "is_connected",
           "density"
           ]
data = []

for order, graph_dict in catalog.items():

    for graph_name, G in graph_dict.items():
        
        g_id = f"{order[-1]}-{graph_name[-1]}"

        n = G.number_of_nodes()

        # Extract graph properties
        graph_data = {
            'graph_id': g_id,
            'order': order,
            'file_name': f"{g_id}.graphml",
            'absolute_path': f"{data_dir}\{order}\{g_id}.graphml",
            'nodes_count': n,
            'edges_count': G.number_of_edges(),
            'is_connected': nx.is_connected(G),
            'density': nx.density(G),
            }

        data.append(graph_data)

# Create DataFrame
df = pd.DataFrame(data)

# Save CSV
df.to_csv(f"{data_dir}\graphs_catalog_metadata_{max_vertices}.csv", index=False)

print(df.head())
print(f"Total graphs processed: {len(df)}")


"""
Generate a plot showing the graphs. It can create a plot with very small 
for max_vertices > 4 so it has been set to 4, but that can be hashed out if
required.
"""
if max_vertices > 4:
    max_vertices = 4
    
#Define size of plot by number of graphs.
cols = max_vertices
rows = len(catalog[f"order{max_vertices}"]) 
fig, axes = plt.subplots(rows, cols, figsize=(cols*3, rows*3))
    

plot_index = 0 

for i in range(1, max_vertices + 1):

    subcat_len = len(catalog[f"order{i}"])
    
    for j in range(subcat_len):

        ax = axes[j, i-1]
            
        # Fetch graph.
        g = catalog[f"order{i}"][f"graph_{j}"] 
            
        # Draw the graph in its box
        nx.draw(g, ax=ax, node_size=150, node_color='skyblue', with_labels=False)
            
        if j == 0:
            ax.set_title(f"{i} vertices")
            
            
#Remove axes in the boxes that have no graph.
for c in range(cols):
    subcat_len = len(catalog[f"order{c+1}"])
    for r in range(subcat_len, rows):
        axes[r, c].set_visible(False)
           
png_file_path = Path(figs_dir) / f"enumerated_graphs{max_vertices}.png"
svg_file_path = Path(figs_dir) / f"enumerated_graphs{max_vertices}.svg"
plt.savefig(png_file_path, format="PNG", dpi=300, bbox_inches="tight")
plt.savefig(svg_file_path, format="SVG", dpi=300, bbox_inches="tight")
plt.show()

    
    