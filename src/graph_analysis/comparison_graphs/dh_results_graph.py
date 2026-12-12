# -*- coding: utf-8 -*-
"""
Created on Fri Sep 18 12:54:06 2026

@author: ben99

Creates a plot comparing the normalised degree variance for the theoretical 
and experimental values from the canonical list with the embryo values added.
"""

import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

root_folder = Path(__file__).resolve().parents[3]
data_dir = root_folder / "data"
data_dir.mkdir(parents=True, exist_ok=True)
figs_dir = root_folder / "figs"
figs_dir.mkdir(parents=True, exist_ok=True)


### Canonical graph values
experimental_order = np.array([1, 2, 3, 4, 5, 6, 7, 8, 9])

experimental_heterogeneity_mean = np.array([
    0.00,
    0.00,
    0.11,
    0.17,
    0.20,
    0.19,
    0.19,
    0.17,
    0.16
])

experimental_heterogeneity_std = np.array([
    0.00,
    0.00,
    0.16,
    0.15,
    0.14,
    0.12,
    0.10,
    0.09,
    0.07
])



### Embryo values
embryo_order = np.array([
    2, 2, 2, 2, 2,
    6, 8, 9,
    15, 16, 17, 21
])

embryo_heterogeneity = np.array([
    0.00, 0.00, 0.00, 0.00, 0.00,
    0.08, 0.17, 0.17,
    0.15, 0.11, 0.09, 0.09
])



### Theory curve
n = np.linspace(1, 21, 500)

theoretical_heterogeneity = (
    2 * (n - 1)**2
    / (n**3 + n**2)
)



### Plot
fig, ax = plt.subplots(figsize=(9, 6))

# Canonical graphs
ax.errorbar(
    experimental_order,
    experimental_heterogeneity_mean,
    yerr=experimental_heterogeneity_std,
    fmt='o-',
    capsize=4,
    linewidth=1.5,
    markersize=5,
    label='Canonical Graphs'
)

# Embryo measurements
ax.scatter(
    embryo_order,
    embryo_heterogeneity,
    s=100,
    marker='x',
    label='Embryos',
    color="red"
)

# Theory
ax.plot(
    n,
    theoretical_heterogeneity,
    linestyle='--',
    linewidth=1.5,
    label=r'$E[\overline{v}] \approx$'+
r'$\frac{2(n-1)^2}{n^3+n^2}$'
)




ax.set_xlim(1, 21)

ax.set_xlabel('Order', fontsize=18)
ax.set_ylabel('Degree Heterogeneity', fontsize=18)

ax.set_title(
    'Degree Heterogeneity of Graphs and Embryo Cell-Connection Graphs',
    fontsize=18
)

ax.set_ylim(0, 0.4)

ax.set_xticks(np.arange(1, 22, 1))

ax.grid(True, alpha=0.25)
ax.legend(fontsize=18)

file_path = Path(figs_dir) / "degree_heterogeneity.png"

plt.savefig(
    file_path,
    dpi=400
)

plt.tight_layout()
plt.show()