#!/usr/bin/env python3
"""The per-family figures: MRIR ("iterations improvement") and wall-clock
seconds against the number of model decisions (the cap), one line per dataset,
for each model, on the graph-coloring and on the random families.

The logs, the runs and the baseline are those of paper_numbers.py. Outputs PNGs
under report/img/ (pure matplotlib/stdlib). Run from the GATQSAT root:

    python3 make_plots.py [--reeval-root DIR] [--out-dir DIR]
"""
import argparse
import os

import matplotlib.pyplot as plt
from matplotlib.text import Text

import figstyle as fs
import paper_numbers as pn

CAPS = [10, 50, 100, 300, 500, 1000]

FLAT = ["flat30-60", "flat50-115", "flat75-180", "flat100-239",
        "flat125-301", "flat150-360", "flat175-417", "flat200-479"]
RANDOM = ["uf50-218", "uf100-430", "uf250-1065", "uuf50-218", "uuf100-430", "uuf250-1065"]
TITLE = {"gatqsat": "GAT-Q-SAT", "graphqsat": "Graph-Q-SAT"}
TRAINED_ON = {"flat50-115"}


# the five seeds of the coloring pair, all evaluated at every cap: the line
# is their mean, the band goes from the lowest to the highest of them
PAIR_SEEDS = set(pn.CURVE_RUNS) | {f"gqsat_{m}{s}" for m in ("graphqsat", "gatqsat")
                                   for s in ("", "_s3", "_s4", "_s5")}


# the training family of the random runs drawn: the line is the mean of its
# five seeds; runs trained on different families are never averaged, hence
# the figure draws them apart
RANDOM_TRAIN = None
# the families whose spread of the seeds is drawn as a band: the two largest
# of each kind, since more overlapping bands would merge into one patch
BANDED = ("flat175-417", "flat200-479", "uf250-1065", "uuf250-1065")


def mean_over_runs(agg, model, dataset, cap, idx):
    """Mean over the runs of the per-run median (idx 0 the MRIR, 1 the seconds),
    with the runs and the baseline of paper_numbers.py: the five seeds of the coloring pair (PAIR_SEEDS, all evaluated at every
    cap), on the flat families, the runs trained on
    satisfiable random 3-SAT on the random families, the one trained on
    RANDOM_TRAIN."""
    variant = TITLE[model]
    if dataset.startswith("flat"):
        return pn.group(variant, pn.COL, dataset, cap, "family", idx, runs=PAIR_SEEDS)
    # the seeds of one training family: never a mean over different families
    assert RANDOM_TRAIN, "set RANDOM_TRAIN to the training family of the runs"
    return pn.group(variant, {RANDOM_TRAIN}, dataset, cap, "family", idx)


def seed_values(model, dataset, cap, idx):
    """The per-seed values of a point: the coloring pair on the flat
    families, the runs trained on RANDOM_TRAIN on the random ones."""
    if dataset.startswith("flat"):
        return pn.group_runs(TITLE[model], pn.COL, dataset, cap, "family", idx,
                             runs=PAIR_SEEDS)
    return pn.group_runs(TITLE[model], {RANDOM_TRAIN}, dataset, cap, "family", idx)


def point(agg, model, dataset, cap, idx, ratio):
    """One point of a curve; cap 0 is MiniSat without restarts, left alone,
    whose MRIR against the baseline is read from the METADATA of the family."""
    if cap == 0:
        return pn.cap0(dataset, "family") if ratio else None
    return mean_over_runs(agg, model, dataset, cap, idx)


def shared_ylim(agg, models, datasets, idx, ratio=False, pad=0.06):
    """Common y range over the models, so two panels can be read side by side
    (in log space for the MRIR)."""
    vals = []
    for m in models:
        for d in datasets:
            for c in [0] + CAPS:
                v = point(agg, m, d, c, idx, ratio)
                if v is not None:
                    vals.append(v)
                # the seeds too: of every coloring family, as in the figures
                # of the coloring pair, and of the random families banded
                if ratio and c and (d.startswith("flat") or d in BANDED):
                    vals += seed_values(m, d, c, idx)
    if not vals:
        return None
    if ratio:
        lo, hi = min(vals + [1.0]), max(vals + [1.0])
        # more room below: a marker at the lowest value would touch the spine
        return lo / (1 + 2.5 * pad), hi * (1 + pad)
    lo, hi = min(vals), max(vals)
    span = (hi - lo) or 1.0
    return max(0.0, lo - pad * span), hi + pad * span


def plot_curves(agg, model, datasets, idx, ylabel, title, out_path, ratio=False,
                ylim=None, dashed=()):
    fig, ax = plt.subplots(figsize=fs.HALF)
    # one line per dataset, in the color of the dataset (the same in every
    # figure, figstyle), all with the same plain marker; a cap with no log is a
    # gap in the line, not a segment across it
    for d in datasets:
        caps = [0] + CAPS if ratio else CAPS
        xs = list(range(len(caps)))
        ys = [point(agg, model, d, c, idx, ratio) for c in caps]
        if all(y is None for y in (ys[1:] if ratio else ys)):
            continue
        ys = [float("nan") if y is None else y for y in ys]
        # the training family thicker, so that it is found at once
        # cap 0 is another solver (MiniSat alone): a mark, not joined to the curve
        k = 1 if ratio else 0
        if ratio:
            # at parity on most families: in gray there, so that the color
            # of the family drawn last does not seem to be the only one
            at1 = ys[0] == ys[0] and abs(ys[0] - 1.0) < 1e-9
            ax.plot(xs[:1], ys[:1], marker="o", ls="none",
                    color="0.45" if at1 else fs.dataset_color(d), label="_cap0",
                    zorder=1.5 if at1 else 2.5)
        # the light colors drawn larger and below, so that a dark curve that
        # coincides with one (flat125-301 over flat150-360) stays visible
        lum = fs.relative_luminance(fs.dataset_color(d))
        light = lum > 0.30
        ax.plot(xs[k:], ys[k:], marker="o", ms=(5.0 if lum > 0.45 else 3.8) if light else 2.6,
                lw=1.6 if d in TRAINED_ON or d == RANDOM_TRAIN else 0.8,
                ls="--" if d in dashed else "-", label=d, color=fs.dataset_color(d),
                zorder=1.8 - 0.1 * lum if light else 2.2)
        # the bands of the two largest families only (BANDED)
        if ratio and d in BANDED:
            # the spread of the seeds, from cap 10 on (cap 0 is MiniSat alone)
            seeds = [seed_values(model, d, c, idx) for c in CAPS]
            ax.fill_between(xs[1:], [min(s) for s in seeds], [max(s) for s in seeds],
                            color=fs.dataset_color(d), alpha=0.13, lw=0)
            # with the edges in the color of the family: the two bands overlap
            for f in (min, max):
                ax.plot(xs[1:], [f(s) for s in seeds], lw=0.8,
                        # dotted on random 3-SAT, where dashes mark the
                        # unsatisfiable families
                        ls=(0, (1, 1)) if not d.startswith("flat") or d == "flat175-417"
                        else (0, (3, 1.5)),
                        color=fs.dataset_color(d), label="_band")
    # the caps at equal spacing, in their order: on a logarithmic axis the
    # labels of 300, 500 and 1000 collide at the width of half the text block
    caps = ([0] if ratio else []) + CAPS
    ax.set_xticks(range(len(caps)))
    # slanted: upright, 500 and 1000 run into each other at this width
    ax.set_xticklabels([str(c) for c in caps], rotation=35, ha="right",
                       rotation_mode="anchor")
    ax.set_xlabel("cap on the decisions")
    ax.set_ylabel(ylabel)
    ax.set_title(title)
    if ratio:
        ax.set_yscale("log", base=2)
        lo, hi = ylim if ylim else ax.get_ylim()
        ticks = [t for t in (0.25, 0.5, 0.75, 1, 1.5, 2, 3, 4, 6, 8) if lo <= t <= hi]
        ax.set_yticks(ticks); ax.set_yticklabels([f"{t:g}" for t in ticks]); ax.minorticks_off()
        # parity, up to the last cap only, not under the labels
        ax.plot([0, len(xs) - 1], [1.0, 1.0], color="gray", linewidth=0.8,
                linestyle="--", label="_parity")
    if ylim is not None:
        ax.set_ylim(*ylim)
    ax.grid(True, alpha=0.3)
    # direct labels at the right end of the curves, in their colors, instead
    # of a legend: the full name of the family, moved apart vertically where
    # the curves end close to each other
    ends = [(l.get_ydata()[-1], l) for l in ax.get_lines()
            if l.get_label() in datasets and l.get_ydata()[-1] == l.get_ydata()[-1]]
    ends.sort(key=lambda e: e[0])
    ax.set_xlim(-0.3, len(xs) - 1 + 2.8)
    fig.tight_layout()
    # the same left margin in every panel, so that panels stacked on the
    # page have their axes aligned
    fig.subplots_adjust(left=0.6 / fig.get_size_inches()[0])
    # and the y label at the same distance from the spine, whatever the ticks
    ax.yaxis.set_label_coords(
        -0.46 / (fig.get_size_inches()[0] * ax.get_position().width), 0.5)
    # the label positions in points of the page, at least one line apart and
    # inside the axes
    fig.canvas.draw()
    tr = ax.transData
    box = ax.get_window_extent()
    line = 7 * 1.3 * fig.dpi / 72
    # labels that would overlap form a group, centered on the mean height of
    # the ends of its curves; groups that then overlap are merged (the label
    # of the training family takes two lines)
    train_of = [l.get_label() in TRAINED_ON or l.get_label() == RANDOM_TRAIN
                for _, l in ends]
    size = [line * (2 if tr_ else 1) for tr_ in train_of]
    want = [tr.transform((0, y))[1] for y, _ in ends]
    # a margin from the top and the bottom of the frame
    lo, hi = box.y0 + 3, box.y1 - 3
    groups = [[k] for k in range(len(want))]

    def place(g):
        # bottom edge of the group, so that its centre is the mean of the ends
        tot = sum(size[k] for k in g)
        c = sum(want[k] for k in g) / len(g)
        return min(max(c - tot / 2, lo), hi - tot)

    merged = True
    while merged:
        merged = False
        for a in range(len(groups) - 1):
            ga, gb = groups[a], groups[a + 1]
            if place(ga) + sum(size[k] for k in ga) > place(gb) + 1e-9:
                groups[a:a + 2] = [ga + gb]
                merged = True
                break
    pos = []
    for g in groups:
        b = place(g)
        for k in g:
            pos.append(b + size[k] / 2)
            b += size[k]
    inv = tr.inverted()
    labels = []
    for (y, l), py in zip(ends, pos):
        d = l.get_label()
        train = d in TRAINED_ON or d == RANDOM_TRAIN
        labels.append(ax.annotate(d + ("\n(training)" if train else ""), xy=(l.get_xdata()[-1], y),
                    xytext=(len(xs) - 1 + 0.7, inv.transform((0, py))[1]),
                    textcoords="data", fontsize=7, va="center", ha="left",
                    # the label in the color of its curve, darkened where it
                    # would be too light to read as text
                    color=fs.text_shade(l.get_color()),
                    # a thin arrow from the label to the end of its curve
                    arrowprops=dict(arrowstyle="-|>", color=fs.text_shade(l.get_color()),
                                    lw=0.5, mutation_scale=5, shrinkA=1.5,
                                    # the tip at the edge of its own mark
                                    shrinkB=l.get_markersize() / 2 + 0.3,
                                    relpos=(0, 0.5),
                                    # the last stretch level with the curve, so that
                                    # a steep arrow does not end on a nearby mark
                                    # (longer than the shrink at the tip)
                                    connectionstyle="arc,angleA=180,angleB=0,armA=1,"
                                                    f"armB={l.get_markersize() / 2 + 3:.1f},rad=0"),
                    fontweight="bold" if train else "normal"))
    # the right limit that leaves room for the widest label, a few points
    # from the frame
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    axw = ax.get_window_extent(r).width
    # (the text alone: the extent of an annotation includes its arrow)
    room = max(Text.get_window_extent(lab, r).width for lab in labels) + 4 if labels else 0
    a, x0 = len(xs) - 1 + 0.7, ax.get_xlim()[0]
    ax.set_xlim(x0, (a * axw - x0 * room) / (axw - room))
    # the x label centered under the ticks, not under the room of the labels
    lo, hi = ax.get_xlim()
    ax.xaxis.label.set_x(((len(xs) - 1) / 2 - lo) / (hi - lo))
    fig.savefig(out_path)
    plt.close(fig)
    print("wrote", out_path)


def main():
    global RANDOM_TRAIN
    ap = argparse.ArgumentParser()
    ap.add_argument("--reeval-root", default=os.environ.get("OUT_ROOT"))
    ap.add_argument("--out-dir", default="report/img")
    args = ap.parse_args()
    pn.REEVAL_ROOT = args.reeval_root
    agg = None
    os.makedirs(args.out_dir, exist_ok=True)

    MODELS = ("graphqsat", "gatqsat")
    UNSAT = [d for d in RANDOM if d.startswith("uuf")]
    flat_mrir = shared_ylim(agg, MODELS, FLAT, 0, ratio=True)
    flat_time = shared_ylim(agg, MODELS, FLAT, 1)

    plot_size(os.path.join(args.out_dir, "size.png"))
    for model in MODELS:
        # MRIR against the cap on graph coloring
        plot_curves(agg, model, FLAT, idx=0, ylabel="MRIR (log scale)",
                    title=TITLE[model],
                    out_path=os.path.join(args.out_dir, f"{model}.png"),
                    ratio=True, ylim=flat_mrir)
        # wall-clock time against the cap
        plot_curves(agg, model, FLAT, idx=1, ylabel="median seconds per instance",
                    title=TITLE[model],
                    out_path=os.path.join(args.out_dir, f"{model}_time.png"),
                    ylim=flat_time)
    # MRIR on random 3-SAT, unsatisfiable families dashed: one row of panels
    # per training family of the runs, the two panels of a row on one scale
    for fam, tag in (("uf50-218", "random"), ("uf100-430", "random100")):
        RANDOM_TRAIN = fam
        rand_mrir = shared_ylim(agg, MODELS, RANDOM, 0, ratio=True, pad=0.12)
        for model in MODELS:
            plot_curves(agg, model, RANDOM, idx=0, ylabel="MRIR (log scale)",
                        title=f"{TITLE[model]}, trained on {fam}",
                        out_path=os.path.join(args.out_dir, f"{model}_{tag}.png"),
                        ratio=True, ylim=rand_mrir, dashed=UNSAT)
    RANDOM_TRAIN = None

def plot_size(out_path, cap=500):
    """The main result at a glance: the MRIR at cap 500 of the coloring-trained
    models on the eight coloring families, against the number of nodes; for
    the two main models the mean over the five seeds with the band from the
    lowest to the highest seed, for the two controls of depth and width the
    mean alone (thinner)."""
    fig, ax = plt.subplots(figsize=(fs.SINGLE[0], 3.0))
    nodes = [int(d[4:].split("-")[0]) for d in FLAT]
    for v, band in (("Graph-Q-SAT", True), ("GAT-Q-SAT", True),
                    ("Graph-Q-SAT deep", False), ("Graph-Q-SAT wide", False)):
        runs = [pn.group_runs(v, pn.COL, d, cap, "family") for d in FLAT]
        mean = [sum(r) / len(r) for r in runs]
        c = fs.model_color(v)
        if band:
            ax.fill_between(nodes, [min(r) for r in runs], [max(r) for r in runs],
                            color=c, alpha=0.18, lw=0)
            # Graph-Q-SAT drawn with a larger mark: at 30 nodes the two coincide
            ax.plot(nodes, mean, marker="o", color=c, lw=1.3, zorder=3,
                    ms=4.2 if v == "Graph-Q-SAT" else 3.0,
                    label=f"{v} ({len(runs[0])} seeds, band)")
        else:
            # above the large marks of the main models, which would hide them
            ax.plot(nodes, mean, marker="o", ms=2.5, color=c, lw=0.9, zorder=4,
                    label=f"{v} ({len(runs[0])} seeds)")
    ax.axvline(50, color="0.45", lw=0.8, ls=":")
    ax.text(52, 4.0, "training size", fontsize=7, color="0.35", va="top", ha="left")
    ax.set_yscale("log", base=2)
    ticks = [1, 1.5, 2, 3, 4]
    ax.set_ylim(0.95, 4.2)
    ax.set_yticks(ticks); ax.set_yticklabels([f"{t:g}" for t in ticks]); ax.minorticks_off()
    ax.axhline(1.0, color="gray", linewidth=0.8, linestyle="--")
    ax.set_xticks(nodes)
    ax.set_xlabel("nodes of the flat graphs (3 colors)")
    ax.set_ylabel(f"MRIR (cap {cap}, log scale)")
    ax.grid(True, alpha=0.3)
    leg = fig.legend(*ax.get_legend_handles_labels(), fontsize=7, ncol=2, loc="lower center",
                     bbox_to_anchor=(0.5, 0.01), handlelength=2, columnspacing=1)
    fig.canvas.draw()
    h = leg.get_window_extent().height / fig.bbox.height
    fig.tight_layout(rect=(0, h + 0.01, 1, 1))
    fig.savefig(out_path)
    plt.close(fig)
    print("wrote", out_path)


if __name__ == "__main__":
    main()
