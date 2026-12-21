#!/usr/bin/env python3
"""
The numbers of the note, recomputed from the re-evaluation logs.

A log written by the current evaluate.py carries, for every problem, the
iterations of the model and both MiniSat baselines (with and without restarts),
so the same run can be read against either of them, or against the stronger of
the two on each instance.  The note uses "family": MiniSat with restarts on
graph colouring, where it is the stronger one and the one Kurin et al. compare
with, and MiniSat without restarts on uniform random 3-SAT, where the restarts
cost iterations on all the families but uuf50-218 (a tie) and uuf100-430.

Usage:
  python paper_numbers.py [--baseline family|no_restarts|with_restarts|best|stronger] [--cap 500]
  python paper_numbers.py --latex      # the rows of the tables of the note
  python paper_numbers.py --reeval     # the complete re-evaluation of results/reeval_cap500
  python paper_numbers.py --e12        # MiniSat as released and the parts of a decision
"""
import argparse
import decimal
import csv
import glob
import os
import statistics

# run -> (variant, training set); the four runs trained on unsatisfiable
# formulas are a control, and are kept apart from the others.  The colouring
# pair has five seeds: the runs trained before the port, the pair retrained on
# the current stack with the same configuration, and SEED=3, 4, 5 (checkpoints on
# Drive; their logs, like those of all the runs, under runs/<run>/reeval).
RUNS = {
    "Dec08_08-39-57_e63e47f25457": ("Graph-Q-SAT", "flat50-115"),
    "Dec09_12-16-16_d4e65e7af705": ("GAT-Q-SAT", "flat50-115"),
    "gqsat_graphqsat": ("Graph-Q-SAT", "flat50-115"),
    "gqsat_gatqsat": ("GAT-Q-SAT", "flat50-115"),
    # retrained with SEED=3, and the two
    # controls with SEED=1 and SEED=2: Graph-Q-SAT at the capacity of GAT-Q-SAT
    # (hidden layers of 104 units), and attention in place of the sum
    "gqsat_graphqsat_s3": ("Graph-Q-SAT", "flat50-115"),
    "gqsat_gatqsat_s3": ("GAT-Q-SAT", "flat50-115"),
    "gqsat_graphwide_s1": ("Graph-Q-SAT wide", "flat50-115"),
    "gqsat_graphwide_s2": ("Graph-Q-SAT wide", "flat50-115"),
    "gqsat_attnagg_s1": ("Attention aggregation", "flat50-115"),
    "gqsat_attnagg_s2": ("Attention aggregation", "flat50-115"),
    # two more seeds of the pair (SEED=4 and SEED=5), since the variation
    # across the seeds is of the order of the differences between the models
    "gqsat_graphqsat_s4": ("Graph-Q-SAT", "flat50-115"),
    "gqsat_gatqsat_s4": ("GAT-Q-SAT", "flat50-115"),
    "gqsat_graphqsat_s5": ("Graph-Q-SAT", "flat50-115"),
    "gqsat_gatqsat_s5": ("GAT-Q-SAT", "flat50-115"),
    # GAT-Q-SAT with attention in place of the mean that pools the global
    # attribute (train.sh gatpool), three seeds
    "gqsat_gatpool_s1": ("GAT-Q-SAT pool", "flat50-115"),
    "gqsat_gatpool_s2": ("GAT-Q-SAT pool", "flat50-115"),
    "gqsat_gatpool_s3": ("GAT-Q-SAT pool", "flat50-115"),
    # three more seeds of the two controls and two of GAT-Q-SAT pool, so that
    # every variant has five
    **{f"gqsat_{k}_s{s}": (v, "flat50-115")
       for k, v, ss in (("graphwide", "Graph-Q-SAT wide", (3, 4, 5)),
                        ("attnagg", "Attention aggregation", (3, 4, 5)),
                        ("gatpool", "GAT-Q-SAT pool", (4, 5)))
       for s in ss},
    # the control on depth: the layers of GAT-Q-SAT with all the attention
    # coefficients equal to 1 (train.sh graphdeep), five seeds
    "gqsat_graphdeep_s1": ("Graph-Q-SAT deep", "flat50-115"),
    "gqsat_graphdeep_s2": ("Graph-Q-SAT deep", "flat50-115"),
    "gqsat_graphdeep_s3": ("Graph-Q-SAT deep", "flat50-115"),
    "gqsat_graphdeep_s4": ("Graph-Q-SAT deep", "flat50-115"),
    "gqsat_graphdeep_s5": ("Graph-Q-SAT deep", "flat50-115"),
    "Dec21_01-59-59_6bed2aa9b612": ("Graph-Q-SAT", "uf50-218"),
    "Dec23_01-48-54_90582559eea7": ("Graph-Q-SAT", "uf100-430"),
    "Nov12_14-06-54_c42e8ad320d8": ("GAT-Q-SAT", "uf50-218"),
    "Nov13_03-55-51_c42e8ad320d8": ("GAT-Q-SAT", "uf100-430"),
    "Dec21_14-55-50_5eccdc34d583": ("Graph-Q-SAT", "uuf50-218"),
    "Dec23_14-42-44_90582559eea7": ("Graph-Q-SAT", "uuf100-430"),
    "Nov12_20-35-32_c42e8ad320d8": ("GAT-Q-SAT", "uuf50-218"),
    "Nov14_03-26-36_54337a27a809": ("GAT-Q-SAT", "uuf100-430"),
    # four more seeds of each model on each satisfiable training family
    # (SEED=1 to 4, GRAD_CLIP=1.0), trained on the current stack, so that the
    # runs trained before the port above are the fifth seed; the runs of
    # GAT-Q-SAT on uf100-430 were resumed from their last checkpoint with 8
    # threads instead of 4, and seeded again at the resumption
    **{f"gqsat_{m.lower().replace('-', '')}_{f[:-4]}_s{s}": (m, f)
       for m in ("Graph-Q-SAT", "GAT-Q-SAT") for f in ("uf50-218", "uf100-430")
       for s in (1, 2, 3, 4)},
}
FLAT = ["flat30-60", "flat75-180", "flat125-301", "flat150-360", "flat200-479"]
FLAT_ALL = ["flat30-60", "flat50-115", "flat75-180", "flat100-239",
            "flat125-301", "flat150-360", "flat175-417", "flat200-479"]
# the name of a variant in the file names of the logs
NAME = {"Graph-Q-SAT": "graphqsat", "GAT-Q-SAT": "gatqsat",
        "Graph-Q-SAT wide": "graphwide", "Attention aggregation": "attnagg",
        "GAT-Q-SAT pool": "gatpool", "Graph-Q-SAT deep": "graphdeep"}
VARIANTS = list(NAME)

# the colouring pair trained before the port (the first seed of each model)
CURVE_RUNS = {"Dec08_08-39-57_e63e47f25457", "Dec09_12-16-16_d4e65e7af705"}
COL = {"flat50-115"}
# the training families of the runs on random formulas, to select those runs:
# one run per model and family, never averaged across the families
SAT, UNSAT = {"uf50-218", "uf100-430"}, {"uuf50-218", "uuf100-430"}
RAND = ["uf50-218", "uf100-430", "uf250-1065",
        "uuf50-218", "uuf100-430", "uuf250-1065"]


def excluded():
    """The instances listed in the EXCLUDED of a SATLIB family: they are left
    out of every log, also of those written before they were excluded."""
    names = set()
    for d in glob.glob(os.path.join(SATLIB, "*", "EXCLUDED")):
        with open(d) as f:
            names.update(l.strip() for l in f if l.strip())
    return names


def scores(path, baseline, names=False):
    """Per-problem MRIR of one evaluation, read against the chosen baseline;
    "stronger" takes, over the problems of the log, the MiniSat run with fewer
    iterations in total. With names, the names of the problems come third."""
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    out_of_panel = excluded()
    rows = [r for r in rows if r.get("problem") not in out_of_panel]
    if baseline == "stronger":
        if not rows or not rows[0].get("model_iters"):
            return (None, None, None) if names else (None, None)
        nr = sum(float(r["minisat_no_restarts"]) for r in rows)
        wr = sum(float(r["minisat_with_restarts"]) for r in rows)
        baseline = "with_restarts" if wr < nr else "no_restarts"
    out, secs, probs = [], [], []
    if MIN_ITERS and rows and rows[0].get("model_iters"):
        rows = [r for r in rows if max(float(r["minisat_no_restarts"]),
                                       float(r["minisat_with_restarts"])) >= MIN_ITERS]
    for row in rows:
        try:
            secs.append(float(row["sec to solve"]))
        except (TypeError, ValueError):
            pass
        if row.get("model_iters"):          # re-evaluation log
            it = float(row["model_iters"])
            nr, wr = float(row["minisat_no_restarts"]), float(row["minisat_with_restarts"])
            b = {"no_restarts": nr, "with_restarts": wr, "best": min(nr, wr)}[baseline]
            out.append(b / it if MEASURE is None else counter_ratio(path, row, baseline))
            probs.append(row.get("problem"))
        elif row.get("score"):              # log before the port: only the score is there
            if baseline != "no_restarts":
                return (None, None, None) if names else (None, None)
            out.append(float(row["score"]))
            probs.append(row.get("problem"))
    return (out, secs, probs) if names else (out, secs)


REEVAL_ROOT = None   # set by --reeval-root when the logs live outside the repo

# None: the MRIR, on the decisions; "conflicts" or "propagations": the median
# over the instances of the ratio of that counter of MiniSat alone (the
# baseline, results/minisat_counters) to the same counter in the episode of
# the model (the last three columns of a log), read by scores (--reeval)
MEASURE = None
MINISAT_COUNTERS = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "results", "minisat_counters")
_COUNTERS = {}


def minisat_counters(dataset, baseline):
    """Instance -> row of results/minisat_counters for the family and the
    baseline (no_restarts or with_restarts)."""
    k = (dataset, baseline)
    if k not in _COUNTERS:
        sfx = {"no_restarts": "norestarts", "with_restarts": "restarts"}[baseline]
        with open(os.path.join(MINISAT_COUNTERS, f"{dataset}-{sfx}.tsv"), newline="") as f:
            _COUNTERS[k] = {r["instance"]: r for r in csv.DictReader(f, delimiter="\t")}
    return _COUNTERS[k]


# the pseudo-count added to both conflict counts, which are 0 on many small
# instances; with 0, a ratio 0/0 is 1 and c/0 is infinite
PSEUDO = 1


def counter_ratio(path, row, baseline):
    """The ratio of MEASURE of the baseline to that of the episode of the model
    on the instance of a row, for the conflicts with PSEUDO added to both."""
    dataset = os.path.basename(path).split("-max")[0].rsplit("-", 1)[0]
    ref = float(minisat_counters(dataset, baseline)[row["problem"]][MEASURE])
    own = float(row[MEASURE])
    if MEASURE != "conflicts":
        return ref / own
    if PSEUDO == 0 and own == 0:
        return 1.0 if ref == 0 else float("inf")
    return (ref + PSEUDO) / (own + PSEUDO)


# where the instances of a dataset are, as in reeval.sh and transfer_study.py
DATA = {"aim": "data/aim", "planning": "data/planning"}


# the transfer panel: the SATLIB families under data/satlib (one directory
# per family, the small-world levels as sw-lp0 ... sw-lp8 and sw-p0)
SATLIB = "data/satlib"

# instances on which MiniSat, with and without restarts, takes fewer decisions
# than this have (almost) nothing to branch on; they are kept in the MRIR, as in
# Kurin et al., and left out only in the robustness check (--min-iters)
MIN_ITERS = 0


def data_dir(dataset):
    if dataset in DATA:
        return DATA[dataset]
    if os.path.isdir(os.path.join(SATLIB, dataset)):
        return os.path.join(SATLIB, dataset)
    if dataset == "flat50-115":
        return "data/graph-coloring/test/flat50-115"
    if dataset.startswith("flat"):
        return f"data/graph-coloring/{dataset}"
    if dataset.endswith("250-1065"):
        return f"data/uniform-random-3-sat/{dataset}"
    return f"data/uniform-random-3-sat/test/{dataset}"


def cap0(dataset, baseline):
    """The MRIR at cap 0, i.e. of MiniSat without restarts (the solver the model
    drives, left alone) against the chosen baseline: 1 against itself, the
    median of the per-problem ratio against the run with restarts."""
    b = resolve(baseline, dataset)
    rows = []
    out_of_panel = excluded()
    with open(os.path.join(data_dir(dataset), "METADATA")) as f:
        for line in f:
            parts = line.strip().split(",")
            if len(parts) >= 3 and parts[0] not in out_of_panel:
                rows.append((float(parts[1]), float(parts[2])))
    if not rows:
        return None
    if b == "stronger":
        b = "with_restarts" if sum(w for _, w in rows) < sum(n for n, _ in rows) \
            else "no_restarts"
    pick = {"no_restarts": lambda n, w: n, "with_restarts": lambda n, w: w,
            "best": lambda n, w: min(n, w)}[b]
    return statistics.median(pick(n, w) / n for n, w in rows)


def resolve(baseline, dataset):
    """"family": with restarts on graph colouring, without on uniform random
    3-SAT, the stronger of the two on any other family (the transfer panel)."""
    if baseline == "family":
        if dataset.startswith("flat"):
            return "with_restarts"
        if dataset.startswith("u"):
            return "no_restarts"
        return "stronger"
    return baseline


# run -> (directory, suffix): the log of the run is read from there and only
# from there (--reeval, which fills it through use)
SOURCE = {}


def logs(run, dataset, cap, model):
    """The logs of one evaluation, in the order in which they are read."""
    if run in SOURCE:
        d, sfx = SOURCE[run]
        p = os.path.join(d, f"{dataset}-{model}-max{cap}{sfx}.tsv")
        return [p] if os.path.exists(p) else []
    dirs = [os.path.join("runs", run, "reeval"), os.path.join("runs", run),
            os.path.join("runs", run, "transfer")]
    if REEVAL_ROOT:
        dirs.insert(0, os.path.join(REEVAL_ROOT, run))
    return [p for d in dirs
            if os.path.exists(p := os.path.join(d, f"{dataset}-{model}-max{cap}.tsv"))]


def cell(run, dataset, cap, baseline, model):
    baseline = resolve(baseline, dataset)
    for p in logs(run, dataset, cap, model):
        sc, secs = scores(p, baseline)
        if sc:
            return statistics.median(sc), statistics.median(secs) if secs else None
    return None, None


def per_problem(run, dataset, cap, baseline, model):
    """Problem -> MRIR of the evaluation that cell reads, or None."""
    baseline = resolve(baseline, dataset)
    for p in logs(run, dataset, cap, model):
        sc, _, probs = scores(p, baseline, names=True)
        if sc:
            return dict(zip(probs, sc))
    return None


# the confidence intervals of the differences between two groups of runs
BOOT_REPS, BOOT_LEVEL = 10000, 0.95


def boot_delta(va, ta, vb, tb, dataset, cap, baseline, reps=BOOT_REPS, seed=0):
    """Mean MRIR of the group (va, ta) minus that of (vb, tb) on a family, and
    the percentile interval of this difference from a two-level bootstrap: in
    every replicate the runs of each group are drawn with replacement, and the
    instances are drawn with replacement once and shared by all the runs (every
    run is evaluated on the same instances); the MRIR of a run is the median
    over the drawn instances, that of a group the mean over its drawn runs.
    Returns (difference, low, high), or None if a group has no log."""
    import numpy as np
    groups = []
    for v, t in ((va, ta), (vb, tb)):
        rs = [per_problem(r, dataset, cap, baseline, NAME[v])
              for r, (rv, rt) in RUNS.items() if rv == v and rt in t]
        groups.append([d for d in rs if d])
    if not all(groups):
        return None
    common = sorted(set.intersection(*(set(d) for g in groups for d in g)))
    a, b = (np.array([[d[p] for p in common] for d in g]) for g in groups)
    point = np.median(a, 1).mean() - np.median(b, 1).mean()
    rng = np.random.default_rng(seed)
    n, out = len(common), np.empty(reps)
    for k in range(reps):
        i = rng.integers(0, n, n)
        ma, mb = np.median(a[:, i], 1), np.median(b[:, i], 1)
        out[k] = (ma[rng.integers(0, len(ma), len(ma))].mean()
                  - mb[rng.integers(0, len(mb), len(mb))].mean())
    q = (1 - BOOT_LEVEL) / 2
    return point, float(np.quantile(out, q)), float(np.quantile(out, 1 - q))


# the running times of Table 5: the five seeds of the colouring pair on
# flat200-479; a directory of results/times/<campaign>/pass<n> is named after
# the checkpoint, the seed trained before the port being _s1 (TIMES_RUNS), and
# minisat/ holds MiniSat alone at cap 0. The campaign of the paper is
# results/times/const (see SEEDS_TIMES below); the older directories pass1,
# pass2 and minisat are read only when it is missing
TIMES_ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results", "times")
TIMES_RUNS = {"gqsat_graphqsat_s1": "Dec08_08-39-57_e63e47f25457",
              "gqsat_gatqsat_s1": "Dec09_12-16-16_d4e65e7af705"}


def seconds(variant, cap, npass=1):
    """Per-seed median seconds per instance of the colouring pair on
    flat200-479 at a cap, from results/times/const/pass<npass> (or the older
    results/times/pass<npass>), in the order of RUNS."""
    model = NAME[variant]
    by_run = {}
    root = SEEDS_TIMES if os.path.isdir(SEEDS_TIMES) else TIMES_ROOT
    for d in glob.glob(os.path.join(root, f"pass{npass}", "*")):
        p = os.path.join(d, f"flat200-479-{model}-max{cap}.tsv")
        if not os.path.exists(p):
            continue
        with open(p) as f:
            secs = [float(r["sec to solve"]) for r in csv.DictReader(f, delimiter="\t")]
        if secs:
            name = os.path.basename(d)
            by_run[TIMES_RUNS.get(name, name)] = statistics.median(secs)
    return [by_run[r] for r, (v, t) in RUNS.items() if v == variant and r in by_run]


# the running times of Table 6: the runs trained on random 3-SAT on the two
# largest random families, each evaluation pinned to one core of node 0 of
# the CPU server with one thread; results/times/const holds all five seeds of
# each model and training family at caps 10 to 1000 and MiniSat alone, all run
# under the same load (always 24 jobs running), pass1 and pass2; the earlier
# campaign on the runs trained before the port alone is in rand and rand10
RAND_TIMED = ("uf250-1065", "uuf250-1065")
SEEDS_TIMES = os.path.join(TIMES_ROOT, "const")


def rand_times(run, model, dataset, cap, npass=1):
    """Seconds per instance of a random-trained run (or, with run None, of
    MiniSat alone) on a family of RAND_TIMED, from results/times/const if
    there, else from the earlier campaign (rand, and rand10 at cap 10)."""
    if os.path.isdir(SEEDS_TIMES):
        d = os.path.join(SEEDS_TIMES, f"pass{npass}")
        p = (os.path.join(d, f"minisat/{dataset}.tsv") if run is None else
             os.path.join(d, f"{run}/{dataset}-{model}-max{cap}.tsv"))
    else:
        d = os.path.join(TIMES_ROOT, "rand10" if cap == 10 else "rand")
        p = (os.path.join(d, f"minisat/pass{npass}/{dataset}.tsv") if run is None else
             os.path.join(d, f"pass{npass}/{run}/{dataset}-{model}-max{cap}.tsv"))
    if not os.path.exists(p):
        return None
    with open(p) as f:
        return [float(r["sec to solve"]) for r in csv.DictReader(f, delimiter="\t")]


def rand_seconds(run, model, dataset, cap, npass=1):
    """Median of rand_times."""
    secs = rand_times(run, model, dataset, cap, npass)
    return statistics.median(secs) if secs else None


def rand_group_seconds(variant, trained, dataset, cap, npass=1):
    """Per-seed medians of rand_times over the runs of a group that were timed."""
    vals = [rand_seconds(r, NAME[variant], dataset, cap, npass)
            for r, (v, t) in RUNS.items() if v == variant and t == trained]
    return [x for x in vals if x is not None]


def group_runs(variant, trained, dataset, cap, baseline, idx=0, runs=None):
    """Per-run medians (idx 0 the MRIR, 1 the seconds) of the runs of a group
    that have a log for this cell; runs, if given, restricts the group."""
    name = NAME[variant]
    vals = [cell(r, dataset, cap, baseline, name)[idx]
            for r, (v, t) in RUNS.items()
            if v == variant and t in trained and (runs is None or r in runs)
]
    return [v for v in vals if v is not None]


def group(variant, trained, dataset, cap, baseline, idx=0, runs=None):
    """Mean over the runs of the group of the per-run median."""
    vals = group_runs(variant, trained, dataset, cap, baseline, idx, runs)
    return statistics.fmean(vals) if vals else None


def fmt(v, w=6, d=2):
    return f"{v:{w}.{d}f}" if v is not None else " " * (w - 1) + "-"


def latex(b, cap):
    """The rows of the tables of the note, as they are written in the
    .tex, so that they are pasted and never copied by hand: Table 2 (per seed,
    in the order of RUNS, the mean, the difference and its interval from
    boot_delta), Table 3
    (the coloring-trained variants, GAT-Q-SAT pool last), Table 4 (uniform random 3-SAT) and
    Table 5 (flat200-479 against the cap: median seconds, from results/times,
    and MRIR, both as the mean over the five seeds) and Table 6 (the
    random-trained runs on uf250-1065 and uuf250-1065: median seconds,
    from results/times/rand, run by run)."""
    tex = lambda v: f"{v:.2f}" if v is not None else "--"
    seed_runs = lambda v: [r for r, (var, t) in RUNS.items() if var == v and t in COL]
    print("% Table 2 (tab:numbers)")
    for d in FLAT_ALL:
        cells, means = [], []
        for v in ("Graph-Q-SAT", "GAT-Q-SAT"):
            vals = [cell(r, d, cap, b, NAME[v])[0] for r in seed_runs(v)]
            m = group(v, COL, d, cap, b)
            means.append(m)
            cells.append("/".join(tex(x) for x in vals) + f" & {tex(m)}")
        delta = f"${means[1] - means[0]:+.2f}$" if None not in means else "--"
        ci = boot_delta("GAT-Q-SAT", COL, "Graph-Q-SAT", COL, d, cap, b)
        ci = f"$[{ci[1]:+.2f},{ci[2]:+.2f}]$" if ci else "--"
        print(f"\\code{{{d}}} & " + " & ".join(cells) + f" & {delta} & {ci} \\\\")
    print("% Table 3 (tab:controls)")
    order = ["Graph-Q-SAT", "Graph-Q-SAT wide", "Graph-Q-SAT deep", "Attention aggregation", "GAT-Q-SAT",
             "GAT-Q-SAT pool"]
    for d in FLAT_ALL:
        print(f"\\code{{{d}}} & " + " & ".join(tex(group(v, COL, d, cap, b)) for v in order)
              + " \\\\")
    print("% Table 4 (tab:unsat)")
    # the runs trained on uf50-218, those trained on uf100-430 (never averaged
    # together, since they are trained on different families) and the
    # coloring-trained ones: the mean over the seeds of each model and
    # training family, and under it the min--max of the seeds of the random-trained runs
    small = lambda x: f"{{\\scriptsize {x}}}"
    for trained in ({"uf50-218"}, {"uf100-430"}, COL):
        for v in ("Graph-Q-SAT", "GAT-Q-SAT"):
            print(f"{v:11s} & " + " & ".join(tex(group(v, trained, d, cap, b))
                                             for d in RAND) + " \\\\")
            if trained != COL:
                rng = [group_runs(v, trained, d, cap, b) for d in RAND]
                n = min(len(x) for x in rng)
                print(small(f"\\quad min--max of {n} runs") + " & "
                      + " & ".join(small(f"{min(x):.2f}--{max(x):.2f}") for x in rng)
                      + " \\\\")
    print("% Table 5 (tab:budget)")
    for v in ("Graph-Q-SAT", "GAT-Q-SAT"):
        cells, rng = [], []
        for c in (50, 500, 1000):
            s = seconds(v, c)
            m = group_runs(v, COL, "flat200-479", c, b)
            cells += [tex(statistics.fmean(s) if s else None),
                      tex(group(v, COL, "flat200-479", c, b))]
            rng += [small(f"{min(s):.2f}--{max(s):.2f}") if s else "--",
                    small(f"{min(m):.2f}--{max(m):.2f}") if m else "--"]
        print(f"{v:11s} & " + " & ".join(cells) + " \\\\")
        print(small("range") + " & " + " & ".join(rng) + " \\\\")
    print("% Table 6 (tab:randtime)")
    caps = (10, 50, 500, 1000)
    for v in ("Graph-Q-SAT", "GAT-Q-SAT"):
        for t in ("uf50-218", "uf100-430"):
            g = [rand_group_seconds(v, t, d, c) for d in RAND_TIMED for c in caps]
            if not all(g):
                continue
            n = min(len(x) for x in g)
            print(f"{v:11s} & \\code{{{t}}} & "
                  + " & ".join(tex(statistics.fmean(x)) for x in g) + " \\\\")
            if n > 1:  # the range of the seeds, to one decimal (half up)
                r1 = lambda x: str(decimal.Decimal(repr(round(x, 6))).quantize(
                    decimal.Decimal("0.1"), decimal.ROUND_HALF_UP))
                print(" & " + small("range") + " & "
                      + " & ".join(small(f"{r1(min(x))}--{r1(max(x))}") for x in g) + " \\\\")
    print("MiniSat alone & & " + " & ".join(tex(rand_seconds(None, None, d, 0)) for d in RAND_TIMED) + " \\\\")


# the SATLIB families of the transfer panel and the small-world levels, as in
# transfer_study.py, evaluated at cap 200
TRANSFER = ["aim", "jnh", "dubois", "pret", "pigeon-hole", "parity", "ais",
            "inductive-inference", "circuit", "beijing", "hanoi", "planning",
            "quasigroup"] + [f"sw-lp{k}" for k in range(9)] + ["sw-p0"]


def comparisons(cap):
    """The comparisons of the note, in the order of --bootstrap: a list of
    (title, va, ta, vb, tb, families, cap), each the difference va minus vb
    on every family of the list."""
    g, a = "Graph-Q-SAT", "GAT-Q-SAT"
    out = [(f"Table 2 - colouring-trained on colouring, cap {cap}: {a} minus {g}",
            a, COL, g, COL, FLAT_ALL, cap)]
    for v in ("Graph-Q-SAT deep", "Graph-Q-SAT wide", "Attention aggregation", "GAT-Q-SAT pool"):
        for w in (a, g):
            out.append((f"Table 3 - colouring, cap {cap}: {v} minus {w}",
                        v, COL, w, COL, FLAT_ALL, cap))
    for t in ("uf50-218", "uf100-430"):
        out.append((f"Figure 6 - trained on {t}, on colouring, cap {cap}: {a} minus {g}",
                    a, {t}, g, {t}, FLAT_ALL, cap))
    out.append((f"Figure 5 - colouring-trained on random 3-SAT, cap {cap}: {a} minus {g}",
                a, COL, g, COL, RAND, cap))
    for t in ("uf50-218", "uf100-430"):
        out.append((f"Table 4 - trained on {t}, cap {cap}: {a} minus {g}",
                    a, {t}, g, {t}, RAND, cap))
    out.append((f"Figures 7 and 8 - colouring-trained on SATLIB, cap 200: {a} minus {g}",
                a, COL, g, COL, TRANSFER, 200))
    return out


def bootstrap(b, cap):
    """The difference of the mean MRIR and its interval (boot_delta) for each
    comparison of the note: an interval that excludes 0 is marked with *."""
    def row(d, va, ta, vb, tb, c):
        r = boot_delta(va, ta, vb, tb, d, c, b)
        if r is None:
            return f"  {d:20s}      -"
        m, lo, hi = r
        return f"  {d:20s} {m:+6.2f}  [{lo:+6.2f}, {hi:+6.2f}]{' *' if lo > 0 or hi < 0 else ''}"
    print(f"baseline = {b}, {int(BOOT_LEVEL * 100)}% intervals, {BOOT_REPS} replicates")
    for title, va, ta, vb, tb, fams, c in comparisons(cap):
        print(f"\n{title}")
        for d in fams:
            print(row(d, va, ta, vb, tb, c))


# ---------------------------------------------------------------------------
# The statistics of the revision (--joint, --multiplicity, --sensitivity and
# --times). Their bootstraps draw the indices in the order of boot_delta (per
# replicate the instances, then the runs of each group), so that with the
# same seed the interval of one family is the one of --bootstrap; the medians
# over the drawn instances are then taken for all the replicates at once.

# the runs trained before the port (those not named gqsat_*), and the sixth,
# unplanned run of Graph-Q-SAT on colouring, which is not in RUNS
PRE_PORT = {r for r in RUNS if not r.startswith("gqsat_")}
SIXTH = "gqsat_graphqsat_retrain_not_in_paper"
SMALL, LARGE = FLAT_ALL[:4], FLAT_ALL[4:]


def runs_of(variant, trained, drop=(), add=()):
    """The runs of a group, in the order of RUNS, without those in drop and
    with those in add."""
    return [r for r, (v, t) in RUNS.items()
            if v == variant and t in trained and r not in drop] + list(add)


_PER_PROBLEM = {}   # the logs read by mats, read once


def mats(groups, dataset, cap, baseline):
    """For groups [(variant, runs), ...], the per-problem MRIR of each group as
    an array (its runs with a log x the problems common to all the groups), or
    None if a group has no log."""
    import numpy as np
    ds = []
    for v, rs in groups:
        g = []
        for r in rs:
            k = (r, dataset, cap, baseline, NAME[v])
            if k not in _PER_PROBLEM:
                _PER_PROBLEM[k] = per_problem(*k)
            g.append(_PER_PROBLEM[k])
        ds.append([d for d in g if d])
    if not all(ds):
        return None
    common = sorted(set.intersection(*(set(d) for g in ds for d in g)))
    return [np.array([[d[p] for p in common] for d in g]) for g in ds]


def drawn(a, inst, runs):
    """The MRIR (replicates x runs) of the drawn runs of a group, each the
    median over the drawn instances."""
    import numpy as np
    return np.take_along_axis(np.median(a[:, inst], axis=2).T, runs, axis=1)


def mean_agg(x):
    return x.mean(-1)


def gmean_agg(x):
    import numpy as np
    return np.exp(np.log(x).mean(-1))


def interval(out, level=BOOT_LEVEL):
    import numpy as np
    q = (1 - level) / 2
    return float(np.quantile(out, q)), float(np.quantile(out, 1 - q))


def boot_reps(a, b, reps=BOOT_REPS, seed=0, agg=mean_agg):
    """The point value and the replicates of the difference between the groups
    a and b (arrays of mats) on one family, drawn as in boot_delta; agg is the
    statistic of a group over its runs (the mean in boot_delta)."""
    import numpy as np
    rng = np.random.default_rng(seed)
    n, sa, sb = a.shape[1], len(a), len(b)
    inst = np.empty((reps, n), dtype=np.intp)
    ra = np.empty((reps, sa), dtype=np.intp)
    rb = np.empty((reps, sb), dtype=np.intp)
    for k in range(reps):
        inst[k] = rng.integers(0, n, n)
        ra[k] = rng.integers(0, sa, sa)
        rb[k] = rng.integers(0, sb, sb)
    point = agg(np.median(a, 1)) - agg(np.median(b, 1))
    return float(point), agg(drawn(a, inst, ra)) - agg(drawn(b, inst, rb))


def joint_reps(groups, fams, cap, baseline, reps=BOOT_REPS, seed=0, agg=mean_agg):
    """The two-way bootstrap of groups [(variant, runs), ...] on a list of
    families: in every replicate the runs of each group are drawn once, for
    all the families (the same run is evaluated on all of them), and the
    instances are drawn per family and shared by all the runs. Returns the
    point values and the replicates, each a dict family -> [statistic of each
    group], and the arrays of mats."""
    import numpy as np
    A = {d: mats(groups, d, cap, baseline) for d in fams}
    sizes = [len(x) for x in A[fams[0]]]
    if not all([len(x) for x in A[d]] == sizes for d in fams):
        raise ValueError("joint_reps: a run lacks a log on some family")
    rng = np.random.default_rng(seed)
    runs = [np.empty((reps, m), dtype=np.intp) for m in sizes]
    inst = {d: np.empty((reps, A[d][0].shape[1]), dtype=np.intp) for d in fams}
    for k in range(reps):
        for r, m in zip(runs, sizes):
            r[k] = rng.integers(0, m, m)
        for d in fams:
            n = inst[d].shape[1]
            inst[d][k] = rng.integers(0, n, n)
    point = {d: [float(agg(np.median(x, 1))) for x in A[d]] for d in fams}
    out = {d: [agg(drawn(x, inst[d], r)) for x, r in zip(A[d], runs)] for d in fams}
    return point, out, A


def run_means(A, fams, k):
    """Per run of group k, the mean over the families of its MRIR."""
    import numpy as np
    return np.mean([np.median(A[d][k], 1) for d in fams], 0)


def perm_test(x, y):
    """Exact one-sided permutation test on the difference of the means of x
    and y, in the direction of the observed one: the number of splits of the
    pooled values at least as extreme, and the number of splits."""
    import itertools
    import numpy as np
    z = np.r_[x, y]
    obs = x.mean() - y.mean()
    s = 1 if obs >= 0 else -1
    c = t = 0
    for idx in itertools.combinations(range(len(z)), len(x)):
        m = np.zeros(len(z), bool)
        m[list(idx)] = True
        t += 1
        c += s * (z[m].mean() - z[~m].mean()) >= s * obs - 1e-12
    return c, t


def excl(lo, hi):
    return " *" if lo > 0 or hi < 0 else "  "


def seeds_str(x):
    return "/".join(f"{v:.2f}" for v in x)


JOINT = [("GAT-Q-SAT", "Graph-Q-SAT"), ("GAT-Q-SAT", "Graph-Q-SAT deep"),
         ("Graph-Q-SAT deep", "Graph-Q-SAT"), ("Graph-Q-SAT wide", "Graph-Q-SAT"),
         ("GAT-Q-SAT", "Graph-Q-SAT wide"), ("Attention aggregation", "Graph-Q-SAT"),
         ("GAT-Q-SAT pool", "GAT-Q-SAT")]
SETS = (("(a) <=100 nodes", SMALL), ("(b) >=125 nodes", LARGE), ("(c) all eight", FLAT_ALL))


def joint_block(groups, fams_sets, cap, b, agg=mean_agg, perm=True):
    """The contrast of the first group minus the second over each set of
    families of fams_sets (a mean over the families of the difference of the
    group statistics), from one two-way bootstrap over all the families, and
    the growth from the first set to the second."""
    allf = [d for d in FLAT_ALL if any(d in fs for _, fs in fams_sets)]
    pt, out, A = joint_reps(groups, allf, cap, b, agg=agg)
    diff = lambda v, fs: sum(v[d][0] - v[d][1] for d in fs) / len(fs)
    for lab, fs in fams_sets:
        lo, hi = interval(diff(out, fs))
        line = f"  {lab:16s} {diff(pt, fs):+6.3f}  [{lo:+6.3f}, {hi:+6.3f}]{excl(lo, hi)}"
        if perm:
            x, y = run_means(A, fs, 0), run_means(A, fs, 1)
            c, t = perm_test(x, y)
            line += (f"  p = {c}/{t} = {c / t:.4f}  above {(x > y.max()).sum()}/{len(x)},"
                     f" {(y > x.max()).sum()}/{len(y)}  runs {seeds_str(sorted(x))} vs {seeds_str(sorted(y))}")
        print(line)
    (_, f1), (_, f2) = fams_sets[0], fams_sets[1]
    lo, hi = interval(diff(out, f2) - diff(out, f1))
    print(f"  {'growth (b)-(a)':16s} {diff(pt, f2) - diff(pt, f1):+6.3f}  [{lo:+6.3f}, {hi:+6.3f}]{excl(lo, hi)}")


def joint(b, cap):
    """The contrasts of the colouring-trained variants over sets of families,
    with runs shared by the families (joint_reps), and the share of the gap
    between GAT-Q-SAT and Graph-Q-SAT closed by Graph-Q-SAT deep."""
    print(f"baseline = {b}, cap {cap}, colouring-trained on colouring: two-way bootstrap"
          f" (runs drawn once per replicate for all the families, instances per family),"
          f" {BOOT_REPS} replicates, seed 0, {int(BOOT_LEVEL * 100)}% intervals")
    print("contrast: mean over the families of the difference of the group means;"
          " growth: (b) minus (a) in the same replicates")
    print("p: exact one-sided permutation test on the run means over the families"
          " (splits at least as extreme / C(10,5)); above: runs of the first group above"
          " all those of the second, and conversely\n")
    for va, vb in JOINT:
        print(f"{va} minus {vb}")
        joint_block([(va, runs_of(va, COL)), (vb, runs_of(vb, COL))], SETS, cap, b)
        print()
    share(b, cap)


def share(b, cap):
    """The share of the gap between GAT-Q-SAT and Graph-Q-SAT closed by
    Graph-Q-SAT deep on the families from 125 nodes (in --joint)."""
    import numpy as np
    a, g, dp = "GAT-Q-SAT", "Graph-Q-SAT", "Graph-Q-SAT deep"
    print(f"share of the gap {a} minus {g} closed by {dp}: (deep - Graph-Q-SAT) / (GAT-Q-SAT -"
          f" Graph-Q-SAT), the three groups in one two-way bootstrap over the four families"
          f" from 125 nodes; replicates with a gap <= 0.05 are dropped")
    pt, out, _ = joint_reps([(a, runs_of(a, COL)), (g, runs_of(g, COL)),
                             (dp, runs_of(dp, COL))], LARGE, cap, b)
    sh, keep = {}, {}
    for d in LARGE:
        den = out[d][0] - out[d][1]
        keep[d] = den > 0.05
        sh[d] = np.where(keep[d], (out[d][2] - out[d][1]) / np.where(keep[d], den, 1), np.nan)
        p = (pt[d][2] - pt[d][1]) / (pt[d][0] - pt[d][1])
        lo, hi = interval(sh[d][keep[d]])
        print(f"  {d:12s} {p:5.2f}  [{lo:+5.2f}, {hi:+5.2f}]  (dropped {(~keep[d]).sum()})")
    num = sum(out[d][2] - out[d][1] for d in LARGE) / 4
    den = sum(out[d][0] - out[d][1] for d in LARGE) / 4
    p = sum(pt[d][2] - pt[d][1] for d in LARGE) / sum(pt[d][0] - pt[d][1] for d in LARGE)
    lo, hi = interval(num[den > 0.05] / den[den > 0.05])
    print(f"  {'mean of four':12s} {p:5.2f}  [{lo:+5.2f}, {hi:+5.2f}]  (dropped {(den <= 0.05).sum()})")
    d1, d2 = LARGE[0], LARGE[-1]
    k = keep[d1] & keep[d2]
    p = ((pt[d1][2] - pt[d1][1]) / (pt[d1][0] - pt[d1][1])
         - (pt[d2][2] - pt[d2][1]) / (pt[d2][0] - pt[d2][1]))
    dd = sh[d1][k] - sh[d2][k]
    lo, hi = interval(dd)
    print(f"  {d1} minus {d2}: {p:+5.2f}  [{lo:+5.2f}, {hi:+5.2f}], share of replicates <= 0: {(dd <= 0).mean():.3f}")


def multiplicity(b, cap):
    """For every comparison of --bootstrap, the interval at the Bonferroni
    level within its block, from the same replicates; and, for the intervals
    with a bound within 0.05 of 0, the bounds over the seeds 0 to 9."""
    import numpy as np
    print(f"baseline = {b}, {BOOT_REPS} replicates, seed 0. A block is the families of one"
          f" comparison in one table or figure of the paper (8 colouring or 6 random families);"
          f" the transfer panel is split into SATLIB (the 11 informative families: dubois and pret,"
          f" with MRIR 1 for all the runs, are not counted) and small-world (10 levels).")
    print("Bonferroni: level 1 - 0.05/m for a block of m families; survives = the 95% interval"
          " excludes 0 and so does the Bonferroni one; NO = only the 95% one does\n")
    barely, n95, nb = [], 0, 0
    for title, va, ta, vb, tb, fams, c in comparisons(cap):
        blocks = [(title, fams)]
        if fams is TRANSFER:
            blocks = [(title.replace("SATLIB", "SATLIB families"), [d for d in fams if not d.startswith("sw-")]),
                      (title.replace("SATLIB", "small-world levels"), [d for d in fams if d.startswith("sw-")])]
        for btitle, bf in blocks:
            groups = [(va, runs_of(va, ta)), (vb, runs_of(vb, tb))]
            rows = []
            for d in bf:
                m = mats(groups, d, c, b)
                rows.append((d, None) if m is None else (d, boot_reps(*m)))
            m_inf = sum(1 for _, r in rows if r is not None and np.any(r[1] != 0))
            lev = 1 - 0.05 / m_inf
            print(f"{btitle}   [m = {m_inf}, Bonferroni level {lev:.4f}]")
            for d, r in rows:
                if r is None:
                    print(f"  {d:20s}      -")
                    continue
                pt, out = r
                lo, hi = interval(out)
                if not np.any(out != 0):
                    print(f"  {d:20s} {pt:+6.2f}  [{lo:+6.2f}, {hi:+6.2f}]    (not counted)")
                    continue
                blo, bhi = interval(out, lev)
                e95, eb = lo > 0 or hi < 0, blo > 0 or bhi < 0
                n95 += e95
                nb += e95 and eb
                surv = "survives" if e95 and eb else ("NO" if e95 else "")
                print(f"  {d:20s} {pt:+6.2f}  [{lo:+6.2f}, {hi:+6.2f}]{excl(lo, hi)}"
                      f"  [{blo:+6.2f}, {bhi:+6.2f}]{excl(blo, bhi)}  {surv}")
                if min(abs(lo), abs(hi)) < 0.05:
                    barely.append((btitle, d, groups, c))
            print()
    print(f"intervals excluding 0: {n95} at 95%, of which {nb} also at the Bonferroni level\n")
    print("bounds within 0.05 of 0 with seed 0 (within 0.01: \"barely\" in the paper):"
          " the 95% bounds over the bootstrap seeds 0-9")
    for btitle, d, groups, c in barely:
        m = mats(groups, d, c, b)
        bounds = np.array([interval(boot_reps(*m, seed=s)[1]) for s in range(10)])
        nex = int(((bounds[:, 0] > 0) | (bounds[:, 1] < 0)).sum())
        print(f"  {btitle.split(':')[0]}: {groups[0][0]} minus {groups[1][0]}, {d}:"
              f" low {bounds[:, 0].min():+.4f} to {bounds[:, 0].max():+.4f},"
              f" high {bounds[:, 1].min():+.4f} to {bounds[:, 1].max():+.4f},"
              f" 0 excluded with {nex} of 10 seeds")


def family_rows(groups, fams, cap, b):
    """Per family: the runs and the mean of each group, their difference with
    the 95% interval (boot_reps, seed 0), and whether the runs are disjoint."""
    import numpy as np
    for d in fams:
        m = mats(groups, d, cap, b)
        if m is None:
            print(f"  {d:12s}      -")
            continue
        x, y = np.median(m[0], 1), np.median(m[1], 1)
        pt, out = boot_reps(*m)
        lo, hi = interval(out)
        sep = "disjoint" if x.min() > y.max() or y.min() > x.max() else "overlap"
        print(f"  {d:12s} {seeds_str(x):>29s} {x.mean():5.2f} | {seeds_str(y):>34s} {y.mean():5.2f}"
              f" | {pt:+6.2f} [{lo:+6.2f}, {hi:+6.2f}]{excl(lo, hi)} {sep}")


def sensitivity(b, cap):
    """The main comparisons with other sets of runs, and with the geometric
    mean of the runs in place of the arithmetic one."""
    import numpy as np
    a, g = "GAT-Q-SAT", "Graph-Q-SAT"
    print(f"baseline = {b}, cap {cap}, {BOOT_REPS} replicates, seed 0, {int(BOOT_LEVEL * 100)}% intervals;"
          f" each row: runs and mean of {a} | runs and mean of {g} | difference [interval]")
    sets = (("as in the paper (5 vs 5)", runs_of(a, COL), runs_of(g, COL)),
            ("only the runs trained after the port (4 vs 4)",
             runs_of(a, COL, drop=PRE_PORT), runs_of(g, COL, drop=PRE_PORT)),
            ("the sixth run of Graph-Q-SAT added (5 vs 6)", runs_of(a, COL),
             runs_of(g, COL, add=[SIXTH])))
    print("\n(i) colouring-trained on colouring")
    for lab, ra, rg in sets:
        print(f"{lab}")
        groups = [(a, ra), (g, rg)]
        family_rows(groups, FLAT_ALL, cap, b)
        joint_block(groups, SETS, cap, b)
    print("\n(ii) colouring-trained on random 3-SAT")
    for lab, ra, rg in sets[:2]:
        print(f"{lab}")
        groups = [(a, ra), (g, rg)]
        family_rows(groups, RAND, cap, b)
        A = {d: mats(groups, d, cap, b) for d in RAND}
        x, y = run_means(A, RAND, 0), run_means(A, RAND, 1)
        c, t = perm_test(x, y)
        print(f"  run means over the six: {seeds_str(sorted(x))} vs {seeds_str(sorted(y))},"
              f" p = {c}/{t} = {c / t:.4f}")
    pre = [r for r in RUNS if r in PRE_PORT and RUNS[r][1] in COL]
    print("  the two runs trained before the port: " + ", ".join(
        f"{d} {cell(pre[1], d, cap, b, NAME[a])[0] - cell(pre[0], d, cap, b, NAME[g])[0]:+.2f}"
        for d in RAND) + f" ({a} minus {g})")
    print(f"\n(iii) colouring-trained on colouring, geometric mean of the runs: geometric means,"
          f" their ratio {a}/{g} [interval] and difference [interval]")
    groups = [(a, runs_of(a, COL)), (g, runs_of(g, COL))]
    log_agg = lambda x: np.log(x).mean(-1)
    for d in FLAT_ALL:
        m = mats(groups, d, cap, b)
        pl, ol = boot_reps(*m, agg=log_agg)
        pg, og = boot_reps(*m, agg=gmean_agg)
        lo, hi = interval(ol)
        glo, ghi = interval(og)
        print(f"  {d:12s} {gmean_agg(np.median(m[0], 1)):5.2f} {gmean_agg(np.median(m[1], 1)):5.2f}"
              f"  ratio {np.exp(pl):5.2f} [{np.exp(lo):5.2f}, {np.exp(hi):5.2f}]{excl(lo, hi)}"
              f"  difference {pg:+6.2f} [{glo:+6.2f}, {ghi:+6.2f}]{excl(glo, ghi)}")
    print("  over the sets of families (difference of the geometric means):")
    joint_block(groups, SETS, cap, b, agg=gmean_agg, perm=False)


def tload(path):
    """Problem -> (seconds, iterations) of a timed log."""
    with open(path) as f:
        return {r["problem"]: (float(r["sec to solve"]), int(r["model_iters"]))
                for r in csv.DictReader(f, delimiter="\t")}


def tlog(run, model, dataset, cap, npass=1):
    """The timed log of results/times/const of a run (None: MiniSat alone)."""
    d = os.path.join(SEEDS_TIMES, f"pass{npass}")
    if run is None:
        return tload(os.path.join(d, "minisat", f"{dataset}.tsv"))
    run = {v: k for k, v in TIMES_RUNS.items()}.get(run, run)
    return tload(os.path.join(d, run, f"{dataset}-{model}-max{cap}.tsv"))


def time_ratio_reps(x, y, reps=BOOT_REPS, seed=0):
    """The two-way bootstrap of the time ratios of two groups of runs, x and y
    (runs x instances, the same instances in the same order): in every
    replicate the instances are drawn once for all the runs, and the runs of
    each group are drawn with replacement.  Returns the point value and the
    replicates of the mean over the runs of x of the median time over the
    instances, divided by that of y, and of the mean over the runs of y of
    the total time, divided by that of x."""
    import numpy as np
    rng = np.random.default_rng(seed)
    n, sx, sy = x.shape[1], len(x), len(y)
    inst = np.empty((reps, n), dtype=np.intp)
    rx = np.empty((reps, sx), dtype=np.intp)
    ry = np.empty((reps, sy), dtype=np.intp)
    for k in range(reps):
        inst[k] = rng.integers(0, n, n)
        rx[k] = rng.integers(0, sx, sx)
        ry[k] = rng.integers(0, sy, sy)
    stat = lambda a, r, f: np.take_along_axis(f(a[:, inst], axis=2).T, r, axis=1).mean(1)
    pm = np.median(x, 1).mean() / np.median(y, 1).mean()
    pt = y.sum(1).mean() / x.sum(1).mean()
    return (float(pm), stat(x, rx, np.median) / stat(y, ry, np.median),
            float(pt), stat(y, ry, np.sum) / stat(x, rx, np.sum))


def times(b):
    """The numbers of the section on running time that are not in Tables 5
    and 6, and the per-instance comparisons, from results/times/const."""
    import numpy as np
    med = lambda t: statistics.median(v[0] for v in t.values())
    a, g = "GAT-Q-SAT", "Graph-Q-SAT"
    F = "flat200-479"
    print("pass 1 unless stated; an episode reaches the cap if its iterations exceed it;"
          " the decisions of the model are min(iterations, cap); a capped episode makes"
          " cap + 1 forward passes (the last one only hands over to VSIDS)\n")
    ms = {p: med(tlog(None, None, F, 0, p)) for p in (1, 2)}
    print(f"{F}: MiniSat alone, median {ms[1]:.4f} s (pass 2 {ms[2]:.4f})")
    T = {}
    for v in (g, a):
        for r in runs_of(v, COL):
            for c in (50, 500, 1000):
                for p in (1, 2):
                    T[v, r, c, p] = tlog(r, NAME[v], F, c, p)
    S = {}
    for v in (g, a):
        print(f"\n{v}, per seed (order of RUNS): median s / reaching the cap / decisions of the model / total s / total s per decision")
        for c in (50, 500, 1000):
            rows = []
            for r in runs_of(v, COL):
                t = T[v, r, c, 1]
                dec = sum(min(i, c) for _, i in t.values())
                tot = sum(s for s, _ in t.values())
                rows.append((med(t), sum(i > c for _, i in t.values()), dec, tot, tot / dec))
            S[v, c] = np.array(rows)
            x = S[v, c]
            print(f"  cap {c:4d}: medians {seeds_str(x[:, 0])}; capped {'/'.join(str(int(k)) for k in x[:, 1])}"
                  f" ({int(x[:, 1].min())} to {int(x[:, 1].max())}); decisions mean {x[:, 2].mean():.0f};"
                  f" total mean {x[:, 3].mean():.0f}; per decision {x[:, 3].mean() / x[:, 2].mean():.4f}"
                  f" (seeds {x[:, 4].min():.4f} to {x[:, 4].max():.4f})")
    for c in (500, 1000):
        r1 = S[a, c][:, 3].mean() / S[a, c][:, 2].mean() / (S[g, c][:, 3].mean() / S[g, c][:, 2].mean())
        print(f"cap {c}: mean median {g} / {a} = {S[g, c][:, 0].mean() / S[a, c][:, 0].mean():.2f};"
              f" total per decision {a} / {g} = {r1:.2f}")
    x = S[g, 1000][:, 0]
    k = int(np.argmax(x))
    print(f"cap 1000 without the slowest seed of {g} ({x[k]:.2f} s, the others {np.delete(x, k).min():.2f}"
          f" to {np.delete(x, k).max():.2f}): factor {np.delete(x, k).mean() / S[a, 1000][:, 0].mean():.2f}")
    for v in (g, a):
        print(f"{v}: mean median at cap 1000 / at cap 50 = {S[v, 1000][:, 0].mean() / S[v, 50][:, 0].mean():.1f}")
    for v in (g, a):
        for c, keep in ((50, False), (500, True)):
            ranks = []
            for r in runs_of(v, COL):
                t = T[v, r, c, 1]
                order = sorted(t, key=lambda q: t[q][0])
                pos = [order.index(q) + 1 for q in t if (t[q][1] > c) == keep]
                ranks.append(min(pos) if keep and pos else max(pos) if pos else 0)
            what = "lowest rank by time of a capped episode" if keep else "highest rank by time of an uncapped episode"
            print(f"{v}, cap {c}: {what} (1 = fastest), per seed: {ranks}")
    print(f"{a}, median at cap 500 and 1000 per seed, pass 1 | pass 2, and the larger over the smaller:")
    for r in runs_of(a, COL):
        m = [(med(T[a, r, 500, p]), med(T[a, r, 1000, p])) for p in (1, 2)]
        print(f"  {r:30s} {m[0][0]:6.2f} {m[0][1]:6.2f} ({max(m[0]) / min(m[0]):.2f}) |"
              f" {m[1][0]:6.2f} {m[1][1]:6.2f} ({max(m[1]) / min(m[1]):.2f})")
    print(f"{a}, the same episodes (ended before cap 500, same iterations at cap 1000) timed at caps 500"
          f" and 1000 within pass 1: q05 q50 q95 of the per-instance ratio, per seed")
    for r in runs_of(a, COL):
        x, y = T[a, r, 500, 1], T[a, r, 1000, 1]
        q = np.quantile([y[k][0] / x[k][0] for k in x if x[k][1] <= 500 and x[k][1] == y[k][1]], [.05, .5, .95])
        print(f"  {r:30s} " + " ".join(f"{v:.3f}" for v in q))
    for v in (g, a):
        m = np.array([[cell(r, F, c, b, NAME[v])[0] for c in (50, 500, 1000)] for r in runs_of(v, COL)])
        print(f"{v} MRIR per seed at caps 50/500/1000: " + "; ".join(seeds_str(s) for s in m)
              + f"; mean change 50->500 {np.mean(m[:, 1] - m[:, 0]):+.2f} (seeds {seeds_str(m[:, 1] - m[:, 0])}),"
              f" largest |change| 500->1000 {np.abs(m[:, 2] - m[:, 1]).max():.2f}")
    hi = np.r_[S[g, 500][:, 0], S[g, 1000][:, 0], S[a, 500][:, 0], S[a, 1000][:, 0]]
    lo = np.r_[S[g, 50][:, 0], S[a, 50][:, 0]]
    print(f"seed medians at caps 500 and 1000: {hi.min():.2f} to {hi.max():.2f} s, {hi.min() / ms[1]:.0f} to"
          f" {hi.max() / ms[1]:.0f} times MiniSat alone; at cap 50: {lo.min():.2f} to {lo.max():.2f} s,"
          f" {lo.min() / ms[1]:.0f} to {lo.max() / ms[1]:.0f} times")
    for v in (g, a):
        x = S[v, 50][:, 0]
        print(f"{v}, cap 50, bound on the cost of a decision in the median episode: median / 50 ="
              f" {x.min() / 50:.4f} to {x.max() / 50:.4f} s ({x.min() / 50 / ms[1]:.2f} to"
              f" {x.max() / 50 / ms[1]:.2f} times MiniSat alone); median / 51 (T + 1 forward passes) ="
              f" {x.min() / 51:.4f} to {x.max() / 51:.4f} s ({x.min() / 51 / ms[1]:.2f} to {x.max() / 51 / ms[1]:.2f} times)")
    print(f"every seed median on {F} above MiniSat alone: "
          f"{all(S[v, c][:, 0].min() > ms[1] for v in (g, a) for c in (50, 500, 1000))} (30 evaluations)")
    print(f"\n{F}, instance by instance, the time of each instance averaged over the five seeds of each model:")
    for p in (1, 2):
        cells = []
        for c in (50, 500, 1000):
            ta = {q: np.mean([T[a, r, c, p][q][0] for r in runs_of(a, COL)]) for q in T[a, runs_of(a, COL)[0], c, p]}
            tg = {q: np.mean([T[g, r, c, p][q][0] for r in runs_of(g, COL)]) for q in ta}
            ratio = np.array([ta[q] / tg[q] for q in ta])
            cells.append(f"cap {c}: {a} faster on {(ratio < 1).sum()}/{len(ratio)}, median ratio {np.median(ratio):.2f}")
        print(f"  pass {p}: " + "; ".join(cells))
    print(f"\n{F}, two-way bootstrap of the time ratios ({BOOT_REPS} replicates, seed 0,"
          f" {int(BOOT_LEVEL * 100)}% intervals): the seeds of each model and the instances drawn"
          f" with replacement, the instances shared by all the runs; medians = mean over the seeds"
          f" of the median time, {g} / {a}; totals = mean over the seeds of the total time over the"
          f" instances, {a} / {g}")
    for p in (1, 2):
        for c in (50, 500, 1000):
            M = {v: np.array([[T[v, r, c, p][q][0] for q in sorted(T[v, r, c, p])]
                              for r in runs_of(v, COL)]) for v in (g, a)}
            pm, om, pt, ot = time_ratio_reps(M[g], M[a])
            print(f"  pass {p}, cap {c:4d}: medians {pm:.2f} [{interval(om)[0]:.2f}, {interval(om)[1]:.2f}];"
                  f" totals {pt:.2f} [{interval(ot)[0]:.2f}, {interval(ot)[1]:.2f}]")
    qs = (.10, .25, .50, .60, .75, .90)
    print(f"\n{F}, quantiles of the time over the instances (s), each averaged over the seeds,"
          f" and their ratio {g} / {a}: " + " ".join(f"q{int(q * 100)}" for q in qs))
    for p in (1, 2):
        for c in (500, 1000):
            Q = {v: np.mean([np.quantile([x[0] for x in T[v, r, c, p].values()], qs)
                             for r in runs_of(v, COL)], 0) for v in (g, a)}
            print(f"  pass {p}, cap {c:4d}: {g} " + " ".join(f"{x:5.2f}" for x in Q[g])
                  + f" | {a} " + " ".join(f"{x:5.2f}" for x in Q[a])
                  + " | ratio " + " ".join(f"{x:.2f}" for x in Q[g] / Q[a]))
    print("\nMiniSat alone, pass 2 / pass 1 of the median and of the total time over the instances:")
    for d in (F,) + RAND_TIMED:
        m1, m2 = tlog(None, None, d, 0, 1), tlog(None, None, d, 0, 2)
        print(f"  {d:12s} median {med(m1):.4f} / {med(m2):.4f} s, ratio {med(m2) / med(m1):.3f};"
              f" total {sum(x[0] for x in m1.values()):.2f} / {sum(x[0] for x in m2.values()):.2f} s,"
              f" ratio {sum(x[0] for x in m2.values()) / sum(x[0] for x in m1.values()):.3f}")

    # the two passes
    print("\nthe two passes (all the 193 evaluations of results/times/const):")
    p1 = sorted(glob.glob(os.path.join(SEEDS_TIMES, "pass1", "*", "*.tsv")))
    same_it, rat, perjob, allr = 0, [], [], []
    for f1 in p1:
        x, y = tload(f1), tload(f1.replace(os.sep + "pass1" + os.sep, os.sep + "pass2" + os.sep))
        same_it += all(x[q][1] == y[q][1] for q in x)
        rat.append(med(y) / med(x))
        r = np.array([y[q][0] / x[q][0] for q in x])
        allr.append(r)
        perjob.append((os.path.relpath(f1, os.path.join(SEEDS_TIMES, "pass1")), *np.quantile(r, [.05, .25, .5, .75, .95])))
    rat = np.array(rat)
    big = np.maximum(rat, 1 / rat) - 1
    print(f"  same iterations on every instance: {same_it} of {len(p1)}; median pass 2 / pass 1"
          f" from {rat.min():.3f} to {rat.max():.3f} (larger over smaller at most {big.max():.3f}),"
          f" within 5% in {(big <= 0.05).sum()} of {len(rat)}")
    allr = np.concatenate(allr)
    jm = np.array([j[3] for j in perjob])
    iq = np.array([j[4] / j[2] for j in perjob])
    s9 = np.array([j[5] / j[1] for j in perjob])
    print(f"  per-instance pass 2 / pass 1 over all: q05 {np.quantile(allr, .05):.3f} q25 {np.quantile(allr, .25):.3f}"
          f" q50 {np.median(allr):.3f} q75 {np.quantile(allr, .75):.3f} q95 {np.quantile(allr, .95):.3f}")
    print(f"  per evaluation (speed factor of the job = median of its per-instance ratios): factor from"
          f" {jm.min():.3f} to {jm.max():.3f} (q05 {np.quantile(jm, .05):.3f}, q95 {np.quantile(jm, .95):.3f});"
          f" q75/q25 within an evaluation median {np.median(iq):.3f} (max {iq.max():.3f}),"
          f" q95/q05 median {np.median(s9):.3f} (max {s9.max():.3f})")
    print("  per evaluation: q05 q25 q50 q75 q95 of the per-instance pass 2 / pass 1")
    for j in perjob:
        print(f"    {j[0]:58s} " + " ".join(f"{q:.3f}" for q in j[1:]))

    # the iterations against the evaluations of section 6
    print(f"\n{F}: timed iterations (pass 1) against the evaluations of the MRIR:")
    for v in (g, a):
        for r in runs_of(v, COL):
            for c in (50, 500, 1000):
                lg = logs(r, F, c, NAME[v])
                with open(lg[0]) as f:
                    ev = {row["problem"]: row for row in csv.DictReader(f, delimiter="\t")}
                t = T[v, r, c, 1]
                diff = [q for q in t if int(ev[q]["model_iters"]) != t[q][1]]
                if diff:
                    mr = statistics.median(float(ev[q]["minisat_with_restarts"]) / t[q][1] for q in t)
                    print(f"  {v} {r} cap {c}: {len(diff)} instance(s) differ ({', '.join(diff)});"
                          f" MRIR {cell(r, F, c, b, NAME[v])[0]:.4f} evaluated, {mr:.4f} timed")

    # the two largest random families
    print("\nuf250-1065 and uuf250-1065 (ratios to the median of MiniSat alone):")
    tr = ("uf50-218", "uf100-430")
    msr = {(d, p): med(tlog(None, None, d, 0, p)) for d in RAND_TIMED for p in (1, 2)}
    print("  MiniSat alone: " + ", ".join(f"{d} {msr[d, 1]:.2f} s (pass 2 {msr[d, 2]:.2f})" for d in RAND_TIMED))
    R = {}
    for v in (g, a):
        for t in tr:
            for r in runs_of(v, {t}):
                for d in RAND_TIMED:
                    for c in (10, 50, 500, 1000):
                        for p in (1, 2):
                            R[v, t, r, d, c, p] = tlog(r, NAME[v], d, c, p)
    for c in (50, 1000):
        x = [np.mean([med(R[v, t, r, d, c, 1]) for r in runs_of(v, {t})]) / msr[d, 1]
             for v in (g, a) for t in tr for d in RAND_TIMED]
        print(f"  cap {c}: means of the groups from {min(x):.2f} to {max(x):.2f} times MiniSat alone")
    for p in (1, 2):
        below = [(v, t, r, d, c, med(R[v, t, r, d, c, p]) / msr[d, p]) for v in (g, a) for t in tr
                 for r in runs_of(v, {t}) for d in RAND_TIMED for c in (50, 500, 1000)
                 if med(R[v, t, r, d, c, p]) < msr[d, p]]
        print(f"  pass {p}, caps 50 to 1000: {len(below)} of 120 seed medians below MiniSat alone: "
              + "; ".join(f"{v} {t} {d} cap {c} {x:.2f}" for v, t, r, d, c, x in below))
    for v, t, d in ((a, "uf100-430", "uf250-1065"), (g, "uf50-218", "uf250-1065")):
        for p in (1, 2):
            x = [med(R[v, t, r, d, 50, p]) / msr[d, p] for r in runs_of(v, {t})]
            print(f"  {v} trained on {t}, {d}, cap 50, pass {p}: {min(x):.2f} to {max(x):.2f} times MiniSat alone")
    x = [cell(r, "uf250-1065", 50, b, NAME[g])[0] for r in runs_of(g, {"uf50-218"})]
    print(f"  {g} trained on uf50-218, uf250-1065, MRIR at cap 50: {min(x):.2f} to {max(x):.2f}")
    x = [sum(i > 1000 for _, i in R[v, t, r, d, 1000, 1].values()) for v in (g, a) for t in tr
         for r in runs_of(v, {t}) for d in RAND_TIMED]
    print(f"  cap 1000: episodes reaching the cap per seed and family, {min(x)} to {max(x)} of 100")
    for v in (g, a):
        x = [(med(R[v, t, r, d, 1000, 1]) - med(R[v, t, r, d, 50, 1])) / 950 for t in tr
             for r in runs_of(v, {t}) for d in RAND_TIMED]
        print(f"  {v}: (median at cap 1000 - median at cap 50) / 950 = {min(x):.4f} to {max(x):.4f} s per decision")
    x = [np.mean([med(R[a, t, r, d, c, 1]) for r in runs_of(a, {t})])
         / np.mean([med(R[g, t, r, d, c, 1]) for r in runs_of(g, {t})])
         for t in tr for d in RAND_TIMED for c in (500, 1000)]
    print(f"  caps 500 and 1000: mean median of {a} / that of {g} trained on the same family, {min(x):.2f} to {max(x):.2f}")
    print("  cap 10:")
    ev = [(v, t, r, d) for v in (g, a) for t in tr for r in runs_of(v, {t}) for d in RAND_TIMED]
    m10 = {e: cell(e[2], e[3], 10, b, NAME[e[0]])[0] for e in ev}
    m500 = {e: cell(e[2], e[3], 500, b, NAME[e[0]])[0] for e in ev}
    out = [e for e in ev if abs(m10[e] - m500[e]) > 0.1 * m500[e]]
    print(f"    MRIR at cap 10 within 10% of that at cap 500 in {len(ev) - len(out)} of {len(ev)}; the others: "
          + "; ".join(f"{e[0]} {e[1]} {e[3]} {m10[e]:.2f} against {m500[e]:.2f}" for e in out))
    for p in (1, 2):
        rows = []
        for e in ev:
            t = R[e[0], e[1], e[2], e[3], 10, p]
            m0 = tlog(None, None, e[3], 0, p)
            rows.append((e, med(t) / msr[e[3], p], sum(s for s, _ in t.values()) / sum(s for s, _ in m0.values()),
                         float(np.median([t[q][0] / m0[q][0] for q in t]))))
        below = [x for x in rows if x[1] < 1]
        print(f"    pass {p}: median below MiniSat alone in {len(below)} of {len(rows)}; total time below in"
              f" {sum(x[2] < 1 for x in rows)}; median of the per-instance ratios below 1 in {sum(x[3] < 1 for x in rows)}")
        if p == 1:
            x = [r[1] for r in rows if r[0][1] == "uf50-218"]
            print(f"      seeds trained on uf50-218: {min(x):.2f} to {max(x):.2f} times MiniSat alone;"
                  f" not below: {sorted(set(r[0][1] for r in rows if r[1] >= 1))}, MRIR at cap 10 at most"
                  f" {max(m10[r[0]] for r in rows if r[1] >= 1):.2f}; lowest MRIR of those below"
                  f" {min(m10[r[0]] for r in below):.2f}")
    for d in RAND_TIMED:
        tot = np.mean([sum(s for s, _ in R[g, "uf50-218", r, d, 10, 1].values()) for r in runs_of(g, {"uf50-218"})])
        t0 = sum(s for s, _ in tlog(None, None, d, 0, 1).values())
        print(f"    {g} trained on uf50-218, {d}: total {tot:.0f} s against {t0:.0f} s for MiniSat alone ({tot / t0:.2f})")
    print("  median over the instances of the per-instance ratio to MiniSat alone, count below 1 of the 40 evaluations:")
    for c in (10, 50):
        cells = []
        for p in (1, 2):
            x = []
            for e in ev:
                t, m0 = R[e[0], e[1], e[2], e[3], c, p], tlog(None, None, e[3], 0, p)
                x.append(float(np.median([t[q][0] / m0[q][0] for q in t])))
            cells.append(f"pass {p} {sum(v < 1 for v in x)} (ratio of the medians below 1:"
                         f" {sum(med(R[e[0], e[1], e[2], e[3], c, p]) < msr[e[3], p] for e in ev)})")
        print(f"    cap {c}: " + "; ".join(cells))


E12 = os.path.join(TIMES_ROOT, "e12", "out")
E12_KEY = {"flat200-479": "flat", "uf250-1065": "uf", "uuf250-1065": "uuf"}


def e12(b, cap):
    """E1 and E2 of results/times/e12: MiniSat as released (stock_minisat.sh)
    against MiniSat alone of the environment, and the parts of a decision of
    the guided solver (evaluate.py --time_decisions, replay_forward.py)."""
    import numpy as np
    rows = lambda p: list(csv.DictReader(open(p), delimiter="\t"))
    mt = lambda t: (statistics.median(t), sum(t))
    fams = ("flat200-479",) + RAND_TIMED
    g, a = "Graph-Q-SAT", "GAT-Q-SAT"

    def stock(cond, p, mode, d):
        return {x["problem"]: x for x in rows(os.path.join(E12, "e1", cond, f"pass{p}", mode, f"{d}.tsv"))}

    print("E1 - MiniSat as released (stock_minisat.sh), node 0, one thread per job, core 2;"
          " iso: alone on the node, load: 23 cores of the ballast of times_const.sh (24 jobs);"
          " wall seconds per instance, median / total over the 100")
    ST = {}
    for d in fams:
        env = {p: [v[0] for v in tlog(None, None, d, 0, p).values()] for p in (1, 2)}
        print(f"  {d}: MiniSat alone of the environment (campaign) pass 1 {mt(env[1])[0]:.4f} / {mt(env[1])[1]:.2f},"
              f" pass 2 {mt(env[2])[0]:.4f} / {mt(env[2])[1]:.2f}")
        for mode in ("norestarts", "restarts"):
            for cond in ("iso", "load"):
                for p in (1, 2):
                    ST[cond, p, mode, d] = [float(x["wall_sec"]) for x in stock(cond, p, mode, d).values()]
                print(f"    {mode:10s} {cond:4s} " + " | ".join(
                    f"pass {p} {mt(ST[cond, p, mode, d])[0]:.4f} / {mt(ST[cond, p, mode, d])[1]:.2f}" for p in (1, 2)))
            s = mt(ST["load", 1, mode, d])
            print(f"    {mode:10s} MiniSat alone (campaign, pass 1) / released (load, pass 1):"
                  f" median {mt(env[1])[0] / s[0]:.2f}, total {mt(env[1])[1] / s[1]:.2f}")
        today = [float(x["sec to solve"]) for x in rows(os.path.join(E12, "e2", f"{E12_KEY[d]}_m0p.tsv"))]
        print(f"    MiniSat alone of the environment timed with E2 (load 24): {mt(today)[0]:.4f} / {mt(today)[1]:.2f}"
              f" (over the campaign: median {mt(today)[0] / mt(env[1])[0]:.2f}, total {mt(today)[1] / mt(env[1])[1]:.2f};"
              f" over the released, no restarts, load, pass 1: median {mt(today)[0] / mt(ST['load', 1, 'norestarts', d])[0]:.2f},"
              f" total {mt(today)[1] / mt(ST['load', 1, 'norestarts', d])[1]:.2f})")
    dev = lambda x, y: abs(x / y - 1)
    k = [(c, p, m, d) for c in ("iso", "load") for p in (1, 2) for m in ("norestarts", "restarts") for d in fams]
    il = max(max(dev(mt(ST["load", p, m, d])[i], mt(ST["iso", p, m, d])[i]) for i in (0, 1))
             for _, p, m, d in k)
    pp = max(max(dev(mt(ST[c, 2, m, d])[i], mt(ST[c, 1, m, d])[i]) for i in (0, 1)) for c, _, m, d in k)
    print(f"  load against iso, median and total: within {100 * il:.1f}%; pass 2 against pass 1: within {100 * pp:.1f}%")

    print("\n  the same search: released (iso, pass 1, no restarts) against the environment (MiniSat alone, E2)")
    for d in fams:
        s = stock("iso", 1, "norestarts", d)
        e = {x["problem"]: x for x in rows(os.path.join(E12, "e2", f"{E12_KEY[d]}_m0p.tsv"))}
        cf = sum(s[q]["conflicts"] != e[q]["conflicts"] for q in s)
        dd = [int(s[q]["decisions"]) - int(e[q]["decisions"]) for q in s]
        dm = [int(e[q]["decisions"]) - int(s[q]["metadata_steps"]) for q in s]
        res = sorted({x["result"] for x in s.values()})
        print(f"    {d} ({'/'.join(res)}): conflicts differ on {cf} of {len(s)}; decisions released minus"
              f" environment from {min(dd)} to {max(dd)} (equal on {sum(x == 0 for x in dd)});"
              f" decisions of the environment minus the steps of METADATA {sorted(set(dm))}")
    print("    (the environment stops when every clause is satisfied, the released MiniSat decides on the"
          " variables still unassigned; METADATA counts the steps, i.e., the decisions but the last on SAT)")
    for d in fams:
        s = stock("load", 1, "norestarts", d)
        n = sum(int(x["decisions"]) for x in s.values())
        print(f"    {d}: released, load, pass 1, no restarts: {1e6 * sum(float(x['wall_sec']) for x in s.values()) / n:.2f}"
              f" us of wall time per decision ({n} decisions)")

    print("\n  cap 10 to 1000, the median time of each evaluation of the random-trained seeds on the two"
          " largest random families (40 per cap) against that of the released MiniSat"
          " (load, the same pass): below it in")
    tr = ("uf50-218", "uf100-430")
    ev = [(v, t, r, d) for v in (g, a) for t in tr for r in runs_of(v, {t}) for d in RAND_TIMED]
    for mode in ("norestarts", "restarts"):
        for p in (1, 2):
            cells = []
            for c in (10, 50, 500, 1000):
                x = []
                for v, t, r, d in ev:
                    tm = tlog(r, NAME[v], d, c, p)
                    s = {q: float(y["wall_sec"]) for q, y in stock("load", p, mode, d).items()}
                    x.append((statistics.median(v_[0] for v_ in tm.values()) / statistics.median(s.values()),
                              sum(v_[0] for v_ in tm.values()) / sum(s.values()),
                              float(np.median([tm[q][0] / s[q] for q in tm]))))
                if c == 10 and mode == "restarts":
                    below = [(e, y) for e, y in zip(ev, x) if y[0] < 1]
                    print(f"    cap 10, released with restarts, pass {p}, the evaluations below it: " + "; ".join(
                        f"{e[0]} {e[1]} {e[3]} {y[0]:.2f}" for e, y in below))
                x = np.array(x)
                cells.append(f"cap {c}: {(x[:, 0] < 1).sum()} (median ratio {x[:, 0].min():.2f} to {x[:, 0].max():.2f},"
                             f" total {(x[:, 1] < 1).sum()}, per instance {(x[:, 2] < 1).sum()})")
            print(f"    {mode:10s} pass {p}: " + "; ".join(cells))
    x = [statistics.median(v_[0] for v_ in tlog(r, NAME[v], "flat200-479", c, 1).values())
         / statistics.median(ST["load", 1, "restarts", "flat200-479"])
         for v in (g, a) for r in runs_of(v, COL) for c in (50, 500, 1000)]
    print(f"    flat200-479, the 30 evaluations at caps 50 to 1000: {min(x):.0f} to {max(x):.0f} times the median"
          f" of the released MiniSat with restarts (load, pass 1)")

    print("\nE2 - the parts of a decision of the model, under the load of 24 jobs (one thread, node 0):"
          " mean ms per decision of the model, and share of their sum")
    parts = ("solver_sec", "graph_sec", "tensor_sec", "forward_sec")
    E2 = (("flat_g50", g), ("flat_a50", a), ("flat_g500", g), ("flat_a500", a),
          ("uf_g50", g), ("uf_a50", a), ("uuf_g50", g), ("uuf_a50", a))
    R = {}
    for nm, v in E2:
        d = rows(os.path.join(E12, "e2", f"{nm}.decisions.tsv"))
        ep = rows(os.path.join(E12, "e2", f"{nm}.tsv"))
        mod = [x for x in d if x["model"] == "1"]
        tail = [x for x in d if x["model"] == "0" and x["step"] != "0"]
        m = {k: statistics.fmean(float(x[k]) for x in mod) for k in parts}
        m["other"] = statistics.fmean(float(x["act_sec"]) - float(x["tensor_sec"]) - float(x["forward_sec"]) for x in mod)
        tot = sum(m.values())
        vs = sum(int(x["decisions"]) for x in ep) - len(mod)
        us = sum(float(x["solver_sec"]) for x in tail) / vs
        R[nm] = (v, tot, m, us)
        print(f"  {nm:9s} {v:11s} {len(mod):5d} decisions: " + " ".join(
            f"{k.replace('_sec', '')} {1e3 * m[k]:.3f} ({100 * m[k] / tot:.1f}%)" for k in m)
              + f"; total {1e3 * tot:.1f} ms; a VSIDS decision of the tail {1e6 * us:.2f} us,"
              f" the decision of the model costs {tot / us:.0f} of them")
    for v in (g, a):
        x = [R[n] for n in R if R[n][0] == v]
        sh = lambda k: [100 * y[2][k] / y[1] for y in x]
        print(f"  {v}: {1e3 * min(y[1] for y in x):.1f} to {1e3 * max(y[1] for y in x):.1f} ms per decision;"
              f" forward {min(sh('forward_sec')):.1f} to {max(sh('forward_sec')):.1f}%, graph"
              f" {min(sh('graph_sec')):.1f} to {max(sh('graph_sec')):.1f}%, solver {1e3 * min(y[2]['solver_sec'] for y in x):.3f}"
              f" to {1e3 * max(y[2]['solver_sec'] for y in x):.3f} ms; {min(y[1] / y[3] for y in x):.0f} to"
              f" {max(y[1] / y[3] for y in x):.0f} VSIDS decisions of the tail")
    print(f"  all: VSIDS decision of the tail {1e6 * min(y[3] for y in R.values()):.2f} to"
          f" {1e6 * max(y[3] for y in R.values()):.2f} us; model decision / VSIDS decision"
          f" {min(y[1] / y[3] for y in R.values()):.0f} to {max(y[1] / y[3] for y in R.values()):.0f}")
    for nm, d in (("flat_g50", "flat, cap 50"), ("flat_g500", "flat, cap 500"),
                  ("uf_g50", "uf, cap 50"), ("uuf_g50", "uuf, cap 50")):
        print(f"  forward {a} / {g}, same family and cap ({d}): "
              f"{statistics.fmean(float(x['forward_sec']) for x in rows(os.path.join(E12, 'e2', nm.replace('_g', '_a') + '.decisions.tsv')) if x['model'] == '1') / statistics.fmean(float(x['forward_sec']) for x in rows(os.path.join(E12, 'e2', nm + '.decisions.tsv')) if x['model'] == '1'):.2f}")

    print("\n  replay_forward.py: the states of the first instance of the trajectory, both networks"
          " on each state, 5 passes; GAT-Q-SAT / Graph-Q-SAT of the median forward and of the total per pass")
    x = []
    for nm in ("flat_g500", "flat_a500", "uf_g50", "uf_a50", "uuf_g50", "uuf_a50"):
        r = rows(os.path.join(E12, "e2", f"{nm}.replay.tsv"))
        ms = sorted({y["model"] for y in r}, key=lambda s: "_gatqsat" in os.path.basename(s))
        f = {m: [float(y["forward_sec"]) for y in r if y["model"] == m] for m in ms}
        q = (statistics.median(f[ms[1]]) / statistics.median(f[ms[0]]), sum(f[ms[1]]) / sum(f[ms[0]]))
        x.append(q)
        print(f"    {nm:9s} {len(f[ms[0]]) // 5:3d} states: median {q[0]:.2f}, total {q[1]:.2f}")
    print(f"    range: median {min(y[0] for y in x):.2f} to {max(y[0] for y in x):.2f},"
          f" total {min(y[1] for y in x):.2f} to {max(y[1] for y in x):.2f}")


def families(b, cap):
    """The medians of Table 1: the decisions of MiniSat without and with
    restarts on the test instances of each family (METADATA, no model, no cap)."""
    print("median decisions of MiniSat on the test instances, no model and no cap (METADATA):"
          " no restarts | restarts")
    for d in FLAT_ALL + RAND:
        with open(os.path.join(data_dir(d), "METADATA")) as f:
            rows = [l.strip().split(",") for l in f if l.strip()]
        nr = statistics.median(float(r[1]) for r in rows)
        wr = statistics.median(float(r[2]) for r in rows)
        print(f"  {d:12s} {nr:10.1f} {wr:10.1f}   ({len(rows)} instances)")


def port(b, cap):
    """The check of the port (section 5): every log written before the port
    by a run trained before it, against the log of the same evaluation on the
    new stack (runs/<run>/reeval). The earlier logs give only the ratio of the
    decisions of MiniSat without restarts to those of the model, without the
    instance, so the multisets of the ratios are compared."""
    pre = [r for r in RUNS if r in PRE_PORT]
    n = same = ncol = scol = nmrir = 0
    big, where = 0.0, ""
    for r in pre:
        for f in sorted(glob.glob(os.path.join("runs", r, "*.tsv"))):
            g = os.path.join("runs", r, "reeval", os.path.basename(f))
            if not os.path.exists(g):
                continue
            x, _ = scores(f, "no_restarts")
            y, _ = scores(g, "no_restarts")
            col = os.path.basename(f).startswith("flat")
            eq = sorted(round(v, 9) for v in x) == sorted(round(v, 9) for v in y)
            n, same, ncol, scol = n + 1, same + eq, ncol + col, scol + (col and eq)
            d = abs(statistics.median(x) - statistics.median(y))
            nmrir += d > 1e-9
            if d > big:
                big, where = d, f"{r}/{os.path.basename(f)}"
    print(f"evaluations repeated on the new stack: {n} ({ncol} on the coloring families)")
    print(f"same multiset of the ratios: {same} ({scol} of the {ncol} on coloring);"
          f" different iterations on some instance: {n - same}")
    print(f"MRIR changed: {nmrir}; largest change {big:.4f} ({where})")


def extra(b, cap):
    """Further contrasts, from the two-way bootstrap of --joint (seed 0)."""
    import csv as _csv
    import numpy as np
    a, g, dp, wd = "GAT-Q-SAT", "Graph-Q-SAT", "Graph-Q-SAT deep", "Graph-Q-SAT wide"
    print(f"baseline = {b}, {BOOT_REPS} replicates, seed 0, {int(BOOT_LEVEL * 100)}% intervals\n")

    print(f"(a) ratio scale, cap {cap}, colouring-trained on colouring: mean over the families"
          f" of the log of the ratio of the geometric means of the runs, as a ratio [interval];"
          f" growth = (b) over (a)")
    for va, vb in ((a, g), (a, dp)):
        pt, out, _ = joint_reps([(va, runs_of(va, COL)), (vb, runs_of(vb, COL))], FLAT_ALL,
                                cap, b, agg=gmean_agg)
        d = lambda v, fs: sum(np.log(v[f][0]) - np.log(v[f][1]) for f in fs) / len(fs)
        print(f"  {va} / {vb}")
        for lab, fs in SETS:
            lo, hi = interval(d(out, fs))
            print(f"    {lab:16s} {np.exp(d(pt, fs)):5.2f}  [{np.exp(lo):5.2f}, {np.exp(hi):5.2f}]")
        lo, hi = interval(d(out, LARGE) - d(out, SMALL))
        print(f"    {'growth':16s} {np.exp(d(pt, LARGE) - d(pt, SMALL)):5.2f}"
              f"  [{np.exp(lo):5.2f}, {np.exp(hi):5.2f}]")

    print(f"\n(b) {a} minus {g}, colouring-trained on colouring, at other caps (as in --joint)")
    for c in (10, 50, 100, 300, 1000):
        print(f"  cap {c}")
        joint_block([(a, runs_of(a, COL)), (g, runs_of(g, COL))], SETS, c, b, perm=False)

    print(f"\n(c) random-trained, cap {cap}: gap {a} minus {g} on uf and on uuf of the same size,"
          f" and its change from uf to uuf [interval] (runs drawn once for both families)")
    for t in ("uf50-218", "uf100-430"):
        print(f"  trained on {t}")
        groups = [(a, runs_of(a, {t})), (g, runs_of(g, {t}))]
        for f1, f2 in (("uf50-218", "uuf50-218"), ("uf100-430", "uuf100-430"),
                       ("uf250-1065", "uuf250-1065")):
            pt, out, _ = joint_reps(groups, [f1, f2], cap, b)
            d = lambda v, f: v[f][0] - v[f][1]
            lo, hi = interval(d(out, f2) - d(out, f1))
            print(f"    {f1:11s} {d(pt, f1):+6.2f}, {f2:11s} {d(pt, f2):+6.2f};"
                  f" change {d(pt, f2) - d(pt, f1):+6.2f} [{lo:+6.2f}, {hi:+6.2f}]{excl(lo, hi)}")

    print(f"\n(d) transfer panel, cap 200, colouring-trained, only the runs trained after the port"
          f" (4 vs 4): {a} minus {g} [95% interval] [Bonferroni interval]")
    groups = [(a, runs_of(a, COL, drop=PRE_PORT)), (g, runs_of(g, COL, drop=PRE_PORT))]
    for lab, fams in (("SATLIB", [d for d in TRANSFER if not d.startswith("sw-")]),
                      ("small-world", [d for d in TRANSFER if d.startswith("sw-")])):
        rows = [(d, boot_reps(*m)) for d in fams if (m := mats(groups, d, 200, b)) is not None]
        m_inf = sum(1 for _, r in rows if np.any(r[1] != 0))
        lev = 1 - 0.05 / m_inf
        print(f"  {lab} [m = {m_inf}, Bonferroni level {lev:.4f}]")
        for d, (pt, out) in rows:
            lo, hi = interval(out)
            if not np.any(out != 0):
                print(f"    {d:20s} {pt:+6.2f}  [{lo:+6.2f}, {hi:+6.2f}]    (not counted)")
                continue
            blo, bhi = interval(out, lev)
            print(f"    {d:20s} {pt:+6.2f}  [{lo:+6.2f}, {hi:+6.2f}]{excl(lo, hi)}"
                  f"  [{blo:+6.2f}, {bhi:+6.2f}]{excl(blo, bhi)}")

    F = "flat200-479"
    print(f"\n(e) {F}, change of the mean MRIR from cap 50 to cap 1000 (instances drawn once,"
          f" shared by the two caps and the two groups): {a} minus each group [interval]")
    for vb in (dp, wd, g):
        groups = [(a, runs_of(a, COL)), (vb, runs_of(vb, COL))]
        M50, M1k = mats(groups, F, 50, b), mats(groups, F, 1000, b)
        rng = np.random.default_rng(0)
        n = M50[0].shape[1]
        pts = [np.median(M1k[k], 1).mean() - np.median(M50[k], 1).mean() for k in (0, 1)]
        res = np.empty(BOOT_REPS)
        for i in range(BOOT_REPS):
            inst = rng.integers(0, n, n)
            v = []
            for k in (0, 1):
                r = rng.integers(0, len(M50[k]), len(M50[k]))
                v.append((np.median(M1k[k][r][:, inst], 1) - np.median(M50[k][r][:, inst], 1)).mean())
            res[i] = v[0] - v[1]
        lo, hi = interval(res)
        print(f"  {a} {pts[0]:+.2f}, {vb} {pts[1]:+.2f}: {pts[0] - pts[1]:+.2f}"
              f" [{lo:+.2f}, {hi:+.2f}]{excl(lo, hi)}")

    print("\n(f) best minus last validation MRIR (results/val_ckpt.tsv), median over the runs")
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "results", "val_ckpt.tsv")) as f:
        vc = [r for r in _csv.DictReader(f, delimiter="\t") if r["run"] in RUNS]
    cut = [r for r in RUNS if r.startswith(TRUNCATED_VAL)]
    for lab, keep in (("all", lambda r: True), (f"without the {len(cut)} with a truncated validation log",
                                               lambda r: r["run"] not in cut)):
        cells = []
        for part, sel in (("all", lambda r: True), ("coloring", lambda r: r["train_family"] in COL),
                          ("random", lambda r: r["train_family"] not in COL)):
            x = [float(r["best_val_mrir"]) - float(r["last_val_mrir"]) for r in vc if keep(r) and sel(r)]
            cells.append(f"{part} {statistics.median(x):.3f} ({len(x)} runs)")
        print(f"  {lab}: " + "; ".join(cells))


# the runs whose validation log stops before the end of the training
TRUNCATED_VAL = ("Dec08_", "Nov13_", "Dec23_14", "Nov14_")


# ---------------------------------------------------------------------------
# --reeval: the complete re-evaluation at cap 500 of results/reeval_cap500,
# i.e. last/ (every run at the checkpoint of the logs of the note), val/
# (every run at its best validation checkpoint, results/val_ckpt.tsv, the
# logs named -val) and ctrl_random/ (the 20 colouring-trained controls on the
# six random families, at their last checkpoint)
REEVAL_CAP500 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results", "reeval_cap500")
CONTROLS = ["Graph-Q-SAT wide", "Graph-Q-SAT deep", "Attention aggregation", "GAT-Q-SAT pool"]


def use(kind, runs=()):
    """Read the logs of the runs from results/reeval_cap500/<kind> (None: back
    to the logs of the note), emptying the cache of mats."""
    SOURCE.clear()
    if kind:
        sfx = "-val" if kind.startswith("val") else ""
        SOURCE.update({r: (os.path.join(REEVAL_CAP500, kind, r), sfx) for r in runs})
    _PER_PROBLEM.clear()


def rows_by_problem(path):
    with open(path, newline="") as f:
        return {r["problem"]: r for r in csv.DictReader(f, delimiter="\t")}


def group_line(groups, fams, cap, b, lab, perm=True):
    """The contrast of the first group minus the second, as the mean over fams
    of the difference of the group means, with the interval of joint_reps
    and, if perm, the permutation test on the run means over fams."""
    pt, out, A = joint_reps(groups, fams, cap, b)
    diff = lambda v: sum(v[d][0] - v[d][1] for d in fams) / len(fams)
    lo, hi = interval(diff(out))
    line = f"  {lab:40s} {diff(pt):+6.3f}  [{lo:+6.3f}, {hi:+6.3f}]{excl(lo, hi)}"
    if perm:
        x, y = run_means(A, fams, 0), run_means(A, fams, 1)
        c, t = perm_test(x, y)
        line += f"  p = {c}/{t} = {c / t:.4f}"
    print(line)


def finite_block(groups, cap, b):
    """As joint_block, for a measure whose replicates may be infinite: each
    interval comes from the replicates in which the contrast is finite, and
    the number of the others is printed."""
    import numpy as np
    pt, out, A = joint_reps(groups, FLAT_ALL, cap, b)
    diff = lambda v, fs: sum(v[d][0] - v[d][1] for d in fs) / len(fs)
    rows = [(lab, diff(pt, fs), diff(out, fs), fs) for lab, fs in SETS]
    rows.append(("growth (b)-(a)", diff(pt, LARGE) - diff(pt, SMALL),
                 diff(out, LARGE) - diff(out, SMALL), None))
    for lab, p, o, fs in rows:
        ok = np.isfinite(o)
        lo, hi = interval(o[ok])
        line = f"  {lab:16s} {p:+6.3f}  [{lo:+6.3f}, {hi:+6.3f}]{excl(lo, hi)}"
        if (~ok).any():
            line += f"  ({(~ok).sum()} replicates not finite, left out)"
        if fs is not None:
            c, t = perm_test(run_means(A, fs, 0), run_means(A, fs, 1))
            line += f"  p = {c}/{t}"
        print(line)


def reeval(b, cap):
    """The checks and contrasts of the complete re-evaluation at cap 500."""
    import numpy as np
    global MEASURE, PSEUDO
    col_runs = [r for r, (v, t) in RUNS.items() if t in COL]
    rnd_runs = [r for r, (v, t) in RUNS.items() if t not in COL]
    print(f"baseline = {b}, cap {cap}, logs of results/reeval_cap500; {BOOT_REPS} replicates,"
          f" seed 0, {int(BOOT_LEVEL * 100)}% intervals, bootstraps as in --joint\n")

    print("(a) reproducibility: every log of last/ against the log of the same evaluation"
          " read by the note (runs/<run>/reeval)")
    for lab, runs, fams in (("colouring-trained on colouring", col_runs, FLAT_ALL),
                            ("random-trained on random 3-SAT", rnd_runs, RAND)):
        n = same = ninst = ndiff = nbase = 0
        big, odd = 0.0, []
        for r in runs:
            v = NAME[RUNS[r][0]]
            for d in fams:
                use(None)
                p = logs(r, d, cap, v)[0]
                use("last", [r])
                q = logs(r, d, cap, v)[0]
                bb = resolve(b, d)
                x, y = statistics.median(scores(q, bb)[0]), statistics.median(scores(p, bb)[0])
                n, same, big = n + 1, same + (x == y), max(big, abs(x - y))
                P, Q = rows_by_problem(p), rows_by_problem(q)
                if set(P) != set(Q):
                    odd.append(f"    {r} {d}: instances differ")
                for k in sorted(set(P) & set(Q)):
                    ninst += 1
                    nbase += any(P[k][c] != Q[k][c]
                                 for c in ("minisat_no_restarts", "minisat_with_restarts"))
                    if P[k]["model_iters"] != Q[k]["model_iters"]:
                        ndiff += 1
                        odd.append(f"    {r} {d} {k}: {P[k]['model_iters']} in the note,"
                                   f" {Q[k]['model_iters']} now")
        print(f"  {lab}: {n} (run, family) pairs, MRIR identical in {same}, largest |difference|"
              f" {big:.4f}; {ninst} instances, iterations of the model different on {ndiff},"
              f" MiniSat baselines different on {nbase}")
        print("\n".join(odd))
    use(None)

    print("\n(b) best-validation checkpoints (val/) against the last ones (the logs of the note)")
    a, g, dp, wd = "GAT-Q-SAT", "Graph-Q-SAT", "Graph-Q-SAT deep", "Graph-Q-SAT wide"
    use("val", col_runs)
    for va, vb in ((a, g), (a, dp), (wd, g)):
        print(f"  {va} minus {vb}, colouring-trained on colouring, at val")
        joint_block([(va, runs_of(va, COL)), (vb, runs_of(vb, COL))], SETS, cap, b)
    pl = "GAT-Q-SAT pool"
    print(f"  {pl} minus {a}, colouring-trained, at val: per family (interval of --bootstrap,"
          f" permutation test on the per-run MRIR) and over the four from 125 nodes")
    groups = [(pl, runs_of(pl, COL)), (a, runs_of(a, COL))]
    for d in LARGE:
        m = mats(groups, d, cap, b)
        pt, out = boot_reps(*m)
        lo, hi = interval(out)
        c, t = perm_test(np.median(m[0], 1), np.median(m[1], 1))
        print(f"    {d:12s} {pt:+6.3f}  [{lo:+6.3f}, {hi:+6.3f}]{excl(lo, hi)}  p = {c}/{t}")
    group_line(groups, LARGE, cap, b, "  over the four")
    print("  at val, as in --joint:")
    share(b, cap)
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "results",
                           "val_curves.tsv"), newline="") as f:
        curves = {}
        for r in csv.DictReader(f, delimiter="\t"):
            curves.setdefault(r["run"], []).append(float(r["val_mrir"]))
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "results",
                           "val_ckpt.tsv"), newline="") as f:
        vc = {r["run"]: r for r in csv.DictReader(f, delimiter="\t")}
    ties = {r: sum(x == max(v) for x in v) for r, v in curves.items() if r in RUNS}
    print(f"  validation points at the maximum (results/val_curves.tsv): "
          f"{sum(n > 1 for n in ties.values())} of {len(ties)} runs reach it more than once ("
          + ", ".join(f"{r} {n}" for r, n in ties.items() if n > 1) + "); select_val_ckpt.py"
          f" takes the first step reaching the maximum, as dqn.py keeps best_eval_so_far")
    print("  runs with a truncated validation log: " + "; ".join(
        f"{r} {vc[r]['n_evals']} of 50 evaluations, best at step {vc[r]['best_step']}"
        f" ({vc[r]['best_ckpt']}), last logged {vc[r]['last_step']}"
        for r in RUNS if r.startswith(TRUNCATED_VAL)))
    use("val", col_runs + [SIXTH])
    print(f"  {a} minus {g} at val with the sixth run of {g} ({SIXTH}, val/), 5 vs 6")
    joint_block([(a, runs_of(a, COL)), (g, runs_of(g, COL, add=[SIXTH]))], SETS, cap, b)
    print("\n  mean MRIR of the colouring-trained variants on colouring: val / last")
    cols = {}
    for k in ("val", None):
        use(k, col_runs)
        cols[k] = {(v, d): group(v, COL, d, cap, b) for v in VARIANTS for d in FLAT_ALL}
    print(f"    {'family':12s} " + " ".join(f"{v[:16]:>16s}" for v in VARIANTS))
    for d in FLAT_ALL:
        print(f"    {d:12s} " + " ".join(f"{cols['val'][v, d]:7.2f} / {cols[None][v, d]:4.2f}"
                                         for v in VARIANTS))
    print("\n  random-trained on random 3-SAT, mean MRIR val / last, and the difference"
          f" {a} minus {g} [interval] at val and at last")
    tr = ("uf50-218", "uf100-430", "uuf50-218", "uuf100-430")
    for t in tr:
        print(f"  trained on {t} ({len(runs_of(a, {t}))} vs {len(runs_of(g, {t}))} runs)")
        for d in RAND:
            cells = []
            for k in ("val", None):
                use(k, rnd_runs)
                m = mats([(a, runs_of(a, {t})), (g, runs_of(g, {t}))], d, cap, b)
                pt, out = boot_reps(*m)
                lo, hi = interval(out)
                cells.append((np.median(m[0], 1).mean(), np.median(m[1], 1).mean(), pt, lo, hi))
            (av, gv, pv, lv, hv), (al, gl, pl, ll, hl) = cells
            print(f"    {d:12s} {a} {av:5.2f} / {al:5.2f}  {g} {gv:5.2f} / {gl:5.2f}"
                  f"  val {pv:+6.2f} [{lv:+6.2f}, {hv:+6.2f}]{excl(lv, hv)}"
                  f"  last {pl:+6.2f} [{ll:+6.2f}, {hl:+6.2f}]{excl(ll, hl)}")
    t = "uf100-430"
    nov13 = [r for r in runs_of(a, {t}) if r in PRE_PORT]
    print(f"  trained on {t}, {a} minus {g} at val [interval of --bootstrap]: all the runs,"
          f" without the {a} run with a truncated validation log ({nov13[0]}), and only the"
          f" runs trained after the port")
    use("val", rnd_runs)
    sets = (("5 vs 5", runs_of(a, {t}), runs_of(g, {t})),
            ("4 vs 5", runs_of(a, {t}, drop=nov13), runs_of(g, {t})),
            ("4 vs 4", runs_of(a, {t}, drop=PRE_PORT), runs_of(g, {t}, drop=PRE_PORT)))
    for d in RAND:
        cells = []
        for lab, ra, rg in sets:
            pt, out = boot_reps(*mats([(a, ra), (g, rg)], d, cap, b))
            lo, hi = interval(out)
            cells.append(f"{lab} {pt:+6.2f} [{lo:+6.2f}, {hi:+6.2f}]{excl(lo, hi)}")
        print(f"    {d:12s} " + "  ".join(cells))
    use(None)
    ra, rg = runs_of(a, {t}, drop=PRE_PORT), runs_of(g, {t}, drop=PRE_PORT)
    pt, out = boot_reps(*mats([(a, ra), (g, rg)], "uf250-1065", cap, b))
    lo, hi = interval(out)
    print(f"  trained on {t}, only the runs trained after the port (4 vs 4), last checkpoint"
          f" (the logs of the note), uf250-1065: {a} minus {g} {pt:+.2f} [{lo:+.2f}, {hi:+.2f}]")
    print(f"\n  random-trained on colouring: mean MRIR at val (val_transfer/) / at last (the logs"
          f" of the note), the difference {a} minus {g} at val and at last, and the contrasts of"
          f" --joint at val and at last")
    for t in ("uf50-218", "uf100-430"):
        groups = [(a, runs_of(a, {t})), (g, runs_of(g, {t}))]
        tr_runs = runs_of(a, {t}) + runs_of(g, {t})
        m = {}
        for k in ("val_transfer", None):
            use(k, tr_runs)
            m[k] = {(v, d): group(v, {t}, d, cap, b) for v in (a, g) for d in FLAT_ALL}
        print(f"  trained on {t} ({len(groups[0][1])} vs {len(groups[1][1])} runs)")
        for d in FLAT_ALL:
            dv, dl = (m[k][a, d] - m[k][g, d] for k in ("val_transfer", None))
            print(f"    {d:12s} {a} {m['val_transfer'][a, d]:5.2f} / {m[None][a, d]:5.2f}"
                  f"  {g} {m['val_transfer'][g, d]:5.2f} / {m[None][g, d]:5.2f}"
                  f"  difference {dv:+6.2f} / {dl:+6.2f}")
        for k, kl in (("val_transfer", "val"), (None, "last")):
            use(k, tr_runs)
            print(f"   at {kl}")
            joint_block(groups, SETS, cap, b)
    use(None)
    print(f"\n  colouring-trained {a} and {g} on random 3-SAT: mean MRIR at val (val_cross/)"
          f" / at last (the logs of the note), and the difference {a} minus {g}")
    pair = [r for r in col_runs if RUNS[r][0] in (a, g)]
    cross = {}
    for k in ("val_cross", None):
        use(k, pair)
        cross[k] = {(v, d): group(v, COL, d, cap, b) for v in (a, g) for d in RAND}
    for d in RAND:
        dv, dl = (cross[k][a, d] - cross[k][g, d] for k in ("val_cross", None))
        print(f"    {d:12s} {a} {cross['val_cross'][a, d]:5.2f} / {cross[None][a, d]:5.2f}"
              f"  {g} {cross['val_cross'][g, d]:5.2f} / {cross[None][g, d]:5.2f}"
              f"  difference {dv:+6.2f} / {dl:+6.2f}")
    for k, lab in (("val_cross", "val"), (None, "last")):
        n = sum(cross[k][a, d] > cross[k][g, d] for d in RAND)
        print(f"    at {lab}: {a} ahead in the mean on {n} of the 6 families")
    print("  exact one-sided permutation test (as in --sensitivity (ii)) on the per-run MRIR of"
          " each family and on the run means over the six, and the joint contrast over the six")
    for lab, drop in (("all the runs (5 vs 5)", ()),
                      ("only the runs trained after the port (4 vs 4)", PRE_PORT)):
        print(f"  {lab}")
        groups = [(a, runs_of(a, COL, drop=drop)), (g, runs_of(g, COL, drop=drop))]
        for k, kl in (("val_cross", "val"), (None, "last")):
            use(k, pair)
            A = {d: mats(groups, d, cap, b) for d in RAND}
            cells = []
            for d in RAND:
                c, t = perm_test(np.median(A[d][0], 1), np.median(A[d][1], 1))
                cells.append(f"{d} {c}/{t}")
            x, y = run_means(A, RAND, 0), run_means(A, RAND, 1)
            c, t = perm_test(x, y)
            print(f"    {kl:4s} " + ", ".join(cells) + f"; mean over the six {x.mean() - y.mean():+.2f},"
                  f" p = {c}/{t} = {c / t:.4f}")
            group_line(groups, RAND, cap, b, f"  {kl}: {a} minus {g} over the six", perm=False)
    use(None)

    print(f"\n(c) colouring-trained controls on random 3-SAT (ctrl_random/, last checkpoint;"
          f" {a} and {g} from the logs of the note): mean MRIR")
    ctrl = [r for r in col_runs if RUNS[r][0] in CONTROLS]
    use("ctrl_random", ctrl)
    order = [g, wd, dp, "Attention aggregation", a, "GAT-Q-SAT pool"]
    print(f"    {'family':12s} " + " ".join(f"{v[:16]:>16s}" for v in order))
    for d in RAND:
        print(f"    {d:12s} " + " ".join(f"{fmt(group(v, COL, d, cap, b), 16)}" for v in order))
    print(f"  contrasts over the six families (mean of the differences of the group means),"
          f" runs drawn once for all six, p as in --joint")
    for v in CONTROLS:
        group_line([(a, runs_of(a, COL)), (v, runs_of(v, COL))], RAND, cap, b, f"{a} minus {v}")
    for v in CONTROLS:
        group_line([(v, runs_of(v, COL)), (g, runs_of(g, COL))], RAND, cap, b, f"{v} minus {g}")
    use(None)

    print("\n(d) conflicts and propagations, colouring-trained on colouring, last checkpoint"
          " (last/, whose MRIR are those of the note): per instance the ratio of the counter of"
          " MiniSat alone (results/minisat_counters, the baseline of the MRIR: with restarts on"
          " colouring) to the same counter in the episode of the model (the decisions of the"
          " model up to the cap, then VSIDS, the conflicts and propagations of the whole"
          " episode); for the conflicts a pseudo-count added to both counts (1, and 0 and 5 to"
          " compare); median over the instances, mean"
          " over the runs, bootstraps as in --joint")
    c = {}
    for path in glob.glob(os.path.join(MINISAT_COUNTERS, "*.tsv")):
        kind = "unsatisfiable" if os.path.basename(path).startswith("uuf") else "satisfiable"
        with open(path, newline="") as f:
            for row in csv.DictReader(f, delimiter="\t"):
                k = (kind, int(row["decisions"]) - int(row["steps"]),
                     row["steps"] == row["metadata_steps"])
                c[k] = c.get(k, 0) + 1
    print("  MiniSat alone, decisions minus steps (steps = METADATA): "
          + ", ".join(f"{k[1]} on {c[k]} {k[0]}{'' if k[2] else ' (steps != METADATA)'}"
                      for k in sorted(c)))
    c, n = {}, 0
    for path in glob.glob(os.path.join(REEVAL_CAP500, "*", "*", "*.tsv")):
        kind = "unsatisfiable" if os.path.basename(path).startswith("uuf") else "satisfiable"
        for row in rows_by_problem(path).values():
            n += 1
            k = (kind, int(row["decisions"]) - int(row["model_iters"]))
            c[k] = c.get(k, 0) + 1
    print(f"  episodes of the model ({n} rows of results/reeval_cap500), decisions minus"
          f" model_iters: " + ", ".join(f"{k[1]} on {c[k]} {k[0]}" for k in sorted(c)))
    zr = zg = nr = ng = pg = 0
    for d in FLAT_ALL:
        ref = minisat_counters(d, resolve(b, d))
        nr += len(ref)
        zr += sum(r["conflicts"] == "0" for r in ref.values())
        for r in col_runs:
            for row in rows_by_problem(os.path.join(
                    REEVAL_CAP500, "last", r, f"{d}-{NAME[RUNS[r][0]]}-max{cap}.tsv")).values():
                ng += 1
                zg += row["conflicts"] == "0"
                pg += row["propagations"] == "0"
    print(f"  no conflict: MiniSat alone on {zr} of {nr} instances, the model in {zg} of {ng}"
          f" episodes (mostly flat30-60 and flat50-115); no propagation: {pg} episodes")
    use("last", col_runs)
    MEASURE = "conflicts"
    for k in (0, 5):
        PSEUDO = k
        _PER_PROBLEM.clear()
        print(f"\n  conflicts with pseudo-count {k}" + (" (0/0 = 1, c/0 = infinite)" if k == 0 else ""))
        for va, vb in ((a, g), (a, dp)):
            pt, _, A = joint_reps([(va, runs_of(va, COL)), (vb, runs_of(vb, COL))], FLAT_ALL, cap, b)
            inf = sum(int(np.isinf(np.median(x, 1)).sum()) for d in FLAT_ALL for x in A[d])
            print(f"  {va} minus {vb} (infinite run medians: {inf})")
            finite_block([(va, runs_of(va, COL)), (vb, runs_of(vb, COL))], cap, b)
    PSEUDO = 1
    for m in ("conflicts", "propagations"):
        MEASURE = m
        _PER_PROBLEM.clear()
        print(f"\n  {m}: reference / guided" + (", pseudo-count 1" if m == "conflicts" else ""))
        for va, vb in ((a, g), (a, dp), (wd, g)):
            print(f"  {va} minus {vb}")
            joint_block([(va, runs_of(va, COL)), (vb, runs_of(vb, COL))], SETS, cap, b)
        print(f"  mean over the runs of the median ratio of the {m}")
        print(f"    {'family':12s} " + " ".join(f"{v[:16]:>16s}" for v in VARIANTS))
        for d in FLAT_ALL:
            print(f"    {d:12s} " + " ".join(f"{fmt(group(v, COL, d, cap, b), 16)}" for v in VARIANTS))
    MEASURE = None
    use(None)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--baseline", default="family",
                    choices=["family", "no_restarts", "with_restarts", "best", "stronger"])
    ap.add_argument("--cap", type=int, default=500)
    ap.add_argument("--min-iters", type=int, default=0,
                    help="leave out the instances that MiniSat solves in fewer decisions")
    ap.add_argument("--latex", action="store_true",
                    help="print the rows of the tables of the note, in LaTeX")
    ap.add_argument("--reeval-root", default=os.environ.get("OUT_ROOT"),
                    help="directory holding <run>/ subdirectories of re-evaluation logs")
    ap.add_argument("--bootstrap", action="store_true",
                    help="print the intervals of boot_delta for the comparisons of the note")
    ap.add_argument("--joint", action="store_true",
                    help="contrasts over sets of colouring families, runs shared by the families")
    ap.add_argument("--multiplicity", action="store_true",
                    help="the intervals of --bootstrap at the Bonferroni level of their block")
    ap.add_argument("--sensitivity", action="store_true",
                    help="the main comparisons with other sets of runs and the geometric mean")
    ap.add_argument("--times", action="store_true",
                    help="the numbers of the section on running time not in Tables 5 and 6")
    ap.add_argument("--families", action="store_true",
                    help="the medians of Table 1, from the METADATA of the families")
    ap.add_argument("--port", action="store_true",
                    help="the check of the port: the logs before it against those after")
    ap.add_argument("--extra", action="store_true",
                    help="further contrasts: ratio scale, caps, random-trained, transfer after the port")
    ap.add_argument("--reeval", action="store_true",
                    help="the complete re-evaluation at cap 500 of results/reeval_cap500")
    ap.add_argument("--e12", action="store_true",
                    help="E1 (MiniSat as released) and E2 (the parts of a decision) of results/times/e12")
    a = ap.parse_args()
    global REEVAL_ROOT, MIN_ITERS
    REEVAL_ROOT = a.reeval_root
    MIN_ITERS = a.min_iters
    b, cap = a.baseline, a.cap
    if a.latex:
        latex(b, cap)
        return
    if a.bootstrap:
        bootstrap(b, cap)
        return
    for opt, fun in ((a.joint, joint), (a.multiplicity, multiplicity),
                     (a.sensitivity, sensitivity), (a.families, families),
                     (a.port, port), (a.extra, extra),
                     (a.reeval, reeval), (a.e12, e12)):
        if opt:
            fun(b, cap)
            return
    if a.times:
        times(b)
        return

    print(f"baseline = {b}, cap = {cap}\n")
    print("Table 2 - colouring-trained, on graph colouring: per seed [runs in RUNS order], mean")
    seeds = lambda v: "/".join(f"{x:.2f}" for x in v) or "-"
    for d in FLAT_ALL:
        cells = []
        for v in VARIANTS:
            vals = group_runs(v, COL, d, cap, b)
            cells.append(f"{v[:10]:>10} {seeds(vals):>16} {fmt(group(v, COL, d, cap, b), 5)}")
        print(f"  {d:12s} " + " | ".join(cells))

    # the runs trained on random formulas, grouped by model and training family
    tr = [t for t in ("uf50-218", "uf100-430", "uuf50-218", "uuf100-430")]
    # mean over the seeds of a model and training family, then min-max and
    # the number of runs; never averaged across training families
    def mmm(m, t, d):
        x = group_runs(m, {t}, d, cap, b)
        return (f"{statistics.fmean(x):5.2f} {min(x):4.2f}-{max(x):4.2f} n={len(x)}"
                if x else "-")
    models = ("Graph-Q-SAT", "GAT-Q-SAT")
    print("\n§6.3 - trained on satisfiable random, tested on colouring (mean min-max n)")
    print(f"  {'family':14s} " + " ".join(f"{m[:5]+' '+t:>24}" for t in tr[:2] for m in models))
    for d in FLAT_ALL:
        print(f"  {d:14s} " + " ".join(f"{mmm(m, t, d):>24}" for t in tr[:2] for m in models))

    print("\nTable 4 - trained on random formulas (mean min-max n; uuf-trained as control)")
    print(f"  {'family':14s} " + " ".join(f"{m[:5]+' '+t:>24}" for t in tr for m in models))
    for d in RAND:
        print(f"  {d:14s} " + " ".join(f"{mmm(m, t, d):>24}" for t in tr for m in models))

    print("\nTable 5 - flat200-479, colouring-trained, against the budget (mean over the seeds)")
    print(f"  {'model':22s} " + " ".join(f"{'cap '+str(c):>20}" for c in (50, 500, 1000)))
    for v in VARIANTS:
        cells = []
        for c in (50, 500, 1000):
            m = group(v, COL, "flat200-479", c, b)
            s = seconds(v, c) if v in ("Graph-Q-SAT", "GAT-Q-SAT") else []
            n = len(group_runs(v, COL, "flat200-479", c, b))
            s = statistics.fmean(s) if s else None
            cells.append(f"{fmt(s,6)}s {fmt(m,6)} n={n}")
        print(f"  {v:22s} " + " ".join(f"{c:>20}" for c in cells))

if __name__ == "__main__":
    main()
