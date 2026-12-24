# GATQSAT: Graph-Q-SAT and GAT-Q-SAT

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/dmeoli/GATQSAT/blob/main/notebooks/gatqsat.ipynb)

A port of [Graph-Q-SAT](https://github.com/NVIDIA/GraphQSat) (Kurin et al.,
NeurIPS 2020) to the current releases of PyTorch and PyTorch Geometric, and
GAT-Q-SAT, which adds two edge-featured graph attention layers to the core block
of its network. Graph-Q-SAT learns the branching heuristic of MiniSat by Deep
Q-Learning on the bipartite graph of the formula, and its quality is measured by
the Median Relative Iteration Reduction (MRIR), i.e., the median over the
instances of the iterations of MiniSat divided by those of the model (above 1,
the model takes fewer decisions than MiniSat on at least half of the instances). The note in [`report/`](report)
compares the two models at matched training set, together with three controls
that separate the effect of the attention from that of the added parameters and
of the added depth.

## Contents

| Path | Description |
|---|---|
| `gqsat/models.py` | the encode-process-decode graph network, with the optional attention layers (`--use_attention`) and the attention aggregation (`--e2v-aggregator attention`) |
| `gqsat/` | learner, agents (also the restricted heuristics), replay buffer, command line (`utils.py`) |
| `minisat/` | the modified MiniSat 2.2 and its environment (SWIG `_GymSolver.so`) |
| `dqn.py`, `train.sh` | the training, and the entry point with the published configuration (`graphqsat`, `gatqsat`, `graphwide`, `attnagg`, `gatpool`, `graphdeep`) |
| `evaluate.py`, `evaluate.sh`, `reeval.sh` | the evaluation, one line per instance with the time, the iterations of the model and those of MiniSat with and without restarts; `reeval.sh` runs the evaluations of the note by phase |
| `make_metadata.py`, `add_metadata.py`, `minisat_counters.py` | the iterations of MiniSat on each instance of a family (`METADATA`), and its counters (`results/minisat_counters`) |
| `paper_numbers.py` | the tables of the note, from the logs |
| `make_plots.py`, `paper_analysis.py`, `transfer_study.py`, `figstyle.py` | the figures of the note, from the same logs; `transfer_study.py` also runs the evaluations on the SATLIB families |
| `data/` | the instances, from [SATLIB](https://www.cs.ubc.ca/~hoos/SATLIB/benchm.html), with the training, validation and test splits (`train_val_test_split.sh`, seed 123456) and the `METADATA` of each family |
| `runs/` | for each of the 54 runs (and for the sixth run of Graph-Q-SAT on coloring, `gqsat_graphqsat_retrain_not_in_paper`, which the note leaves out), the last checkpoint and the one with the best validation MRIR in `ckpt/` (with `model.yaml`, `status.yaml` and `CHECKPOINTS`, from `pack_ckpts.py`) and the logs of its evaluations (`reeval/`, `transfer/`); for the 10 runs trained before the port, also all their checkpoints, their event files and the logs written before the port |
| `results/times/` | the timed evaluations that give the seconds of Tables 5 and 6 and of Figure 10 (one CPU core each, always 24 running), in `const/`: both runs (`pass1/`, the one reported, and `pass2/`), each with MiniSat alone at cap 0 (`minisat/`), and the script that ran them; in `e12/`, MiniSat as released (`times/stock_minisat.sh`) and the parts of a decision of the guided solver (`--time_decisions`, `times/replay_forward.py`), with `e12.sh`, which ran them, and `e12_summary.py`; the other directories hold two earlier campaigns (`pass1/`, `pass2/` and `minisat/` on coloring, `rand/` and `rand10/` on random 3-SAT), not used in the note |
| `results/reeval_cap500/` | the complete re-evaluation at cap 500, one log per run and family as in `runs/<run>/reeval`: `last/` every run at the checkpoint of the note, `val/` at the one with the best validation MRIR, `val_cross/` the coloring-trained Graph-Q-SAT and GAT-Q-SAT at that checkpoint on the random families, `val_transfer/` the random-trained runs at that checkpoint on the coloring families, `ctrl_random/` the 20 coloring-trained controls on the random families (read by `paper_numbers.py --reeval`) |
| `results/minisat_counters/` | the decisions, conflicts and propagations of MiniSat alone, with and without restarts, on the test instances of each family (`minisat_counters.py`) |
| `report/` | the note (`latexmk -pdf gatqsat.tex`) and its figures |
| `notebooks/gatqsat.ipynb` | the trainings and the evaluations of the coloring-trained runs of the note on Colab in one *Run all* (the runs on random formulas are not in it: the first of each group was trained before the port, the other four with `SEED=1` to `4` and `GRAD_CLIP=1.0` through `train.sh` on a CPU server, and the logs of their evaluations are in `runs/`), which resumes from what is already on Drive |
| `slides/` | the talk on the note, whose frames (`slides/frames/`) are also those of the slides of [NeuroSAT](https://github.com/dmeoli/NeuroSAT) |

## The port

The original code is written for PyTorch 1.1 and for the releases of 2020 of
PyTorch Geometric and of the compiled extensions `torch-scatter` and `torch-sparse`,
which can no longer be installed together. In the port the aggregations come
from `torch_geometric.utils.scatter`, the environment is constructed without
`gym.make` (so that it runs with `gym` and with `gymnasium`), the SWIG wrapper
is rebuilt against `numpy` 2, and the checkpoints trained before the port load
with the current `GATConv` (`SATModel.reconcile_gat_lin_keys`, since the old
version stored the same linear map twice, as `lin_src` and `lin_dst`). Their
evaluation on the new stack reproduces the earlier scores (as a multiset, since
the earlier logs do not name the instances) in 233 of 344 evaluations (102 of
128 on coloring), and the MRIR changes by less than 0.08 in the others. The
retrained runs add a seed (`--seed`, or `SEED=<n> bash train.sh ...`).

## Usage

```sh
pip install -r requirements.txt   # or requirements-lock.txt, the environment of the note
cd minisat && make python-wrap && cd ..   # the environment of MiniSat

# train with the published configuration (variants: graphqsat, gatqsat, the
# controls graphwide, attnagg and graphdeep, and gatpool, described in train.sh)
bash train.sh graphqsat data/graph-coloring/train/flat50-115 data/graph-coloring/val/flat50-115 runs/graphqsat
SEED=1 bash train.sh gatqsat data/graph-coloring/train/flat50-115 data/graph-coloring/val/flat50-115 runs/gatqsat_s1
GRAD_CLIP=1.0 bash train.sh gatqsat data/uniform-random-3-sat/train/uf50-218 data/uniform-random-3-sat/val/uf50-218 runs/gatqsat_uf50

# evaluate a checkpoint, one runs/*.tsv  (add --no-cuda on CPU)
python evaluate.py --env-name sat-v0 --core-steps -1 --eps-final 0.0 \
    --no_restarts --test_time_max_decisions_allowed 500 \
    --eval-problems-paths data/graph-coloring/flat30-60 \
    --model-dir runs/<run> --model-checkpoint model_50000.chkp

# restricted heuristics (Shirokikh et al. 2023): trade model decisions for time
#   --release_after T    the model takes the first T decisions, VSIDS the others
#   --action_pool_size L one forward pass gives the L best actions, executed in order
#   --warmstart_release  the Q-values of the root initialize the activities of
#                        VSIDS, which then runs unaided
python evaluate.py ... --release_after 5 --action_pool_size 4
python evaluate.py ... --warmstart_release

# re-evaluate the trained checkpoints, logging both MiniSat baselines per problem
bash reeval.sh tables     # the flat families at cap 500, flat200-479 also at 50 and 1000
# (other phases: colouring, curves, seeds, depth, cross, random, aa, and transfer,
# which evaluates the random-trained runs on coloring)
python paper_numbers.py   # the note: MiniSat with restarts on coloring, without on random 3-SAT, the stronger one on the transfer panel
python paper_numbers.py --baseline no_restarts     # or with_restarts, best, stronger
python paper_numbers.py --latex                    # the rows of Tables 2 to 6 of the note
python paper_numbers.py --reeval                   # the checks of results/reeval_cap500 (STATS.md)

# the figures of the note from the logs in runs/ (the scripts also write a few
# figures that the note does not use)
python make_plots.py
python paper_analysis.py
python transfer_study.py --plot-only
# the evaluations of the transfer study (OUT_ROOT: where to write their logs)
OUT_ROOT=<logs> CKPT_ROOT=<checkpoints> python transfer_study.py
```

The logs of `results/times/const` (and `times_const.sh`, which reads the
checkpoints from `runs/<run>/ckpt`) call the two runs trained before the port
`gqsat_graphqsat_s1` and `gqsat_gatqsat_s1`, which in `RUNS` of `paper_numbers.py`
are `Dec08_08-39-57_e63e47f25457` and `Dec09_12-16-16_d4e65e7af705` (`TIMES_RUNS`);
all the other runs have the same name in both. The campaign ran from a copy of
commit `1a1f9e0`, with the `minisat` submodule at `213d2fc`; the later commits
add to the evaluation only the counters of MiniSat, read after the clock has
stopped, and a timing of the parts of a decision that is off by default
(only two readings of the clock per step of the environment are always made).

`requirements-lock.txt` is the environment of the timings and of the
evaluations on the CPU server, and `.github/workflows/reeval.yml` installs it to
re-evaluate the runs on the GitHub runners (one job per run and group of
families, `ckpt` last or val, any cap, the families of the note or given ones).
`results/times/const` holds the script of the timing campaign and its log next
to the timed logs. `results/times/e12` was run by `e12.sh` from a copy of commit
`12116d0` (the `minisat` submodule at `2ac8c34`) on the cores of the same node,
under the same load of 24 jobs (MiniSat as released also alone on the node);
`python paper_numbers.py --e12` gives its numbers. The states dumped for the
replay (`--dump_states`, 7 MB of `.npz`) are not in the repository. `results/val_ckpt.tsv` names, for each run, the last
checkpoint and the one with the best validation MRIR, and
`results/val_curves.tsv` holds every validation point of the 54 runs (and, in its last rows and in the last row of `val_ckpt.tsv`, of the sixth run of Graph-Q-SAT), from which
`python select_val_ckpt.py --from-curves results/val_curves.tsv` rebuilds the
former.

### Weighted MaxSAT in the branch and bound of SMS++

`smspp/` is a second environment (`--env-name maxsat-v0`): the branch and bound
of [SMS++](https://gitlab.com/smspp/smspp-project) on weighted MaxSAT instances,
whose relaxation in each node is OLL within a budget of calls of the SAT solver.
A state is the graph of the residual formula of the node to branch on, with the
rows of Graph-Q-SAT or, with `--bnb-features 1`, also the weights, the costs, the
best solution and the cores; an action fixes a variable, and the reward is
`-penalty` per node. A policy learned there, or here on MiniSat, is exported as
a TorchScript module that the `GQSATBranchRule` of SMS++ reads (libtorch only).
SMS++ is installed from any of its channels (Ubuntu PPA, conda-forge, Homebrew,
vcpkg, Conan, Spack, Nix, AUR, MSYS2, xmake), as described in the
[installation guide](https://gitlab.com/smspp/smspp-project/-/wikis/Installing-SMS++).

```sh
# the environment, against an installed SATBlock of SMS++ and pybind11
cmake -S smspp -B smspp/build -DCMAKE_PREFIX_PATH=<SMS++ install> \
      -Dpybind11_DIR=$(python -m pybind11 --cmakedir) -DPYBIND11_FINDPYTHON=ON
cmake --build smspp/build

# the steps of the rule of the cores of SMS++, the reference of the score
python smspp/make_metadata.py <train>:<eval>
bash train_maxsat.sh gatqsat <train> <eval> runs/maxsat_gatqsat

# a checkpoint as a TorchScript module for SMS++
python smspp/export_torchscript.py runs/<run>/model.yaml runs/<run>/model_50000.chkp policy.pt
```

## Citing

If you use this software, please cite it as

```bibtex
@software{meoli_gatqsat,
  title   = {{GAT-Q-SAT}: Graph Attention Q-learning for {SAT} branching},
  author  = {Meoli, Donato},
  license = {Apache-2.0},
  url     = {https://github.com/dmeoli/GATQSAT}
}
```

and the work it extends as

```bibtex
@inproceedings{kurin2020graphqsat,
  title     = {Can Q-Learning with Graph Networks Learn a Generalizable Branching Heuristic for a SAT Solver?},
  author    = {Kurin, Vitaly and Godil, Saad and Whiteson, Shimon and Catanzaro, Bryan},
  booktitle = {Advances in Neural Information Processing Systems 33},
  year      = {2020}
}
```

## Acknowledgements & License

Built on [Graph-Q-SAT](https://github.com/NVIDIA/GraphQSat) (Kurin et al.),
[Fei Wang](https://github.com/feiwang3311/minisat)'s env, the
[MiniSat](https://github.com/niklasso/minisat) solver, and
[PyTorch Geometric](https://github.com/pyg-team/pytorch_geometric)'s MetaLayer /
[Graph Nets](https://arxiv.org/abs/1806.01261). See [LICENSE](LICENSE).
