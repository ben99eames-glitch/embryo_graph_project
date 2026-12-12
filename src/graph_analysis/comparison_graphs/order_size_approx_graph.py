# -*- coding: utf-8 -*-
"""
Created on Tue Sep 15 17:25:11 2026

@author: ben99

Comparison plot of exact number of simple connected unlabeled graphs vs the 
Erdos-Renyi approximation.
"""

import math
import matplotlib.pyplot as plt
from pathlib import Path

root_folder = Path(__file__).resolve().parents[3]
data_dir = root_folder / "data"
data_dir.mkdir(parents=True, exist_ok=True)
figs_dir = root_folder / "figs"
figs_dir.mkdir(parents=True, exist_ok=True)

# Exact sequence
sequence = [
    1,
    1,
    1,
    2,
    6,
    21,
    112,
    853,
    11117,
    261080,
    11716571,
    1006700565,
    164059830476,
    50335907869219,
    29003487462848061,
    31397381142761241960,
    63969560113225176176277,
    245871831682084026519528568,
    1787331725248899088890200576580,
    24636021429399867655322650759681644
]

n_values = list(range(len(sequence)))

# Approximation:
# c_n ≈ 2^(n choose 2) / n!
approximation = [
    2 ** (n * (n - 1) // 2) / math.factorial(n)
    for n in n_values
]

# Ratio of approximation to exact value
ratio = [
    approx / exact
    for approx, exact in zip(approximation, sequence)
]

# Percentage error
percentage_error = [
    abs(approx - exact) / exact * 100
    for approx, exact in zip(approximation, sequence)
]

# ln(n) / n
ln_over_n = [
    math.log(n) / n if n > 0 else None
    for n in n_values
]



plt.figure(figsize=(10, 6))

plt.scatter(
    n_values,
    ratio,
    s=45,
    label="Approximation / exact value"
)

plt.plot(
    n_values,
    ratio,
    linewidth=2
)

# Perfect approximation
plt.axhline(
    1,
    linestyle="--",
    linewidth=1.5,
    label="Perfect approximation",

)

plt.xlabel(r"Order", fontsize=18)
plt.ylabel(r"$\mathrm{Approximation}/\mathrm{Exact}$", fontsize=18)



plt.xticks(n_values, fontsize=12)
plt.yticks(fontsize=12)
plt.grid(
    True,
    linestyle="--",
    alpha=0.5
)

plt.legend(fontsize=16)

plt.tight_layout()

file_path = Path(figs_dir) / "approximation_accuracy.pdf"

plt.savefig(
    file_path, dpi=300,
    bbox_inches="tight"
)

plt.show()