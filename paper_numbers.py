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
            out.append(b / it)
            probs.append(row.get("problem"))
        elif row.get("score"):              # log before the port: only the score is there
            if baseline != "no_restarts":
                return (None, None, None) if names else (None, None)
            out.append(float(row["score"]))
            probs.append(row.get("problem"))
    return (out, secs, probs) if names else (out, secs)


REEVAL_ROOT = None   # set by --reeval-root when the logs live outside the repo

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


def logs(run, dataset, cap, model):
    """The logs of one evaluation, in the order in which they are read."""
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


def bootstrap(b, cap):
    """The difference of the mean MRIR and its interval (boot_delta) for each
    comparison of the note: an interval that excludes 0 is marked with *."""
    def row(d, va, ta, vb, tb, c):
        r = boot_delta(va, ta, vb, tb, d, c, b)
        if r is None:
            return f"  {d:20s}      -"
        m, lo, hi = r
        return f"  {d:20s} {m:+6.2f}  [{lo:+6.2f}, {hi:+6.2f}]{' *' if lo > 0 or hi < 0 else ''}"
    g, a = "Graph-Q-SAT", "GAT-Q-SAT"
    print(f"baseline = {b}, {int(BOOT_LEVEL * 100)}% intervals, {BOOT_REPS} replicates\n")
    print(f"Table 2 - colouring-trained on colouring, cap {cap}: {a} minus {g}")
    for d in FLAT_ALL:
        print(row(d, a, COL, g, COL, cap))
    for v in ("Graph-Q-SAT deep", "Graph-Q-SAT wide", "Attention aggregation", "GAT-Q-SAT pool"):
        for w in (a, g):
            print(f"\nTable 3 - colouring, cap {cap}: {v} minus {w}")
            for d in FLAT_ALL:
                print(row(d, v, COL, w, COL, cap))
    for t in ("uf50-218", "uf100-430"):
        print(f"\nFigure 6 - trained on {t}, on colouring, cap {cap}: {a} minus {g}")
        for d in FLAT_ALL:
            print(row(d, a, {t}, g, {t}, cap))
    print(f"\nFigure 5 - colouring-trained on random 3-SAT, cap {cap}: {a} minus {g}")
    for d in RAND:
        print(row(d, a, COL, g, COL, cap))
    for t in ("uf50-218", "uf100-430"):
        print(f"\nTable 4 - trained on {t}, cap {cap}: {a} minus {g}")
        for d in RAND:
            print(row(d, a, {t}, g, {t}, cap))
    print(f"\nFigures 7 and 8 - colouring-trained on SATLIB, cap 200: {a} minus {g}")
    for d in TRANSFER:
        print(row(d, a, COL, g, COL, 200))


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
