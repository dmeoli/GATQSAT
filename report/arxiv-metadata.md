# arXiv submission of the note

The fields of the submission form, in its order. The abstract is that of `gatqsat.tex`
in plain text (the form does not take LaTeX commands); `make_arxiv.py` builds the
package to upload (`arxiv.tar.gz`).

- **Title**: Some Clauses Are More Equal Than Others: Graph Attention in a Learned Branching Heuristic for SAT
- **Authors**: Antonio Frangioni, Donato Meoli
- **Primary category**: cs.LG (Machine Learning)
- **Cross-lists**: cs.AI (Artificial Intelligence), cs.LO (Logic in Computer Science)
- **License**: CC BY 4.0
- **Comments**: 26 pages, 8 figures, 4 tables. Code, instances and logs:
  https://github.com/dmeoli/GATQSAT
- **ACM class**: I.2.6; I.2.8
- **MSC class, report number, journal reference, DOI**: none

**Abstract** (1802 characters of at most 1920):

We study the branching heuristic of a Conflict-Driven Clause Learning solver for Boolean satisfiability when it is learned by reinforcement, as in Graph-Q-SAT, where a graph network reads the bipartite graph of the formula and is trained by Deep Q-Learning to reduce the number of decisions. We add to the core block of that network two edge-featured graph attention layers, which weight by learned coefficients the neighbors that the sum of Graph-Q-SAT treats alike. We compare the resulting model (GAT-Q-SAT) with Graph-Q-SAT at matched training set and configuration, with two controls that separate the effect of the attention from that of the added parameters (but not from the added depth). On flat graph coloring GAT-Q-SAT takes fewer decisions than Graph-Q-SAT on all the families but the smallest, where the two are level; the difference is small near the training size and large on larger graphs, mostly because Graph-Q-SAT degrades. A wider Graph-Q-SAT does not close the gap, attention in place of the sum is worse than Graph-Q-SAT throughout, and attention in the pooling of the global attribute does not improve GAT-Q-SAT. Trained on satisfiable uniform random 3-SAT and tested on graph coloring, GAT-Q-SAT is again the better of the two; trained on coloring, it appears to be better on some structured families not seen in training, but not on small-world coloring. Yet, on satisfiable uniform random 3-SAT Graph-Q-SAT is ahead. On the instances used here neither model is competitive with the solver in running time, each decision costing a forward pass of the network. This evidence rests on five seeds per model on graph coloring (fewer for the other variants), and one run per training family on random formulas, where one run of GAT-Q-SAT failed. Computational results are reported.
