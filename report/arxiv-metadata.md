# arXiv submission of the note

The fields of the submission form, in its order. The abstract is that of `gatqsat.tex`
in plain text (the form does not take LaTeX commands); `make_arxiv.py` builds the
package to upload (`arxiv.tar.gz`).

- **Title**: Some Clauses Are More Equal Than Others: Graph Attention in a Learned Branching Heuristic for SAT
- **Authors**: Antonio Frangioni, Donato Meoli
- **Primary category**: cs.LG (Machine Learning)
- **Cross-lists**: cs.AI (Artificial Intelligence), cs.LO (Logic in Computer Science)
- **License**: CC BY 4.0 (all the figures are our own; the code in the repository stays Apache 2.0, as Graph-Q-SAT)
- **Comments**: 30 pages, 9 figures, 5 tables. Code, instances and logs:
  https://github.com/dmeoli/GATQSAT
- **ACM class**: I.2.6; I.2.8
- **MSC class, report number, journal reference, DOI**: none

**Abstract** (1574 characters of at most 1920):

We study the branching heuristic of a Conflict-Driven Clause Learning solver for Boolean Satisfiability when it is learned by reinforcement as in Graph-Q-SAT, i.e., by a graph network that reads the bipartite graph of the formula and is trained by Deep Q-Learning to reduce the number of decisions. Since the sum in the core block of that network treats alike all the clauses of a variable (and all the variables of a clause), we add to that block two edge-featured graph attention layers, which weight the neighbors by learned coefficients, and compare the resulting model (GAT-Q-SAT) with Graph-Q-SAT at matched training set and configuration, and with three controls that separate the attention from the added parameters and depth. On flat graph coloring the advantage of GAT-Q-SAT is larger on the larger graphs: near the training size it is mostly within the spread of the seeds, whereas on graphs 2.5 to 4 times larger the Median Relative Iteration Reduction (MRIR) of GAT-Q-SAT is higher than at the training size and that of Graph-Q-SAT eventually declines. The added depth accounts for part of this advantage (less so as the graphs grow), but none of the controls matches it. When training and test domains differ, GAT-Q-SAT often (but not always) appears the better of the two, while Graph-Q-SAT appears ahead on average when trained and tested on satisfiable random 3-SAT. Yet, the evidence rests on few runs (five seeds per main model on coloring, one run per training family on random formulas), and neither model is competitive with the solver in running time.
