# Network Graph Analysis of Preimplantation Embryo Development



## Overview



This project investigates early stage embryo development using a network graph analysis. Network graphs have been used by representing each cell as a node and touch connections as edges. A meta-graph represents transitions between the possible graphs. Different meta-graphs can be created with different rulesets governing the transitions (from cell splitting and rearrangement) and limits on what graphs are possible.

It generates the full list of canonical unlabelled simple connected graphs up to a specified order and uses them to generate a meta-graph of potential embryo developments. Alongside this a training pipeline for Cellpose was developed for accurate segmentation so the embryo's network graphs could be extracted.

Metrics developed in the main dissertation were used to explore comparisons between the canonical set of graphs and the real embryos, giving a quantitative method of measuring embryo development and a baseline canonical set to see how embryo geometry differs.



#### Project Objectives

* Generate the canonical set of unlabelled simple connected graphs.
* Construct a meta-graph describing the relationships and transitions between graphs.
* Calculate graph metrics including density, clustering coefficient, degree assortativity and a normalised degree variance.
* Extract cell connectivity networks from segmented embryo images.
* Compare experimental embryo networks against canonical graph properties.





#### Methods



##### Graph Generation



Canonical sets of connected, unlabelled simple graphs are generated to provide a reference population of possible cellular connectivity networks.



##### Graph Analysis



A range of graph metrics are calculated, including:



* Graph density
* Degree heterogeneity
* Clustering coefficient
* Degree assortativity
* Average shortest path length
* Maximum node degree



##### Experimental Networks



Cell connectivity networks are extracted from segmented embryo images and represented as NetworkX graphs. An instruction manual for the segmentation of early stage embryos using Cellpose and FIJI(ImageJ) (Cellpose 3D Pipeline) has been included.



These experimental networks can then be compared against the properties of canonical graph populations.



#### Repository Structure



embryo\_graph\_project/

│

├── src/

&#x20;      |── graph\_analysis        Python code for generating graphs and the metas

&#x20;                       |── comparison\_graphs       Python code for generating comparison graphs between theory, canonical set and embryo data

&#x20;                       └── getting\_numbers         Python code for extracting the metrics from the canonical graph set

&#x20;      └──segmentation\_code

├── data/      Graph (and meta-graph) datasets and graph metrics

├── figs/      Generated figures and visualisations

│

├── README.md

├── requirements.txt

├── .gitignore

└── Cellpose 3D Pipeline.docx





##### 

##### Usage



The main scripts are located in the src/ directory.



See individual scripts for their functionality and execution instructions.



##### Results



Selected figures and visualisations are available in the figs/ directory.

!\[Meta\_graph](figs/meta\_graph5.png)



##### Requirements



To run this code you need to have geng from Nauty installed on your computer.

To do so, go to \[link](https://pallini.di.uniroma1.it/) and download nauty and Traces

as per the instructions.



Packages used in Python:

* Python
* NetworkX
* NumPy
* SciPy
* Pandas
* Matplotlib



Also used outside of Python are:

* Cellpose
* Fiji / ImageJ





This purpose of this project was to provide a proof of concept and see if further investigation was worthwhile. More embryo data/images would be needed to get useful results.



Author



Ben Eames

