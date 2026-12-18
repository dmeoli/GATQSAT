# New experiments: implementation notes (branch feature/reeval-counters)

Nothing here has been compiled or run on a GPU or a server; the light Python
parts were run as said below. `paper_numbers.py` and `paper_numbers.py --latex`
print the same output, byte for byte, before and after the branch.

## Commits

| Commit | What |
|---|---|
| E5 `16a8b5a` (minisat `dd2ef68`) | MiniSat's decisions, conflicts and propagations of each episode in the evaluation logs |
| E3 `27bdfce` | `select_val_ckpt.py` and `results/val_ckpt.tsv` |
| E6 `e20cd12` | `pack_ckpts.py` and `runs/<run>/ckpt/` for the 54 runs of `RUNS` |
| CI `c708a9f` | `.github/workflows/reeval.yml`, `.github/scripts/reeval_matrix.py`, `CKPT`/`CKPT_SUBDIR` in `reeval.sh` |
| E1 `5164288` | `times/stock_minisat.sh` |
| E2 `3621de8` (minisat `2ac8c34`) | `--time_decisions`, `--dump_states` and `times/replay_forward.py` |

The submodule `minisat` has two new commits on its own branch
`feature/reeval-counters`, which must be pushed to its remote
(`dmeoli/minisat`) before this branch: the workflow checks out the submodule
at the recorded commit.

## E5: counters

`GymSolver` gets `get_decisions()`, `get_conflicts()` and `get_propagations()`,
MiniSat's own counters since the construction of the environment (so over the
whole episode, the simplification included, and the decisions of the agent
and of VSIDS together, plus the last call that finds the formula solved; they
are not `model_iters`). `gym_sat_Env.solver_counters()` returns them, or None
with a wrapper built before them. The per-problem lines of `evaluate()` get
three more columns at the end, `decisions`, `conflicts`, `propagations`
(`NA` when the environment does not give them): every reader of the logs goes
by column name (`csv.DictReader`), and `scores()` gives the same result on a
log with and without them (checked on a log of `runs/gqsat_gatqsat/reeval`).

The SWIG wrapper in the repository (`GymSolver_wrap.cxx`, `GymSolver.py`) was
not regenerated here (no swig on this machine): `make python-wrap` now
regenerates it when `swig` is installed (`SWIG=no` keeps the old one), and the
workflow uploads the regenerated files in the artifact `gymsolver`, to be
committed in the submodule. The tracked `_GymSolver.so` and
`GymSolver_wrap.o` are stale binaries, as before.

## E3: best validation checkpoint

    python select_val_ckpt.py --paper --ckpt-root <checkpoints> [--ckpt-root ...] --out results/val_ckpt.tsv
    python select_val_ckpt.py <run dir> ...

The validation MRIR is the scalar `data/median_relative_score__<val set>`
(tensorboardX's name for `data/median relative score: <val set>`), read by a
small TFRecord/protobuf reader. Event files of resumed runs are read in the
order of their creation time and merged by step, the last value winning. A
scalar at step s is written by `dqn.py` at `step_ctr - 1` right after saving
`model_<step_ctr>.chkp`, so it is mapped to `model_<s+1>.chkp`; when that file
is missing the first later checkpoint is taken (`best_ckpt_exact = 0`). This
never happened: all 54 are exact. Ties go to the first step reaching the
maximum, as `best_eval_so_far` in `dqn.py`. The last checkpoint is the one
with the largest step, i.e., the one of the logs of the note (`reeval.sh`); for
most runs it is a save after the end of an episode (e.g., `model_50104`), a few
updates after the network of the last validation point (`model_50000`).

Output of the run (54 runs, 30 on colouring and 24 on random 3-SAT): the best
checkpoint is never the last one (on `gqsat_graphdeep_s1` the two tie, and
the first step wins); the validation MRIR of the best one exceeds
that of the last validation point by 0.22 in the median (0.17 on colouring,
0.48 on random), 1.44 at most (`gqsat_graphqsat_uf100_s3`, best at step 7999).
Six runs have incomplete validation curves in their event files, so their
best is over what was logged: `Dec08_08-39-57_e63e47f25457` (22 points, up to
step 21999), `Nov13_03-55-51_c42e8ad320d8` (9, up to 8999),
`Dec23_14-42-44_90582559eea7` (17, up to 16999), `Nov14_03-26-36_54337a27a809`
(47), `gqsat_graphwide_s2` and `gqsat_gatqsat_uf100_s4` (49).

## E6: checkpoints in the repository

    python pack_ckpts.py --ckpt-root <checkpoints> [--ckpt-root ...] [--max-mb 60] [--force]

For each run of `RUNS` (looked up in `runs/`, then in each root, where the
most checkpoints are) `runs/<run>/ckpt/` holds `model.yaml`, the last and the
best-validation checkpoint, `CHECKPOINTS` (`last <file>`, `val <file>`) and
`status.yaml` stripped of the state of the optimizer and of the scheduler
(1.5 MB down to about 2 KB) and of the paths of the training machines
(`buffer_path`, `latest_model_name`, `logdir`; `args.logdir` set to
`runs/<run>`, which `evaluate.py` overrides anyway). All 54 stripped files
parse and keep `args`. Total: 41.3 MB, of which 33.9 MB are files not already
in `runs/` (the runs trained before the port already have all their
checkpoints there, so their copies add no git object). Sources: the 10 runs
from before the port from `runs/`, the coloring runs from the Drive folder
`neuroSAT_ckpts`, the 16 random runs `gqsat_*_uf*_s*` from its copy on the
external disk (they are only there).

## CI: `reeval.yml`

Manual (`workflow_dispatch`), with inputs `ckpt` (last|val), `cap` (default
500), `runs` (`all` or a list of runs of `RUNS`) and `eval_timeout`. The job
`build` (ubuntu-24.04, i.e., the current ubuntu-latest, chosen for its Python
3.12, whose headers the Makefile of MiniSat looks for under
`/usr/include/python3.12`) plans the matrix and builds `_GymSolver.so` once,
with swig. The `eval` jobs install CPU torch and `requirements.txt` and run
`reeval.sh one <run> <family> <cap>` with `CKPT=<ckpt> CKPT_SUBDIR=ckpt`, so
with the arguments of the note: the model drives MiniSat without restarts
(`--no_restarts`), and both baselines (with and without restarts) come from
the METADATA of the family. The families: the 8 flat ones for the runs trained
on colouring, the 6 random ones for the others (with `reeval.sh`'s
`data_path`: the test split for the training families, the whole family for
the others). All runs make 384 run/family pairs, so the families are grouped
two per job (192 jobs); each job uploads `tsv_<run>_<fam1>+<fam2>_max<cap>_<ckpt>`
and `collect` makes the tarball artifact `reeval_max<cap>_<ckpt>`. With
`CKPT=val` the logs are named `<family>-<model>-max<cap>-val.tsv`; the default
behaviour of `reeval.sh` is unchanged. Checked here: the planner (192 jobs for
`all`), the YAML, and `reeval.sh one` with a stub interpreter (it passes
`--model-dir runs/<run>/ckpt` and the right checkpoint for last and val).

## E1: stock MiniSat (`times/stock_minisat.sh`)

    CPUS="2 4 ... 48" NODE=0 PASSES=2 OUT=<dir> [MARKER=<file>] bash times/stock_minisat.sh

The repository's MiniSat has the gym hooks inside `Solver::search`, so the
stock solver is the last commit of MiniSat's authors in the history of the
submodule, `37dc6c6` (niklasso/minisat): `git archive` from the submodule, or
the GitHub archive of that commit checked against its SHA-256 (`3db05b02...`,
computed here; the downloaded tree is identical to `git archive`). It is built
unchanged with `-std=gnu++98 -fpermissive`, and the `minisat` (simp) binary is
run, as the environment uses SimpSolver with preprocessing. Restarts off is
`-rfirst=2147483647` (stock MiniSat has no switch; the first restart would
come after 2^31-1 conflicts), on is the default Luby schedule. Each instance
of flat200-479, uf250-1065 and uuf250-1065 is run in both modes, with wall
time (measured by the script), MiniSat's CPU time, decisions, conflicts,
propagations, the result and the steps of METADATA for the same setting (a
check that the stock solver takes the decisions of the environment at cap 0).
The jobs follow `times_const.sh`: one core each (`numactl --physcpubind
--membind`, else `taskset`), a queue on `CPUS`, ballast on the idle cores
until the pass ends, two passes for the A/A, an optional marker file.

## E2: timing of a decision and replay

    python evaluate.py ... --time_decisions decisions.tsv [--dump_states states/]
    python times/replay_forward.py --states states/<problem>.npz \
        --model runs/<A>/ckpt:<ckpt> --model runs/<B>/ckpt:<ckpt> [--reps 5] [--out replay.tsv]

`--time_decisions` (off by default) writes per decision: problem, step,
`model` (1 if the network's decision is used, 0 past the cap), `solver_sec`
(MiniSat's `step`, or the whole VSIDS tail past the cap), `graph_sec`
(`parse_state_as_graph`), `tensor_sec` and `forward_sec` (the conversion to
tensors and the network inside `GraphAgent.forward`), `act_sec` (the whole
`act`), and the vertices and edges of the graph; step 0 is the reset. The
writes fall inside "sec to solve", so a timed evaluation is not one for the
per-problem times. `--dump_states` saves the graphs given to the agent on the
first problem of each set (after the clock stops); `replay_forward.py` loads
them and gives them, in the same order, to each network in turn (A, B, A, B
per state, after a warm-up pass), one thread, timing conversion and network
apart, and prints the median per network. The loading of a network moved to
`evaluate.load_net`, used by both. Checked here with stubs for torch, gym and
GymSolver: the per-problem lines (with and without the counters), the timing
file and the npz of the states.

## What remains, and where

- push the two commits of the submodule `minisat`, then this branch;
- CI (GitHub): `reeval.yml` with `ckpt=last` and `ckpt=val` at cap 500 (and
  other caps if wanted); commit the regenerated wrapper from the artifact
  `gymsolver` into the submodule; the logs of `ckpt=last` should give back the
  scores of the logs of the note, while the times are not comparable to them;
- server (idle machine, as `times_const.sh`): `times/stock_minisat.sh`, and
  `evaluate.py --time_decisions` plus `--dump_states` on flat200-479,
  uf250-1065 and uuf250-1065 for one seed of each model, then
  `times/replay_forward.py` on the dumped states with the two networks.
