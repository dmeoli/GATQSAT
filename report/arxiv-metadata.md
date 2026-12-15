# arXiv submission of the note

The fields of the submission form, in its order. The abstract is that of `gatqsat.tex`
in plain text (the form does not take LaTeX commands); `make_arxiv.py` builds the
package to upload (`arxiv.tar.gz`).

- **Title**: Some Clauses Are More Equal Than Others: Graph Attention in a Learned Branching Heuristic for SAT
- **Authors**: Antonio Frangioni, Donato Meoli
- **Primary category**: cs.LG (Machine Learning)
- **Cross-lists**: cs.AI (Artificial Intelligence), cs.LO (Logic in Computer Science)
- **License**: CC BY 4.0 (all the figures are our own; the code in the repository stays Apache 2.0, as Graph-Q-SAT)
- **Comments**: 35 pages, 10 figures, 6 tables. Code, instances and logs:
  https://github.com/dmeoli/GATQSAT
- **ACM class**: I.2.6; I.2.8
- **MSC class, report number, journal reference, DOI**: none

**Abstract** (1708 characters of at most 1920):

We study the branching heuristic of a Conflict-Driven Clause Learning solver learned as in Graph-Q-SAT, i.e., by a graph network trained with Deep Q-Learning to take fewer decisions. Since the core block of this network sums alike all clauses of a variable, we add to it two edge-featured graph attention layers. We compare the resulting GAT-Q-SAT with Graph-Q-SAT and three controls separating the attention from the added parameters and depth, all trained identically (five seeds per model and training family, fewer for two controls and unsatisfiable training formulas). The Median Relative Iteration Reduction (MRIR) is the median ratio of MiniSat's decisions to those of MiniSat guided by the model for at most a given number (the cap) of decisions. At cap 500 on the 3-coloring of random graphs, the advantage of GAT-Q-SAT over Graph-Q-SAT in mean MRIR is larger on larger graphs: up to twice the training size it is mostly within the seed spread, while on graphs 2.5 to 4 times larger it is 1.08 to 1.47. The added depth accounts for part of this advantage; however, no control matches it. Across domains (coloring to random 3-SAT and SATLIB, random 3-SAT to coloring), GAT-Q-SAT often (but not always) has the higher mean, although the seeds overlap on most families; trained and tested on satisfiable random 3-SAT, they overlap on all. Yet, the MRIR ignores the cost of the network. At caps 50, 500 and 1000 the median time of the guided solver is 100 to 2600 times that of unguided MiniSat on the largest coloring family, and higher in 114 of 120 evaluations on the two largest random families. At cap 10 there, instead, it is lower in 30 of 40, including all seeds trained on 50-variable formulas.
