# arXiv submission of the note

The fields of the submission form, in its order. The abstract is that of `gatqsat.tex`
in plain text (the form does not take LaTeX commands); `make_arxiv.py` builds the
package to upload (`arxiv.tar.gz`).

- **Title**: Some Clauses Are More Equal Than Others: Graph Attention in a Learned Branching Heuristic for SAT
- **Authors**: Antonio Frangioni, Donato Meoli
- **Primary category**: cs.LG (Machine Learning)
- **Cross-lists**: cs.AI (Artificial Intelligence), cs.LO (Logic in Computer Science)
- **License**: arXiv.org perpetual, non-exclusive license (not CC BY: Figure 1 is adapted from the figures of Battaglia et al., 2018)
- **Comments**: 27 pages, 8 figures, 4 tables. Code, instances and logs:
  https://github.com/dmeoli/GATQSAT
- **ACM class**: I.2.6; I.2.8
- **MSC class, report number, journal reference, DOI**: none

**Abstract** (1541 characters of at most 1920):

We study the branching heuristic of a Conflict-Driven Clause Learning solver for Boolean Satisfiability when it is learned by reinforcement as in Graph-Q-SAT, i.e., by a graph network that reads the bipartite graph of the formula and is trained by Deep Q-Learning to reduce the number of decisions. We add to the core block of that network two edge-featured graph attention layers, which weight by learned coefficients the neighbors that its sum treats alike, and compare the resulting model (GAT-Q-SAT) with Graph-Q-SAT at matched training set and configuration, and with three controls that separate the attention from the added parameters and depth. On flat graph coloring GAT-Q-SAT takes fewer decisions than Graph-Q-SAT on all the families but the smallest, where the two are level; the difference is mostly within the spread of the seeds near the training size, and large on the larger graphs, where GAT-Q-SAT improves and Graph-Q-SAT then degrades. The added depth accounts for part of this gain (less so as the graphs grow), but none of the controls matches it. When training and test domains differ, GAT-Q-SAT often (but not always) appears the better of the two; trained and tested on satisfiable random 3-SAT, however, Graph-Q-SAT appears ahead on average. Yet, these results rest on five seeds per main model on coloring (fewer for three of the variants) and on a single run per training family on random formulas, where one run of GAT-Q-SAT failed. Neither model is competitive with the solver in running time on graph coloring.
