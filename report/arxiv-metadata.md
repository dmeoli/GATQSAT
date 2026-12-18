# arXiv submission of the note

The fields of the submission form, in its order. The abstract is that of `gatqsat.tex`
in plain text (the form does not take LaTeX commands); `make_arxiv.py` builds the
package to upload (`arxiv.tar.gz`).

- **Title**: Some Clauses Are More Equal Than Others: Graph Attention in a Learned Branching Heuristic for SAT
- **Authors**: Antonio Frangioni, Donato Meoli
- **Primary category**: cs.LG (Machine Learning)
- **Cross-lists**: cs.AI (Artificial Intelligence), cs.LO (Logic in Computer Science)
- **License**: CC BY 4.0 (all the figures are our own; the code in the repository stays Apache 2.0, as Graph-Q-SAT)
- **Comments**: 37 pages, 10 figures, 6 tables. Code, instances and logs:
  https://github.com/dmeoli/GATQSAT
- **ACM class**: I.2.6; I.2.8
- **MSC class, report number, journal reference, DOI**: none

**Abstract** (1712 characters of at most 1920):

We study the branching heuristic of a Conflict-Driven Clause Learning solver learned as in Graph-Q-SAT, i.e., by a graph network trained with Deep Q-Learning to take fewer decisions. Since the core block of this network sums alike all clauses of a variable, we add to it two edge-featured graph attention layers. We compare the resulting GAT-Q-SAT with Graph-Q-SAT and three controls separating the attention from the added parameters and depth (five seeds per model and training family, one per unsatisfiable training family). The Median Relative Iteration Reduction (MRIR) is the median ratio of MiniSat's decisions to those of MiniSat guided by the model for at most a given number of decisions (the cap). At cap 500 on 3-coloring of random graphs, the difference of GAT-Q-SAT from Graph-Q-SAT in mean MRIR is mostly within the variation across seeds and instances up to twice the training size, and is +1.08 to +1.47 on graphs 2.5 to 4 times larger. Part of it seems due to the added depth; no control matches GAT-Q-SAT in the mean, but the gap to the deep control exceeds this variation only on graphs 4 times larger. Elsewhere, GAT-Q-SAT usually has the higher mean (always beyond this variation from coloring to random 3-SAT, sometimes otherwise), but not on small-world coloring (behind on near-random graphs, close elsewhere), nor trained and tested on random 3-SAT, where neither model is ahead beyond this variation in 8 of 12 cases. Yet, at caps 50, 500 and 1000 the median time of the guided solver is 100 to 2600 times that of unguided MiniSat on the largest coloring family, and higher in 114 of 120 evaluations on the two largest random families. At cap 10 on the latter, it is lower in 30 of 40.
