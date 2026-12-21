# Statistics of the revision

The output of the options added to `paper_numbers.py`, run from the root
of the repository with the default baseline (`family`) and cap (500); the
outputs of the existing options (none, `--latex`, `--bootstrap`) are
unchanged byte for byte.

## Definitions

- **Bootstrap draws.** All the new bootstraps draw the indices in the order
  of `boot_delta` (seed 0, 10000 replicates), so that the 95% interval of a
  single family is the one printed by `--bootstrap`; the medians over the
  drawn instances are then computed for all the replicates at once.
- **`--joint`.** Two-way (crossed) bootstrap of a contrast averaged over a
  set of families: in every replicate the runs of each group are drawn once
  with replacement and kept for all the families (each run is evaluated on
  all of them), and the instances are drawn per family and shared by all the
  runs. The contrast is the mean over the families of the difference of the
  group means; (a), (b), (c) and the growth (b)-(a) come from the same
  replicates (one pass over the eight families). The permutation p is exact
  and one-sided, in the direction of the observed difference, over the run
  means across the families (count of the C(10,5) = 252 splits at least as
  extreme). The share closed by deep, (deep - Graph-Q-SAT) / (GAT-Q-SAT -
  Graph-Q-SAT), comes from one joint bootstrap of the three groups over the
  four families from 125 nodes, dropping the replicates whose gap is at most
  0.05.
- **`--multiplicity`.** A block is the families of one comparison in one
  table or figure: Table 2, each of the 8 comparisons of Table 3, Figure 6
  (per training family), Figure 5, Table 4 (per training family), each over
  its 8 colouring or 6 random families; the transfer panel is split into the
  11 informative SATLIB families (`dubois` and `pret`, where every run has
  MRIR 1, are not counted) and the 10 small-world levels, which the paper
  discusses in separate paragraphs. The Bonferroni interval has level
  1 - 0.05/m and comes from the same replicates as the 95% one.
- **`--sensitivity`.** The runs trained before the port are those not named
  `gqsat_*`; the sixth run of Graph-Q-SAT is
  `gqsat_graphqsat_retrain_not_in_paper`. In (iii) the statistic of a group
  is the geometric mean of the MRIR of its runs; the ratio is the exponential
  of the bootstrapped difference of the mean logs.
- **`--times`.** From `results/times/const`, pass 1 unless stated. An
  episode reaches the cap if its iterations exceed it; the decisions of the
  model are min(iterations, cap); a capped episode makes cap + 1 forward
  passes (the model is called once more at the step that hands over to
  VSIDS, `MiniSATEnv.step`), hence the second bound, median / 51. Pass 2 /
  pass 1 ratios are per instance; the speed factor of a job is the median of
  its per-instance ratios. The bootstrap of the time ratios on flat200-479
  draws, in every replicate, the five seeds of each model and the 100
  instances with replacement, the instances shared by all the runs, and
  forms each ratio from the means over the drawn seeds. The quantiles of the
  time are those of numpy (linear interpolation) over the 100 instances of
  each run, averaged over the five seeds.
- **`--families`.** The medians of Table 1, from the METADATA of each family
  (no restarts, then restarts).
- **`--port`.** Each log written before the port by a run trained before it
  against the log of the same evaluation on the new stack
  (`runs/<run>/reeval`); the earlier logs give only the ratio of the
  decisions of MiniSat without restarts to those of the model, without the
  instance, so the multisets of the ratios (to 9 decimals) are compared.
- **`--extra`.** (a) as `--sensitivity` (iii), on the log scale; (b) as
  `--joint` at the other caps; (c) the change of the gap from uf to uuf of
  the same size, the runs drawn once for the two families; (d) as
  `--multiplicity` on the transfer panel, with the 4 vs 4 runs trained after
  the port; (e) the instances drawn once for both caps and both groups; (f)
  the four runs whose validation log stops before the end of the training are
  `Dec08`, `Nov13`, `Dec23_14` and `Nov14`.
- **`--reeval`.** The logs of `results/reeval_cap500`, all at cap 500:
  `last/` holds every run at the checkpoint of the logs of the note (the
  colouring-trained runs on the eight colouring families, the
  random-trained ones on the six random families), `val/` the same
  evaluations at the checkpoint with the best validation MRIR
  (`results/val_ckpt.tsv`, files named `-val`), `val_cross/` the
  colouring-trained Graph-Q-SAT and GAT-Q-SAT (five seeds each) at that
  checkpoint on the six random families, `val_transfer/` the 20 runs
  trained on uf50-218 and uf100-430 at that checkpoint on the eight
  colouring families, and `ctrl_random/` the 20
  colouring-trained controls (wide, deep, attention aggregation, pool, five
  seeds each) on the six random families at their last checkpoint. (a)
  compares each log of `last/` with the log of the same evaluation that the
  note reads (`runs/<run>/reeval`): the MRIR against the `family` baseline,
  and the iterations of the model and the two MiniSat baselines instance by
  instance. (b) and (c) use the bootstraps of `--joint` (seed 0, 10000
  replicates, runs drawn once per replicate for all the families, instances
  per family): in (b) the contrasts of `--joint` on the `val/` logs, the
  means at val against those of the note, and, per training family of the
  random-trained runs and per random family, the difference of the means at
  val and at last with the interval of `--bootstrap` (the runs trained on
  uuf50-218 and uuf100-430 are one per model, so their intervals draw the
  instances only); in (c) the contrast over the six random families is the
  mean of the six differences of the group means, and p is the permutation
  test of `--joint` on the run means over the six. The colouring-trained
  pair on the random families at val is read as in `--sensitivity` (ii):
  the exact permutation test on the per-run MRIR of each family and on the
  run means over the six (C(10,5) = 252 splits, or C(8,4) = 70 with the runs
  trained after the port), with the joint contrast over the six. (d) The
  columns `decisions`, `conflicts` and `propagations` of a log are the
  counters of MiniSat in the episode of the model
  (`MiniSATEnv.solver_counters`, read at its end): the decisions of the
  model up to the cap and of VSIDS after it, and the conflicts and
  propagations of the whole episode. `results/minisat_counters` holds the
  same counters for MiniSat alone, with and without restarts, on the test
  instances of the 14 families (`minisat_counters.py`), whose steps equal
  the METADATA. On both sides `decisions` is the number of steps plus 1 on
  every satisfiable formula and equal to it on every unsatisfiable one, so
  the counters are of the same kind and no ratio is off by one. The measure
  is, per instance, the counter of MiniSat alone with the baseline of the
  MRIR (with restarts on colouring) over the counter of the episode of the
  model, the median over the instances, the mean over the runs; for the
  conflicts, which are 0 on many episodes of flat30-60 and flat50-115, both
  counts are increased by a pseudo-count, 1 unless stated (with 0/0 = 1 and
  c/0 = infinity instead the mean of a variant rises by up to 1.5 on
  flat50-115, 0.2 on flat125-301 and 0.08 from flat150-360 on). The logs are those of `last/`, since the
  logs of the note have no counters; (a) shows they give the same MRIR.
  Further at val, in (b): GAT-Q-SAT pool minus GAT-Q-SAT per family from
  125 nodes (interval of `--bootstrap`, permutation test on the per-run
  MRIR of the family) and over the four; the share closed by deep computed
  exactly as in `--joint` (the same function); the validation points at the
  maximum, `select_val_ckpt.py` taking the first step that reaches it; the
  four truncated validation logs (the ties are counted over the 54 runs of
  `RUNS`); GAT-Q-SAT minus Graph-Q-SAT with the sixth run of Graph-Q-SAT
  (`gqsat_graphqsat_retrain_not_in_paper`, whose validation points are the
  last rows of `results/val_curves.tsv` and `results/val_ckpt.tsv`, with
  its `val_set` written without the leading `../`, which no reader uses;
  `--extra` (f) reads only the runs of `RUNS`), as in `--sensitivity` (i)
  but at val; the random-trained runs on colouring at val against last,
  with the contrasts of `--joint`; and, for the runs trained on uf100-430,
  the difference without the GAT-Q-SAT run with a truncated validation log
  (`Nov13`) and with the runs trained after the port only, and with these
  4 vs 4 at the last checkpoint on uf250-1065 (cited in the paper). In (d) the
  conflicts are also given with pseudo-count 0 (0/0 = 1, c/0 infinite: no
  run median is infinite, but some replicates are, on flat30-60 and
  flat50-115, and the intervals of the contrasts that include those
  families come from the finite replicates, whose number left out is
  printed) and 5.

## Agreement with the referees' scripts

- `--joint`: with the family sets of `m1/stat/an3.py` and its seed, the
  intervals coincide to the third decimal (e.g., GAT-Q-SAT minus Graph-Q-SAT
  over all eight, +0.718 [+0.527, +0.911]); with seed 1 and 4000 replicates
  the growth reproduces `m1/design/trend.out` (+1.01 [+0.62, +1.42], +0.48
  [+0.07, +0.86], +0.53 [+0.14, +0.98], +0.03 [-0.31, +0.38]). The values
  printed here for (a) and (b) differ from an3's in the third decimal because
  they come from one pass over all eight families, so that (a), (b) and their
  difference share the replicates. The exact p and the run means coincide
  with `m1/stat/an2.out`. The shares agree with an2 (per family, seed 1) and
  an3 (125 minus 200: [-0.10, +1.31], 0.042 here [-0.09, +1.32], 0.043)
  within the Monte Carlo error, the draws being joint over the four
  families here.
- `--multiplicity`: the 95% and Bonferroni intervals coincide with
  `m1/stat/raw.out` (`an.py`) on every block but the transfer panel, which
  an.py takes as one block of 21 (m = 21) where here it is two (m = 11 and
  10); the "barely" bounds over the seeds coincide with `an3.out`.
- `--times`: the per-instance counts and the counts below MiniSat alone
  coincide with `m1/time/boot.py` (43, 53 and 0 instances; 30/24/28 at cap
  10, 6/2/6 at cap 50, and 31/25/28, 5/1/5 in pass 2); the pass-to-pass
  quantiles with `m1/time/an.py` and `an2.py`, except that an.py counts 20
  medians off by more than 5% as |pass 2 / pass 1 - 1| (173 within), where
  here, as in the paper, the larger is divided by the smaller (172 within).
  The 95% intervals of `--multiplicity` coincide with those of `--bootstrap`
  on all its 129 rows.
- The bootstrap of the time ratios and the quantiles of `--times`, the counts
  of `--port` and every number of `--extra` coincide with those of the
  referees' scripts (`m2/time`, `m3/sd`) within the Monte Carlo error; (c)
  of `--extra` with `m3/sd/did.py`, which takes the runs trained on
  uf50-218.

## python paper_numbers.py --joint

```
baseline = family, cap 500, colouring-trained on colouring: two-way bootstrap (runs drawn once per replicate for all the families, instances per family), 10000 replicates, seed 0, 95% intervals
contrast: mean over the families of the difference of the group means; growth: (b) minus (a) in the same replicates
p: exact one-sided permutation test on the run means over the families (splits at least as extreme / C(10,5)); above: runs of the first group above all those of the second, and conversely

GAT-Q-SAT minus Graph-Q-SAT
  (a) <=100 nodes  +0.212  [+0.064, +0.379] *  p = 1/252 = 0.0040  above 5/5, 0/5  runs 2.44/2.49/2.51/2.53/2.66 vs 2.20/2.26/2.30/2.41/2.41
  (b) >=125 nodes  +1.223  [+0.856, +1.583] *  p = 1/252 = 0.0040  above 5/5, 0/5  runs 2.85/2.93/3.12/3.18/3.21 vs 1.55/1.60/1.82/2.06/2.14
  (c) all eight    +0.718  [+0.527, +0.911] *  p = 1/252 = 0.0040  above 5/5, 0/5  runs 2.69/2.71/2.81/2.83/2.92 vs 1.93/1.98/2.06/2.17/2.23
  growth (b)-(a)   +1.012  [+0.592, +1.409] *

GAT-Q-SAT minus Graph-Q-SAT deep
  (a) <=100 nodes  +0.179  [+0.006, +0.317] *  p = 2/252 = 0.0079  above 4/5, 0/5  runs 2.44/2.49/2.51/2.53/2.66 vs 2.22/2.28/2.37/2.41/2.45
  (b) >=125 nodes  +0.659  [+0.264, +0.957] *  p = 1/252 = 0.0040  above 5/5, 0/5  runs 2.85/2.93/3.12/3.18/3.21 vs 2.14/2.17/2.54/2.56/2.58
  (c) all eight    +0.419  [+0.197, +0.574] *  p = 1/252 = 0.0040  above 5/5, 0/5  runs 2.69/2.71/2.81/2.83/2.92 vs 2.21/2.31/2.40/2.46/2.48
  growth (b)-(a)   +0.479  [+0.067, +0.840] *

Graph-Q-SAT deep minus Graph-Q-SAT
  (a) <=100 nodes  +0.032  [-0.109, +0.229]    p = 75/252 = 0.2976  above 1/5, 0/5  runs 2.22/2.28/2.37/2.41/2.45 vs 2.20/2.26/2.30/2.41/2.41
  (b) >=125 nodes  +0.565  [+0.227, +0.986] *  p = 1/252 = 0.0040  above 5/5, 0/5  runs 2.14/2.17/2.54/2.56/2.58 vs 1.55/1.60/1.82/2.06/2.14
  (c) all eight    +0.299  [+0.134, +0.531] *  p = 2/252 = 0.0079  above 4/5, 0/5  runs 2.21/2.31/2.40/2.46/2.48 vs 1.93/1.98/2.06/2.17/2.23
  growth (b)-(a)   +0.533  [+0.114, +0.968] *

Graph-Q-SAT wide minus Graph-Q-SAT
  (a) <=100 nodes  +0.003  [-0.146, +0.162]    p = 119/252 = 0.4722  above 0/5, 2/5  runs 2.21/2.26/2.32/2.39/2.41 vs 2.20/2.26/2.30/2.41/2.41
  (b) >=125 nodes  +0.031  [-0.289, +0.383]    p = 108/252 = 0.4286  above 1/5, 0/5  runs 1.59/1.73/1.77/2.05/2.18 vs 1.55/1.60/1.82/2.06/2.14
  (c) all eight    +0.017  [-0.166, +0.220]    p = 102/252 = 0.4048  above 1/5, 0/5  runs 1.96/1.99/2.00/2.22/2.29 vs 1.93/1.98/2.06/2.17/2.23
  growth (b)-(a)   +0.028  [-0.313, +0.383]  

GAT-Q-SAT minus Graph-Q-SAT wide
  (a) <=100 nodes  +0.209  [+0.052, +0.376] *  p = 1/252 = 0.0040  above 5/5, 0/5  runs 2.44/2.49/2.51/2.53/2.66 vs 2.21/2.26/2.32/2.39/2.41
  (b) >=125 nodes  +1.192  [+0.819, +1.527] *  p = 1/252 = 0.0040  above 5/5, 0/5  runs 2.85/2.93/3.12/3.18/3.21 vs 1.59/1.73/1.77/2.05/2.18
  (c) all eight    +0.701  [+0.481, +0.900] *  p = 1/252 = 0.0040  above 5/5, 0/5  runs 2.69/2.71/2.81/2.83/2.92 vs 1.96/1.99/2.00/2.22/2.29
  growth (b)-(a)   +0.983  [+0.594, +1.323] *

Attention aggregation minus Graph-Q-SAT
  (a) <=100 nodes  -0.738  [-0.909, -0.529] *  p = 1/252 = 0.0040  above 0/5, 5/5  runs 1.38/1.53/1.57/1.59/1.81 vs 2.20/2.26/2.30/2.41/2.41
  (b) >=125 nodes  -1.234  [-1.530, -0.948] *  p = 1/252 = 0.0040  above 0/5, 5/5  runs 0.47/0.57/0.60/0.64/0.71 vs 1.55/1.60/1.82/2.06/2.14
  (c) all eight    -0.986  [-1.151, -0.802] *  p = 1/252 = 0.0040  above 0/5, 5/5  runs 0.99/1.03/1.05/1.11/1.26 vs 1.93/1.98/2.06/2.17/2.23
  growth (b)-(a)   -0.496  [-0.868, -0.171] *

GAT-Q-SAT pool minus GAT-Q-SAT
  (a) <=100 nodes  -0.371  [-0.983, +0.044]    p = 8/252 = 0.0317  above 0/5, 3/5  runs 0.95/2.43/2.44/2.48/2.49 vs 2.44/2.49/2.51/2.53/2.66
  (b) >=125 nodes  -0.744  [-1.689, -0.022] *  p = 5/252 = 0.0198  above 0/5, 3/5  runs 0.54/2.38/2.74/2.92/2.99 vs 2.85/2.93/3.12/3.18/3.21
  (c) all eight    -0.557  [-1.323, -0.022] *  p = 5/252 = 0.0198  above 0/5, 3/5  runs 0.74/2.40/2.59/2.70/2.74 vs 2.69/2.71/2.81/2.83/2.92
  growth (b)-(a)   -0.374  [-0.815, +0.060]  

share of the gap GAT-Q-SAT minus Graph-Q-SAT closed by Graph-Q-SAT deep: (deep - Graph-Q-SAT) / (GAT-Q-SAT - Graph-Q-SAT), the three groups in one two-way bootstrap over the four families from 125 nodes; replicates with a gap <= 0.05 are dropped
  flat125-301   0.68  [+0.25, +1.22]  (dropped 6)
  flat150-360   0.57  [+0.19, +1.07]  (dropped 0)
  flat175-417   0.40  [+0.01, +1.05]  (dropped 2)
  flat200-479   0.17  [-0.39, +0.64]  (dropped 2)
  mean of four  0.46  [+0.23, +0.76]  (dropped 0)
  flat125-301 minus flat200-479: +0.51  [-0.09, +1.32], share of replicates <= 0: 0.043
```

## python paper_numbers.py --multiplicity

```
baseline = family, 10000 replicates, seed 0. A block is the families of one comparison in one table or figure of the paper (8 colouring or 6 random families); the transfer panel is split into SATLIB (the 11 informative families: dubois and pret, with MRIR 1 for all the runs, are not counted) and small-world (10 levels).
Bonferroni: level 1 - 0.05/m for a block of m families; survives = the 95% interval excludes 0 and so does the Bonferroni one; NO = only the 95% one does

Table 2 - colouring-trained on colouring, cap 500: GAT-Q-SAT minus Graph-Q-SAT   [m = 8, Bonferroni level 0.9938]
  flat30-60             -0.01  [ -0.18,  +0.12]    [ -0.23,  +0.19]    
  flat50-115            +0.11  [ -0.07,  +0.31]    [ -0.15,  +0.40]    
  flat75-180            +0.43  [ +0.16,  +0.74] *  [ +0.03,  +0.91] *  survives
  flat100-239           +0.31  [ -0.10,  +0.82]    [ -0.30,  +1.06]    
  flat125-301           +1.08  [ +0.51,  +1.68] *  [ +0.31,  +1.96] *  survives
  flat150-360           +1.47  [ +0.85,  +2.04] *  [ +0.58,  +2.31] *  survives
  flat175-417           +1.21  [ +0.73,  +1.91] *  [ +0.48,  +2.27] *  survives
  flat200-479           +1.14  [ +0.46,  +1.79] *  [ +0.25,  +2.12] *  survives

Table 3 - colouring, cap 500: Graph-Q-SAT deep minus GAT-Q-SAT   [m = 8, Bonferroni level 0.9938]
  flat30-60             -0.08  [ -0.22,  +0.10]    [ -0.29,  +0.18]    
  flat50-115            -0.19  [ -0.33,  +0.02]    [ -0.41,  +0.10]    
  flat75-180            -0.15  [ -0.47,  +0.12]    [ -0.64,  +0.26]    
  flat100-239           -0.30  [ -0.69,  +0.16]    [ -0.89,  +0.39]    
  flat125-301           -0.34  [ -0.90,  +0.17]    [ -1.17,  +0.41]    
  flat150-360           -0.63  [ -1.18,  +0.08]    [ -1.47,  +0.35]    
  flat175-417           -0.72  [ -1.29,  +0.08]    [ -1.59,  +0.41]    
  flat200-479           -0.94  [ -1.71,  -0.27] *  [ -2.02,  -0.00] *  survives

Table 3 - colouring, cap 500: Graph-Q-SAT deep minus Graph-Q-SAT   [m = 8, Bonferroni level 0.9938]
  flat30-60             -0.09  [ -0.24,  +0.07]    [ -0.30,  +0.15]    
  flat50-115            -0.07  [ -0.23,  +0.15]    [ -0.33,  +0.22]    
  flat75-180            +0.28  [ -0.06,  +0.60]    [ -0.21,  +0.77]    
  flat100-239           +0.01  [ -0.37,  +0.59]    [ -0.57,  +0.86]    
  flat125-301           +0.73  [ +0.19,  +1.32] *  [ +0.01,  +1.58] *  survives
  flat150-360           +0.84  [ +0.18,  +1.61] *  [ -0.09,  +1.90]    NO
  flat175-417           +0.49  [ +0.03,  +1.41] *  [ -0.22,  +1.77]    NO
  flat200-479           +0.19  [ -0.29,  +0.62]    [ -0.43,  +0.87]    

Table 3 - colouring, cap 500: Graph-Q-SAT wide minus GAT-Q-SAT   [m = 8, Bonferroni level 0.9938]
  flat30-60             -0.06  [ -0.18,  +0.11]    [ -0.24,  +0.17]    
  flat50-115            -0.03  [ -0.29,  +0.15]    [ -0.38,  +0.23]    
  flat75-180            -0.31  [ -0.67,  +0.02]    [ -0.84,  +0.16]    
  flat100-239           -0.43  [ -0.90,  +0.02]    [ -1.14,  +0.21]    
  flat125-301           -1.14  [ -1.72,  -0.61] *  [ -2.00,  -0.41] *  survives
  flat150-360           -1.59  [ -2.13,  -1.00] *  [ -2.36,  -0.77] *  survives
  flat175-417           -1.10  [ -1.75,  -0.60] *  [ -2.09,  -0.40] *  survives
  flat200-479           -0.94  [ -1.68,  -0.12] *  [ -2.02,  +0.20]    NO

Table 3 - colouring, cap 500: Graph-Q-SAT wide minus Graph-Q-SAT   [m = 8, Bonferroni level 0.9938]
  flat30-60             -0.07  [ -0.20,  +0.07]    [ -0.26,  +0.13]    
  flat50-115            +0.08  [ -0.14,  +0.24]    [ -0.23,  +0.33]    
  flat75-180            +0.11  [ -0.20,  +0.42]    [ -0.32,  +0.59]    
  flat100-239           -0.12  [ -0.48,  +0.33]    [ -0.66,  +0.51]    
  flat125-301           -0.06  [ -0.50,  +0.36]    [ -0.69,  +0.55]    
  flat150-360           -0.12  [ -0.68,  +0.45]    [ -0.92,  +0.67]    
  flat175-417           +0.11  [ -0.29,  +0.55]    [ -0.48,  +0.72]    
  flat200-479           +0.20  [ -0.25,  +0.76]    [ -0.44,  +1.03]    

Table 3 - colouring, cap 500: Attention aggregation minus GAT-Q-SAT   [m = 8, Bonferroni level 0.9938]
  flat30-60             -0.26  [ -0.42,  -0.05] *  [ -0.49,  +0.02]    NO
  flat50-115            -0.46  [ -0.70,  -0.21] *  [ -0.81,  -0.11] *  survives
  flat75-180            -1.22  [ -1.64,  -0.86] *  [ -1.86,  -0.72] *  survives
  flat100-239           -1.86  [ -2.39,  -1.35] *  [ -2.63,  -1.19] *  survives
  flat125-301           -2.75  [ -3.38,  -2.12] *  [ -3.67,  -1.85] *  survives
  flat150-360           -2.85  [ -3.36,  -2.29] *  [ -3.59,  -2.08] *  survives
  flat175-417           -2.32  [ -2.98,  -1.91] *  [ -3.34,  -1.73] *  survives
  flat200-479           -1.90  [ -2.61,  -1.21] *  [ -2.94,  -1.04] *  survives

Table 3 - colouring, cap 500: Attention aggregation minus Graph-Q-SAT   [m = 8, Bonferroni level 0.9938]
  flat30-60             -0.26  [ -0.43,  -0.09] *  [ -0.50,  -0.02] *  survives
  flat50-115            -0.35  [ -0.59,  -0.10] *  [ -0.71,  -0.01] *  survives
  flat75-180            -0.79  [ -1.16,  -0.42] *  [ -1.33,  -0.28] *  survives
  flat100-239           -1.55  [ -1.95,  -1.05] *  [ -2.15,  -0.86] *  survives
  flat125-301           -1.68  [ -2.17,  -1.13] *  [ -2.39,  -0.93] *  survives
  flat150-360           -1.39  [ -1.95,  -0.88] *  [ -2.21,  -0.70] *  survives
  flat175-417           -1.11  [ -1.51,  -0.75] *  [ -1.73,  -0.63] *  survives
  flat200-479           -0.76  [ -1.07,  -0.47] *  [ -1.22,  -0.35] *  survives

Table 3 - colouring, cap 500: GAT-Q-SAT pool minus GAT-Q-SAT   [m = 8, Bonferroni level 0.9938]
  flat30-60             -0.07  [ -0.18,  +0.10]    [ -0.25,  +0.16]    
  flat50-115            -0.33  [ -0.96,  +0.12]    [ -1.22,  +0.20]    
  flat75-180            -0.46  [ -1.40,  +0.16]    [ -1.83,  +0.30]    
  flat100-239           -0.63  [ -1.64,  +0.16]    [ -2.07,  +0.39]    
  flat125-301           -0.64  [ -1.99,  +0.36]    [ -2.55,  +0.66]    
  flat150-360           -1.02  [ -2.12,  -0.07] *  [ -2.62,  +0.22]    NO
  flat175-417           -0.75  [ -1.71,  +0.03]    [ -2.09,  +0.34]    
  flat200-479           -0.58  [ -1.39,  +0.34]    [ -1.77,  +0.68]    

Table 3 - colouring, cap 500: GAT-Q-SAT pool minus Graph-Q-SAT   [m = 8, Bonferroni level 0.9938]
  flat30-60             -0.07  [ -0.21,  +0.07]    [ -0.27,  +0.12]    
  flat50-115            -0.21  [ -0.83,  +0.25]    [ -1.13,  +0.34]    
  flat75-180            -0.03  [ -0.97,  +0.63]    [ -1.36,  +0.79]    
  flat100-239           -0.32  [ -1.30,  +0.55]    [ -1.65,  +0.85]    
  flat125-301           +0.44  [ -0.91,  +1.51]    [ -1.43,  +1.86]    
  flat150-360           +0.45  [ -0.69,  +1.43]    [ -1.22,  +1.80]    
  flat175-417           +0.47  [ -0.37,  +1.31]    [ -0.76,  +1.60]    
  flat200-479           +0.56  [ -0.11,  +1.38]    [ -0.37,  +1.67]    

Figure 6 - trained on uf50-218, on colouring, cap 500: GAT-Q-SAT minus Graph-Q-SAT   [m = 8, Bonferroni level 0.9938]
  flat30-60             +0.63  [ +0.07,  +1.22] *  [ -0.12,  +1.46]    NO
  flat50-115            +0.45  [ -0.24,  +1.16]    [ -0.47,  +1.42]    
  flat75-180            +0.47  [ -0.43,  +1.37]    [ -0.76,  +1.67]    
  flat100-239           +0.41  [ -0.53,  +1.29]    [ -0.87,  +1.62]    
  flat125-301           +0.56  [ -0.40,  +1.38]    [ -0.75,  +1.72]    
  flat150-360           +0.35  [ -0.29,  +0.99]    [ -0.56,  +1.21]    
  flat175-417           +0.40  [ -0.02,  +0.86]    [ -0.16,  +1.06]    
  flat200-479           +0.14  [ -0.22,  +0.48]    [ -0.36,  +0.62]    

Figure 6 - trained on uf100-430, on colouring, cap 500: GAT-Q-SAT minus Graph-Q-SAT   [m = 8, Bonferroni level 0.9938]
  flat30-60             +1.13  [ +0.86,  +1.39] *  [ +0.76,  +1.47] *  survives
  flat50-115            +0.84  [ +0.49,  +1.17] *  [ +0.35,  +1.30] *  survives
  flat75-180            +0.63  [ +0.27,  +1.02] *  [ +0.14,  +1.18] *  survives
  flat100-239           +0.42  [ +0.12,  +0.77] *  [ +0.05,  +0.92] *  survives
  flat125-301           +0.20  [ -0.00,  +0.42]    [ -0.05,  +0.55]    
  flat150-360           +0.05  [ -0.08,  +0.22]    [ -0.12,  +0.30]    
  flat175-417           +0.08  [ -0.09,  +0.24]    [ -0.13,  +0.30]    
  flat200-479           +0.00  [ -0.20,  +0.21]    [ -0.28,  +0.29]    

Figure 5 - colouring-trained on random 3-SAT, cap 500: GAT-Q-SAT minus Graph-Q-SAT   [m = 6, Bonferroni level 0.9917]
  uf50-218              +0.77  [ +0.42,  +1.12] *  [ +0.30,  +1.23] *  survives
  uf100-430             +0.68  [ +0.35,  +1.04] *  [ +0.23,  +1.17] *  survives
  uf250-1065            +0.53  [ +0.25,  +0.87] *  [ +0.14,  +0.99] *  survives
  uuf50-218             +0.95  [ +0.42,  +1.42] *  [ +0.24,  +1.56] *  survives
  uuf100-430            +0.56  [ +0.19,  +0.97] *  [ +0.08,  +1.11] *  survives
  uuf250-1065           +0.33  [ +0.07,  +0.66] *  [ +0.01,  +0.80] *  survives

Table 4 - trained on uf50-218, cap 500: GAT-Q-SAT minus Graph-Q-SAT   [m = 6, Bonferroni level 0.9917]
  uf50-218              +0.03  [ -0.30,  +0.30]    [ -0.46,  +0.41]    
  uf100-430             -0.05  [ -0.81,  +0.54]    [ -1.16,  +0.80]    
  uf250-1065            -1.03  [ -3.01,  +0.46]    [ -4.07,  +0.94]    
  uuf50-218             +0.35  [ +0.14,  +0.57] *  [ +0.06,  +0.64] *  survives
  uuf100-430            +0.49  [ +0.11,  +0.88] *  [ -0.00,  +1.01]    NO
  uuf250-1065           +0.11  [ +0.00,  +0.22] *  [ -0.04,  +0.26]    NO

Table 4 - trained on uf100-430, cap 500: GAT-Q-SAT minus Graph-Q-SAT   [m = 6, Bonferroni level 0.9917]
  uf50-218              -0.26  [ -0.64,  +0.25]    [ -0.75,  +0.41]    
  uf100-430             -0.20  [ -0.71,  +0.37]    [ -0.88,  +0.65]    
  uf250-1065            -2.48  [ -5.36,  -0.34] *  [ -6.53,  +0.19]    NO
  uuf50-218             -0.05  [ -0.48,  +0.47]    [ -0.58,  +0.65]    
  uuf100-430            +0.03  [ -0.22,  +0.35]    [ -0.29,  +0.48]    
  uuf250-1065           -0.02  [ -0.45,  +0.38]    [ -0.60,  +0.48]    

Figures 7 and 8 - colouring-trained on SATLIB families, cap 200: GAT-Q-SAT minus Graph-Q-SAT   [m = 11, Bonferroni level 0.9955]
  aim                   +0.79  [ +0.20,  +1.59] *  [ +0.02,  +1.98] *  survives
  jnh                   +0.29  [ -0.17,  +0.77]    [ -0.40,  +1.00]    
  dubois                +0.00  [ +0.00,  +0.00]    (not counted)
  pret                  +0.00  [ +0.00,  +0.00]    (not counted)
  pigeon-hole           +0.15  [ +0.00,  +0.33] *  [ -0.07,  +0.41]    NO
  parity                +0.12  [ -0.56,  +0.47]    [ -0.95,  +0.81]    
  ais                   +1.00  [ +0.10,  +2.60] *  [ -0.05,  +3.47]    NO
  inductive-inference   -0.03  [ -0.55,  +0.43]    [ -0.97,  +0.72]    
  circuit               +0.00  [ -0.26,  +0.17]    [ -0.54,  +0.34]    
  beijing               +0.04  [ -1.15,  +2.53]    [ -5.20,  +6.14]    
  hanoi                 -0.46  [ -1.40,  +0.22]    [ -1.84,  +0.37]    
  planning              +0.68  [ -0.38,  +1.70]    [ -1.10,  +2.29]    
  quasigroup            +0.23  [ -0.13,  +0.67]    [ -0.31,  +0.92]    

Figures 7 and 8 - colouring-trained on small-world levels, cap 200: GAT-Q-SAT minus Graph-Q-SAT   [m = 10, Bonferroni level 0.9950]
  sw-lp0                -1.15  [ -2.12,  -0.07] *  [ -2.44,  +0.39]    NO
  sw-lp1                -0.94  [ -1.79,  +0.03]    [ -2.05,  +0.44]    
  sw-lp2                -0.29  [ -0.99,  +0.46]    [ -1.31,  +0.84]    
  sw-lp3                +0.14  [ -0.04,  +0.33]    [ -0.21,  +0.56]    
  sw-lp4                -0.02  [ -0.15,  +0.18]    [ -0.23,  +0.37]    
  sw-lp5                +0.04  [ -0.12,  +0.20]    [ -0.24,  +0.33]    
  sw-lp6                -0.03  [ -0.48,  +0.17]    [ -1.10,  +0.34]    
  sw-lp7                -0.00  [ -0.04,  +0.05]    [ -0.06,  +0.09]    
  sw-lp8                +0.00  [ -0.05,  +0.03]    [ -0.09,  +0.04]    
  sw-p0                 +0.00  [ -0.04,  +0.04]    [ -0.06,  +0.06]    

intervals excluding 0: 49 at 95%, of which 37 also at the Bonferroni level

bounds within 0.05 of 0 with seed 0 (within 0.01: "barely" in the paper): the 95% bounds over the bootstrap seeds 0-9
  Table 3 - colouring, cap 500: Graph-Q-SAT deep minus GAT-Q-SAT, flat50-115: low -0.3331 to -0.3236, high +0.0207 to +0.0272, 0 excluded with 0 of 10 seeds
  Table 3 - colouring, cap 500: Graph-Q-SAT deep minus Graph-Q-SAT, flat175-417: low +0.0028 to +0.0320, high +1.3832 to +1.4184, 0 excluded with 10 of 10 seeds
  Table 3 - colouring, cap 500: Graph-Q-SAT wide minus GAT-Q-SAT, flat75-180: low -0.6791 to -0.6602, high +0.0128 to +0.0239, 0 excluded with 0 of 10 seeds
  Table 3 - colouring, cap 500: Graph-Q-SAT wide minus GAT-Q-SAT, flat100-239: low -0.9115 to -0.8865, high -0.0068 to +0.0211, 0 excluded with 2 of 10 seeds
  Table 3 - colouring, cap 500: GAT-Q-SAT pool minus GAT-Q-SAT, flat175-417: low -1.7357 to -1.6889, high +0.0038 to +0.0303, 0 excluded with 0 of 10 seeds
  Figure 6 - trained on uf50-218, on colouring, cap 500: GAT-Q-SAT minus Graph-Q-SAT, flat175-417: low -0.0283 to -0.0103, high +0.8434 to +0.8591, 0 excluded with 0 of 10 seeds
  Figure 6 - trained on uf100-430, on colouring, cap 500: GAT-Q-SAT minus Graph-Q-SAT, flat125-301: low -0.0026 to +0.0018, high +0.4185 to +0.4269, 0 excluded with 7 of 10 seeds
  Table 4 - trained on uf50-218, cap 500: GAT-Q-SAT minus Graph-Q-SAT, uuf250-1065: low -0.0012 to +0.0049, high +0.2223 to +0.2258, 0 excluded with 7 of 10 seeds
  Figures 7 and 8 - colouring-trained on SATLIB families, cap 200: GAT-Q-SAT minus Graph-Q-SAT, pigeon-hole: low -0.0028 to +0.0038, high +0.3218 to +0.3280, 0 excluded with 4 of 10 seeds
  Figures 7 and 8 - colouring-trained on small-world levels, cap 200: GAT-Q-SAT minus Graph-Q-SAT, sw-lp1: low -1.7884 to -1.7505, high +0.0107 to +0.0553, 0 excluded with 0 of 10 seeds
  Figures 7 and 8 - colouring-trained on small-world levels, cap 200: GAT-Q-SAT minus Graph-Q-SAT, sw-lp3: low -0.0414 to -0.0318, high +0.3256 to +0.3394, 0 excluded with 0 of 10 seeds
  Figures 7 and 8 - colouring-trained on small-world levels, cap 200: GAT-Q-SAT minus Graph-Q-SAT, sw-lp7: low -0.0419 to -0.0398, high +0.0497 to +0.0530, 0 excluded with 0 of 10 seeds
  Figures 7 and 8 - colouring-trained on small-world levels, cap 200: GAT-Q-SAT minus Graph-Q-SAT, sw-lp8: low -0.0479 to -0.0436, high +0.0272 to +0.0280, 0 excluded with 0 of 10 seeds
  Figures 7 and 8 - colouring-trained on small-world levels, cap 200: GAT-Q-SAT minus Graph-Q-SAT, sw-p0: low -0.0394 to -0.0371, high +0.0422 to +0.0444, 0 excluded with 0 of 10 seeds
```

## python paper_numbers.py --sensitivity

```
baseline = family, cap 500, 10000 replicates, seed 0, 95% intervals; each row: runs and mean of GAT-Q-SAT | runs and mean of Graph-Q-SAT | difference [interval]

(i) colouring-trained on colouring
as in the paper (5 vs 5)
  flat30-60         2.00/2.00/2.00/1.83/1.80  1.93 |           1.83/2.00/1.83/2.00/2.00  1.93 |  -0.01 [ -0.18,  +0.12]   overlap
  flat50-115        2.25/2.33/2.29/2.27/2.17  2.26 |           2.18/2.20/2.12/2.18/2.05  2.15 |  +0.11 [ -0.07,  +0.31]   overlap
  flat75-180        2.94/2.72/3.03/2.90/2.82  2.88 |           2.37/2.57/2.35/2.42/2.57  2.45 |  +0.43 [ +0.16,  +0.74] * disjoint
  flat100-239       2.76/3.08/3.33/3.04/2.97  3.04 |           2.64/2.87/2.49/2.60/3.03  2.73 |  +0.31 [ -0.10,  +0.82]   overlap
  flat125-301       3.09/3.57/3.46/3.52/3.82  3.49 |           2.43/2.82/2.67/2.05/2.11  2.42 |  +1.08 [ +0.51,  +1.68] * disjoint
  flat150-360       3.40/3.59/3.83/3.27/3.44  3.50 |           1.74/2.18/2.65/2.00/1.61  2.04 |  +1.47 [ +0.85,  +2.04] * disjoint
  flat175-417       2.59/2.54/2.88/2.98/2.93  2.78 |           1.17/1.77/1.80/1.77/1.34  1.57 |  +1.21 [ +0.73,  +1.91] * disjoint
  flat200-479       2.64/1.68/2.56/2.70/2.66  2.45 |           1.05/1.48/1.44/1.48/1.11  1.31 |  +1.14 [ +0.46,  +1.79] * disjoint
  (a) <=100 nodes  +0.212  [+0.064, +0.379] *  p = 1/252 = 0.0040  above 5/5, 0/5  runs 2.44/2.49/2.51/2.53/2.66 vs 2.20/2.26/2.30/2.41/2.41
  (b) >=125 nodes  +1.223  [+0.856, +1.583] *  p = 1/252 = 0.0040  above 5/5, 0/5  runs 2.85/2.93/3.12/3.18/3.21 vs 1.55/1.60/1.82/2.06/2.14
  (c) all eight    +0.718  [+0.527, +0.911] *  p = 1/252 = 0.0040  above 5/5, 0/5  runs 2.69/2.71/2.81/2.83/2.92 vs 1.93/1.98/2.06/2.17/2.23
  growth (b)-(a)   +1.012  [+0.592, +1.409] *
only the runs trained after the port (4 vs 4)
  flat30-60              2.00/2.00/1.83/1.80  1.91 |                2.00/1.83/2.00/2.00  1.96 |  -0.05 [ -0.21,  +0.12]   overlap
  flat50-115             2.33/2.29/2.27/2.17  2.26 |                2.20/2.12/2.18/2.05  2.14 |  +0.13 [ -0.09,  +0.33]   overlap
  flat75-180             2.72/3.03/2.90/2.82  2.87 |                2.57/2.35/2.42/2.57  2.47 |  +0.39 [ +0.08,  +0.72] * disjoint
  flat100-239            3.08/3.33/3.04/2.97  3.11 |                2.87/2.49/2.60/3.03  2.75 |  +0.36 [ -0.11,  +0.90]   overlap
  flat125-301            3.57/3.46/3.52/3.82  3.59 |                2.82/2.67/2.05/2.11  2.41 |  +1.18 [ +0.53,  +1.80] * disjoint
  flat150-360            3.59/3.83/3.27/3.44  3.53 |                2.18/2.65/2.00/1.61  2.11 |  +1.42 [ +0.74,  +2.05] * disjoint
  flat175-417            2.54/2.88/2.98/2.93  2.83 |                1.77/1.80/1.77/1.34  1.67 |  +1.16 [ +0.64,  +1.93] * disjoint
  flat200-479            1.68/2.56/2.70/2.66  2.40 |                1.48/1.44/1.48/1.11  1.38 |  +1.02 [ +0.36,  +1.76] * disjoint
  (a) <=100 nodes  +0.207  [+0.037, +0.391] *  p = 1/70 = 0.0143  above 4/4, 0/4  runs 2.44/2.51/2.53/2.66 vs 2.20/2.30/2.41/2.41
  (b) >=125 nodes  +1.197  [+0.815, +1.587] *  p = 1/70 = 0.0143  above 4/4, 0/4  runs 2.85/3.12/3.18/3.21 vs 1.55/1.82/2.06/2.14
  (c) all eight    +0.702  [+0.507, +0.905] *  p = 1/70 = 0.0143  above 4/4, 0/4  runs 2.69/2.81/2.83/2.92 vs 1.98/2.06/2.17/2.23
  growth (b)-(a)   +0.990  [+0.544, +1.445] *
the sixth run of Graph-Q-SAT added (5 vs 6)
  flat30-60         2.00/2.00/2.00/1.83/1.80  1.93 |      1.83/2.00/1.83/2.00/2.00/1.93  1.93 |  -0.01 [ -0.17,  +0.12]   overlap
  flat50-115        2.25/2.33/2.29/2.27/2.17  2.26 |      2.18/2.20/2.12/2.18/2.05/2.29  2.17 |  +0.09 [ -0.10,  +0.28]   overlap
  flat75-180        2.94/2.72/3.03/2.90/2.82  2.88 |      2.37/2.57/2.35/2.42/2.57/2.73  2.50 |  +0.38 [ +0.09,  +0.69] * overlap
  flat100-239       2.76/3.08/3.33/3.04/2.97  3.04 |      2.64/2.87/2.49/2.60/3.03/3.43  2.84 |  +0.19 [ -0.28,  +0.71]   overlap
  flat125-301       3.09/3.57/3.46/3.52/3.82  3.49 |      2.43/2.82/2.67/2.05/2.11/2.54  2.44 |  +1.06 [ +0.48,  +1.62] * disjoint
  flat150-360       3.40/3.59/3.83/3.27/3.44  3.50 |      1.74/2.18/2.65/2.00/1.61/2.44  2.10 |  +1.40 [ +0.80,  +1.97] * disjoint
  flat175-417       2.59/2.54/2.88/2.98/2.93  2.78 |      1.17/1.77/1.80/1.77/1.34/1.76  1.60 |  +1.18 [ +0.70,  +1.86] * disjoint
  flat200-479       2.64/1.68/2.56/2.70/2.66  2.45 |      1.05/1.48/1.44/1.48/1.11/1.11  1.28 |  +1.17 [ +0.49,  +1.83] * disjoint
  (a) <=100 nodes  +0.165  [-0.015, +0.344]    p = 13/462 = 0.0281  above 1/5, 0/6  runs 2.44/2.49/2.51/2.53/2.66 vs 2.20/2.26/2.30/2.41/2.41/2.59
  (b) >=125 nodes  +1.202  [+0.854, +1.543] *  p = 1/462 = 0.0022  above 5/5, 0/6  runs 2.85/2.93/3.12/3.18/3.21 vs 1.55/1.60/1.82/1.96/2.06/2.14
  (c) all eight    +0.684  [+0.486, +0.878] *  p = 1/462 = 0.0022  above 5/5, 0/6  runs 2.69/2.71/2.81/2.83/2.92 vs 1.93/1.98/2.06/2.17/2.23/2.28
  growth (b)-(a)   +1.037  [+0.650, +1.416] *

(ii) colouring-trained on random 3-SAT
as in the paper (5 vs 5)
  uf50-218          1.10/1.48/1.63/1.48/1.09  1.36 |           1.09/0.44/0.28/0.62/0.51  0.59 |  +0.77 [ +0.42,  +1.12] * overlap
  uf100-430         0.70/1.26/1.48/1.17/0.63  1.05 |           0.60/0.27/0.29/0.38/0.29  0.37 |  +0.68 [ +0.35,  +1.04] * disjoint
  uf250-1065        1.27/1.49/1.50/1.47/1.57  1.46 |           1.20/0.78/1.00/0.75/0.94  0.93 |  +0.53 [ +0.25,  +0.87] * disjoint
  uuf50-218         1.22/1.58/2.10/1.84/1.22  1.59 |           1.51/0.52/0.40/0.22/0.55  0.64 |  +0.95 [ +0.42,  +1.42] * overlap
  uuf100-430        0.96/0.99/1.77/1.60/0.83  1.23 |           1.09/0.58/0.61/0.40/0.66  0.67 |  +0.56 [ +0.19,  +0.97] * overlap
  uuf250-1065       1.37/1.22/1.49/1.49/1.31  1.37 |           1.37/1.07/1.15/0.44/1.19  1.04 |  +0.33 [ +0.07,  +0.66] * overlap
  run means over the six: 1.10/1.11/1.34/1.51/1.66 vs 0.47/0.61/0.62/0.69/1.15, p = 3/252 = 0.0119
only the runs trained after the port (4 vs 4)
  uf50-218               1.48/1.63/1.48/1.09  1.42 |                0.44/0.28/0.62/0.51  0.46 |  +0.96 [ +0.65,  +1.27] * disjoint
  uf100-430              1.26/1.48/1.17/0.63  1.13 |                0.27/0.29/0.38/0.29  0.31 |  +0.83 [ +0.48,  +1.19] * disjoint
  uf250-1065             1.49/1.50/1.47/1.57  1.51 |                0.78/1.00/0.75/0.94  0.87 |  +0.64 [ +0.39,  +0.96] * disjoint
  uuf50-218              1.58/2.10/1.84/1.22  1.69 |                0.52/0.40/0.22/0.55  0.42 |  +1.26 [ +0.92,  +1.61] * disjoint
  uuf100-430             0.99/1.77/1.60/0.83  1.30 |                0.58/0.61/0.40/0.66  0.56 |  +0.74 [ +0.34,  +1.17] * disjoint
  uuf250-1065            1.22/1.49/1.49/1.31  1.37 |                1.07/1.15/0.44/1.19  0.96 |  +0.41 [ +0.13,  +0.78] * disjoint
  run means over the six: 1.11/1.34/1.51/1.66 vs 0.47/0.61/0.62/0.69, p = 1/70 = 0.0143
  the two runs trained before the port: uf50-218 +0.01, uf100-430 +0.09, uf250-1065 +0.06, uuf50-218 -0.29, uuf100-430 -0.14, uuf250-1065 -0.00 (GAT-Q-SAT minus Graph-Q-SAT)

(iii) colouring-trained on colouring, geometric mean of the runs: geometric means, their ratio GAT-Q-SAT/Graph-Q-SAT [interval] and difference [interval]
  flat30-60     1.92  1.93  ratio  1.00 [ 0.91,  1.06]    difference  -0.01 [ -0.18,  +0.12]  
  flat50-115    2.26  2.15  ratio  1.05 [ 0.97,  1.15]    difference  +0.11 [ -0.07,  +0.31]  
  flat75-180    2.88  2.45  ratio  1.17 [ 1.06,  1.31] *  difference  +0.43 [ +0.16,  +0.74] *
  flat100-239   3.03  2.72  ratio  1.11 [ 0.97,  1.32]    difference  +0.31 [ -0.09,  +0.82]  
  flat125-301   3.49  2.40  ratio  1.45 [ 1.20,  1.77] *  difference  +1.09 [ +0.52,  +1.68] *
  flat150-360   3.50  2.01  ratio  1.75 [ 1.37,  2.23] *  difference  +1.49 [ +0.87,  +2.06] *
  flat175-417   2.78  1.55  ratio  1.79 [ 1.41,  2.47] *  difference  +1.23 [ +0.74,  +1.91] *
  flat200-479   2.41  1.30  ratio  1.86 [ 1.31,  2.48] *  difference  +1.11 [ +0.44,  +1.77] *
  over the sets of families (difference of the geometric means):
  (a) <=100 nodes  +0.212  [+0.066, +0.378] *
  (b) >=125 nodes  +1.231  [+0.858, +1.583] *
  (c) all eight    +0.722  [+0.530, +0.910] *
  growth (b)-(a)   +1.020  [+0.596, +1.413] *
```

## python paper_numbers.py --times

```
pass 1 unless stated; an episode reaches the cap if its iterations exceed it; the decisions of the model are min(iterations, cap); a capped episode makes cap + 1 forward passes (the last one only hands over to VSIDS)

flat200-479: MiniSat alone, median 0.0150 s (pass 2 0.0150)

Graph-Q-SAT, per seed (order of RUNS): median s / reaching the cap / decisions of the model / total s / total s per decision
  cap   50: medians 1.55/1.60/1.58/1.59/1.65; capped 95/96/90/91/95 (90 to 96); decisions mean 4854; total mean 155; per decision 0.0319 (seeds 0.0307 to 0.0329)
  cap  500: medians 17.05/12.87/11.45/15.57/15.77; capped 62/42/43/52/51 (42 to 62); decisions mean 34126; total mean 1170; per decision 0.0343 (seeds 0.0333 to 0.0354)
  cap 1000: medians 39.42/13.11/11.25/17.85/19.97; capped 53/25/20/34/32 (20 to 53); decisions mean 54777; total mean 2096; per decision 0.0383 (seeds 0.0351 to 0.0431)

GAT-Q-SAT, per seed (order of RUNS): median s / reaching the cap / decisions of the model / total s / total s per decision
  cap   50: medians 2.53/2.18/2.53/2.65/2.14; capped 85/89/82/88/86 (82 to 89); decisions mean 4742; total mean 227; per decision 0.0479 (seeds 0.0422 to 0.0530)
  cap  500: medians 8.15/12.57/12.44/7.28/6.71; capped 28/30/30/20/29 (20 to 30); decisions mean 24865; total mean 1316; per decision 0.0529 (seeds 0.0436 to 0.0565)
  cap 1000: medians 8.97/12.81/11.88/9.32/6.80; capped 15/14/14/5/20 (5 to 20); decisions mean 34467; total mean 2064; per decision 0.0599 (seeds 0.0558 to 0.0637)
cap 500: mean median Graph-Q-SAT / GAT-Q-SAT = 1.54; total per decision GAT-Q-SAT / Graph-Q-SAT = 1.54
cap 1000: mean median Graph-Q-SAT / GAT-Q-SAT = 2.04; total per decision GAT-Q-SAT / Graph-Q-SAT = 1.56
cap 1000 without the slowest seed of Graph-Q-SAT (39.42 s, the others 11.25 to 19.97): factor 1.56
Graph-Q-SAT: mean median at cap 1000 / at cap 50 = 12.7
GAT-Q-SAT: mean median at cap 1000 / at cap 50 = 4.1
Graph-Q-SAT, cap 50: highest rank by time of an uncapped episode (1 = fastest), per seed: [5, 4, 10, 11, 5]
Graph-Q-SAT, cap 500: lowest rank by time of a capped episode (1 = fastest), per seed: [39, 55, 56, 49, 50]
GAT-Q-SAT, cap 50: highest rank by time of an uncapped episode (1 = fastest), per seed: [18, 11, 18, 24, 14]
GAT-Q-SAT, cap 500: lowest rank by time of a capped episode (1 = fastest), per seed: [70, 70, 68, 78, 72]
GAT-Q-SAT, median at cap 500 and 1000 per seed, pass 1 | pass 2, and the larger over the smaller:
  Dec09_12-16-16_d4e65e7af705      8.15   8.97 (1.10) |   8.09   8.79 (1.09)
  gqsat_gatqsat                   12.57  12.81 (1.02) |  12.59  12.65 (1.00)
  gqsat_gatqsat_s3                12.44  11.88 (1.05) |  11.99  11.99 (1.00)
  gqsat_gatqsat_s4                 7.28   9.32 (1.28) |   8.72   9.34 (1.07)
  gqsat_gatqsat_s5                 6.71   6.80 (1.01) |   6.73   6.82 (1.01)
GAT-Q-SAT, the same episodes (ended before cap 500, same iterations at cap 1000) timed at caps 500 and 1000 within pass 1: q05 q50 q95 of the per-instance ratio, per seed
  Dec09_12-16-16_d4e65e7af705    0.998 1.091 1.165
  gqsat_gatqsat                  0.982 1.016 1.071
  gqsat_gatqsat_s3               0.928 0.949 0.979
  gqsat_gatqsat_s4               1.204 1.267 1.284
  gqsat_gatqsat_s5               0.977 1.016 1.058
Graph-Q-SAT MRIR per seed at caps 50/500/1000: 1.59/1.05/0.77; 1.76/1.48/1.47; 1.65/1.44/1.34; 1.62/1.48/1.23; 1.44/1.11/1.04; mean change 50->500 -0.30 (seeds -0.54/-0.28/-0.21/-0.14/-0.32), largest |change| 500->1000 0.28
GAT-Q-SAT MRIR per seed at caps 50/500/1000: 2.43/2.64/2.64; 1.99/1.68/1.62; 2.16/2.56/2.59; 2.09/2.70/2.70; 2.65/2.66/2.66; mean change 50->500 +0.19 (seeds 0.21/-0.31/0.40/0.61/0.02), largest |change| 500->1000 0.06
seed medians at caps 500 and 1000: 6.71 to 39.42 s, 446 to 2622 times MiniSat alone; at cap 50: 1.55 to 2.65 s, 103 to 177 times
Graph-Q-SAT, cap 50, bound on the cost of a decision in the median episode: median / 50 = 0.0309 to 0.0330 s (2.06 to 2.20 times MiniSat alone); median / 51 (T + 1 forward passes) = 0.0303 to 0.0324 s (2.02 to 2.15 times)
GAT-Q-SAT, cap 50, bound on the cost of a decision in the median episode: median / 50 = 0.0427 to 0.0531 s (2.84 to 3.53 times MiniSat alone); median / 51 (T + 1 forward passes) = 0.0419 to 0.0520 s (2.79 to 3.46 times)
every seed median on flat200-479 above MiniSat alone: True (30 evaluations)

flat200-479, instance by instance, the time of each instance averaged over the five seeds of each model:
  pass 1: cap 50: GAT-Q-SAT faster on 0/100, median ratio 1.49; cap 500: GAT-Q-SAT faster on 43/100, median ratio 1.10; cap 1000: GAT-Q-SAT faster on 53/100, median ratio 0.95
  pass 2: cap 50: GAT-Q-SAT faster on 0/100, median ratio 1.60; cap 500: GAT-Q-SAT faster on 41/100, median ratio 1.14; cap 1000: GAT-Q-SAT faster on 54/100, median ratio 0.94

flat200-479, two-way bootstrap of the time ratios (10000 replicates, seed 0, 95% intervals): the seeds of each model and the instances drawn with replacement, the instances shared by all the runs; medians = mean over the seeds of the median time, Graph-Q-SAT / GAT-Q-SAT; totals = mean over the seeds of the total time over the instances, GAT-Q-SAT / Graph-Q-SAT
  pass 1, cap   50: medians 0.66 [0.61, 0.72]; totals 1.47 [1.34, 1.60]
  pass 1, cap  500: medians 1.54 [1.03, 2.18]; totals 1.12 [0.92, 1.34]
  pass 1, cap 1000: medians 2.04 [1.13, 3.46]; totals 0.98 [0.76, 1.26]
  pass 2, cap   50: medians 0.62 [0.59, 0.64]; totals 1.57 [1.50, 1.65]
  pass 2, cap  500: medians 1.53 [1.03, 2.15]; totals 1.14 [0.96, 1.33]
  pass 2, cap 1000: medians 2.07 [1.14, 3.46]; totals 0.98 [0.76, 1.24]

flat200-479, quantiles of the time over the instances (s), each averaged over the seeds, and their ratio Graph-Q-SAT / GAT-Q-SAT: q10 q25 q50 q60 q75 q90
  pass 1, cap  500: Graph-Q-SAT  2.03  4.68 14.54 16.57 17.57 18.50 | GAT-Q-SAT  1.75  3.62  9.43 14.41 25.10 28.27 | ratio 1.16 1.29 1.54 1.15 0.70 0.65
  pass 1, cap 1000: Graph-Q-SAT  2.08  4.74 20.32 28.27 36.76 41.28 | GAT-Q-SAT  1.88  3.89  9.96 14.94 33.63 61.59 | ratio 1.11 1.22 2.04 1.89 1.09 0.67
  pass 2, cap  500: Graph-Q-SAT  2.08  4.74 14.71 16.77 17.79 18.75 | GAT-Q-SAT  1.78  3.75  9.62 14.76 25.69 29.12 | ratio 1.17 1.27 1.53 1.14 0.69 0.64
  pass 2, cap 1000: Graph-Q-SAT  2.11  4.78 20.57 28.36 37.03 41.79 | GAT-Q-SAT  1.88  3.89  9.92 15.05 33.61 61.63 | ratio 1.12 1.23 2.07 1.88 1.10 0.68

MiniSat alone, pass 2 / pass 1 of the median and of the total time over the instances:
  flat200-479  median 0.0150 / 0.0150 s, ratio 1.001; total 2.25 / 2.25 s, ratio 1.000
  uf250-1065   median 1.2467 / 1.2606 s, ratio 1.011; total 159.60 / 161.34 s, ratio 1.011
  uuf250-1065  median 3.8679 / 3.8707 s, ratio 1.001; total 399.73 / 400.06 s, ratio 1.001

the two passes (all the 193 evaluations of results/times/const):
  same iterations on every instance: 193 of 193; median pass 2 / pass 1 from 0.839 to 1.223 (larger over smaller at most 0.223), within 5% in 172 of 193
  per-instance pass 2 / pass 1 over all: q05 0.939 q25 0.986 q50 1.000 q75 1.015 q95 1.072
  per evaluation (speed factor of the job = median of its per-instance ratios): factor from 0.844 to 1.242 (q05 0.957, q95 1.048); q75/q25 within an evaluation median 1.021 (max 1.080), q95/q05 median 1.064 (max 1.226)
  per evaluation: q05 q25 q50 q75 q95 of the per-instance pass 2 / pass 1
    Dec21_01-59-59_6bed2aa9b612/uf250-1065-graphqsat-max10.tsv 0.957 0.993 1.016 1.044 1.115
    Dec21_01-59-59_6bed2aa9b612/uf250-1065-graphqsat-max1000.tsv 0.993 1.001 1.005 1.012 1.022
    Dec21_01-59-59_6bed2aa9b612/uf250-1065-graphqsat-max50.tsv 0.980 0.995 1.003 1.024 1.057
    Dec21_01-59-59_6bed2aa9b612/uf250-1065-graphqsat-max500.tsv 0.982 0.993 1.000 1.006 1.017
    Dec21_01-59-59_6bed2aa9b612/uuf250-1065-graphqsat-max10.tsv 0.986 0.997 1.003 1.011 1.026
    Dec21_01-59-59_6bed2aa9b612/uuf250-1065-graphqsat-max1000.tsv 0.995 1.001 1.004 1.009 1.022
    Dec21_01-59-59_6bed2aa9b612/uuf250-1065-graphqsat-max50.tsv 0.948 0.973 0.991 0.998 1.018
    Dec21_01-59-59_6bed2aa9b612/uuf250-1065-graphqsat-max500.tsv 0.980 0.991 0.999 1.004 1.016
    Dec23_01-48-54_90582559eea7/uf250-1065-graphqsat-max10.tsv 0.967 1.001 1.019 1.054 1.101
    Dec23_01-48-54_90582559eea7/uf250-1065-graphqsat-max1000.tsv 0.945 0.955 0.962 0.971 0.984
    Dec23_01-48-54_90582559eea7/uf250-1065-graphqsat-max50.tsv 0.839 0.899 0.926 0.950 0.980
    Dec23_01-48-54_90582559eea7/uf250-1065-graphqsat-max500.tsv 0.951 0.972 0.986 0.999 1.030
    Dec23_01-48-54_90582559eea7/uuf250-1065-graphqsat-max10.tsv 0.992 0.998 1.001 1.005 1.010
    Dec23_01-48-54_90582559eea7/uuf250-1065-graphqsat-max1000.tsv 1.027 1.035 1.042 1.049 1.057
    Dec23_01-48-54_90582559eea7/uuf250-1065-graphqsat-max50.tsv 0.958 0.976 0.985 0.991 1.000
    Dec23_01-48-54_90582559eea7/uuf250-1065-graphqsat-max500.tsv 0.979 0.994 1.002 1.017 1.043
    Nov12_14-06-54_c42e8ad320d8/uf250-1065-gatqsat-max10.tsv   0.917 0.966 0.999 1.031 1.110
    Nov12_14-06-54_c42e8ad320d8/uf250-1065-gatqsat-max1000.tsv 0.977 0.987 0.993 0.999 1.006
    Nov12_14-06-54_c42e8ad320d8/uf250-1065-gatqsat-max50.tsv   0.939 0.971 0.987 1.005 1.047
    Nov12_14-06-54_c42e8ad320d8/uf250-1065-gatqsat-max500.tsv  1.002 1.019 1.033 1.049 1.066
    Nov12_14-06-54_c42e8ad320d8/uuf250-1065-gatqsat-max10.tsv  0.976 0.990 1.003 1.012 1.028
    Nov12_14-06-54_c42e8ad320d8/uuf250-1065-gatqsat-max1000.tsv 0.987 0.994 0.999 1.002 1.007
    Nov12_14-06-54_c42e8ad320d8/uuf250-1065-gatqsat-max50.tsv  0.974 0.997 1.010 1.026 1.059
    Nov12_14-06-54_c42e8ad320d8/uuf250-1065-gatqsat-max500.tsv 0.971 0.985 0.993 1.002 1.013
    Nov13_03-55-51_c42e8ad320d8/uf250-1065-gatqsat-max10.tsv   0.946 0.991 1.004 1.025 1.075
    Nov13_03-55-51_c42e8ad320d8/uf250-1065-gatqsat-max1000.tsv 0.989 0.996 1.001 1.004 1.012
    Nov13_03-55-51_c42e8ad320d8/uf250-1065-gatqsat-max50.tsv   0.977 1.009 1.031 1.053 1.082
    Nov13_03-55-51_c42e8ad320d8/uf250-1065-gatqsat-max500.tsv  0.922 0.942 0.952 0.960 0.968
    Nov13_03-55-51_c42e8ad320d8/uuf250-1065-gatqsat-max10.tsv  0.965 0.985 0.996 1.001 1.013
    Nov13_03-55-51_c42e8ad320d8/uuf250-1065-gatqsat-max1000.tsv 0.991 0.994 0.998 1.001 1.005
    Nov13_03-55-51_c42e8ad320d8/uuf250-1065-gatqsat-max50.tsv  0.979 0.995 1.008 1.022 1.048
    Nov13_03-55-51_c42e8ad320d8/uuf250-1065-gatqsat-max500.tsv 1.188 1.206 1.223 1.239 1.259
    gqsat_gatqsat/flat200-479-gatqsat-max1000.tsv              0.947 0.984 0.996 1.006 1.025
    gqsat_gatqsat/flat200-479-gatqsat-max50.tsv                1.111 1.168 1.185 1.192 1.198
    gqsat_gatqsat/flat200-479-gatqsat-max500.tsv               0.970 0.995 1.005 1.013 1.053
    gqsat_gatqsat_s1/flat200-479-gatqsat-max1000.tsv           0.977 0.993 0.998 1.003 1.013
    gqsat_gatqsat_s1/flat200-479-gatqsat-max50.tsv             0.881 0.931 0.960 0.996 1.039
    gqsat_gatqsat_s1/flat200-479-gatqsat-max500.tsv            0.949 0.987 0.997 1.014 1.057
    gqsat_gatqsat_s3/flat200-479-gatqsat-max1000.tsv           0.990 0.999 1.004 1.010 1.020
    gqsat_gatqsat_s3/flat200-479-gatqsat-max50.tsv             0.963 1.016 1.050 1.069 1.131
    gqsat_gatqsat_s3/flat200-479-gatqsat-max500.tsv            0.881 0.930 0.967 0.977 1.002
    gqsat_gatqsat_s4/flat200-479-gatqsat-max1000.tsv           0.992 1.005 1.012 1.020 1.060
    gqsat_gatqsat_s4/flat200-479-gatqsat-max50.tsv             0.949 0.992 1.004 1.022 1.051
    gqsat_gatqsat_s4/flat200-479-gatqsat-max500.tsv            1.158 1.179 1.189 1.196 1.202
    gqsat_gatqsat_s5/flat200-479-gatqsat-max1000.tsv           0.987 1.000 1.006 1.016 1.033
    gqsat_gatqsat_s5/flat200-479-gatqsat-max50.tsv             1.165 1.201 1.242 1.253 1.263
    gqsat_gatqsat_s5/flat200-479-gatqsat-max500.tsv            0.956 0.991 1.008 1.016 1.059
    gqsat_gatqsat_uf100_s1/uf250-1065-gatqsat-max10.tsv        0.954 0.994 1.013 1.059 1.106
    gqsat_gatqsat_uf100_s1/uf250-1065-gatqsat-max1000.tsv      1.024 1.037 1.045 1.051 1.062
    gqsat_gatqsat_uf100_s1/uf250-1065-gatqsat-max50.tsv        0.920 0.963 0.982 1.013 1.049
    gqsat_gatqsat_uf100_s1/uf250-1065-gatqsat-max500.tsv       0.978 0.992 1.000 1.012 1.031
    gqsat_gatqsat_uf100_s1/uuf250-1065-gatqsat-max10.tsv       0.970 0.983 0.990 0.997 1.014
    gqsat_gatqsat_uf100_s1/uuf250-1065-gatqsat-max1000.tsv     0.979 0.987 0.992 0.999 1.008
    gqsat_gatqsat_uf100_s1/uuf250-1065-gatqsat-max50.tsv       0.960 0.990 1.001 1.017 1.050
    gqsat_gatqsat_uf100_s1/uuf250-1065-gatqsat-max500.tsv      0.940 0.968 0.978 0.989 1.003
    gqsat_gatqsat_uf100_s2/uf250-1065-gatqsat-max10.tsv        0.949 0.981 0.994 1.002 1.021
    gqsat_gatqsat_uf100_s2/uf250-1065-gatqsat-max1000.tsv      0.975 0.984 0.989 0.994 1.001
    gqsat_gatqsat_uf100_s2/uf250-1065-gatqsat-max50.tsv        1.017 1.037 1.059 1.090 1.137
    gqsat_gatqsat_uf100_s2/uf250-1065-gatqsat-max500.tsv       0.933 0.978 0.991 1.000 1.058
    gqsat_gatqsat_uf100_s2/uuf250-1065-gatqsat-max10.tsv       0.997 1.007 1.010 1.018 1.029
    gqsat_gatqsat_uf100_s2/uuf250-1065-gatqsat-max1000.tsv     0.986 0.997 1.002 1.005 1.010
    gqsat_gatqsat_uf100_s2/uuf250-1065-gatqsat-max50.tsv       0.957 0.987 1.000 1.015 1.037
    gqsat_gatqsat_uf100_s2/uuf250-1065-gatqsat-max500.tsv      1.008 1.042 1.052 1.061 1.076
    gqsat_gatqsat_uf100_s3/uf250-1065-gatqsat-max10.tsv        0.966 0.996 1.004 1.011 1.064
    gqsat_gatqsat_uf100_s3/uf250-1065-gatqsat-max1000.tsv      0.980 0.988 0.993 1.000 1.007
    gqsat_gatqsat_uf100_s3/uf250-1065-gatqsat-max50.tsv        1.016 1.032 1.056 1.087 1.145
    gqsat_gatqsat_uf100_s3/uf250-1065-gatqsat-max500.tsv       0.945 1.007 1.013 1.019 1.032
    gqsat_gatqsat_uf100_s3/uuf250-1065-gatqsat-max10.tsv       0.997 1.009 1.014 1.020 1.029
    gqsat_gatqsat_uf100_s3/uuf250-1065-gatqsat-max1000.tsv     1.000 1.008 1.013 1.024 1.050
    gqsat_gatqsat_uf100_s3/uuf250-1065-gatqsat-max50.tsv       0.988 1.000 1.008 1.018 1.032
    gqsat_gatqsat_uf100_s3/uuf250-1065-gatqsat-max500.tsv      0.939 0.967 0.992 0.999 1.007
    gqsat_gatqsat_uf100_s4/uf250-1065-gatqsat-max10.tsv        0.975 0.998 1.008 1.021 1.062
    gqsat_gatqsat_uf100_s4/uf250-1065-gatqsat-max1000.tsv      0.988 0.992 0.995 0.998 1.018
    gqsat_gatqsat_uf100_s4/uf250-1065-gatqsat-max50.tsv        0.978 0.994 1.009 1.034 1.059
    gqsat_gatqsat_uf100_s4/uf250-1065-gatqsat-max500.tsv       0.911 0.937 0.978 1.012 1.058
    gqsat_gatqsat_uf100_s4/uuf250-1065-gatqsat-max10.tsv       0.936 0.960 0.971 0.979 0.986
    gqsat_gatqsat_uf100_s4/uuf250-1065-gatqsat-max1000.tsv     0.984 0.996 1.003 1.010 1.024
    gqsat_gatqsat_uf100_s4/uuf250-1065-gatqsat-max50.tsv       0.942 0.960 0.974 0.982 0.992
    gqsat_gatqsat_uf100_s4/uuf250-1065-gatqsat-max500.tsv      0.814 0.844 0.869 0.898 0.948
    gqsat_gatqsat_uf50_s1/uf250-1065-gatqsat-max10.tsv         0.890 0.948 0.977 0.995 1.014
    gqsat_gatqsat_uf50_s1/uf250-1065-gatqsat-max1000.tsv       0.978 0.986 0.991 0.997 1.003
    gqsat_gatqsat_uf50_s1/uf250-1065-gatqsat-max50.tsv         0.946 0.989 1.007 1.027 1.062
    gqsat_gatqsat_uf50_s1/uf250-1065-gatqsat-max500.tsv        0.969 0.987 1.001 1.016 1.033
    gqsat_gatqsat_uf50_s1/uuf250-1065-gatqsat-max10.tsv        0.943 0.972 0.985 0.994 1.008
    gqsat_gatqsat_uf50_s1/uuf250-1065-gatqsat-max1000.tsv      0.939 0.948 0.952 0.955 0.960
    gqsat_gatqsat_uf50_s1/uuf250-1065-gatqsat-max50.tsv        0.955 0.975 0.992 1.014 1.036
    gqsat_gatqsat_uf50_s1/uuf250-1065-gatqsat-max500.tsv       1.027 1.045 1.053 1.061 1.074
    gqsat_gatqsat_uf50_s2/uf250-1065-gatqsat-max10.tsv         0.950 0.985 1.002 1.023 1.073
    gqsat_gatqsat_uf50_s2/uf250-1065-gatqsat-max1000.tsv       0.996 1.005 1.011 1.018 1.045
    gqsat_gatqsat_uf50_s2/uf250-1065-gatqsat-max50.tsv         0.897 0.948 0.978 1.000 1.038
    gqsat_gatqsat_uf50_s2/uf250-1065-gatqsat-max500.tsv        0.973 0.988 1.012 1.028 1.043
    gqsat_gatqsat_uf50_s2/uuf250-1065-gatqsat-max10.tsv        0.970 0.981 0.990 0.999 1.014
    gqsat_gatqsat_uf50_s2/uuf250-1065-gatqsat-max1000.tsv      0.989 0.998 1.000 1.003 1.006
    gqsat_gatqsat_uf50_s2/uuf250-1065-gatqsat-max50.tsv        0.941 0.969 0.989 1.011 1.034
    gqsat_gatqsat_uf50_s2/uuf250-1065-gatqsat-max500.tsv       0.987 0.995 1.005 1.015 1.025
    gqsat_gatqsat_uf50_s3/uf250-1065-gatqsat-max10.tsv         0.924 0.973 1.004 1.030 1.092
    gqsat_gatqsat_uf50_s3/uf250-1065-gatqsat-max1000.tsv       0.976 0.999 1.014 1.018 1.025
    gqsat_gatqsat_uf50_s3/uf250-1065-gatqsat-max50.tsv         0.954 1.001 1.033 1.072 1.170
    gqsat_gatqsat_uf50_s3/uf250-1065-gatqsat-max500.tsv        0.931 0.944 0.953 0.961 0.973
    gqsat_gatqsat_uf50_s3/uuf250-1065-gatqsat-max10.tsv        0.935 0.964 0.973 0.985 0.996
    gqsat_gatqsat_uf50_s3/uuf250-1065-gatqsat-max1000.tsv      0.973 0.981 0.988 0.995 1.004
    gqsat_gatqsat_uf50_s3/uuf250-1065-gatqsat-max50.tsv        0.957 0.986 1.017 1.054 1.087
    gqsat_gatqsat_uf50_s3/uuf250-1065-gatqsat-max500.tsv       0.955 1.009 1.021 1.031 1.058
    gqsat_gatqsat_uf50_s4/uf250-1065-gatqsat-max10.tsv         0.880 0.921 0.965 0.993 1.043
    gqsat_gatqsat_uf50_s4/uf250-1065-gatqsat-max1000.tsv       0.976 1.004 1.012 1.018 1.025
    gqsat_gatqsat_uf50_s4/uf250-1065-gatqsat-max50.tsv         0.949 0.983 1.015 1.045 1.091
    gqsat_gatqsat_uf50_s4/uf250-1065-gatqsat-max500.tsv        0.980 0.993 1.004 1.008 1.016
    gqsat_gatqsat_uf50_s4/uuf250-1065-gatqsat-max10.tsv        0.985 0.997 1.004 1.013 1.037
    gqsat_gatqsat_uf50_s4/uuf250-1065-gatqsat-max1000.tsv      0.981 0.987 0.989 0.992 0.998
    gqsat_gatqsat_uf50_s4/uuf250-1065-gatqsat-max50.tsv        0.950 0.978 0.999 1.012 1.049
    gqsat_gatqsat_uf50_s4/uuf250-1065-gatqsat-max500.tsv       0.974 1.000 1.008 1.014 1.036
    gqsat_graphqsat/flat200-479-graphqsat-max1000.tsv          0.985 0.994 1.004 1.012 1.025
    gqsat_graphqsat/flat200-479-graphqsat-max50.tsv            0.938 0.959 0.998 1.008 1.026
    gqsat_graphqsat/flat200-479-graphqsat-max500.tsv           0.978 1.001 1.009 1.026 1.058
    gqsat_graphqsat_s1/flat200-479-graphqsat-max1000.tsv       0.963 0.991 1.000 1.005 1.025
    gqsat_graphqsat_s1/flat200-479-graphqsat-max50.tsv         1.004 1.037 1.046 1.073 1.129
    gqsat_graphqsat_s1/flat200-479-graphqsat-max500.tsv        0.968 0.995 1.017 1.035 1.071
    gqsat_graphqsat_s3/flat200-479-graphqsat-max1000.tsv       0.995 1.007 1.019 1.032 1.069
    gqsat_graphqsat_s3/flat200-479-graphqsat-max50.tsv         0.939 0.963 0.996 1.003 1.018
    gqsat_graphqsat_s3/flat200-479-graphqsat-max500.tsv        0.985 0.992 1.000 1.005 1.016
    gqsat_graphqsat_s4/flat200-479-graphqsat-max1000.tsv       1.001 1.011 1.020 1.031 1.070
    gqsat_graphqsat_s4/flat200-479-graphqsat-max50.tsv         0.928 0.958 0.989 1.001 1.046
    gqsat_graphqsat_s4/flat200-479-graphqsat-max500.tsv        0.975 0.994 1.006 1.021 1.053
    gqsat_graphqsat_s5/flat200-479-graphqsat-max1000.tsv       0.980 0.995 1.000 1.005 1.025
    gqsat_graphqsat_s5/flat200-479-graphqsat-max50.tsv         0.981 0.998 1.004 1.013 1.045
    gqsat_graphqsat_s5/flat200-479-graphqsat-max500.tsv        0.991 1.001 1.013 1.038 1.083
    gqsat_graphqsat_uf100_s1/uf250-1065-graphqsat-max10.tsv    0.943 0.993 1.001 1.026 1.081
    gqsat_graphqsat_uf100_s1/uf250-1065-graphqsat-max1000.tsv  0.975 0.991 1.000 1.011 1.026
    gqsat_graphqsat_uf100_s1/uf250-1065-graphqsat-max50.tsv    0.959 0.991 1.006 1.027 1.115
    gqsat_graphqsat_uf100_s1/uf250-1065-graphqsat-max500.tsv   0.967 0.983 0.995 1.006 1.019
    gqsat_graphqsat_uf100_s1/uuf250-1065-graphqsat-max10.tsv   0.996 1.000 1.002 1.004 1.009
    gqsat_graphqsat_uf100_s1/uuf250-1065-graphqsat-max1000.tsv 0.987 0.994 0.999 1.006 1.013
    gqsat_graphqsat_uf100_s1/uuf250-1065-graphqsat-max50.tsv   0.975 0.987 0.997 1.003 1.018
    gqsat_graphqsat_uf100_s1/uuf250-1065-graphqsat-max500.tsv  0.981 0.996 1.009 1.022 1.061
    gqsat_graphqsat_uf100_s2/uf250-1065-graphqsat-max10.tsv    0.938 0.973 0.990 1.000 1.021
    gqsat_graphqsat_uf100_s2/uf250-1065-graphqsat-max1000.tsv  0.982 0.991 0.995 1.000 1.009
    gqsat_graphqsat_uf100_s2/uf250-1065-graphqsat-max50.tsv    0.941 0.973 0.991 1.006 1.036
    gqsat_graphqsat_uf100_s2/uf250-1065-graphqsat-max500.tsv   0.968 0.988 0.996 1.006 1.019
    gqsat_graphqsat_uf100_s2/uuf250-1065-graphqsat-max10.tsv   0.981 0.992 0.998 1.003 1.012
    gqsat_graphqsat_uf100_s2/uuf250-1065-graphqsat-max1000.tsv 0.987 0.992 0.997 1.004 1.011
    gqsat_graphqsat_uf100_s2/uuf250-1065-graphqsat-max50.tsv   0.970 0.993 1.006 1.017 1.030
    gqsat_graphqsat_uf100_s2/uuf250-1065-graphqsat-max500.tsv  0.973 0.984 0.990 0.999 1.008
    gqsat_graphqsat_uf100_s3/uf250-1065-graphqsat-max10.tsv    0.903 0.956 0.992 1.007 1.048
    gqsat_graphqsat_uf100_s3/uf250-1065-graphqsat-max1000.tsv  0.970 0.983 0.994 1.003 1.012
    gqsat_graphqsat_uf100_s3/uf250-1065-graphqsat-max50.tsv    0.942 0.969 0.994 1.014 1.053
    gqsat_graphqsat_uf100_s3/uf250-1065-graphqsat-max500.tsv   0.956 0.978 0.990 1.004 1.023
    gqsat_graphqsat_uf100_s3/uuf250-1065-graphqsat-max10.tsv   0.992 0.998 1.001 1.003 1.010
    gqsat_graphqsat_uf100_s3/uuf250-1065-graphqsat-max1000.tsv 0.967 0.979 0.987 0.995 1.005
    gqsat_graphqsat_uf100_s3/uuf250-1065-graphqsat-max50.tsv   0.964 0.978 0.987 0.998 1.011
    gqsat_graphqsat_uf100_s3/uuf250-1065-graphqsat-max500.tsv  0.981 0.993 1.002 1.010 1.021
    gqsat_graphqsat_uf100_s4/uf250-1065-graphqsat-max10.tsv    0.925 0.960 0.982 0.998 1.022
    gqsat_graphqsat_uf100_s4/uf250-1065-graphqsat-max1000.tsv  0.967 0.981 0.987 0.994 1.007
    gqsat_graphqsat_uf100_s4/uf250-1065-graphqsat-max50.tsv    0.949 0.989 1.011 1.039 1.087
    gqsat_graphqsat_uf100_s4/uf250-1065-graphqsat-max500.tsv   0.823 0.836 0.844 0.856 0.886
    gqsat_graphqsat_uf100_s4/uuf250-1065-graphqsat-max10.tsv   0.997 1.005 1.011 1.017 1.032
    gqsat_graphqsat_uf100_s4/uuf250-1065-graphqsat-max1000.tsv 0.992 0.994 0.996 0.999 1.003
    gqsat_graphqsat_uf100_s4/uuf250-1065-graphqsat-max50.tsv   0.951 0.972 0.981 0.996 1.011
    gqsat_graphqsat_uf100_s4/uuf250-1065-graphqsat-max500.tsv  0.978 0.989 1.001 1.013 1.043
    gqsat_graphqsat_uf50_s1/uf250-1065-graphqsat-max10.tsv     0.959 0.997 1.012 1.034 1.090
    gqsat_graphqsat_uf50_s1/uf250-1065-graphqsat-max1000.tsv   0.994 1.001 1.004 1.009 1.015
    gqsat_graphqsat_uf50_s1/uf250-1065-graphqsat-max50.tsv     1.053 1.077 1.106 1.151 1.198
    gqsat_graphqsat_uf50_s1/uf250-1065-graphqsat-max500.tsv    0.840 0.848 0.856 0.864 0.884
    gqsat_graphqsat_uf50_s1/uuf250-1065-graphqsat-max10.tsv    0.993 1.001 1.006 1.012 1.028
    gqsat_graphqsat_uf50_s1/uuf250-1065-graphqsat-max1000.tsv  0.993 0.998 1.000 1.003 1.006
    gqsat_graphqsat_uf50_s1/uuf250-1065-graphqsat-max50.tsv    0.982 0.998 1.013 1.024 1.057
    gqsat_graphqsat_uf50_s1/uuf250-1065-graphqsat-max500.tsv   0.941 0.955 0.964 0.973 0.989
    gqsat_graphqsat_uf50_s2/uf250-1065-graphqsat-max10.tsv     0.946 0.989 1.014 1.049 1.113
    gqsat_graphqsat_uf50_s2/uf250-1065-graphqsat-max1000.tsv   0.990 0.996 0.999 1.002 1.007
    gqsat_graphqsat_uf50_s2/uf250-1065-graphqsat-max50.tsv     0.868 0.912 0.948 0.981 1.013
    gqsat_graphqsat_uf50_s2/uf250-1065-graphqsat-max500.tsv    0.964 0.985 0.995 1.009 1.038
    gqsat_graphqsat_uf50_s2/uuf250-1065-graphqsat-max10.tsv    0.988 1.001 1.003 1.007 1.016
    gqsat_graphqsat_uf50_s2/uuf250-1065-graphqsat-max1000.tsv  0.996 1.000 1.004 1.008 1.014
    gqsat_graphqsat_uf50_s2/uuf250-1065-graphqsat-max50.tsv    0.996 1.009 1.019 1.030 1.051
    gqsat_graphqsat_uf50_s2/uuf250-1065-graphqsat-max500.tsv   0.966 0.984 0.996 1.005 1.017
    gqsat_graphqsat_uf50_s3/uf250-1065-graphqsat-max10.tsv     0.978 1.005 1.023 1.062 1.124
    gqsat_graphqsat_uf50_s3/uf250-1065-graphqsat-max1000.tsv   0.980 0.988 0.993 0.996 1.003
    gqsat_graphqsat_uf50_s3/uf250-1065-graphqsat-max50.tsv     0.878 0.919 0.952 0.978 1.015
    gqsat_graphqsat_uf50_s3/uf250-1065-graphqsat-max500.tsv    0.961 0.980 0.997 1.004 1.020
    gqsat_graphqsat_uf50_s3/uuf250-1065-graphqsat-max10.tsv    0.988 0.998 1.004 1.012 1.024
    gqsat_graphqsat_uf50_s3/uuf250-1065-graphqsat-max1000.tsv  0.988 0.993 0.996 0.998 1.002
    gqsat_graphqsat_uf50_s3/uuf250-1065-graphqsat-max50.tsv    0.978 0.997 1.007 1.023 1.044
    gqsat_graphqsat_uf50_s3/uuf250-1065-graphqsat-max500.tsv   0.967 0.978 0.986 0.995 1.009
    gqsat_graphqsat_uf50_s4/uf250-1065-graphqsat-max10.tsv     0.990 1.003 1.028 1.073 1.132
    gqsat_graphqsat_uf50_s4/uf250-1065-graphqsat-max1000.tsv   0.992 0.995 0.998 1.001 1.004
    gqsat_graphqsat_uf50_s4/uf250-1065-graphqsat-max50.tsv     0.847 0.917 0.946 0.977 1.005
    gqsat_graphqsat_uf50_s4/uf250-1065-graphqsat-max500.tsv    0.958 0.981 0.992 1.006 1.027
    gqsat_graphqsat_uf50_s4/uuf250-1065-graphqsat-max10.tsv    0.987 0.998 1.001 1.009 1.018
    gqsat_graphqsat_uf50_s4/uuf250-1065-graphqsat-max1000.tsv  0.998 1.003 1.010 1.017 1.027
    gqsat_graphqsat_uf50_s4/uuf250-1065-graphqsat-max50.tsv    1.009 1.030 1.043 1.060 1.081
    gqsat_graphqsat_uf50_s4/uuf250-1065-graphqsat-max500.tsv   0.986 1.000 1.012 1.023 1.036
    minisat/flat200-479.tsv                                    0.981 0.994 1.000 1.005 1.034
    minisat/uf250-1065.tsv                                     1.008 1.010 1.011 1.012 1.017
    minisat/uuf250-1065.tsv                                    0.998 1.000 1.001 1.001 1.003

flat200-479: timed iterations (pass 1) against the evaluations of the MRIR:
  Graph-Q-SAT Dec08_08-39-57_e63e47f25457 cap 500: 1 instance(s) differ (flat200-7.cnf); MRIR 1.0523 evaluated, 1.0386 timed
  Graph-Q-SAT Dec08_08-39-57_e63e47f25457 cap 1000: 1 instance(s) differ (flat200-7.cnf); MRIR 0.7731 evaluated, 0.7731 timed
  Graph-Q-SAT gqsat_graphqsat_s3 cap 1000: 1 instance(s) differ (flat200-55.cnf); MRIR 1.3350 evaluated, 1.3350 timed
  GAT-Q-SAT Dec09_12-16-16_d4e65e7af705 cap 1000: 1 instance(s) differ (flat200-15.cnf); MRIR 2.6390 evaluated, 2.6390 timed

uf250-1065 and uuf250-1065 (ratios to the median of MiniSat alone):
  MiniSat alone: uf250-1065 1.25 s (pass 2 1.26), uuf250-1065 3.87 s (pass 2 3.87)
  cap 50: means of the groups from 0.95 to 2.81 times MiniSat alone
  cap 1000: means of the groups from 7.16 to 44.22 times MiniSat alone
  pass 1, caps 50 to 1000: 6 of 120 seed medians below MiniSat alone: Graph-Q-SAT uf50-218 uuf250-1065 cap 50 0.93; Graph-Q-SAT uf50-218 uuf250-1065 cap 50 0.96; Graph-Q-SAT uf50-218 uuf250-1065 cap 50 0.91; Graph-Q-SAT uf50-218 uuf250-1065 cap 50 0.98; Graph-Q-SAT uf50-218 uuf250-1065 cap 50 0.98; Graph-Q-SAT uf100-430 uuf250-1065 cap 50 0.95
  pass 2, caps 50 to 1000: 5 of 120 seed medians below MiniSat alone: Graph-Q-SAT uf50-218 uuf250-1065 cap 50 0.92; Graph-Q-SAT uf50-218 uuf250-1065 cap 50 0.96; Graph-Q-SAT uf50-218 uuf250-1065 cap 50 0.93; Graph-Q-SAT uf50-218 uuf250-1065 cap 50 0.98; Graph-Q-SAT uf100-430 uuf250-1065 cap 50 0.95
  GAT-Q-SAT trained on uf100-430, uf250-1065, cap 50, pass 1: 2.04 to 3.94 times MiniSat alone
  GAT-Q-SAT trained on uf100-430, uf250-1065, cap 50, pass 2: 2.00 to 4.01 times MiniSat alone
  Graph-Q-SAT trained on uf50-218, uf250-1065, cap 50, pass 1: 1.12 to 1.28 times MiniSat alone
  Graph-Q-SAT trained on uf50-218, uf250-1065, cap 50, pass 2: 1.04 to 1.37 times MiniSat alone
  Graph-Q-SAT trained on uf50-218, uf250-1065, MRIR at cap 50: 1.88 to 4.75
  cap 1000: episodes reaching the cap per seed and family, 85 to 100 of 100
  Graph-Q-SAT: (median at cap 1000 - median at cap 50) / 950 = 0.0179 to 0.0301 s per decision
  GAT-Q-SAT: (median at cap 1000 - median at cap 50) / 950 = 0.0420 to 0.0600 s per decision
  caps 500 and 1000: mean median of GAT-Q-SAT / that of Graph-Q-SAT trained on the same family, 1.70 to 2.25
  cap 10:
    MRIR at cap 10 within 10% of that at cap 500 in 33 of 40; the others: Graph-Q-SAT uf50-218 uf250-1065 4.60 against 5.87; Graph-Q-SAT uf50-218 uf250-1065 2.90 against 2.64; Graph-Q-SAT uf50-218 uf250-1065 4.71 against 4.19; Graph-Q-SAT uf100-430 uf250-1065 3.49 against 6.21; Graph-Q-SAT uf100-430 uf250-1065 1.18 against 1.44; Graph-Q-SAT uf100-430 uf250-1065 3.45 against 7.05; Graph-Q-SAT uf100-430 uf250-1065 2.07 against 1.83
    pass 1: median below MiniSat alone in 30 of 40; total time below in 28; median of the per-instance ratios below 1 in 24
      seeds trained on uf50-218: 0.39 to 0.82 times MiniSat alone; not below: ['uf100-430'], MRIR at cap 10 at most 1.18; lowest MRIR of those below 1.11
    pass 2: median below MiniSat alone in 31 of 40; total time below in 28; median of the per-instance ratios below 1 in 25
    Graph-Q-SAT trained on uf50-218, uf250-1065: total 92 s against 160 s for MiniSat alone (0.57)
    Graph-Q-SAT trained on uf50-218, uuf250-1065: total 295 s against 400 s for MiniSat alone (0.74)
  median over the instances of the per-instance ratio to MiniSat alone, count below 1 of the 40 evaluations:
    cap 10: pass 1 24 (ratio of the medians below 1: 30); pass 2 25 (ratio of the medians below 1: 31)
    cap 50: pass 1 2 (ratio of the medians below 1: 6); pass 2 1 (ratio of the medians below 1: 5)
```

## python paper_numbers.py --families

```
median decisions of MiniSat on the test instances, no model and no cap (METADATA): no restarts | restarts
  flat30-60          10.0       10.0   (100 instances)
  flat50-115         15.0       15.0   (100 instances)
  flat75-180         29.0       29.0   (100 instances)
  flat100-239        54.5       54.5   (100 instances)
  flat125-301       106.0      106.0   (100 instances)
  flat150-360       196.0      179.0   (101 instances)
  flat175-417       295.0      271.5   (100 instances)
  flat200-479       611.5      500.5   (100 instances)
  uf50-218           33.0       33.0   (100 instances)
  uf100-430         178.5      207.0   (100 instances)
  uf250-1065      62192.0    91135.5   (100 instances)
  uuf50-218          65.0       65.0   (100 instances)
  uuf100-430        570.0      533.5   (100 instances)
  uuf250-1065    178955.5   565122.5   (100 instances)
```

## python paper_numbers.py --port

```
evaluations repeated on the new stack: 344 (128 on the coloring families)
same multiset of the ratios: 233 (102 of the 128 on coloring); different iterations on some instance: 111
MRIR changed: 49; largest change 0.0791 (Dec21_01-59-59_6bed2aa9b612/uf250-1065-graphqsat-max300.tsv)
```

## python paper_numbers.py --extra

```
baseline = family, 10000 replicates, seed 0, 95% intervals

(a) ratio scale, cap 500, colouring-trained on colouring: mean over the families of the log of the ratio of the geometric means of the runs, as a ratio [interval]; growth = (b) over (a)
  GAT-Q-SAT / Graph-Q-SAT
    (a) <=100 nodes   1.08  [ 1.02,  1.15]
    (b) >=125 nodes   1.71  [ 1.44,  2.02]
    (c) all eight     1.36  [ 1.25,  1.48]
    growth            1.58  [ 1.30,  1.89]
  GAT-Q-SAT / Graph-Q-SAT deep
    (a) <=100 nodes   1.07  [ 1.01,  1.13]
    (b) >=125 nodes   1.32  [ 1.12,  1.50]
    (c) all eight     1.19  [ 1.09,  1.27]
    growth            1.22  [ 1.04,  1.43]

(b) GAT-Q-SAT minus Graph-Q-SAT, colouring-trained on colouring, at other caps (as in --joint)
  cap 10
  (a) <=100 nodes  +0.214  [+0.056, +0.388] *
  (b) >=125 nodes  +0.480  [+0.243, +0.682] *
  (c) all eight    +0.347  [+0.210, +0.477] *
  growth (b)-(a)   +0.267  [-0.044, +0.526]  
  cap 50
  (a) <=100 nodes  +0.219  [+0.070, +0.380] *
  (b) >=125 nodes  +0.913  [+0.607, +1.191] *
  (c) all eight    +0.566  [+0.401, +0.720] *
  growth (b)-(a)   +0.694  [+0.339, +1.022] *
  cap 100
  (a) <=100 nodes  +0.212  [+0.064, +0.379] *
  (b) >=125 nodes  +1.071  [+0.734, +1.384] *
  (c) all eight    +0.642  [+0.466, +0.807] *
  growth (b)-(a)   +0.860  [+0.469, +1.220] *
  cap 300
  (a) <=100 nodes  +0.212  [+0.064, +0.379] *
  (b) >=125 nodes  +1.190  [+0.821, +1.538] *
  (c) all eight    +0.701  [+0.512, +0.886] *
  growth (b)-(a)   +0.978  [+0.558, +1.364] *
  cap 1000
  (a) <=100 nodes  +0.212  [+0.064, +0.379] *
  (b) >=125 nodes  +1.272  [+0.892, +1.647] *
  (c) all eight    +0.742  [+0.545, +0.942] *
  growth (b)-(a)   +1.060  [+0.631, +1.470] *

(c) random-trained, cap 500: gap GAT-Q-SAT minus Graph-Q-SAT on uf and on uuf of the same size, and its change from uf to uuf [interval] (runs drawn once for both families)
  trained on uf50-218
    uf50-218     +0.03, uuf50-218    +0.35; change  +0.33 [ -0.00,  +0.72]  
    uf100-430    -0.05, uuf100-430   +0.49; change  +0.54 [ +0.00,  +1.30] *
    uf250-1065   -1.03, uuf250-1065  +0.11; change  +1.15 [ -0.34,  +3.13]  
  trained on uf100-430
    uf50-218     -0.26, uuf50-218    -0.05; change  +0.21 [ -0.10,  +0.46]  
    uf100-430    -0.20, uuf100-430   +0.03; change  +0.23 [ -0.16,  +0.67]  
    uf250-1065   -2.48, uuf250-1065  -0.02; change  +2.46 [ +0.20,  +5.49] *

(d) transfer panel, cap 200, colouring-trained, only the runs trained after the port (4 vs 4): GAT-Q-SAT minus Graph-Q-SAT [95% interval] [Bonferroni interval]
  SATLIB [m = 11, Bonferroni level 0.9955]
    aim                   +0.99  [ +0.38,  +1.80] *  [ +0.17,  +2.24] *
    jnh                   +0.30  [ -0.18,  +0.87]    [ -0.34,  +1.17]  
    dubois                +0.00  [ +0.00,  +0.00]    (not counted)
    pret                  +0.00  [ +0.00,  +0.00]    (not counted)
    pigeon-hole           +0.19  [ +0.02,  +0.37] *  [ -0.12,  +0.46]  
    parity                +0.05  [ -0.72,  +0.43]    [ -1.19,  +0.82]  
    ais                   +0.63  [ +0.00,  +2.61] *  [ -0.12,  +4.02]  
    inductive-inference   -0.01  [ -0.60,  +0.54]    [ -1.05,  +0.91]  
    circuit               +0.00  [ -0.20,  +0.24]    [ -0.42,  +0.56]  
    beijing               +0.32  [ -0.81,  +3.79]    [ -1.37, +13.16]  
    hanoi                 -0.60  [ -1.73,  +0.22]    [ -2.26,  +0.39]  
    planning              +0.78  [ -0.55,  +1.96]    [ -1.48,  +2.67]  
    quasigroup            +0.19  [ -0.26,  +0.66]    [ -0.45,  +0.90]  
  small-world [m = 10, Bonferroni level 0.9950]
    sw-lp0                -0.91  [ -2.05,  +0.33]    [ -2.49,  +0.87]  
    sw-lp1                -0.71  [ -1.70,  +0.40]    [ -2.05,  +0.88]  
    sw-lp2                -0.11  [ -0.96,  +0.76]    [ -1.31,  +1.13]  
    sw-lp3                +0.15  [ -0.04,  +0.38]    [ -0.18,  +0.67]  
    sw-lp4                -0.02  [ -0.19,  +0.19]    [ -0.29,  +0.39]  
    sw-lp5                +0.05  [ -0.15,  +0.22]    [ -0.29,  +0.35]  
    sw-lp6                -0.04  [ -0.63,  +0.20]    [ -1.26,  +0.31]  
    sw-lp7                -0.01  [ -0.06,  +0.04]    [ -0.12,  +0.08]  
    sw-lp8                -0.00  [ -0.06,  +0.03]    [ -0.10,  +0.05]  
    sw-p0                 -0.00  [ -0.05,  +0.04]    [ -0.07,  +0.06]  

(e) flat200-479, change of the mean MRIR from cap 50 to cap 1000 (instances drawn once, shared by the two caps and the two groups): GAT-Q-SAT minus each group [interval]
  GAT-Q-SAT +0.18, Graph-Q-SAT deep -0.70: +0.88 [+0.29, +1.44] *
  GAT-Q-SAT +0.18, Graph-Q-SAT wide -0.38: +0.56 [-0.03, +1.13]  
  GAT-Q-SAT +0.18, Graph-Q-SAT -0.44: +0.62 [+0.11, +1.15] *

(f) best minus last validation MRIR (results/val_ckpt.tsv), median over the runs
  all: all 0.223 (54 runs); coloring 0.173 (30 runs); random 0.478 (24 runs)
  without the 4 with a truncated validation log: all 0.223 (50 runs); coloring 0.171 (29 runs); random 0.463 (21 runs)
```

## python paper_numbers.py --reeval

```
/run/media/david/Donato Meoli/golia/claude-scratch/gatqsat-R/impl2/GATQSAT/paper_numbers.py:1360: RuntimeWarning: invalid value encountered in subtract
  diff = lambda v, fs: sum(v[d][0] - v[d][1] for d in fs) / len(fs)
baseline = family, cap 500, logs of results/reeval_cap500; 10000 replicates, seed 0, 95% intervals, bootstraps as in --joint

(a) reproducibility: every log of last/ against the log of the same evaluation read by the note (runs/<run>/reeval)
  colouring-trained on colouring: 240 (run, family) pairs, MRIR identical in 240, largest |difference| 0.0000; 24030 instances, iterations of the model different on 11, MiniSat baselines different on 0
    gqsat_graphqsat flat175-417 flat175-86.cnf: 228 in the note, 238 now
    gqsat_gatqsat flat125-301 flat125-56.cnf: 13 in the note, 14 now
    gqsat_graphqsat_s4 flat150-360 flat150-72.cnf: 101 in the note, 119 now
    gqsat_gatpool_s2 flat175-417 flat175-41.cnf: 142 in the note, 143 now
    gqsat_attnagg_s4 flat125-301 flat125-20.cnf: 187 in the note, 320 now
    gqsat_attnagg_s4 flat150-360 flat150-72.cnf: 483 in the note, 460 now
    gqsat_attnagg_s4 flat175-417 flat175-27.cnf: 817 in the note, 769 now
    gqsat_attnagg_s4 flat200-479 flat200-69.cnf: 2249 in the note, 2045 now
    gqsat_graphdeep_s1 flat200-479 flat200-80.cnf: 1264 in the note, 1626 now
    gqsat_graphdeep_s2 flat150-360 flat150-33.cnf: 149 in the note, 128 now
    gqsat_graphdeep_s3 flat30-60 flat30-3.cnf: 10 in the note, 9 now
  random-trained on random 3-SAT: 144 (run, family) pairs, MRIR identical in 144, largest |difference| 0.0000; 14400 instances, iterations of the model different on 2, MiniSat baselines different on 0
    gqsat_gatqsat_uf50_s1 uf100-430 uf100-0929.cnf: 13 in the note, 14 now
    gqsat_gatqsat_uf100_s2 uf100-430 uf100-0963.cnf: 372 in the note, 371 now

(b) best-validation checkpoints (val/) against the last ones (the logs of the note)
  GAT-Q-SAT minus Graph-Q-SAT, colouring-trained on colouring, at val
  (a) <=100 nodes  +0.189  [+0.033, +0.337] *  p = 1/252 = 0.0040  above 5/5, 0/5  runs 2.39/2.46/2.48/2.49/2.52 vs 2.19/2.23/2.31/2.31/2.36
  (b) >=125 nodes  +1.041  [+0.709, +1.369] *  p = 1/252 = 0.0040  above 5/5, 0/5  runs 2.43/2.66/2.69/3.03/3.20 vs 1.64/1.75/1.76/1.80/1.86
  (c) all eight    +0.615  [+0.424, +0.799] *  p = 1/252 = 0.0040  above 5/5, 0/5  runs 2.41/2.57/2.59/2.78/2.83 vs 1.97/1.99/2.02/2.06/2.06
  growth (b)-(a)   +0.852  [+0.507, +1.210] *
  GAT-Q-SAT minus Graph-Q-SAT deep, colouring-trained on colouring, at val
  (a) <=100 nodes  +0.031  [-0.131, +0.156]    p = 52/252 = 0.2063  above 1/5, 0/5  runs 2.39/2.46/2.48/2.49/2.52 vs 2.35/2.44/2.44/2.45/2.51
  (b) >=125 nodes  +0.360  [-0.015, +0.726]    p = 9/252 = 0.0357  above 3/5, 0/5  runs 2.43/2.66/2.69/3.03/3.20 vs 2.21/2.32/2.45/2.56/2.68
  (c) all eight    +0.196  [-0.024, +0.391]    p = 8/252 = 0.0317  above 2/5, 0/5  runs 2.41/2.57/2.59/2.78/2.83 vs 2.32/2.38/2.40/2.50/2.59
  growth (b)-(a)   +0.329  [-0.036, +0.732]  
  Graph-Q-SAT wide minus Graph-Q-SAT, colouring-trained on colouring, at val
  (a) <=100 nodes  +0.030  [-0.107, +0.168]    p = 68/252 = 0.2698  above 2/5, 0/5  runs 2.22/2.27/2.30/2.36/2.39 vs 2.19/2.23/2.31/2.31/2.36
  (b) >=125 nodes  +0.157  [-0.081, +0.385]    p = 17/252 = 0.0675  above 3/5, 0/5  runs 1.69/1.80/1.88/2.06/2.15 vs 1.64/1.75/1.76/1.80/1.86
  (c) all eight    +0.094  [-0.033, +0.213]    p = 3/252 = 0.0119  above 4/5, 0/5  runs 2.04/2.08/2.09/2.14/2.21 vs 1.97/1.99/2.02/2.06/2.06
  growth (b)-(a)   +0.127  [-0.166, +0.413]  
  GAT-Q-SAT pool minus GAT-Q-SAT, colouring-trained, at val: per family (interval of --bootstrap, permutation test on the per-run MRIR) and over the four from 125 nodes
    flat125-301  +0.047  [-0.455, +0.456]    p = 87/252
    flat150-360  -0.039  [-0.646, +0.626]    p = 116/252
    flat175-417  +0.181  [-0.425, +0.842]    p = 72/252
    flat200-479  +0.437  [-0.116, +1.164]    p = 8/252
    over the four                          +0.157  [-0.191, +0.537]    p = 44/252 = 0.1746
  at val, as in --joint:
share of the gap GAT-Q-SAT minus Graph-Q-SAT closed by Graph-Q-SAT deep: (deep - Graph-Q-SAT) / (GAT-Q-SAT - Graph-Q-SAT), the three groups in one two-way bootstrap over the four families from 125 nodes; replicates with a gap <= 0.05 are dropped
  flat125-301   1.06  [+0.47, +2.14]  (dropped 29)
  flat150-360   0.55  [+0.15, +1.16]  (dropped 0)
  flat175-417   0.68  [+0.26, +1.48]  (dropped 0)
  flat200-479   0.42  [-0.12, +1.05]  (dropped 9)
  mean of four  0.65  [+0.40, +1.03]  (dropped 0)
  flat125-301 minus flat200-479: +0.64  [-0.26, +1.87], share of replicates <= 0: 0.069
  validation points at the maximum (results/val_curves.tsv): 7 of 54 runs reach it more than once (gqsat_gatqsat_s3 2, gqsat_graphwide_s1 2, gqsat_attnagg_s2 2, gqsat_gatpool_s3 2, gqsat_graphwide_s5 2, gqsat_graphdeep_s1 3, gqsat_graphdeep_s2 2); select_val_ckpt.py takes the first step reaching the maximum, as dqn.py keeps best_eval_so_far
  runs with a truncated validation log: Dec08_08-39-57_e63e47f25457 22 of 50 evaluations, best at step 20999 (model_21000.chkp), last logged 21999; Nov13_03-55-51_c42e8ad320d8 9 of 50 evaluations, best at step 6999 (model_7000.chkp), last logged 8999; Dec23_14-42-44_90582559eea7 17 of 50 evaluations, best at step 8999 (model_9000.chkp), last logged 16999; Nov14_03-26-36_54337a27a809 47 of 50 evaluations, best at step 2999 (model_3000.chkp), last logged 46999
  GAT-Q-SAT minus Graph-Q-SAT at val with the sixth run of Graph-Q-SAT (gqsat_graphqsat_retrain_not_in_paper, val/), 5 vs 6
  (a) <=100 nodes  +0.162  [+0.005, +0.310] *  p = 2/462 = 0.0043  above 4/5, 0/6  runs 2.39/2.46/2.48/2.49/2.52 vs 2.19/2.23/2.31/2.31/2.36/2.44
  (b) >=125 nodes  +1.030  [+0.703, +1.361] *  p = 1/462 = 0.0022  above 5/5, 0/6  runs 2.43/2.66/2.69/3.03/3.20 vs 1.64/1.75/1.76/1.80/1.83/1.86
  (c) all eight    +0.596  [+0.403, +0.780] *  p = 1/462 = 0.0022  above 5/5, 0/6  runs 2.41/2.57/2.59/2.78/2.83 vs 1.97/1.99/2.02/2.06/2.06/2.13
  growth (b)-(a)   +0.868  [+0.528, +1.229] *

  mean MRIR of the colouring-trained variants on colouring: val / last
    family            Graph-Q-SAT        GAT-Q-SAT Graph-Q-SAT wide Attention aggreg   GAT-Q-SAT pool Graph-Q-SAT deep
    flat30-60       1.86 / 1.93    1.92 / 1.93    2.00 / 1.86    1.69 / 1.67    1.90 / 1.86    1.92 / 1.84
    flat50-115      2.13 / 2.15    2.28 / 2.26    2.14 / 2.23    1.68 / 1.80    2.20 / 1.94    2.15 / 2.08
    flat75-180      2.50 / 2.45    2.73 / 2.88    2.56 / 2.57    1.48 / 1.66    2.79 / 2.42    2.79 / 2.73
    flat100-239     2.62 / 2.73    2.94 / 3.04    2.54 / 2.61    1.12 / 1.17    2.97 / 2.41    2.89 / 2.74
    flat125-301     2.37 / 2.42    3.16 / 3.49    2.74 / 2.35    0.51 / 0.74    3.20 / 2.86    3.21 / 3.15
    flat150-360     2.01 / 2.04    3.30 / 3.50    2.06 / 1.92    0.46 / 0.65    3.26 / 2.49    2.72 / 2.88
    flat175-417     1.45 / 1.57    2.60 / 2.78    1.63 / 1.68    0.42 / 0.46    2.78 / 2.04    2.23 / 2.06
    flat200-479     1.22 / 1.31    2.16 / 2.45    1.25 / 1.51    0.49 / 0.55    2.60 / 1.87    1.61 / 1.51

  random-trained on random 3-SAT, mean MRIR val / last, and the difference GAT-Q-SAT minus Graph-Q-SAT [interval] at val and at last
  trained on uf50-218 (5 vs 5 runs)
    uf50-218     GAT-Q-SAT  2.26 /  2.17  Graph-Q-SAT  2.33 /  2.14  val  -0.07 [ -0.38,  +0.31]    last  +0.03 [ -0.30,  +0.30]  
    uf100-430    GAT-Q-SAT  2.74 /  2.60  Graph-Q-SAT  2.92 /  2.65  val  -0.18 [ -1.13,  +0.80]    last  -0.05 [ -0.81,  +0.54]  
    uf250-1065   GAT-Q-SAT  2.36 /  2.62  Graph-Q-SAT  3.24 /  3.65  val  -0.87 [ -2.23,  +0.24]    last  -1.03 [ -3.01,  +0.46]  
    uuf50-218    GAT-Q-SAT  2.49 /  2.58  Graph-Q-SAT  2.36 /  2.23  val  +0.13 [ -0.07,  +0.30]    last  +0.35 [ +0.14,  +0.57] *
    uuf100-430   GAT-Q-SAT  2.26 /  2.39  Graph-Q-SAT  2.35 /  1.89  val  -0.09 [ -0.41,  +0.21]    last  +0.49 [ +0.11,  +0.88] *
    uuf250-1065  GAT-Q-SAT  1.62 /  1.62  Graph-Q-SAT  1.58 /  1.50  val  +0.03 [ -0.05,  +0.14]    last  +0.11 [ +0.00,  +0.22] *
  trained on uf100-430 (5 vs 5 runs)
    uf50-218     GAT-Q-SAT  1.33 /  0.73  Graph-Q-SAT  1.32 /  0.99  val  +0.01 [ -0.27,  +0.30]    last  -0.26 [ -0.64,  +0.25]  
    uf100-430    GAT-Q-SAT  1.15 /  0.54  Graph-Q-SAT  1.36 /  0.74  val  -0.21 [ -0.53,  +0.10]    last  -0.20 [ -0.71,  +0.37]  
    uf250-1065   GAT-Q-SAT  2.64 /  1.19  Graph-Q-SAT  4.17 /  3.67  val  -1.53 [ -3.61,  +0.61]    last  -2.48 [ -5.36,  -0.34] *
    uuf50-218    GAT-Q-SAT  1.41 /  0.65  Graph-Q-SAT  1.17 /  0.70  val  +0.24 [ +0.10,  +0.38] *  last  -0.05 [ -0.48,  +0.47]  
    uuf100-430   GAT-Q-SAT  1.20 /  0.68  Graph-Q-SAT  0.87 /  0.65  val  +0.33 [ +0.21,  +0.46] *  last  +0.03 [ -0.22,  +0.35]  
    uuf250-1065  GAT-Q-SAT  1.46 /  0.97  Graph-Q-SAT  1.17 /  0.99  val  +0.30 [ +0.12,  +0.46] *  last  -0.02 [ -0.45,  +0.38]  
  trained on uuf50-218 (1 vs 1 runs)
    uf50-218     GAT-Q-SAT  1.90 /  1.68  Graph-Q-SAT  1.77 /  1.72  val  +0.13 [ -0.04,  +0.50]    last  -0.04 [ -0.29,  +0.34]  
    uf100-430    GAT-Q-SAT  1.63 /  1.56  Graph-Q-SAT  1.75 /  1.66  val  -0.12 [ -0.66,  +0.56]    last  -0.10 [ -0.47,  +0.42]  
    uf250-1065   GAT-Q-SAT  2.07 /  1.75  Graph-Q-SAT  1.65 /  1.77  val  +0.42 [ -0.21,  +1.11]    last  -0.01 [ -0.56,  +0.81]  
    uuf50-218    GAT-Q-SAT  2.56 /  1.59  Graph-Q-SAT  2.60 /  2.38  val  -0.04 [ -0.28,  +0.14]    last  -0.80 [ -1.03,  -0.62] *
    uuf100-430   GAT-Q-SAT  2.46 /  1.60  Graph-Q-SAT  2.33 /  1.99  val  +0.13 [ -0.04,  +0.30]    last  -0.38 [ -0.55,  -0.26] *
    uuf250-1065  GAT-Q-SAT  1.60 /  1.15  Graph-Q-SAT  1.60 /  1.60  val  +0.00 [ -0.05,  +0.10]    last  -0.45 [ -0.55,  -0.34] *
  trained on uuf100-430 (1 vs 1 runs)
    uf50-218     GAT-Q-SAT  1.50 /  1.23  Graph-Q-SAT  1.47 /  1.12  val  +0.03 [ -0.28,  +0.24]    last  +0.11 [ -0.07,  +0.41]  
    uf100-430    GAT-Q-SAT  1.23 /  1.27  Graph-Q-SAT  1.49 /  0.83  val  -0.26 [ -0.74,  +0.23]    last  +0.44 [ -0.00,  +0.73]  
    uf250-1065   GAT-Q-SAT  1.77 /  1.88  Graph-Q-SAT  2.30 /  1.44  val  -0.53 [ -2.11,  +0.06]    last  +0.44 [ -0.13,  +1.06]  
    uuf50-218    GAT-Q-SAT  1.94 /  1.66  Graph-Q-SAT  1.81 /  1.56  val  +0.13 [ -0.01,  +0.30]    last  +0.10 [ +0.01,  +0.25] *
    uuf100-430   GAT-Q-SAT  1.72 /  1.38  Graph-Q-SAT  1.42 /  1.16  val  +0.30 [ +0.18,  +0.38] *  last  +0.22 [ +0.13,  +0.35] *
    uuf250-1065  GAT-Q-SAT  1.55 /  1.45  Graph-Q-SAT  1.46 /  1.40  val  +0.08 [ -0.01,  +0.19]    last  +0.05 [ +0.01,  +0.12] *
  trained on uf100-430, GAT-Q-SAT minus Graph-Q-SAT at val [interval of --bootstrap]: all the runs, without the GAT-Q-SAT run with a truncated validation log (Nov13_03-55-51_c42e8ad320d8), and only the runs trained after the port
    uf50-218     5 vs 5  +0.01 [ -0.27,  +0.30]    4 vs 5  +0.00 [ -0.29,  +0.33]    4 vs 4  -0.00 [ -0.33,  +0.34]  
    uf100-430    5 vs 5  -0.21 [ -0.53,  +0.10]    4 vs 5  -0.19 [ -0.53,  +0.13]    4 vs 4  -0.18 [ -0.58,  +0.17]  
    uf250-1065   5 vs 5  -1.53 [ -3.61,  +0.61]    4 vs 5  -1.37 [ -3.57,  +0.90]    4 vs 4  -0.94 [ -2.70,  +1.38]  
    uuf50-218    5 vs 5  +0.24 [ +0.10,  +0.38] *  4 vs 5  +0.25 [ +0.11,  +0.40] *  4 vs 4  +0.22 [ +0.07,  +0.37] *
    uuf100-430   5 vs 5  +0.33 [ +0.21,  +0.46] *  4 vs 5  +0.35 [ +0.21,  +0.48] *  4 vs 4  +0.33 [ +0.19,  +0.47] *
    uuf250-1065  5 vs 5  +0.30 [ +0.12,  +0.46] *  4 vs 5  +0.30 [ +0.09,  +0.46] *  4 vs 4  +0.25 [ +0.05,  +0.40] *
  trained on uf100-430, only the runs trained after the port (4 vs 4), last checkpoint (the logs of the note), uf250-1065: GAT-Q-SAT minus Graph-Q-SAT -1.80 [-4.84, +0.25]

  random-trained on colouring: mean MRIR at val (val_transfer/) / at last (the logs of the note), the difference GAT-Q-SAT minus Graph-Q-SAT at val and at last, and the contrasts of --joint at val and at last
  trained on uf50-218 (5 vs 5 runs)
    flat30-60    GAT-Q-SAT  1.46 /  1.47  Graph-Q-SAT  0.87 /  0.84  difference  +0.60 /  +0.63
    flat50-115   GAT-Q-SAT  1.47 /  1.48  Graph-Q-SAT  0.89 /  1.03  difference  +0.58 /  +0.45
    flat75-180   GAT-Q-SAT  1.50 /  1.63  Graph-Q-SAT  0.88 /  1.16  difference  +0.62 /  +0.47
    flat100-239  GAT-Q-SAT  1.64 /  1.50  Graph-Q-SAT  0.81 /  1.08  difference  +0.84 /  +0.41
    flat125-301  GAT-Q-SAT  1.60 /  1.37  Graph-Q-SAT  0.72 /  0.81  difference  +0.89 /  +0.56
    flat150-360  GAT-Q-SAT  1.25 /  1.08  Graph-Q-SAT  0.60 /  0.73  difference  +0.65 /  +0.35
    flat175-417  GAT-Q-SAT  1.09 /  0.94  Graph-Q-SAT  0.57 /  0.54  difference  +0.51 /  +0.40
    flat200-479  GAT-Q-SAT  0.82 /  0.79  Graph-Q-SAT  0.64 /  0.65  difference  +0.18 /  +0.14
   at val
  (a) <=100 nodes  +0.657  [-0.101, +1.356]    p = 19/252 = 0.0754  above 2/5, 0/5  runs 0.55/1.25/1.72/1.84/2.24 vs 0.22/0.28/0.84/1.15/1.82
  (b) >=125 nodes  +0.558  [-0.090, +1.145]    p = 16/252 = 0.0635  above 3/5, 0/5  runs 0.19/0.78/1.51/1.54/1.93 vs 0.38/0.38/0.53/0.57/1.29
  (c) all eight    +0.608  [-0.080, +1.228]    p = 16/252 = 0.0635  above 3/5, 0/5  runs 0.37/1.01/1.63/1.67/2.08 vs 0.30/0.33/0.70/0.84/1.55
  growth (b)-(a)   -0.099  [-0.413, +0.213]  
   at last
  (a) <=100 nodes  +0.491  [-0.261, +1.230]    p = 32/252 = 0.1270  above 1/5, 0/5  runs 0.69/1.57/1.62/1.80/1.92 vs 0.18/0.20/1.15/1.77/1.85
  (b) >=125 nodes  +0.364  [-0.193, +0.891]    p = 41/252 = 0.1627  above 1/5, 0/5  runs 0.35/0.94/0.97/1.19/1.77 vs 0.30/0.36/0.41/1.07/1.27
  (c) all eight    +0.428  [-0.213, +1.017]    p = 32/252 = 0.1270  above 1/5, 0/5  runs 0.52/1.26/1.29/1.50/1.85 vs 0.24/0.28/0.78/1.42/1.56
  growth (b)-(a)   -0.127  [-0.550, +0.254]  
  trained on uf100-430 (5 vs 5 runs)
    flat30-60    GAT-Q-SAT  0.69 /  1.34  Graph-Q-SAT  0.19 /  0.21  difference  +0.51 /  +1.13
    flat50-115   GAT-Q-SAT  0.18 /  1.00  Graph-Q-SAT  0.18 /  0.15  difference  -0.00 /  +0.84
    flat75-180   GAT-Q-SAT  0.23 /  0.78  Graph-Q-SAT  0.21 /  0.14  difference  +0.03 /  +0.63
    flat100-239  GAT-Q-SAT  0.29 /  0.56  Graph-Q-SAT  0.23 /  0.14  difference  +0.06 /  +0.42
    flat125-301  GAT-Q-SAT  0.40 /  0.41  Graph-Q-SAT  0.28 /  0.21  difference  +0.11 /  +0.20
    flat150-360  GAT-Q-SAT  0.47 /  0.34  Graph-Q-SAT  0.36 /  0.29  difference  +0.11 /  +0.05
    flat175-417  GAT-Q-SAT  0.54 /  0.41  Graph-Q-SAT  0.44 /  0.34  difference  +0.11 /  +0.08
    flat200-479  GAT-Q-SAT  0.59 /  0.42  Graph-Q-SAT  0.50 /  0.41  difference  +0.09 /  +0.00
   at val
  (a) <=100 nodes  +0.147  [+0.014, +0.297] *  p = 11/252 = 0.0437  above 2/5, 0/5  runs 0.21/0.22/0.23/0.49/0.58 vs 0.14/0.20/0.21/0.23/0.23
  (b) >=125 nodes  +0.104  [+0.007, +0.185] *  p = 7/252 = 0.0278  above 1/5, 0/5  runs 0.44/0.46/0.51/0.51/0.56 vs 0.31/0.34/0.38/0.39/0.56
  (c) all eight    +0.126  [+0.041, +0.212] *  p = 3/252 = 0.0119  above 3/5, 0/5  runs 0.33/0.37/0.39/0.48/0.55 vs 0.22/0.27/0.30/0.30/0.39
  growth (b)-(a)   -0.043  [-0.218, +0.108]  
   at last
  (a) <=100 nodes  +0.757  [+0.467, +1.048] *  p = 1/252 = 0.0040  above 5/5, 0/5  runs 0.41/0.89/0.92/0.95/1.42 vs 0.11/0.14/0.16/0.16/0.24
  (b) >=125 nodes  +0.082  [-0.078, +0.259]    p = 51/252 = 0.2024  above 2/5, 0/5  runs 0.20/0.26/0.31/0.54/0.65 vs 0.23/0.27/0.29/0.29/0.48
  (c) all eight    +0.420  [+0.212, +0.639] *  p = 2/252 = 0.0079  above 4/5, 0/5  runs 0.31/0.61/0.62/0.72/1.03 vs 0.19/0.20/0.21/0.23/0.36
  growth (b)-(a)   -0.675  [-0.871, -0.468] *

  colouring-trained GAT-Q-SAT and Graph-Q-SAT on random 3-SAT: mean MRIR at val (val_cross/) / at last (the logs of the note), and the difference GAT-Q-SAT minus Graph-Q-SAT
    uf50-218     GAT-Q-SAT  1.37 /  1.36  Graph-Q-SAT  0.92 /  0.59  difference  +0.45 /  +0.77
    uf100-430    GAT-Q-SAT  1.23 /  1.05  Graph-Q-SAT  1.07 /  0.37  difference  +0.15 /  +0.68
    uf250-1065   GAT-Q-SAT  1.70 /  1.46  Graph-Q-SAT  1.99 /  0.93  difference  -0.29 /  +0.53
    uuf50-218    GAT-Q-SAT  1.67 /  1.59  Graph-Q-SAT  0.99 /  0.64  difference  +0.68 /  +0.95
    uuf100-430   GAT-Q-SAT  1.42 /  1.23  Graph-Q-SAT  0.93 /  0.67  difference  +0.49 /  +0.56
    uuf250-1065  GAT-Q-SAT  1.32 /  1.37  Graph-Q-SAT  1.12 /  1.04  difference  +0.20 /  +0.33
    at val: GAT-Q-SAT ahead in the mean on 5 of the 6 families
    at last: GAT-Q-SAT ahead in the mean on 6 of the 6 families
  exact one-sided permutation test (as in --sensitivity (ii)) on the per-run MRIR of each family and on the run means over the six, and the joint contrast over the six
  all the runs (5 vs 5)
    val  uf50-218 30/252, uf100-430 95/252, uf250-1065 83/252, uuf50-218 23/252, uuf100-430 22/252, uuf250-1065 38/252; mean over the six +0.28, p = 55/252 = 0.2183
    val: GAT-Q-SAT minus Graph-Q-SAT over the six +0.282  [-0.404, +0.882]  
    last uf50-218 2/252, uf100-430 1/252, uf250-1065 1/252, uuf50-218 3/252, uuf100-430 4/252, uuf250-1065 5/252; mean over the six +0.64, p = 3/252 = 0.0119
    last: GAT-Q-SAT minus Graph-Q-SAT over the six +0.636  [+0.348, +0.915] *
  only the runs trained after the port (4 vs 4)
    val  uf50-218 4/70, uf100-430 5/70, uf250-1065 29/70, uuf50-218 4/70, uuf100-430 4/70, uuf250-1065 9/70; mean over the six +0.58, p = 6/70 = 0.0857
    val: GAT-Q-SAT minus Graph-Q-SAT over the six +0.583  [-0.024, +1.105]  
    last uf50-218 1/70, uf100-430 1/70, uf250-1065 1/70, uuf50-218 1/70, uuf100-430 1/70, uuf250-1065 1/70; mean over the six +0.81, p = 1/70 = 0.0143
    last: GAT-Q-SAT minus Graph-Q-SAT over the six +0.807  [+0.587, +1.032] *

(c) colouring-trained controls on random 3-SAT (ctrl_random/, last checkpoint; GAT-Q-SAT and Graph-Q-SAT from the logs of the note): mean MRIR
    family            Graph-Q-SAT Graph-Q-SAT wide Graph-Q-SAT deep Attention aggreg        GAT-Q-SAT   GAT-Q-SAT pool
    uf50-218                 0.59             0.83             1.34             0.34             1.36             1.31
    uf100-430                0.37             0.49             0.98             0.24             1.05             1.11
    uf250-1065               0.93             1.23             1.89             0.74             1.46             1.76
    uuf50-218                0.64             0.72             1.30             0.32             1.59             1.21
    uuf100-430               0.67             0.61             1.04             0.54             1.23             0.98
    uuf250-1065              1.04             0.85             1.26             0.96             1.37             1.12
  contrasts over the six families (mean of the differences of the group means), runs drawn once for all six, p as in --joint
  GAT-Q-SAT minus Graph-Q-SAT wide         +0.555  [+0.278, +0.864] *  p = 1/252 = 0.0040
  GAT-Q-SAT minus Graph-Q-SAT deep         +0.043  [-0.227, +0.314]    p = 95/252 = 0.3770
  GAT-Q-SAT minus Attention aggregation    +0.819  [+0.627, +1.039] *  p = 1/252 = 0.0040
  GAT-Q-SAT minus GAT-Q-SAT pool           +0.093  [-0.279, +0.498]    p = 92/252 = 0.3651
  Graph-Q-SAT wide minus Graph-Q-SAT       +0.081  [-0.239, +0.370]    p = 78/252 = 0.3095
  Graph-Q-SAT deep minus Graph-Q-SAT       +0.593  [+0.310, +0.867] *  p = 2/252 = 0.0079
  Attention aggregation minus Graph-Q-SAT  -0.182  [-0.424, -0.015] *  p = 12/252 = 0.0476
  GAT-Q-SAT pool minus Graph-Q-SAT         +0.543  [+0.128, +0.922] *  p = 8/252 = 0.0317

(d) conflicts and propagations, colouring-trained on colouring, last checkpoint (last/, whose MRIR are those of the note): per instance the ratio of the counter of MiniSat alone (results/minisat_counters, the baseline of the MRIR: with restarts on colouring) to the same counter in the episode of the model (the decisions of the model up to the cap, then VSIDS, the conflicts and propagations of the whole episode); for the conflicts a pseudo-count added to both counts (1, and 0 and 5 to compare); median over the instances, mean over the runs, bootstraps as in --joint
  MiniSat alone, decisions minus steps (steps = METADATA): 1 on 2202 satisfiable, 0 on 600 unsatisfiable
  episodes of the model (111681 rows of results/reeval_cap500), decisions minus model_iters: 1 on 88281 satisfiable, 0 on 23400 unsatisfiable
  no conflict: MiniSat alone on 47 of 801 instances, the model in 2902 of 24030 episodes (mostly flat30-60 and flat50-115); no propagation: 0 episodes

  conflicts with pseudo-count 0 (0/0 = 1, c/0 = infinite)
  GAT-Q-SAT minus Graph-Q-SAT (infinite run medians: 0)
  (a) <=100 nodes  +1.163  [+0.641, +1.829] *  (202 replicates not finite, left out)  p = 1/252
  (b) >=125 nodes  +1.404  [+0.995, +1.895] *  p = 1/252
  (c) all eight    +1.283  [+0.965, +1.687] *  (202 replicates not finite, left out)  p = 1/252
  growth (b)-(a)   +0.241  [-0.548, +0.979]    (202 replicates not finite, left out)
  GAT-Q-SAT minus Graph-Q-SAT deep (infinite run medians: 0)
  (a) <=100 nodes  +0.202  [-0.652, +0.785]    (1060 replicates not finite, left out)  p = 43/252
  (b) >=125 nodes  +0.552  [+0.085, +1.000] *  p = 1/252
  (c) all eight    +0.377  [-0.104, +0.724]    (1060 replicates not finite, left out)  p = 2/252
  growth (b)-(a)   +0.350  [-0.403, +1.342]    (1060 replicates not finite, left out)

  conflicts with pseudo-count 5
  GAT-Q-SAT minus Graph-Q-SAT (infinite run medians: 0)
  (a) <=100 nodes  +0.268  [+0.118, +0.400] *  p = 1/252
  (b) >=125 nodes  +1.168  [+0.813, +1.546] *  p = 1/252
  (c) all eight    +0.718  [+0.529, +0.913] *  p = 1/252
  growth (b)-(a)   +0.901  [+0.520, +1.326] *
  GAT-Q-SAT minus Graph-Q-SAT deep (infinite run medians: 0)
  (a) <=100 nodes  +0.030  [-0.109, +0.160]    p = 69/252
  (b) >=125 nodes  +0.482  [+0.105, +0.820] *  p = 2/252
  (c) all eight    +0.256  [+0.062, +0.427] *  p = 1/252
  growth (b)-(a)   +0.452  [+0.029, +0.833] *

  conflicts: reference / guided, pseudo-count 1
  GAT-Q-SAT minus Graph-Q-SAT
  (a) <=100 nodes  +0.629  [+0.348, +1.017] *  p = 1/252 = 0.0040  above 5/5, 0/5  runs 2.45/2.47/2.60/2.73/2.74 vs 1.85/1.91/1.92/2.05/2.11
  (b) >=125 nodes  +1.347  [+0.951, +1.810] *  p = 1/252 = 0.0040  above 5/5, 0/5  runs 2.72/2.78/2.98/3.10/3.34 vs 1.33/1.42/1.60/1.88/1.95
  (c) all eight    +0.988  [+0.766, +1.284] *  p = 1/252 = 0.0040  above 5/5, 0/5  runs 2.69/2.72/2.73/2.89/2.92 vs 1.66/1.69/1.76/1.90/2.00
  growth (b)-(a)   +0.718  [+0.134, +1.270] *
  GAT-Q-SAT minus Graph-Q-SAT deep
  (a) <=100 nodes  +0.111  [-0.260, +0.427]    p = 33/252 = 0.1310  above 2/5, 0/5  runs 2.45/2.47/2.60/2.73/2.74 vs 2.28/2.38/2.45/2.61/2.71
  (b) >=125 nodes  +0.537  [+0.087, +0.951] *  p = 1/252 = 0.0040  above 5/5, 0/5  runs 2.72/2.78/2.98/3.10/3.34 vs 2.10/2.41/2.46/2.60/2.65
  (c) all eight    +0.324  [+0.039, +0.560] *  p = 1/252 = 0.0040  above 5/5, 0/5  runs 2.69/2.72/2.73/2.89/2.92 vs 2.37/2.40/2.51/2.52/2.52
  growth (b)-(a)   +0.426  [-0.151, +1.019]  
  Graph-Q-SAT wide minus Graph-Q-SAT
  (a) <=100 nodes  +0.059  [-0.225, +0.338]    p = 81/252 = 0.3214  above 2/5, 0/5  runs 1.73/1.91/2.05/2.22/2.24 vs 1.85/1.91/1.92/2.05/2.11
  (b) >=125 nodes  +0.052  [-0.279, +0.424]    p = 92/252 = 0.3651  above 1/5, 0/5  runs 1.39/1.53/1.62/1.93/1.96 vs 1.33/1.42/1.60/1.88/1.95
  (c) all eight    +0.055  [-0.185, +0.316]    p = 77/252 = 0.3056  above 2/5, 0/5  runs 1.67/1.72/1.72/2.07/2.10 vs 1.66/1.69/1.76/1.90/2.00
  growth (b)-(a)   -0.007  [-0.389, +0.401]  
  mean over the runs of the median ratio of the conflicts
    family            Graph-Q-SAT        GAT-Q-SAT Graph-Q-SAT wide Attention aggreg   GAT-Q-SAT pool Graph-Q-SAT deep
    flat30-60                1.00             1.15             1.06             1.00             1.28             1.20
    flat50-115               1.89             2.32             1.85             1.52             2.28             2.06
    flat75-180               2.19             3.45             2.54             1.31             3.32             3.59
    flat100-239              2.80             3.47             2.66             0.95             2.91             3.10
    flat125-301              2.29             3.81             2.23             0.67             3.24             3.62
    flat150-360              1.76             3.35             1.70             0.59             2.50             2.85
    flat175-417              1.33             2.65             1.49             0.44             1.87             1.95
    flat200-479              1.16             2.11             1.33             0.52             1.73             1.36

  propagations: reference / guided
  GAT-Q-SAT minus Graph-Q-SAT
  (a) <=100 nodes  +0.226  [+0.086, +0.445] *  p = 1/252 = 0.0040  above 5/5, 0/5  runs 1.90/1.90/1.92/2.03/2.05 vs 1.63/1.70/1.71/1.81/1.83
  (b) >=125 nodes  +1.202  [+0.827, +1.620] *  p = 1/252 = 0.0040  above 5/5, 0/5  runs 2.57/2.65/2.78/2.99/3.18 vs 1.33/1.41/1.63/1.79/2.00
  (c) all eight    +0.714  [+0.528, +0.956] *  p = 1/252 = 0.0040  above 5/5, 0/5  runs 2.24/2.34/2.35/2.52/2.54 vs 1.56/1.57/1.66/1.81/1.82
  growth (b)-(a)   +0.976  [+0.514, +1.419] *
  GAT-Q-SAT minus Graph-Q-SAT deep
  (a) <=100 nodes  +0.000  [-0.163, +0.174]    p = 126/252 = 0.5000  above 2/5, 0/5  runs 1.90/1.90/1.92/2.03/2.05 vs 1.88/1.88/2.01/2.01/2.02
  (b) >=125 nodes  +0.496  [+0.076, +0.874] *  p = 2/252 = 0.0079  above 4/5, 0/5  runs 2.57/2.65/2.78/2.99/3.18 vs 2.05/2.17/2.40/2.47/2.60
  (c) all eight    +0.248  [+0.034, +0.448] *  p = 3/252 = 0.0119  above 4/5, 0/5  runs 2.24/2.34/2.35/2.52/2.54 vs 2.04/2.09/2.14/2.24/2.24
  growth (b)-(a)   +0.496  [+0.015, +0.920] *
  Graph-Q-SAT wide minus Graph-Q-SAT
  (a) <=100 nodes  -0.021  [-0.178, +0.176]    p = 96/252 = 0.3810  above 1/5, 0/5  runs 1.55/1.61/1.74/1.80/1.88 vs 1.63/1.70/1.71/1.81/1.83
  (b) >=125 nodes  +0.071  [-0.260, +0.423]    p = 85/252 = 0.3373  above 0/5, 1/5  runs 1.41/1.56/1.60/1.95/2.00 vs 1.33/1.41/1.63/1.79/2.00
  (c) all eight    +0.025  [-0.160, +0.248]    p = 96/252 = 0.3810  above 2/5, 0/5  runs 1.58/1.58/1.58/1.87/1.94 vs 1.56/1.57/1.66/1.81/1.82
  growth (b)-(a)   +0.092  [-0.275, +0.426]  
  mean over the runs of the median ratio of the propagations
    family            Graph-Q-SAT        GAT-Q-SAT Graph-Q-SAT wide Attention aggreg   GAT-Q-SAT pool Graph-Q-SAT deep
    flat30-60                1.04             1.06             1.05             1.02             1.07             1.08
    flat50-115               1.48             1.62             1.42             1.25             1.56             1.57
    flat75-180               1.93             2.39             1.98             1.26             2.19             2.45
    flat100-239              2.49             2.78             2.42             0.97             2.34             2.75
    flat125-301              2.16             3.46             2.18             0.75             3.01             3.27
    flat150-360              1.80             3.28             1.72             0.67             2.40             2.64
    flat175-417              1.36             2.52             1.53             0.51             1.86             2.02
    flat200-479              1.22             2.07             1.39             0.56             1.78             1.41
```

## python paper_numbers.py --e12

```
E1 - MiniSat as released (stock_minisat.sh), node 0, one thread per job, core 2; iso: alone on the node, load: 23 cores of the ballast of times_const.sh (24 jobs); wall seconds per instance, median / total over the 100
  flat200-479: MiniSat alone of the environment (campaign) pass 1 0.0150 / 2.25, pass 2 0.0150 / 2.25
    norestarts iso  pass 1 0.0119 / 1.41 | pass 2 0.0122 / 1.42
    norestarts load pass 1 0.0119 / 1.43 | pass 2 0.0122 / 1.43
    norestarts MiniSat alone (campaign, pass 1) / released (load, pass 1): median 1.26, total 1.57
    restarts   iso  pass 1 0.0108 / 1.20 | pass 2 0.0106 / 1.18
    restarts   load pass 1 0.0108 / 1.20 | pass 2 0.0108 / 1.20
    restarts   MiniSat alone (campaign, pass 1) / released (load, pass 1): median 1.40, total 1.87
    MiniSat alone of the environment timed with E2 (load 24): 0.0312 / 4.63 (over the campaign: median 2.08, total 2.06; over the released, no restarts, load, pass 1: median 2.62, total 3.23)
  uf250-1065: MiniSat alone of the environment (campaign) pass 1 1.2467 / 159.60, pass 2 1.2606 / 161.34
    norestarts iso  pass 1 0.3289 / 40.37 | pass 2 0.3289 / 40.38
    norestarts load pass 1 0.3284 / 40.40 | pass 2 0.3304 / 40.42
    norestarts MiniSat alone (campaign, pass 1) / released (load, pass 1): median 3.80, total 3.95
    restarts   iso  pass 1 0.4521 / 87.85 | pass 2 0.4511 / 87.76
    restarts   load pass 1 0.4524 / 87.87 | pass 2 0.4515 / 87.86
    restarts   MiniSat alone (campaign, pass 1) / released (load, pass 1): median 2.76, total 1.82
    MiniSat alone of the environment timed with E2 (load 24): 1.3868 / 189.88 (over the campaign: median 1.11, total 1.19; over the released, no restarts, load, pass 1: median 4.22, total 4.70)
  uuf250-1065: MiniSat alone of the environment (campaign) pass 1 3.8679 / 399.73, pass 2 3.8707 / 400.06
    norestarts iso  pass 1 0.9487 / 97.65 | pass 2 0.9483 / 97.78
    norestarts load pass 1 0.9507 / 97.83 | pass 2 0.9498 / 97.82
    norestarts MiniSat alone (campaign, pass 1) / released (load, pass 1): median 4.07, total 4.09
    restarts   iso  pass 1 3.0937 / 296.50 | pass 2 3.0871 / 296.43
    restarts   load pass 1 3.0956 / 296.63 | pass 2 3.0878 / 296.76
    restarts   MiniSat alone (campaign, pass 1) / released (load, pass 1): median 1.25, total 1.35
    MiniSat alone of the environment timed with E2 (load 24): 3.8946 / 423.88 (over the campaign: median 1.01, total 1.06; over the released, no restarts, load, pass 1: median 4.10, total 4.33)
  load against iso, median and total: within 1.8%; pass 2 against pass 1: within 2.1%

  the same search: released (iso, pass 1, no restarts) against the environment (MiniSat alone, E2)
    flat200-479 (SAT): conflicts differ on 0 of 100; decisions released minus environment from 0 to 7 (equal on 24); decisions of the environment minus the steps of METADATA [1]
    uf250-1065 (SAT): conflicts differ on 0 of 100; decisions released minus environment from 0 to 11 (equal on 6); decisions of the environment minus the steps of METADATA [1]
    uuf250-1065 (UNSAT): conflicts differ on 0 of 100; decisions released minus environment from 0 to 0 (equal on 100); decisions of the environment minus the steps of METADATA [0]
    (the environment stops when every clause is satisfied, the released MiniSat decides on the variables still unassigned; METADATA counts the steps, i.e., the decisions but the last on SAT)
    flat200-479: released, load, pass 1, no restarts: 16.20 us of wall time per decision (88498 decisions)
    uf250-1065: released, load, pass 1, no restarts: 5.31 us of wall time per decision (7612562 decisions)
    uuf250-1065: released, load, pass 1, no restarts: 5.35 us of wall time per decision (18279918 decisions)

  cap 10 to 1000, the median time of each evaluation of the random-trained seeds on the two largest random families (40 per cap) against that of the released MiniSat (load, the same pass): below it in
    norestarts pass 1: cap 10: 0 (median ratio 1.48 to 9.27, total 0, per instance 0); cap 50: 0 (median ratio 3.70 to 14.94, total 0, per instance 0); cap 500: 0 (median ratio 15.18 to 86.34, total 0, per instance 0); cap 1000: 0 (median ratio 26.51 to 185.95, total 0, per instance 0)
    norestarts pass 2: cap 10: 0 (median ratio 1.56 to 9.17, total 0, per instance 0); cap 50: 0 (median ratio 3.76 to 15.30, total 0, per instance 0); cap 500: 0 (median ratio 15.09 to 83.04, total 0, per instance 0); cap 1000: 0 (median ratio 26.39 to 183.58, total 0, per instance 0)
    cap 10, released with restarts, pass 1, the evaluations below it: Graph-Q-SAT uf50-218 uuf250-1065 0.86; Graph-Q-SAT uf50-218 uuf250-1065 0.89; Graph-Q-SAT uf50-218 uuf250-1065 0.88; Graph-Q-SAT uf50-218 uuf250-1065 0.91; Graph-Q-SAT uf50-218 uuf250-1065 0.94; Graph-Q-SAT uf100-430 uuf250-1065 0.88; GAT-Q-SAT uf50-218 uuf250-1065 0.90; GAT-Q-SAT uf50-218 uuf250-1065 0.93; GAT-Q-SAT uf50-218 uuf250-1065 0.88; GAT-Q-SAT uf50-218 uuf250-1065 0.97; GAT-Q-SAT uf50-218 uuf250-1065 0.96
    restarts   pass 1: cap 10: 11 (median ratio 0.86 to 6.73, total 8, per instance 0); cap 50: 0 (median ratio 1.14 to 10.84, total 0, per instance 0); cap 500: 0 (median ratio 4.66 to 62.67, total 0, per instance 0); cap 1000: 0 (median ratio 8.14 to 134.98, total 0, per instance 0)
    cap 10, released with restarts, pass 2, the evaluations below it: Graph-Q-SAT uf50-218 uuf250-1065 0.86; Graph-Q-SAT uf50-218 uuf250-1065 0.89; Graph-Q-SAT uf50-218 uuf250-1065 0.88; Graph-Q-SAT uf50-218 uuf250-1065 0.91; Graph-Q-SAT uf50-218 uuf250-1065 0.93; Graph-Q-SAT uf100-430 uuf250-1065 0.90; GAT-Q-SAT uf50-218 uuf250-1065 0.91; GAT-Q-SAT uf50-218 uuf250-1065 0.92; GAT-Q-SAT uf50-218 uuf250-1065 0.87; GAT-Q-SAT uf50-218 uuf250-1065 0.94; GAT-Q-SAT uf50-218 uuf250-1065 0.97
    restarts   pass 2: cap 10: 11 (median ratio 0.86 to 6.71, total 10, per instance 0); cap 50: 0 (median ratio 1.16 to 11.20, total 0, per instance 0); cap 500: 0 (median ratio 4.64 to 60.76, total 0, per instance 0); cap 1000: 0 (median ratio 8.12 to 134.34, total 0, per instance 0)
    flat200-479, the 30 evaluations at caps 50 to 1000: 144 to 3662 times the median of the released MiniSat with restarts (load, pass 1)

E2 - the parts of a decision of the model, under the load of 24 jobs (one thread, node 0): mean ms per decision of the model, and share of their sum
  flat_g50  Graph-Q-SAT  4907 decisions: solver 0.146 (0.4%) graph 3.052 (8.2%) tensor 0.066 (0.2%) forward 33.553 (90.4%) other 0.306 (0.8%); total 37.1 ms; a VSIDS decision of the tail 22.56 us, the decision of the model costs 1646 of them
  flat_a50  GAT-Q-SAT    4747 decisions: solver 0.127 (0.2%) graph 2.744 (4.9%) tensor 0.056 (0.1%) forward 52.992 (94.2%) other 0.344 (0.6%); total 56.3 ms; a VSIDS decision of the tail 21.84 us, the decision of the model costs 2576 of them
  flat_g500 Graph-Q-SAT 33359 decisions: solver 0.138 (0.4%) graph 2.641 (8.2%) tensor 0.048 (0.1%) forward 29.255 (90.5%) other 0.254 (0.8%); total 32.3 ms; a VSIDS decision of the tail 23.55 us, the decision of the model costs 1373 of them
  flat_a500 GAT-Q-SAT   27839 decisions: solver 0.140 (0.2%) graph 2.743 (4.9%) tensor 0.050 (0.1%) forward 52.918 (94.2%) other 0.324 (0.6%); total 56.2 ms; a VSIDS decision of the tail 23.82 us, the decision of the model costs 2359 of them
  uf_g50    Graph-Q-SAT  5000 decisions: solver 0.100 (0.3%) graph 2.141 (7.5%) tensor 0.054 (0.2%) forward 26.113 (91.0%) other 0.288 (1.0%); total 28.7 ms; a VSIDS decision of the tail 23.06 us, the decision of the model costs 1244 of them
  uf_a50    GAT-Q-SAT    4993 decisions: solver 0.101 (0.2%) graph 2.237 (4.5%) tensor 0.055 (0.1%) forward 46.433 (94.4%) other 0.358 (0.7%); total 49.2 ms; a VSIDS decision of the tail 21.02 us, the decision of the model costs 2340 of them
  uuf_g50   Graph-Q-SAT  5000 decisions: solver 0.099 (0.3%) graph 2.104 (7.4%) tensor 0.056 (0.2%) forward 25.719 (91.0%) other 0.271 (1.0%); total 28.2 ms; a VSIDS decision of the tail 22.21 us, the decision of the model costs 1272 of them
  uuf_a50   GAT-Q-SAT    5000 decisions: solver 0.096 (0.2%) graph 2.179 (4.7%) tensor 0.049 (0.1%) forward 43.598 (94.3%) other 0.329 (0.7%); total 46.3 ms; a VSIDS decision of the tail 21.75 us, the decision of the model costs 2126 of them
  Graph-Q-SAT: 28.2 to 37.1 ms per decision; forward 90.4 to 91.0%, graph 7.4 to 8.2%, solver 0.099 to 0.146 ms; 1244 to 1646 VSIDS decisions of the tail
  GAT-Q-SAT: 46.3 to 56.3 ms per decision; forward 94.2 to 94.4%, graph 4.5 to 4.9%, solver 0.096 to 0.140 ms; 2126 to 2576 VSIDS decisions of the tail
  all: VSIDS decision of the tail 21.02 to 23.82 us; model decision / VSIDS decision 1244 to 2576
  forward GAT-Q-SAT / Graph-Q-SAT, same family and cap (flat, cap 50): 1.58
  forward GAT-Q-SAT / Graph-Q-SAT, same family and cap (flat, cap 500): 1.81
  forward GAT-Q-SAT / Graph-Q-SAT, same family and cap (uf, cap 50): 1.78
  forward GAT-Q-SAT / Graph-Q-SAT, same family and cap (uuf, cap 50): 1.70

  replay_forward.py: the states of the first instance of the trajectory, both networks on each state, 5 passes; GAT-Q-SAT / Graph-Q-SAT of the median forward and of the total per pass
    flat_g500 151 states: median 1.77, total 1.77
    flat_a500 112 states: median 1.76, total 1.75
    uf_g50     51 states: median 1.89, total 1.75
    uf_a50     51 states: median 1.77, total 1.76
    uuf_g50    51 states: median 1.83, total 1.75
    uuf_a50    51 states: median 1.79, total 1.74
    range: median 1.76 to 1.89, total 1.74 to 1.77
```
