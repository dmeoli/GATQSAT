# arXiv submission of the note

The fields of the submission form, in its order. The abstract is that of `gatqsat.tex`
in plain text (the form does not take LaTeX commands); `make_arxiv.py` builds the
package to upload (`arxiv.tar.gz`).

- **Title**: Some Clauses Are More Equal Than Others: Graph Attention in a Learned Branching Heuristic for SAT
- **Authors**: Antonio Frangioni, Donato Meoli
- **Primary category**: cs.LG (Machine Learning)
- **Cross-lists**: cs.AI (Artificial Intelligence), cs.LO (Logic in Computer Science)
- **License**: CC BY 4.0 (all the figures are our own; the code in the repository stays Apache 2.0, as Graph-Q-SAT)
- **Comments**: 34 pages, 10 figures, 6 tables. Code, instances and logs:
  https://github.com/dmeoli/GATQSAT
- **ACM class**: I.2.6; I.2.8
- **MSC class, report number, journal reference, DOI**: none

**Abstract** (1690 characters of at most 1920):

We study the branching heuristic of a Conflict-Driven Clause Learning solver for Boolean Satisfiability when it is learned by reinforcement as in Graph-Q-SAT, i.e., by a graph network that reads the bipartite graph of the formula and is trained by Deep Q-Learning to reduce the number of decisions. Since the sum in its core block treats alike all the clauses of a variable, we add to that block two edge-featured graph attention layers, which weight the neighbors by learned coefficients. We compare the resulting model (GAT-Q-SAT) with Graph-Q-SAT at matched training set and configuration, and with three controls that separate the attention from the added parameters and depth. On flat graph coloring, the Median Relative Iteration Reduction (MRIR) of GAT-Q-SAT is at most 0.43 above that of Graph-Q-SAT up to twice the training size, mostly within the spread of the seeds. On graphs 2.5 to 4 times larger it is higher by 1.08 to 1.47, while the MRIR of Graph-Q-SAT eventually declines. The added depth accounts for part of this advantage (less so on the largest graphs), but none of the controls matches it. When training and test domains differ, GAT-Q-SAT often (but not always) appears the better of the two, while trained and tested on satisfiable random 3-SAT the seeds of the two models overlap. Yet, the evidence rests on few runs (five seeds per model and training family, fewer for two controls). Moreover, on the three families timed, with a cap of 50 or more decisions of the model, the median time of the guided solver exceeds that of the solver alone in all evaluations but one; with a cap of 10, on the two largest random families, it is lower in six of eight evaluations.
