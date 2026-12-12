# -*- coding: utf-8 -*-
"""
Created on Fri Sep 18 12:36:49 2026

@author: ben99

Creates graph of theoretical density against canonical graphs and 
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

experimental_density_mean = np.array([
    0.00,
    1.00,
    0.83,
    0.69,
    0.62,
    0.57,
    0.53,
    0.51,
    0.51
])

experimental_density_std = np.array([
    0.00,
    0.00,
    0.24,
    0.19,
    0.16,
    0.14,
    0.12,
    0.10,
    0.09
])



# Embryo values
embryo_order = np.array([
    2, 2, 2, 2, 2,
    6, 8, 9,
    15, 16, 17, 21
])

embryo_density = np.array([
    1.00, 1.00, 1.00, 1.00, 1.00,
    0.60, 0.68, 0.61,
    0.39, 0.47, 0.49, 0.39
])



# Plot
fig, ax = plt.subplots(figsize=(9, 6))

# Canonical graph population
ax.errorbar(
    experimental_order,
    experimental_density_mean,
    yerr=experimental_density_std,
    fmt='o-',
    capsize=4,
    linewidth=1.5,
    markersize=5,
    label='Canonical Graphs'
)

# Embryo measurements
ax.scatter(
    embryo_order,
    embryo_density,
    s=100,
    marker='x',
    label='Embryos',
    color="red"
)

# Reference line at density = 0.5
ax.axhline(
    y=0.5,
    linestyle='--',
    linewidth=1.5,
    label=r'$D = 0.5$'
)




ax.set_xlim(0, 22)

ax.set_xlabel('Order', fontsize=18)
ax.set_ylabel('Density', fontsize=18)

ax.set_title('Density of Graphs and Embryo Cell-Connection Graphs', fontsize=18)

ax.set_xlim(1, 21)
ax.set_ylim(0, 1.1)

ax.set_xticks(np.arange(1, 22, 1))

ax.grid(True, alpha=0.25)
ax.legend(fontsize=18)

file_path = Path(figs_dir) / "density.png"

plt.savefig(file_path, dpi=400)

plt.tight_layout()
plt.show()