# -*- coding: utf-8 -*-
"""
Created on Mon Aug 24 11:48:42 2026

@author: ben99

Creates overlays of the 3D projection of an embryo and the corresponding 
cellpose masks. The embryo images should be .tif files and the masks .npy 
files. The masks are biased so that masks closer to the surface are more 
obvious. The strength of the masks can be changed with mask_alpha and the 
relative strength of masks closer to the surface can be changed by z_bias.

"""

import numpy as np
import tifffile
import matplotlib.pyplot as plt
from matplotlib import colormaps
from pathlib import Path

#Choose your root folder.
root_folder = Path(__file__).resolve().parents[2]
data_dir = root_folder / "data"
data_dir.mkdir(parents=True, exist_ok=True)
figs_dir = root_folder / "figs"
figs_dir.mkdir(parents=True, exist_ok=True)



embryo_file = "XXXXX"
masks_file = "YYYYY"

mask_alpha = 0.30

"""0.01 to 0.15 seems a reasonable range"""
z_bias = 0.1



embryo = tifffile.imread(embryo_file)

data = np.load(
    masks_file,
    allow_pickle=True
).item()

masks = data["masks"]

Z, Y, X = masks.shape

print("Embryo shape:", embryo.shape)
print("Masks shape:", masks.shape)
print("Number of masks:", masks.max())


#maximum intensity projection
embryo_mip = np.max(
    embryo,
    axis=0
)


#normalise
image = embryo_mip.astype(np.float32)

vmin = np.percentile(image, 1)
vmax = np.percentile(image, 99)

image = (image - vmin) / (vmax - vmin)

image = np.clip(image, 0, 1)

rgb = np.stack(
    [image, image, image],
    axis=-1
)


#weight Zs
z_position = np.arange(Z)

z_weights = np.exp(
    -z_bias * z_position
)

# Normalise so the largest weight = 1
z_weights /= z_weights.max()

print("Z weights:")
print(z_weights)



number_of_masks = int(masks.max())

mask_scores = np.zeros(
    (number_of_masks + 1, Y, X),
    dtype=np.float32
)


for z in range(Z):

    slice_masks = masks[z]

    labels = np.unique(slice_masks)

    for label in labels:

        if label == 0:
            continue

        pixels = slice_masks == label

        mask_scores[label, pixels] += z_weights[z]



total_score = np.sum(
    mask_scores,
    axis=0
)

total_score[total_score == 0] = 1




cmap = colormaps["tab20"]


#cpmpoosite all masks

mask_rgb = np.zeros(
    (Y, X, 3),
    dtype=np.float32
)

mask_strength = np.zeros(
    (Y, X),
    dtype=np.float32
)


for label in range(1, number_of_masks + 1):

    score = mask_scores[label]

    contribution = score / total_score

    colour = cmap(
        (label - 1) % 20
    )[:3]

    mask_rgb += (
        contribution[..., None]
        * np.array(colour)
    )

    mask_strength += contribution


#transparency

has_mask = total_score > 0

rgb[has_mask] = (
    (1 - mask_alpha)
    * rgb[has_mask]
    +
    mask_alpha
    * mask_rgb[has_mask]
)




plt.figure(figsize=(10, 10))

plt.imshow(rgb)

plt.axis("off")

plt.tight_layout()

plt.savefig(data_dir, dpi=500)

plt.show()