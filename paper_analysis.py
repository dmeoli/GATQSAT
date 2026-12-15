#!/usr/bin/env python3
"""Train-set-aware analysis of the Graph-Q-SAT / GAT-Q-SAT runs for the report.

The runs, their grouping and the baseline are those of paper_numbers.py, so the
bars and the curves drawn here are the numbers of the tables: the coloring
group is the runs trained on flat50-115 (all the seeds), the random group the runs
trained on satisfiable uniform random 3-SAT (the four trained on unsatisfiable
formulas are a control and are not pooled with them), and the MRIR is read
against MiniSat with restarts on coloring and without on random 3-SAT.

Pure matplotlib/stdlib. Run from the GATQSAT root:
    python3 paper_analysis.py [--reeval-root DIR]      (or OUT_ROOT=DIR)
"""
import argparse
import math
import os
import statistics

import matplotlib.pyplot as plt
import numpy as np

import figstyle as fs
import paper_numbers as pn

CAPS = [10, 50, 100, 300, 500, 1000]
FLAT = pn.FLAT_ALL
RANDOM = pn.RAND
SIZE = {"flat30-60": 90, "flat50-115": 150, "flat75-180": 225, "flat100-239": 300,
        "flat125-301": 375, "flat150-360": 450, "flat175-417": 525, "flat200-479": 600,
        "uf50-218": 50, "uf100-430": 100, "uf250-1065": 250,
        "uuf50-218": 50, "uuf100-430": 100, "uuf250-1065": 250}
COL = dict(fs.MODEL_COLOR)  # figures not in the note
TRAIN = {"coloring": pn.COL, "random": pn.SAT}
BAR = {"coloring": pn.COL, "random": {"uf50-218"}}
BASELINE = "family"


def ratio_axis(ax, lo=None, hi=None):
    """The MRIR is a ratio: a log2 axis puts 1/2 and 2 at the same distance
    from parity, which is drawn as a dashed line."""
    ax.set_yscale("log", base=2)
    ticks = [0.01, 0.03, 0.1, 0.25, 0.5, 0.75, 1, 1.5, 2, 3, 4, 6, 8]
    if lo is not None and hi is not None:
        ax.set_ylim(lo, hi)
        ticks = [t for t in ticks if lo <= t <= hi]
    ax.set_yticks(ticks)
    ax.set_yticklabels([f"{t:g}" for t in ticks])
    ax.minorticks_off()
    ax.axhline(1.0, color="gray", lw=.8, ls="--", zorder=0.8)  # below the bars


def ratio_bars(ax, xs, vals, width, labels=True, level_tol=0.005, **kw):
    """Bars that start at parity, going up for MRIR > 1 and down for MRIR < 1,
    with their values written on them unless labels is False."""
    heights = [(v - 1) if v is not None else 0 for v in vals]
    ax.bar(xs, heights, width, bottom=1, **kw)
    # a value at (or within level_tol of) parity has a bar too short to see:
    # it is marked by a short dash in the color of the bar at its value, so
    # that it is not read as a missing value
    level = [(x, v) for x, v in zip(xs, vals) if v is not None and abs(v - 1) < level_tol]
    if level:
        ax.hlines([v for _, v in level], [x - width / 2 for x, _ in level],
                  [x + width / 2 for x, _ in level], colors=kw.get("color"), linewidth=2.2,
                  zorder=3)
    for x, v in zip(xs, vals if labels else []):
        if v is not None:
            ax.text(x, v * (1.03 if v >= 1 else 0.97), f"{v:.2f}", ha="center",
                    va="bottom" if v >= 1 else "top", fontsize=7)


def mean_mrir(data, key, dataset, cap):
    train, model = key
    return pn.group(model, TRAIN[train], dataset, cap, BASELINE)


def mean_sec(data, key, dataset, cap):
    train, model = key
    return pn.group(model, TRAIN[train], dataset, cap, BASELINE, idx=1)


def fig_train_test(data, out):
    """Mean MRIR (cap 500) per regime, GAT vs Graph, on a log2 axis."""
    SAT_R = [d for d in RANDOM if d.startswith("uf")]
    UNSAT_R = [d for d in RANDOM if d.startswith("uuf")]
    # a bar mixes several families, hence it has the violet of its model (figstyle)
    regimes = [("coloring", FLAT, "coloring\n→ coloring"),
               ("coloring", SAT_R, "coloring\n→ random sat"),
               ("coloring", UNSAT_R, "coloring\n→ random unsat"),
               ("random", FLAT, "random sat\n→ coloring"),
               ("random", SAT_R, "random sat\n→ random sat"),
               ("random", UNSAT_R, "random sat\n→ random unsat")]
    cap = 500
    gat, graph = [], []
    for train, dss, _ in regimes:
        # the bar of a random group is the mean of the seeds trained on
        # uf50-218: those trained on uf100-430 are not replicas of them, and
        # are drawn as marks only
        g = [pn.group("GAT-Q-SAT", BAR[train], d, cap, BASELINE) for d in dss]
        h = [pn.group("Graph-Q-SAT", BAR[train], d, cap, BASELINE) for d in dss]
        gat.append(statistics.fmean([x for x in g if x is not None]))
        graph.append(statistics.fmean([x for x in h if x is not None]))
    x = range(len(regimes)); w = 0.30
    fig, ax = plt.subplots(figsize=fs.FULL)
    for off, m, vals in [(-w/2, "Graph-Q-SAT", graph), (w/2, "GAT-Q-SAT", gat)]:
        xs = [i + off for i in x]
        ratio_bars(ax, xs, vals, w, labels=False, color=fs.model_color(m))
        # each run as a dot (its mean over the families of the bar), so that
        # the spread of the seeds is seen next to their mean
        for xi, (train, dss, _), v in zip(xs, regimes, vals):
            # the seeds of the bar, and beside a random bar also those
            # trained on uf100-430 (triangles)
            marks = TRAIN[train]
            runs = [r for r, (vv, tt) in pn.RUNS.items() if vv == m and tt in marks]
            per = []
            for r in runs:
                c = [pn.cell(r, d, cap, BASELINE, pn.NAME[m])[0] for d in dss]
                c = [y for y in c if y is not None]
                if c:
                    per.append((r, statistics.fmean(c)))
            # a one-sided swarm away from the bar: a run that would hide
            # another goes 0.6 of a diameter further out, so that the hollow
            # marks overlap but stay countable, and the runs of one bar do
            # not reach those of the next group
            cs = fs.swarm([y for _, y in per], 0.045)
            for j, (r, y) in enumerate(per):
                jit = (-1 if m == "Graph-Q-SAT" else 1) * cs[j] * 0.12 * w
                # outside the bar, on the outer side of the pair, so that the
                # runs of each model sit next to their own bar
                side = -1 if m == "Graph-Q-SAT" else 1
                xo = 0.5 * w + 0.06
                ax.plot([xi + side * xo + jit], [y], ls="none", ms=3.2, mfc="none", mec=fs.model_color(m),
                        mew=0.9, zorder=4, marker="^" if pn.RUNS[r][1] == "uf100-430" else "o")
            # the value inside the end of its bar, on the side away from the
            # dots; a bar too short to hold it gets it beyond its end, moved
            # past a dot that ends near it (within 12% on the log axis)
            ys = [y for _, y in per]
            # the inner side of the bar (next to the other model's bar)
            tx, ha = xi, "center"
            if abs(math.log2(v)) >= 0.6:
                # inside the bar, at its end
                ax.text(tx, v / 1.06 if v >= 1 else v * 1.06,
                        f"{v:.2f}", ha=ha, va="top" if v >= 1 else "bottom",
                        fontsize=6.5, zorder=5,
                        color="white" if m == "GAT-Q-SAT" else "black")
            else:
                # beyond the end, kept off the other bar of the pair: it ends
                # just inside the inner edge and runs outwards
                tx, ha = (xi + w / 2 - 0.06, "right") if m == "Graph-Q-SAT" \
                    else (xi - w / 2 + 0.06, "left")
                if v < 1:  # below the axis the other bar is not in the way
                    tx, ha = xi, "center"
                ax.text(tx, v * 1.04 if v >= 1 else v / 1.04,
                        f"{v:.2f}", ha=ha, va="bottom" if v >= 1 else "top",
                        fontsize=6.5)
    ratio_axis(ax, 0.15, 4)
    ax.set_xticks(list(x)); ax.set_xticklabels([r[2] for r in regimes], fontsize=7)
    ax.set_xlabel("training domain → test domain")
    ax.set_ylabel("MRIR (cap 500, log scale)")
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch
    from matplotlib.legend_handler import HandlerTuple
    # the hollow marks in the colors of the two models, as they are drawn
    def marks(mk):
        return tuple(Line2D([], [], ls="none", marker=mk, ms=3.2, mfc="none",
                            mec=fs.model_color(m), mew=0.9)
                     for m in ("Graph-Q-SAT", "GAT-Q-SAT"))
    hs = [Patch(facecolor=fs.model_color(m), edgecolor="white")
          for m in ("Graph-Q-SAT", "GAT-Q-SAT")] + [marks("o"), marks("^")]
    ax.legend(hs, ["Graph-Q-SAT", "GAT-Q-SAT", "seed of the bar",
                   "seed trained on uf100-430"],
              handler_map={tuple: HandlerTuple(ndivide=None, pad=0.3)},
              fontsize=7, ncol=4, columnspacing=1.0, handlelength=2.0,
              loc="upper right", bbox_to_anchor=(1.0, 1.17), frameon=False)
    ax.set_axisbelow(True); ax.grid(axis="y", alpha=.3); fig.tight_layout()
    fig.savefig(out); plt.close(fig); print("wrote", out)


def fig_time(data, out):
    """Wall-clock companion to fig_train_test: median seconds-to-solve (cap 500) per
    regime, GAT vs Graph. Fewer iterations (MRIR) does NOT mean less wall-clock ---
    each model decision is a GNN forward, and attention makes it costlier still."""
    regimes = [("coloring", FLAT, "coloring\n→ coloring"),
               ("random", FLAT, "random\n→ coloring"),
               ("random", RANDOM, "random\n→ random")]
    cap = 500
    gat, graph = [], []
    for train, dss, _ in regimes:
        g = [mean_sec(data, (train, "GAT-Q-SAT"), d, cap) for d in dss]
        h = [mean_sec(data, (train, "Graph-Q-SAT"), d, cap) for d in dss]
        gat.append(statistics.fmean([x for x in g if x is not None]))
        graph.append(statistics.fmean([x for x in h if x is not None]))
    x = range(len(regimes)); w = 0.33
    plt.figure(figsize=(8, 4.5))
    plt.bar([i - w/2 for i in x], graph, w, label="Graph-Q-SAT", color=COL["Graph-Q-SAT"])
    plt.bar([i + w/2 for i in x], gat,  w, label="GAT-Q-SAT",   color=COL["GAT-Q-SAT"])
    for i, (a, b) in enumerate(zip(graph, gat)):
        plt.text(i - w/2, a, f"{a:.1f}", ha="center", va="bottom", fontsize=8)
        plt.text(i + w/2, b, f"{b:.1f}", ha="center", va="bottom", fontsize=8)
    plt.xticks(list(x), [r[2] for r in regimes], fontsize=9)
    plt.ylabel("mean wall-clock sec to solve (cap 500)")
    plt.title("Mean wall-clock seconds to solve (cap 500)")
    plt.legend(); plt.grid(axis="y", alpha=.3); plt.tight_layout()
    plt.savefig(out); plt.close(); print("wrote", out)


def fig_mrir_time(data, out):
    """Side-by-side: iteration reduction (MRIR) and wall-clock cost (sec), Graph vs
    GAT, per regime --- the two together show that fewer iterations is not less time."""
    regimes = [("coloring", FLAT, "col\n→col"),
               ("random", FLAT, "rand\n→col"),
               ("random", RANDOM, "rand\n→rand")]
    cap = 500
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.3))
    for ax, metric, ylabel, title in [
            (axes[0], mean_mrir, "mean MRIR vs MiniSat (cap 500)",
             "Iterations (MRIR, cap 500)"),
            (axes[1], mean_sec, "mean wall-clock sec to solve (cap 500)",
             "Wall-clock seconds to solve (cap 500)")]:
        gat, graph = [], []
        for train, dss, _ in regimes:
            g = [metric(data, (train, "GAT-Q-SAT"), d, cap) for d in dss]
            h = [metric(data, (train, "Graph-Q-SAT"), d, cap) for d in dss]
            gat.append(statistics.fmean([x for x in g if x is not None]))
            graph.append(statistics.fmean([x for x in h if x is not None]))
        x = range(len(regimes)); w = 0.33
        ax.bar([i - w/2 for i in x], graph, w, label="Graph-Q-SAT", color=COL["Graph-Q-SAT"])
        ax.bar([i + w/2 for i in x], gat,  w, label="GAT-Q-SAT",   color=COL["GAT-Q-SAT"])
        for i, (a, b) in enumerate(zip(graph, gat)):
            ax.text(i - w/2, a, f"{a:.1f}", ha="center", va="bottom", fontsize=8)
            ax.text(i + w/2, b, f"{b:.1f}", ha="center", va="bottom", fontsize=8)
        if metric is mean_mrir:
            ax.axhline(1.0, color="gray", lw=.8, ls="--")
        ax.set_xticks(list(x)); ax.set_xticklabels([r[2] for r in regimes], fontsize=9)
        ax.set_ylabel(ylabel); ax.set_title(title, fontsize=10); ax.grid(axis="y", alpha=.3)
    axes[0].legend()
    fig.tight_layout(); fig.savefig(out); plt.close(); print("wrote", out)


def fig_curves(data, train, datasets, title, out):
    """MRIR vs decision-cap, GAT vs Graph, averaged over the datasets; cap 0 is
    MiniSat without restarts against the baseline, read from the METADATA."""
    # a summary curve of the coloring pair trained before the port; the cap
    # figures of the paper (make_plots.py) use all five seeds
    runs = pn.CURVE_RUNS if train == "coloring" else None
    fig, ax = plt.subplots(figsize=(7, 4.3))
    for model in ("Graph-Q-SAT", "GAT-Q-SAT"):
        xs, ys = [0], [statistics.fmean(pn.cap0(d, BASELINE) for d in datasets)]
        for c in CAPS:
            vals = [pn.group(model, TRAIN[train], d, c, BASELINE, runs=runs) for d in datasets]
            xs.append(c)
            ys.append(statistics.fmean(vals) if all(v is not None for v in vals) else float("nan"))
        ax.plot(xs, ys, marker="o", lw=1.8, label=model, color=COL[model])
    ax.set_xscale("symlog", linthresh=10); ax.set_xticks([0]+CAPS)
    ax.set_xticklabels(["0"]+[str(c) for c in CAPS])
    ratio_axis(ax)
    ax.set_xlabel("cap on the decisions of the model"); ax.set_ylabel("mean MRIR (log scale)")
    ax.set_title(title); ax.legend(); ax.grid(alpha=.3); fig.tight_layout()
    fig.savefig(out); plt.close(fig); print("wrote", out)


def fig_generalization(data, out):
    """Random-trained models tested on graph coloring: MRIR (cap 500) against
    the number of nodes, one panel per training family (the seeds of the two
    families are not replicas, hence never averaged), with the mean over the
    seeds of each model and the band from the lowest to the highest seed."""
    nodes = [int(d[4:].split("-")[0]) for d in FLAT]
    fams = ("uf50-218", "uf100-430")
    fig, axs = plt.subplots(1, 2, figsize=(fs.TEXT, 2.9), sharey=True)
    for ax, fam in zip(axs, fams):
        for model in ("Graph-Q-SAT", "GAT-Q-SAT"):
            c = fs.model_color(model)
            runs = [pn.group_runs(model, {fam}, d, 500, BASELINE) for d in FLAT]
            n = len(runs[0])
            if n > 1:
                ax.fill_between(nodes, [min(r) for r in runs], [max(r) for r in runs],
                                color=c, alpha=0.18, lw=0)
            # Graph-Q-SAT with larger marks, drawn below: the two coincide at places
            ax.plot(nodes, [statistics.fmean(r) for r in runs], color=c, lw=1.2,
                    marker="o", ms=3.6 if model == "Graph-Q-SAT" else 2.6,
                    zorder=2 if model == "Graph-Q-SAT" else 2.5,
                    label=f"{model} ({n} seeds{', band' if n > 1 else ''})")
        if fam == "uf50-218":
            # Table 3 of Kurin et al. (2020): Graph-Q-SAT trained on uf50-218,
            # five runs, same cap and same reference (MiniSat with restarts)
            kurin = {"mean": [1.51, 1.36, 1.40, 1.44, 1.02, 0.76, 0.67, 0.67],
                     "min": [1.25, 0.47, 0.31, 0.31, 0.32, 0.37, 0.44, 0.54],
                     "max": [1.65, 1.80, 2.06, 2.38, 1.87, 1.40, 1.36, 0.87]}
            ax.plot(nodes, kurin["mean"], color="black", lw=0.9, ls=":", marker="x",
                    ms=3.2, zorder=1.5, label="Graph-Q-SAT [Kurin et al.] (mean of 5)")
            for k in ("min", "max"):
                ax.plot(nodes, kurin[k], color="black", lw=0.5, ls=(0, (1, 2)),
                        zorder=1.4, label="_kurin")
        ratio_axis(ax, 0.06, 3)
        ticks = [0.125, 0.25, 0.5, 1, 2]
        ax.set_yticks(ticks); ax.set_yticklabels([f"{t:g}" for t in ticks]); ax.minorticks_off()
        ax.set_xticks(nodes); ax.tick_params(axis="x", labelsize=7)
        ax.set_title(f"trained on {fam}", fontsize=9)
        ax.set_xlabel("nodes of the flat graphs (3 colors)")
        ax.grid(alpha=.3)
    axs[0].set_ylabel("MRIR (cap 500, log scale)")
    hs, ls = axs[0].get_legend_handles_labels()
    # the range of Kurin et al. as a thin dotted line in the legend
    from matplotlib.lines import Line2D
    hs.append(Line2D([], [], color="black", lw=0.5, ls=(0, (1, 2))))
    ls.append("their min and max")
    leg = fig.legend(hs, ls, fontsize=7, ncol=2, loc="lower center",
                     bbox_to_anchor=(0.5, 0.01), handlelength=3.0, columnspacing=1.2)
    fig.canvas.draw()
    h = leg.get_window_extent().height / fig.bbox.height
    fig.tight_layout(rect=(0, h + 0.01, 1, 1)); fig.savefig(out); plt.close(fig); print("wrote", out)


def fig_cactus(out, caps=(10, 50)):
    """Running time on the two largest random families, drawn as in Figure 5 of
    Kurin et al. (2020): the time summed over the instances solved, these sorted
    by time, for MiniSat alone and for each model and satisfiable training
    family (the mean of the curves of its seeds, and a band from the lowest to
    the highest), one row per cap on the decisions of the model."""
    fig, axs = plt.subplots(len(caps), 2, figsize=(fs.TEXT, 2.2 * len(caps) + 0.6),
                            squeeze=False)
    for row, cap in zip(axs, caps):
        for ax, d in zip(row, pn.RAND_TIMED):
            ys = np.cumsum(sorted(pn.rand_times(None, None, d, 0)))
            ax.plot(range(1, len(ys) + 1), ys, color="black", lw=1.4, label="MiniSat alone",
                    zorder=3)
            for model in ("Graph-Q-SAT", "GAT-Q-SAT"):
                for tt in ("uf50-218", "uf100-430"):
                    curves = []
                    for r, (vv, t2) in pn.RUNS.items():
                        if vv != model or t2 != tt:
                            continue
                        secs = pn.rand_times(r, pn.NAME[model], d, cap)
                        if secs:  # timed
                            curves.append(np.cumsum(sorted(secs)))
                    if not curves:
                        continue
                    n = min(len(c) for c in curves)
                    cs = np.array([c[:n] for c in curves]); xs = range(1, n + 1)
                    col = fs.model_color(model); ls = "--" if tt == "uf100-430" else "-"
                    ax.plot(xs, cs.mean(axis=0), color=col, lw=1.2, ls=ls, zorder=2,
                            label=f"{model}, trained on {tt}")
                    if len(cs) > 1:
                        ax.fill_between(xs, cs.min(axis=0), cs.max(axis=0), color=col,
                                        alpha=.12 if tt == "uf100-430" else .2, lw=0, zorder=1)
            ax.set_title(f"{d}, cap {cap}", fontsize=9)
            ax.set_xlim(0, 101); ax.set_ylim(0, None)
            ax.grid(alpha=.3)
        row[0].set_ylabel("cumulative seconds")
    for ax in axs[-1]:
        ax.set_xlabel("instances solved")
    leg = fig.legend(*axs[0][0].get_legend_handles_labels(), fontsize=7, ncol=2,
                     loc="lower center", bbox_to_anchor=(0.5, 0.01), handlelength=3.0,
                     columnspacing=1.2)
    fig.canvas.draw()
    h = leg.get_window_extent().height / fig.bbox.height
    fig.tight_layout(rect=(0, h + 0.01, 1, 1)); fig.savefig(out); plt.close(fig); print("wrote", out)


def write_summary(data, out):
    # the coloring seeds are averaged; the two random runs are trained on
    # different families, so each has its own section
    lines = ["# Experiment summary (MRIR at cap 500)\n"]
    for trains, dss, name in [(pn.COL, FLAT, "Coloring-trained on coloring (mean of the seeds)"),
                              ({"uf50-218"}, FLAT, "Trained on uf50-218, on coloring"),
                              ({"uf100-430"}, FLAT, "Trained on uf100-430, on coloring"),
                              ({"uf50-218"}, RANDOM, "Trained on uf50-218, on random"),
                              ({"uf100-430"}, RANDOM, "Trained on uf100-430, on random")]:
        lines.append(f"\n## {name}\n")
        lines.append("| dataset | Graph-Q-SAT | GAT-Q-SAT | Δ (GAT−Graph) |")
        lines.append("|---|---|---|---|")
        for d in dss:
            g = pn.group("Graph-Q-SAT", trains, d, 500, BASELINE)
            a = pn.group("GAT-Q-SAT", trains, d, 500, BASELINE)
            if g is None and a is None:
                continue
            dlt = f"{a-g:+.2f}" if (g is not None and a is not None) else "—"
            lines.append(f"| {d} | {g:.2f} | {a:.2f} | {dlt} |" if g and a
                         else f"| {d} | {g} | {a} | {dlt} |")
    with open(out, "w") as f:
        f.write("\n".join(lines) + "\n")
    print("wrote", out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reeval-root", default=os.environ.get("OUT_ROOT"))
    pn.REEVAL_ROOT = ap.parse_args().reeval_root
    data = None
    od = os.environ.get("PAPER_IMG_DIR", "report/img")
    os.makedirs(od, exist_ok=True)
    fig_train_test(data, f"{od}/train_test.png")
    fig_time(data, f"{od}/time.png")
    fig_mrir_time(data, f"{od}/mrir_time.png")
    fig_curves(data, "coloring", FLAT, "Trained & tested on graph coloring (in-distribution)",
               f"{od}/coloring_indist.png")
    fig_curves(data, "random", RANDOM, "Trained & tested on uniform-random 3-SAT",
               f"{od}/random_indist.png")
    fig_generalization(data, f"{od}/generalization.png")
    if os.path.isdir(os.path.join(pn.TIMES_ROOT, "rand10")):
        fig_cactus(f"{od}/cactus.png")
        fig_cactus(f"{od}/cactus10.png", caps=(10,))  # the slides
    write_summary(data, f"{od}/summary.md")


if __name__ == "__main__":
    main()
