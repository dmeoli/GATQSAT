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

**Abstract** (1721 characters of at most 1920):

We study the branching heuristic of a Conflict-Driven Clause Learning solver learned as in Graph-Q-SAT, i.e., by a graph network trained with Deep Q-Learning to take fewer decisions. Since the core block of this network sums alike all clauses of a variable, we add to it two edge-featured graph attention layers. We compare the resulting GAT-Q-SAT with Graph-Q-SAT and three controls separating attention from added parameters and depth (five seeds per model and training family). The Median Relative Iteration Reduction (MRIR) is the median ratio of MiniSat's decisions to those of MiniSat guided by the model for up to a given number (the cap) of decisions. At cap 500 on 3-coloring of random graphs, GAT-Q-SAT exceeds Graph-Q-SAT in mean MRIR by 0.21 over graphs up to twice the training size and by 1.22 over those 2.5 to 4 times larger; the latter and the growth exceed the variation across seeds and instances at both the last and best-validation checkpoints. Part of this gap seems due to the added depth: the deep control closes about half at the last checkpoints and about two thirds (possibly all) at the best-validation ones, and, at the last checkpoints, matches GAT-Q-SAT when trained on coloring and tested on random 3-SAT. Elsewhere, GAT-Q-SAT usually has the higher mean, but not on small-world coloring, nor trained and tested on random 3-SAT, where mostly neither model is ahead beyond this variation. Yet, a decision of the model costs as much as 1200 to 2600 of VSIDS (mostly in the forward pass), and in all timed evaluations the guided solver is slower than MiniSat as released without restarts; only the MiniSat of its environment, 4 times slower on random 3-SAT, is beaten at cap 10 (in 30 of 40).
