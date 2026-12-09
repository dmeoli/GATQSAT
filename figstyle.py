"""The common style of the figures of the note (report/gatqsat.tex).

Every figure is drawn at the size at which it is printed, the text block of
the note being 15.8 cm wide, and is included with the same fraction of
\\textwidth (FULL at \\textwidth, SINGLE at 0.75\\textwidth, HALF in a
subfigure of 0.49\\textwidth); hence the fonts come out at the same size in
all of them, and no figure is scaled up or down by LaTeX.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

TEXT = 15.8 / 2.54                # width of the text block, in inches
FULL = (TEXT, 2.5)                # a figure across the text block
SINGLE = (0.75 * TEXT, 2.5)       # a single plot
HALF = (0.49 * TEXT, 2.5)         # one of two plots side by side, legend below
DPI = 300

plt.rcParams.update({
    "font.size": 8,
    "axes.titlesize": 8,
    "axes.labelsize": 8,
    "xtick.labelsize": 7,
    "ytick.labelsize": 7,
    "legend.fontsize": 7,
    "legend.frameon": False,
    "lines.linewidth": 1.2,
    "lines.markersize": 3.5,
    "axes.linewidth": 0.6,
    "grid.linewidth": 0.5,
    "xtick.major.width": 0.6,
    "ytick.major.width": 0.6,
    "savefig.dpi": DPI,
})

# The colors.  A color has one meaning in the whole paper: the models have
# hues, the families of instances other hues (below).  The two main models are in
# complementary colors, GAT-Q-SAT in
# the deep violet of the theme and Graph-Q-SAT in ochre; the other four
# variants, which only appear next to them, take hues far from both and from
# one another (brick, green, light and dark blue, checked for protanopia and
# deuteranopia).  The marks stay plain (no hatches, solid
# lines): the colors alone tell the models apart.
from matplotlib import colors as mcolors

# The families of instances: the "muted" scheme of Paul Tol, from cool to
# warm as the graphs grow, so that the order of the sizes can be read, with
# its indigo and its sand replaced by a blue and a pink, so that no family has
# the violet or the ochre of the two main models.  An unsatisfiable family has
# the color of the satisfiable one with as many variables (its curve dashed).
DATASET_COLOR = {
    "flat30-60": "#225599", "flat50-115": "#88ccee", "flat75-180": "#44aa99",
    "flat100-239": "#117733", "flat125-301": "#6e9a3c", "flat150-360": "#f4b6c2",
    "flat175-417": "#c25a6a", "flat200-479": "#882255",
    "uf50-218": "#33bb00", "uf100-430": "#e7298a", "uf250-1065": "#004949",
}
# an unsatisfiable family takes a nearby shade of the hue of its satisfiable
# twin (OKLab Delta E about 12: related at a glance, yet told apart; lighter
# for the dark ones, darker for the light one), and a dashed line: two labels
# never share a color
DATASET_COLOR.update({"uuf50-218": "#88cc77", "uuf100-430": "#f07db5",
                      "uuf250-1065": "#3d8080"})

MODEL_COLOR = {"Graph-Q-SAT": "#d99600", "GAT-Q-SAT": "#4b2e83",
               "Graph-Q-SAT wide": "#a6361c", "Attention aggregation": "#009e73",
               "GAT-Q-SAT pool": "#0072b2",
               "Graph-Q-SAT deep": "#56b4e9"}
MODEL_HATCH = {}
MODEL_LS = {}


def dataset_color(d):
    return DATASET_COLOR[d]


def model_color(model):
    return MODEL_COLOR[model]


def model_legend(ax, models, extra=(), **kw):
    """A legend of the models, by their color, followed by the handles in
    extra (e.g., the marker of the single runs)."""
    from matplotlib.patches import Patch
    hs = [Patch(facecolor=MODEL_COLOR[m], hatch=MODEL_HATCH.get(m, ""),
                edgecolor="white", label=m) for m in models]
    ax.legend(handles=hs + list(extra), **kw)


# The check of the layout.  Before a figure is written, every piece of text
# (tick labels, axis labels, titles, legend entries, values written on the
# bars) is compared with every other one, with the edge of the figure and,
# for the legend and the values, with the plotted lines, markers and bars;
# an overlap is printed and stops the script, so that no figure with two
# labels on top of each other (or a legend over a curve) reaches the paper.
import matplotlib.figure as _mfig
import matplotlib.text as _mtext
import matplotlib.lines as _mlines
import matplotlib.patches as _mpatches


def swarm(ys, dlog):
    """Column of each value in a one-sided beeswarm on a log axis: a value
    goes to the first column holding no value within dlog decades of it."""
    import math
    cols, out = [], []
    for i in sorted(range(len(ys)), key=lambda i: ys[i]):
        ly = math.log10(ys[i])
        k = 0
        while k < len(cols) and any(abs(ly - z) < dlog for z in cols[k]):
            k += 1
        if k == len(cols):
            cols.append([])
        cols[k].append(ly)
        out.append((i, k))
    return [k for _, k in sorted(out)]


def relative_luminance(color):
    """WCAG relative luminance of a color."""
    import matplotlib.colors as mc
    c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4
         for x in mc.to_rgb(color)]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def text_shade(color, ratio=4.5):
    """The color darkened, keeping its hue, until its contrast against white
    is at least ratio (WCAG), so that a label in the color of its curve stays
    readable in print."""
    import matplotlib.colors as mc
    r, g, b = mc.to_rgb(color)

    def lum(c):
        c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
        return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]

    k = 1.0
    while 1.05 / (lum((r * k, g * k, b * k)) + 0.05) < ratio and k > 0:
        k -= 0.02
    return (r * k, g * k, b * k)


def _texts(fig):
    # the tick labels of the ticks outside the view are kept by matplotlib
    # but not drawn: they are left out
    hidden = set()
    for ax in fig.axes:
        for axis, k in ((ax.xaxis, 0), (ax.yaxis, 1)):
            lo, hi = sorted(axis.get_view_interval())
            for tick in axis.get_major_ticks() + axis.get_minor_ticks():
                if not (lo - 1e-9 * abs(hi - lo) <= tick.get_loc() <= hi + 1e-9 * abs(hi - lo)):
                    hidden.update((id(tick.label1), id(tick.label2)))
    out = []
    for t in fig.findobj(_mtext.Text):
        if t.get_visible() and t.get_text().strip() and t.get_alpha() != 0 \
                and id(t) not in hidden:
            out.append(t)
    return out


def _oriented(t, r, box):
    """The rectangle of a text as drawn, i.e. rotated with it: its center is
    that of the axis-aligned box, its sides those of the text unrotated."""
    import math
    rot = t.get_rotation()
    if rot % 180 == 0:
        return None
    t.set_rotation(0)
    flat = _mtext.Text.get_window_extent(t, r)
    t.set_rotation(rot)
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    cx, cy = (box.x0 + box.x1) / 2, (box.y0 + box.y1) / 2
    hw, hh = flat.width / 2, flat.height / 2
    return [(cx + dx * c - dy * s, cy + dx * s + dy * c)
            for dx, dy in ((-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh))]


def _corners(b):
    return [(b.x0, b.y0), (b.x1, b.y0), (b.x1, b.y1), (b.x0, b.y1)]


def _polys_overlap(p, q, pad):
    """Separating axis test on two convex quadrilaterals, with a tolerance."""
    for poly in (p, q):
        for i in range(4):
            (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % 4]
            nx, ny = y1 - y0, x0 - x1
            n = (nx * nx + ny * ny) ** 0.5 or 1.0
            a = [(x * nx + y * ny) / n for x, y in p]
            b = [(x * nx + y * ny) / n for x, y in q]
            if max(a) < min(b) + pad or max(b) < min(a) + pad:
                return False
    return True


def overlaps(fig, pad=0.5):
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    W, H = fig.bbox.width, fig.bbox.height
    texts = _texts(fig)
    # for an annotation, the box of its text alone (not of its arrow)
    boxes = [(t, _mtext.Text.get_window_extent(t, r)) for t in texts]
    bad = []
    for i, (a, ba) in enumerate(boxes):
        if ba.x0 < -pad or ba.y0 < -pad or ba.x1 > W + pad or ba.y1 > H + pad:
            bad.append(f"'{a.get_text()}' outside the figure")
        for b, bb in boxes[i + 1:]:
            if ba.overlaps(bb) and ba.intersection(ba, bb).width > pad \
                    and ba.intersection(ba, bb).height > pad:
                # a rotated text is compared by its rotated rectangle, whose
                # axis-aligned box overlaps those of its neighbors anyway
                pa, pb = _oriented(a, r, ba), _oriented(b, r, bb)
                if (pa or pb) and not _polys_overlap(pa or _corners(ba),
                                                     pb or _corners(bb), pad):
                    continue
                bad.append(f"'{a.get_text()}' on '{b.get_text()}'")
    # a text written inside the axes (a value, a direct label) must not cross
    # their frame
    for ax in fig.axes:
        ab = ax.get_window_extent(r)
        for t in ax.texts:
            if not (t.get_visible() and t.get_text().strip()):
                continue
            tb = _mtext.Text.get_window_extent(t, r)
            inside = tb.x0 >= ab.x0 + pad and tb.x1 <= ab.x1 - pad \
                and tb.y0 >= ab.y0 + pad and tb.y1 <= ab.y1 - pad
            outside = tb.x1 <= ab.x0 or tb.x0 >= ab.x1 or tb.y1 <= ab.y0 or tb.y0 >= ab.y1
            if not (inside or outside):
                bad.append(f"'{t.get_text()}' on the frame of the axes")
    # the legends and the values written in the axes, against what is drawn
    for ax in fig.axes:
        marks = []
        for ln in ax.get_lines():
            # every drawn line, also the unlabeled marks (single runs, seeds),
            # except the guides (parity, training size), which a text may cross
            if ln.get_visible() and not (ln.get_label() or "").startswith("_parity") \
                    and not (ln.get_label() or "").startswith("_guide") \
                    and (not (ln.get_label() or "").startswith("_")
                         or ln.get_linestyle() in ("None", "none", "")):
                xy = ax.transData.transform(ln.get_xydata())
                # the radius of the mark in pixels, so that a text touching
                # the edge of a mark is caught, not only one over its centre
                rad = (ln.get_markersize() / 2 + ln.get_markeredgewidth()) \
                    * fig.dpi / 72 if ln.get_marker() not in (None, "", "None", "none") else 0
                marks.append((ln.get_label(), xy, ln.get_linestyle() not in ("None", "none", ""), rad))
        bars = [p.get_window_extent(r) for p in ax.patches
                if isinstance(p, _mpatches.Rectangle) and p.get_visible()
                and p.get_width() != 0]
        guards = []
        leg = ax.get_legend()
        if leg is not None and leg.get_visible():
            lb = leg.get_window_extent(r)
            ab = ax.get_window_extent(r)
            if lb.overlaps(ab):
                guards.append(("legend", lb))
        guards += [(f"value '{t.get_text()}'", _mtext.Text.get_window_extent(t, r))
                   for t in ax.texts]
        for name, gb in guards:
            for lab, xy, lw, rad in marks:
                import numpy as _np
                ok = _np.isfinite(xy).all(axis=1)
                xy = xy[ok]
                # the segments, sampled, so that a curve crossing a box between
                # two markers is caught as well
                pts = []
                for (x0, y0), (x1, y1) in (zip(xy[:-1], xy[1:]) if lw else ()):
                    for s in _np.linspace(0, 1, 25):
                        pts.append((x0 + s * (x1 - x0), y0 + s * (y1 - y0)))
                if any(gb.contains(x, y) for x, y in pts) or any(
                        gb.x0 - rad <= x <= gb.x1 + rad and gb.y0 - rad <= y <= gb.y1 + rad
                        for x, y in map(tuple, xy)):
                    bad.append(f"{name} on the curve '{lab}'")
                    break
            for bb in bars:
                if gb.overlaps(bb) and gb.intersection(gb, bb).width > pad \
                        and gb.intersection(gb, bb).height > pad and name == "legend":
                    bad.append(f"{name} on a bar")
                    break
    return bad


_savefig = _mfig.Figure.savefig


def _checked_savefig(self, fname, *a, **k):
    bad = overlaps(self)
    if bad:
        raise SystemExit(f"{fname}: overlaps in the layout:\n  " + "\n  ".join(bad))
    r = _savefig(self, fname, *a, **k)
    # RGB, without the alpha channel: in a PDF it becomes a soft mask that
    # some viewers and printers show as a faint gray box
    if str(fname).endswith(".png"):
        from PIL import Image
        Image.open(fname).convert("RGB").save(fname)
    return r


_mfig.Figure.savefig = _checked_savefig
