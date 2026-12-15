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

**Abstract** (1743 characters of at most 1920):

We study the branching heuristic of a Conflict-Driven Clause Learning solver learned as in Graph-Q-SAT, by a graph network trained by Deep Q-Learning to take fewer decisions. Since its core block sums alike all clauses of a variable, we add to it two edge-featured graph attention layers. We compare the resulting GAT-Q-SAT with Graph-Q-SAT and three controls separating the attention from the added parameters and depth, trained identically (five seeds per model and training family, fewer for two controls and unsatisfiable formulas). We measure the Median Relative Iteration Reduction (MRIR), the median ratio of MiniSat's decisions to those of MiniSat guided by the model for at most a given number (the cap) of decisions. At cap 500, on the 3-coloring of random graphs, the advantage of GAT-Q-SAT is larger on larger graphs: up to twice the training size it is mostly within the seed spread, while on graphs 2.5 to 4 times larger its mean MRIR (2.45 to 3.50) exceeds that of Graph-Q-SAT (1.31 to 2.42) by 1.08 to 1.47. The added depth accounts for part of this advantage, which no control matches. Tested across domains (coloring-trained on random 3-SAT and SATLIB, random-trained on coloring), GAT-Q-SAT often (but not always) has the higher mean, whereas trained and tested on satisfiable random 3-SAT both models' seeds overlap. Yet, the MRIR ignores the cost of the network: at caps 50 to 1000, the guided solver has a median time 100 to 2600 times that of unguided MiniSat on the largest coloring family, and a higher one in 114 of 120 evaluations (20 seeds, three caps, two families) on the two largest random families. At cap 10 there (40 evaluations) the median is lower in 30, including all seeds trained on 50-variable formulas.
