# -*- coding: utf-8 -*-
"""
Created on Thu Sep 17 11:38:38 2026

@author: ben99

Creates a plot comparing the normalised degree variance for the theoretical 
and experimental values from the canonical list.
"""

import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path

root_folder = Path(__file__).resolve().parents[3]
data_dir = root_folder / "data"
data_dir.mkdir(parents=True, exist_ok=True)
figs_dir = root_folder / "figs"
figs_dir.mkdir(parents=True, exist_ok=True)

# Theoretical function
def theoretical_variance(n):
    return (2 * (n - 1)**2) / (n**3 + n**2)

# Smooth data points for the theoretical curve
n_curve = np.linspace(2, 10, 500)
y_curve = theoretical_variance(n_curve)

# Define the experimental data points
n_experimental = np.array([3, 4, 5, 6, 7, 8, 9])
y_experimental = np.array([0.11, 0.17, 0.20, 0.19, 0.19, 0.17, 0.16])
error_bars = np.array([0.16, 0.15, 0.14, 0.12, 0.10, 0.09, 0.07])


plt.figure(figsize=(8, 5))


plt.plot(n_curve, y_curve, label=r'Theoretical $E[\overline{v}(G(n, \frac{1}{2}))]$', color='blue', linewidth=2)


plt.errorbar(n_experimental, y_experimental, yerr=error_bars, fmt='o', color='red', 
             ecolor='darkred', elinewidth=1.5, capsize=4, label='Experimental Data ($\pm$ SD)')


plt.xlabel('Order ($n$)', fontsize=16)
plt.ylabel('Variance', fontsize=16)
plt.xlim(1.5, 9)
plt.ylim(0, 0.45)
plt.grid(True, linestyle='--', alpha=0.6)
plt.legend(fontsize=14)
plt.yticks(fontsize=11)
plt.xticks(fontsize=11)


plt.tight_layout()

file_path = Path(figs_dir) / "dhapprox.png"

plt.savefig(file_path, dpi=400)

plt.show()
