# -*- coding: utf-8 -*-
"""
Created on Mon Sep 28 11:25:15 2026

@author: ben99

Script to change the absolute_path in the graphs_catalog_metadata df/csv. It 
keeps the location within the root folder the same and changes the root folder.
"""

from pathlib import Path
import pandas as pd


# Choose your root folder.
root_folder = Path(__file__).resolve().parents[2]
data_dir = root_folder / "data"
figs_dir = root_folder / "figs"
figs_dir.mkdir(parents=True, exist_ok=True)



df = pd.read_csv(data_dir / "graphs_catalog_metadata.csv")

base = r"xxxxxxxx"

df["absolute_path"] = base + df["absolute_path"].astype(str).str.split("yyyyyyy").str[1]

df.to_csv(data_dir / "graphs_catalog_metadata.csv")
    
    