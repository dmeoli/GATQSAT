#!/usr/bin/env python3
"""Cross-domain transfer of the coloring-trained heuristics.

Evaluates the models trained on graph coloring (flat50-115), with no
retraining, on the structured SATLIB families of data (AIM, planning and
those under data/satlib), and on the small-world coloring instances at
the nine morphing levels of SATLIB, from a random graph (p = 1) to p = 2^-8, and on the ring lattice (p = 0).

Every evaluation writes one line per problem, with the iterations of the model
and of both MiniSat baselines, as reeval.sh does; a complete log is not
evaluated again, so the study can be stopped and resumed. The runs are those of
paper_numbers.py, and the pair Graph-Q-SAT / GAT-Q-SAT (all its seeds) is evaluated before the three controls and GAT-Q-SAT pool, so that an interrupted session leaves the
main comparison complete. The MRIR is read from the logs with paper_numbers.py,
against the stronger of the two MiniSat runs on each family, and averaged over
the seeds.

Produces transfer.png, transfer_sw.png and transfer_summary.md under
PAPER_IMG_DIR (../img/paper by default). Run from the GATQSAT root:
    python3 transfer_study.py [--plot-only]
On Colab:
    OUT_ROOT=<Drive>/transfer_logs CKPT_ROOT=<Drive> PAPER_IMG_DIR=<Drive>/transfer \
        DEVICE_FLAG= python3 transfer_study.py
"""
import argparse
import os
import re
import statistics
import subprocess
import sys

import matplotlib.pyplot as plt

import figstyle as fs
import paper_numbers as pn
from paper_analysis import ratio_axis, ratio_bars

# (label, dataset) of the structured families, i.e. the directory under data
# (aim, planning) or data/satlib; the order is the one of the figure
FAMILIES = [
    ("AIM", "aim"), ("jnh", "jnh"), ("dubois", "dubois"), ("pret", "pret"),
    ("pigeon\nhole", "pigeon-hole"), ("parity", "parity"), ("all\ninterval\nseries", "ais"),
    ("inductive\ninference", "inductive-inference"), ("circuit\nfault\nanalysis", "circuit"),
    ("Beijing", "beijing"), ("towers\nof\nHanoi", "hanoi"), ("planning", "planning"),
    ("quasi-\ngroup", "quasigroup"),
]
# the small-world levels: lpk has morphing ratio 2^-k, p0 is the lattice
SW = [(f"sw-lp{k}", 2.0 ** -k) for k in range(9)] + [("sw-p0", 0.0)]
CAP = 200
MAIN = ["Graph-Q-SAT", "GAT-Q-SAT"]
CONTROLS = ["Graph-Q-SAT wide", "Attention aggregation", "Graph-Q-SAT deep"]
# the variant that extends GAT-Q-SAT, evaluated after the controls
EXTENSIONS = ["GAT-Q-SAT pool"]
DEVICE_FLAG = os.environ.get("DEVICE_FLAG", "--no-cuda")
# seconds given to one run on one family: past the cap MiniSat runs with no
# restarts and no limit, and on some formulas it does not end; a family over
# the limit is marked (<log>.timeout, removed to try again) and left out
TIMEOUT = int(os.environ.get("TRANSFER_TIMEOUT", "3600"))
OUT_ROOT = os.environ.get("OUT_ROOT", "runs")
CKPT_ROOT = os.environ.get("CKPT_ROOT", "")
ROW = re.compile(r"^(sec to solve|[0-9])")


def runs_of(variant):
    return [r for r, (v, t) in pn.RUNS.items() if v == variant and t in pn.COL]


def run_dir(run):
    """runs/<run> in the repository, else the Drive folder of the checkpoints."""
    return os.path.join("runs", run) if os.path.isdir(os.path.join("runs", run)) \
        else os.path.join(CKPT_ROOT, run)


def last_checkpoint(d):
    steps = [int(m.group(1)) for f in os.listdir(d)
             if (m := re.fullmatch(r"model_(\d+)\.chkp", f))]
    return f"model_{max(steps)}.chkp" if steps else None


def trained(run):
    """True when the training of run is over: a run of the repository, or one on
    Drive whose last checkpoint has reached the batch updates of its status.yaml;
    a run still training is not evaluated, since its log would count as complete
    and never be redone."""
    if os.path.isdir(os.path.join("runs", run)):
        return True
    d = run_dir(run)
    ck = last_checkpoint(d) if os.path.isdir(d) else None
    try:
        with open(os.path.join(d, "status.yaml")) as f:
            n = int(re.search(r"^\s*batch_updates:\s*(\d+)", f.read(), re.M).group(1))
    except (OSError, AttributeError):
        return False
    return ck is not None and int(re.search(r"\d+", ck).group()) >= n


def n_problems(path):
    return sum(f.endswith(".cnf") for f in os.listdir(path))


def n_rows(log):
    if not os.path.isfile(log):
        return 0
    with open(log) as f:
        return sum(1 for _ in f) - 1


def log_dir(run):
    return os.path.join(OUT_ROOT, run) if OUT_ROOT != "runs" \
        else os.path.join("runs", run, "transfer")


def run_eval(run, variant, name):
    """Write the per-problem log of one checkpoint on one family, unless done."""
    path = pn.data_dir(name)
    if n_rows(os.path.join(path, "METADATA")) + 1 < n_problems(path):
        print(f"[skip] METADATA of {path} incomplete (run make_metadata.py first)")
        return
    out = os.path.join(log_dir(run), f"{name}-{pn.NAME[variant]}-max{CAP}.tsv")
    if n_rows(out) >= n_problems(path):
        return
    if os.path.isfile(out + ".timeout"):
        print(f"[skip] {run} {name}: over the time limit")
        return
    d = run_dir(run)
    ck = last_checkpoint(d) if os.path.isdir(d) else None
    if ck is None:
        print(f"[skip] {run}: no checkpoint")
        return
    if not trained(run):
        print(f"[skip] {run}: still training ({ck})")
        return
    os.makedirs(log_dir(run), exist_ok=True)
    cmd = [
        sys.executable, "evaluate.py", "--env-name", "sat-v0", "--core-steps", "-1",
        "--eps-final", "0.0", "--no_restarts", *DEVICE_FLAG.split(),
        "--test_time_max_decisions_allowed", str(CAP),
        "--eval-problems-paths", path, "--model-dir", d, "--model-checkpoint", ck,
    ]
    print(f"{run} {name} cap {CAP}", flush=True)
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=TIMEOUT)
    except subprocess.TimeoutExpired:
        with open(out + ".timeout", "w") as f:
            f.write(f"{TIMEOUT}\n")
        print(f"[over {TIMEOUT} s, left out] {run} {name}", file=sys.stderr)
        return
    lines = [l for l in res.stdout.splitlines() if ROW.match(l)]
    if len(lines) - 1 >= n_problems(path):
        with open(out, "w") as f:
            f.write("\n".join(lines) + "\n")
    else:
        print(f"[incomplete, discarded] {run} {name}", file=sys.stderr)


def mrir(variant, name):
    """(mean over the seeds, per-seed values) of the MRIR on one family."""
    vals = []
    for run in runs_of(variant):
        if OUT_ROOT == "runs":
            p = os.path.join(log_dir(run), f"{name}-{pn.NAME[variant]}-max{CAP}.tsv")
            sc = pn.scores(p, "stronger")[0] if os.path.isfile(p) else None
            v = statistics.median(sc) if sc else None
        else:
            v = pn.cell(run, name, CAP, "family", pn.NAME[variant])[0]
        if v is not None:
            vals.append(v)
    return (statistics.fmean(vals) if vals else None), vals


def trivial_share(name):
    """Share of the instances that MiniSat solves in fewer than 10 decisions."""
    rows = []
    out_of_panel = pn.excluded()
    with open(os.path.join(pn.data_dir(name), "METADATA")) as f:
        for line in f:
            p = line.strip().split(",")
            if len(p) >= 3 and p[0] not in out_of_panel:
                rows.append(max(float(p[1]), float(p[2])))
    return sum(r < 10 for r in rows) / len(rows) if rows else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plot-only", action="store_true", help="read the logs, evaluate nothing")
    a = ap.parse_args()
    pn.REEVAL_ROOT = None if OUT_ROOT == "runs" else OUT_ROOT
    names = [n for _, n in FAMILIES] + [n for n, _ in SW]
    if not a.plot_only:
        for group in (MAIN, CONTROLS, EXTENSIONS):
            for variant in group:
                for run in runs_of(variant):
                    for name in names:
                        run_eval(run, variant, name)

    variants = [v for v in MAIN + CONTROLS + EXTENSIONS if any(mrir(v, n)[0] for n in names)]
    od = os.environ.get("PAPER_IMG_DIR", "../img/paper")
    os.makedirs(od, exist_ok=True)

    # the structured families: bars from parity on a log2 axis
    LOW = 0.125
    fams = [(l, n) for l, n in FAMILIES if any(mrir(v, n)[0] for v in variants)]
    # narrower groups than usual, to leave room between them for the seeds
    w = 0.4 / max(len(variants), 1)
    # the two main models at the two ends of each group, so that their seeds
    # can be drawn just outside it, on the side of their bar
    order = [v for v in variants if v == MAIN[0]] + \
            [v for v in variants if v not in MAIN] + \
            [v for v in variants if v == MAIN[1]]
    # taller than the other full-width figures: the slanted names take room
    fig, ax = plt.subplots(figsize=(fs.FULL[0], 3.6))
    for i, v in enumerate(order):
        xs = [k + (i - (len(variants) - 1) / 2) * w for k in range(len(fams))]
        # no values on the bars: with six variants on thirteen families they
        # would overlap, and they are in transfer_summary.md
        ratio_bars(ax, xs, [mrir(v, n)[0] for _, n in fams], w, labels=False, label=v,
                   color=fs.model_color(v), hatch=fs.MODEL_HATCH.get(v),
                   edgecolor="white", linewidth=0, level_tol=0.02)
        # for the two main models (five seeds each) every seed as a mark on its
        # bar; a seed below the axis is drawn on its lower edge, with its value
        if v in MAIN:
            side = -1 if v == MAIN[0] else 1
            for x, (_, nm) in zip(xs, fams):
                _, s = mrir(v, nm)
                # seeds all level with their mean are not drawn: the mark on
                # the bar already gives them
                m = sum(s) / len(s) if s else 0
                if len(s) > 1 and all(abs(y - m) < 0.02 for y in s):
                    s = []
                # a one-sided swarm away from the bar: a seed that would hide
                # another goes 0.6 of a diameter further out, so that the
                # hollow marks overlap but stay countable and do not reach
                # the seeds of the next group (those below the axis share a
                # mark)
                cs = fs.swarm([max(y, LOW * 1.08) for y in s], 0.028)
                # one diameter of the mark (2.8 points and its edge) in data
                # units of the horizontal axis
                dx = 3.8 / (fs.FULL[0] * 72 * 0.9 / len(fams))
                for j, y in enumerate(s if len(s) > 1 else []):
                    low = y < LOW
                    jx = 0 if low else side * cs[j] * 0.6 * dx
                    ax.plot([x + side * 1.8 * w + jx], [max(y, LOW * 1.08)], ls="none", ms=2.8,
                            mfc="none", mec=fs.model_color(v), mew=0.9, zorder=4,
                            marker="v" if low else "o", clip_on=False)
                below = sorted(y for y in s if y < LOW) if len(s) > 1 else []
                if below:
                    # on the inner side of the triangle, under the bars of its
                    # own group: on the outer side it stood over the tick of
                    # the next group and read as belonging to it
                    ax.annotate("\n".join(f"{y:.2f}" for y in sorted(below, reverse=True)),
                                xy=(x + side * 1.8 * w, LOW * 1.03), xytext=(-side * 3.5, 0),
                                textcoords="offset points", fontsize=7,
                                ha="left" if side < 0 else "right", va="bottom")
    ratio_axis(ax, LOW, 4)
    ticks = [0.125, 0.25, 0.5, 1, 2, 4]
    ax.set_yticks(ticks); ax.set_yticklabels([f"{t:g}" for t in ticks]); ax.minorticks_off()
    ax.set_xticks(range(len(fams)))
    # on one line and slanted: at 7 points the stacked names of thirteen families
    # run into each other
    ax.set_xticklabels([f"{l.replace(chr(10), ' ').replace('- ', '')} ({n_problems(pn.data_dir(n))})"
                        for l, n in fams], fontsize=7, rotation=30, ha="right",
                       rotation_mode="anchor")
    ax.set_ylabel(f"MRIR (cap {CAP}, log scale)")
    # above the axes: inside, the bars below parity of the left families run into it
    from matplotlib.lines import Line2D
    h, l = ax.get_legend_handles_labels()
    for v in MAIN:
        h.append(Line2D([], [], ls="none", marker="o", ms=2.8, mfc="none",
                        mec=fs.model_color(v), mew=0.9))
        l.append(f"seeds of {v}")
    ax.legend(h, l, ncol=(len(l) + 1) // 2, loc="lower center", bbox_to_anchor=(0.5, 1.0),
              frameon=False, fontsize=7, columnspacing=1.2, handlelength=1.8)
    ax.set_axisbelow(True); ax.grid(axis="y", alpha=.3); fig.tight_layout()
    fig.savefig(f"{od}/transfer.png"); plt.close(fig); print("wrote", f"{od}/transfer.png")

    # the small-world levels: MRIR against the morphing ratio
    fig, ax = plt.subplots(figsize=(fs.SINGLE[0], 3.0))
    xs = [k for k in range(len(SW))]
    ctrl = [v for v in variants if v not in MAIN]
    for v in variants:
        ys = [mrir(v, n)[0] for n, _ in SW]
        main = v in MAIN
        # each control drawn a little larger than the next one, which goes
        # above it, so that two controls at the same value stay two rings
        k = len(ctrl) - 1 - ctrl.index(v) if not main else 0
        ax.plot(xs, [y if y is not None else float("nan") for y in ys], marker="o",
                ms=(4.2 if v == "Graph-Q-SAT" else 3.0) if main else 1.8 + 0.5 * k,
                mew=None if main else 0.6, lw=1.3 if main else 0.8,
                label=f"{v} ({max(len(mrir(v, n)[1]) for n, _ in SW)} seeds)", color=fs.model_color(v),
                mfc=None if main else "white",
                ls=fs.MODEL_LS.get(v, "-"), zorder=3 if main else 4 + 0.1 * (len(ctrl) - k))
        if main:  # the band from the lowest to the highest seed
            ss = [mrir(v, n)[1] for n, _ in SW]
            # the lowest and the highest seed as two thin dotted lines, not a
            # fill: the two bands overlap almost everywhere
            for f in (min, max):
                ax.plot(xs, [f(s) if s else float("nan") for s in ss], lw=0.8,
                        ls=(0, (1, 1.3)), color=fs.model_color(v), label="_band")
    ratio_axis(ax, 0.004, 4)
    # fewer ticks than ratio_axis puts: on three decades its upper ones run into each other
    ticks = [0.01, 0.03, 0.1, 0.3, 1, 3]
    ax.set_yticks(ticks); ax.set_yticklabels([f"{t:g}" for t in ticks]); ax.minorticks_off()
    ax.set_xticks(xs); ax.set_xticklabels(["1"] + [f"$2^{{-{k}}}$" for k in range(1, 9)] + ["0"])
    ax.set_xlabel("morphing ratio $p$ (1: random graph, 0: ring lattice)")
    ax.set_ylabel(f"MRIR (cap {CAP}, log scale)")
    from matplotlib.lines import Line2D
    h, l = ax.get_legend_handles_labels()
    from matplotlib.legend_handler import HandlerTuple
    h.append(tuple(Line2D([], [], lw=0.8, ls=(0, (1, 1.3)), color=fs.model_color(v)) for v in MAIN))
    l.append("lowest and highest seed")
    ax.legend(h, l, handler_map={tuple: HandlerTuple(ndivide=None)}, frameon=True, framealpha=1,
              edgecolor="none"); ax.grid(alpha=.3); fig.tight_layout()
    fig.savefig(f"{od}/transfer_sw.png"); plt.close(fig); print("wrote", f"{od}/transfer_sw.png")

    with open(f"{od}/transfer_summary.md", "w") as f:
        f.write(f"# Transfer of the coloring-trained models (MRIR against the stronger "
                f"MiniSat, cap {CAP}, mean over the seeds [per seed])\n\n")
        f.write("| family | n | <10 decisions | " + " | ".join(variants) + " |\n")
        f.write("|---|---|---|" + "---|" * len(variants) + "\n")
        for label, n in fams + [(s, s) for s, _ in SW]:
            if not os.path.isfile(os.path.join(pn.data_dir(n), "METADATA")):
                continue
            cells = []
            for v in variants:
                m, vals = mrir(v, n)
                cells.append(f"{m:.2f} [{', '.join(f'{x:.2f}' for x in vals)}]" if m else "-")
            ts = trivial_share(n)
            f.write(f"| {label.replace(chr(10), ' ')} | {n_problems(pn.data_dir(n))} | "
                    f"{'' if ts is None else f'{ts:.0%}'} | " + " | ".join(cells) + " |\n")
    print(f"wrote {od}/transfer_summary.md")


if __name__ == "__main__":
    main()
