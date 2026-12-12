# -*- coding: utf-8 -*-
"""
Created on Fri Sep 11 10:40:43 2026

@author: ben99

Takes a folder of cellpose labelled masks and finds and saves the network 
graphs.
"""

from pathlib import Path
import numpy as np
import tifffile
import networkx as nx

#Choose your root folder.
root_folder = Path(__file__).resolve().parents[2]
data_dir = root_folder / "data"
data_dir.mkdir(parents=True, exist_ok=True)
figs_dir = root_folder / "figs"
figs_dir.mkdir(parents=True, exist_ok=True)


# Folder containing your Cellpose _masks.tif files
INPUT_FOLDER = Path(r"XXXXX")

# Folder where graphs will be saved
OUTPUT_FOLDER = data_dir / "embryo_graphs"
OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)




def mask_to_graph(mask):
    """
    Converts a Cellpose labeled mask into a network graph. Each mask represents
    one cell and where two masks touch an edge is added.

    Node attributes added are:
        area
        centroid_x
        centroid_y
        centroid_z 
    """

    # Make sure mask is integer
    mask = np.asarray(mask)

    # Get cell labels
    labels = np.unique(mask)
    labels = labels[labels != 0]

    print(f"    Number of cells: {len(labels)}")


    G = nx.Graph()


    for label in labels:

        positions = np.where(mask == label)

        # Number of pixels/voxels belonging to cell
        area = len(positions[0])

        # Centroid
        centroid = [float(np.mean(p)) for p in positions]

        if mask.ndim == 2:

            y, x = centroid

            G.add_node(
                int(label),
                area=area,
                centroid_x=x,
                centroid_y=y
            )

        elif mask.ndim == 3:

            z, y, x = centroid

            G.add_node(
                int(label),
                area=area,
                centroid_x=x,
                centroid_y=y,
                centroid_z=z
            )

        else:
            raise ValueError(
                f"Unsupported mask dimensions: {mask.ndim}"
            )




    # For a 3D mask use 26-neighbouring pixels

    edges = set()

    for axis in range(mask.ndim):

        # Shift mask by one pixel along this axis
        shifted = np.roll(mask, -1, axis=axis)

        # Remove the wrapped boundary introduced by roll
        slicer = [slice(None)] * mask.ndim
        slicer[axis] = -1

        shifted[tuple(slicer)] = 0

        # Current and neighbouring labels
        a = mask
        b = shifted

        # Only interested in two different cells
        touching = (
            (a != 0) &
            (b != 0) &
            (a != b)
        )

        labels_a = a[touching]
        labels_b = b[touching]

        for cell_a, cell_b in zip(labels_a, labels_b):

            edge = tuple(sorted(
                (int(cell_a), int(cell_b))
            ))

            edges.add(edge)


    G.add_edges_from(edges)

    print(f"    Number of edges: {G.number_of_edges()}")

    return G


### Run for all mask files
mask_files = sorted(INPUT_FOLDER.glob("*_masks.tif"))

print(f"Found {len(mask_files)} mask files.")

if len(mask_files) == 0:
    print("No *_masks.tif files found.")
    print(f"Check INPUT_FOLDER:\n{INPUT_FOLDER}")

else:

    for mask_file in mask_files:


        try:


            mask = tifffile.imread(mask_file)

            print(f"    Mask shape: {mask.shape}")
            print(f"    Mask dimensions: {mask.ndim}D")



            G = mask_to_graph(mask)



            embryo_name = mask_file.name.replace(
                "_masks.tif",
                ""
            )

            output_file = OUTPUT_FOLDER / (
                embryo_name + ".graphml"
            )



            nx.write_graphml(G, output_file)

            print(f"    Saved: {output_file}")

        except Exception as e:

            print(f"    ERROR processing {mask_file.name}")
            print(f"    {e}")


print("\nFinished.")