# -*- coding: utf-8 -*-
"""
Created on Fri Sep 18 13:00:20 2026

@author: ben99

Creates graph of theoretical clustering coeff against canonical graphs and 
embryos.
"""

import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

root_folder = Path(__file__).resolve().parents[3]
data_dir = root_folder / "data"
data_dir.mkdir(parents=True, exist_ok=True)
figs_dir = root_folder / "figs"
figs_dir.mkdir(parents=True, exist_ok=True)


# Canonical graphs
experimental_order = np.array([1, 2, 3, 4, 5, 6, 7, 8, 9])

experimental_clustering_mean = np.array([
    0.00,
    0.00,
    0.50,
    0.40,
    0.46,
    0.47,
    0.48,
    0.49,
    0.49
])

experimental_clustering_std = np.array([
    0.00,
    0.00,
    0.71,
    0.46,
    0.35,
    0.28,
    0.23,
    0.19,
    0.15
])



# Embryo values
embryo_order = np.array([
    2, 2, 2, 2, 2,
    6, 8, 9,
    15, 16, 17, 21
])

embryo_clustering = np.array([
    0.00, 0.00, 0.00, 0.00, 0.00,
    0.42, 0.69, 0.70,
    0.62, 0.67, 0.62, 0.61
])



# Theoretical values
n = np.linspace(1, 21, 500)

theoretical_clustering = np.full_like(n, 0.5)


# Plot
fig, ax = plt.subplots(figsize=(9, 6))

# Canonical graph population
ax.errorbar(
    experimental_order,
    experimental_clustering_mean,
    yerr=experimental_clustering_std,
    fmt='o-',
    capsize=4,
    linewidth=1.5,
    markersize=5,
    label='Canonical Graphs'
)

# Embryo measurements
ax.scatter(
    embryo_order,
    embryo_clustering,
    s=100,
    marker='x',
    label='Embryos',
    color="red"
)

# Theoretical relationship
ax.plot(
    n,
    theoretical_clustering,
    linestyle='--',
    linewidth=1.5,
    label=r'$E[C] \approx \frac{1}{2}$'
)




ax.set_xlim(1, 21)

ax.set_xlabel('Order', fontsize=18)
ax.set_ylabel('Clustering', fontsize=18)

ax.set_title(
    'Clustering of Graphs and Embryo Cell-Connection Graphs',
    fontsize=18
)

ax.set_ylim(0, 1.1)

ax.set_xticks(np.arange(1, 22, 1))

ax.grid(True, alpha=0.25)
ax.legend(fontsize=18)


file_path = Path(figs_dir) / "clustering.png"

plt.savefig(
    file_path,
    dpi=400
)

plt.tight_layout()
plt.show()