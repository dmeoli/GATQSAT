#!/usr/bin/env python3
"""
The checkpoint with the best validation MRIR of a run, the one Kurin et al.
(2020) evaluate, next to the last one, which is the one of the logs of the note.

The validation MRIR is the scalar "data/median relative score: <validation
set>" (stored by tensorboardX as "data/median_relative_score__<set>") that
dqn.py writes every eval_freq batch updates.  It is written at step
step_ctr - 1 and measures the network just saved as model_<step_ctr>.chkp, so a
scalar at step s belongs to model_<s+1>.chkp; when that file is missing, the
first checkpoint saved after it is taken, and the table says so (column
best_ckpt_exact).  A run resumed several times has several event files: they
are read in the order of their creation time (the number in their name) and,
for a step written more than once, the last value wins.

The event files are read with a small reader of the TFRecord format and of the
few fields of the Event protocol buffer that a scalar needs, so neither
tensorboard nor tensorboardX is required.

results/val_curves.tsv holds every validation point of the runs of the note,
with the checkpoint that each point selects, so that the table can be rebuilt
from it alone (--from-curves).

Usage:
  python select_val_ckpt.py <run dir> [<run dir> ...]
  python select_val_ckpt.py --paper [--ckpt-root DIR ...] [--out results/val_ckpt.tsv]
                            [--curves results/val_curves.tsv]
      every run of RUNS in paper_numbers.py, looked up under runs/ and then
      under each --ckpt-root (where the most checkpoints are, when in several)
  python select_val_ckpt.py --from-curves results/val_curves.tsv [--out ...]
"""
import argparse
import glob
import math
import os
import re
import struct
import sys

# "data/median relative score: <set>" as dqn.py writes it; tensorboardX
# stores it as "data/median_relative_score__<set>"
TAG_RE = re.compile(r"^data/median[ _]relative[ _]score(?:: |__)(.*)$")
CKPT_RE = re.compile(r"^model_(\d+)\.chkp$")


# -- TFRecord and protocol buffer ------------------------------------------

def _records(path):
    """The payloads of the records of a TFRecord file (length, its masked CRC,
    the data, its masked CRC); a truncated last record is ignored."""
    with open(path, "rb") as f:
        while True:
            head = f.read(12)
            if len(head) < 12:
                return
            (n,) = struct.unpack("<Q", head[:8])
            data = f.read(n)
            if len(data) < n or len(f.read(4)) < 4:
                return
            yield data


def _varint(b, i):
    x = shift = 0
    while True:
        c = b[i]
        i += 1
        x |= (c & 0x7F) << shift
        if not c & 0x80:
            return x, i
        shift += 7


def _fields(b):
    """(field number, wire type, value) of a message; for wire type 2 the
    value is the bytes, for 0 the integer, for 1 and 5 the raw bytes."""
    i, n = 0, len(b)
    while i < n:
        key, i = _varint(b, i)
        num, wt = key >> 3, key & 7
        if wt == 0:
            v, i = _varint(b, i)
        elif wt == 1:
            v, i = b[i:i + 8], i + 8
        elif wt == 2:
            ln, i = _varint(b, i)
            v, i = b[i:i + ln], i + ln
        elif wt == 5:
            v, i = b[i:i + 4], i + 4
        else:  # groups are not used by Event
            raise ValueError(f"wire type {wt}")
        yield num, wt, v


def _tensor_value(b):
    """The first float of a TensorProto (float_val, field 5, or the
    tensor_content, field 4, of a DT_FLOAT tensor)."""
    dtype = 1
    for num, wt, v in _fields(b):
        if num == 1 and wt == 0:
            dtype = v
    for num, wt, v in _fields(b):
        if num == 5:
            if wt == 2 and len(v) >= 4:
                return struct.unpack("<f", v[:4])[0]
            if wt == 5:
                return struct.unpack("<f", v)[0]
        if num == 6 and wt == 1:  # double_val
            return struct.unpack("<d", v)[0]
        if num == 4 and wt == 2:
            if dtype == 2 and len(v) >= 8:
                return struct.unpack("<d", v[:8])[0]
            if len(v) >= 4:
                return struct.unpack("<f", v[:4])[0]
    return None


def scalars(path, needle=None):
    """(step, tag, value) of the scalar summaries of an event file: Event has
    step = 2 and summary = 5; Summary.value = 1; Value has tag = 1,
    simple_value = 2 and tensor = 8.  With needle (bytes), only the records
    that contain it are decoded."""
    for rec in _records(path):
        if needle is not None and needle not in rec:
            continue
        step, summary = 0, None
        for num, wt, v in _fields(rec):
            if num == 2 and wt == 0:
                step = v if v < 1 << 63 else v - (1 << 64)
            elif num == 5 and wt == 2:
                summary = v
        if summary is None:
            continue
        for num, wt, val in _fields(summary):
            if num != 1 or wt != 2:
                continue
            tag, value = None, None
            for n2, w2, v2 in _fields(val):
                if n2 == 1 and w2 == 2:
                    tag = v2.decode("utf-8", "replace")
                elif n2 == 2 and w2 == 5:
                    value = struct.unpack("<f", v2)[0]
                elif n2 == 8 and w2 == 2 and value is None:
                    value = _tensor_value(v2)
            if tag is not None and value is not None:
                yield step, tag, value


def _file_key(path):
    """Creation time of an event file, from its name
    (events.out.tfevents.<seconds>.<host>), then the name."""
    parts = os.path.basename(path).split(".")
    try:
        return int(parts[3]), path
    except (IndexError, ValueError):
        return os.path.getmtime(path), path


def validation_curve(run_dir):
    """tag -> {step: value} of the validation MRIR, the event files merged
    by step, the last written value winning."""
    curves = {}
    for path in sorted(glob.glob(os.path.join(run_dir, "events.out.tfevents.*")),
                       key=_file_key):
        for step, tag, value in scalars(path, needle=b"relative"):
            m = TAG_RE.match(tag)
            if m:
                curves.setdefault(m.group(1), {})[step] = value
    return curves


# -- checkpoints -------------------------------------------------------------

def checkpoints(run_dir):
    return sorted(int(m.group(1)) for f in os.listdir(run_dir)
                  for m in [CKPT_RE.match(f)] if m)


def ckpt_of(ck, s):
    """The checkpoint measured by the validation point at step s (the first
    one saved from step s + 1 on) and whether it is exactly model_<s+1>."""
    after = [c for c in ck if c >= s + 1]
    return (after[0], after[0] == s + 1) if after else (None, False)


def select(run_dir, tag=None):
    """The best and the last validation point of a run and their checkpoints."""
    curves = validation_curve(run_dir)
    if not curves:
        raise ValueError(f"{run_dir}: no validation MRIR scalar in its event files")
    ck = checkpoints(run_dir)
    return select_curve(curves, lambda s: ckpt_of(ck, s),
                        f"model_{ck[-1]}.chkp" if ck else "", run_dir, tag)


def select_curve(curves, ckpt, last_ckpt, run_dir, tag=None):
    """select() on the curves tag -> {step: value}, with ckpt(step) giving
    the checkpoint of a point and last_ckpt the last checkpoint of the run."""
    if tag is None:
        if len(curves) > 1:
            raise ValueError(f"{run_dir}: several validation sets {sorted(curves)}, "
                             "choose one with --tag")
        tag = next(iter(curves))
    curve = curves[tag]
    steps = sorted(curve)
    finite = [s for s in steps if not math.isnan(curve[s])]
    # the first step reaching the maximum, as dqn.py keeps its best_eval_so_far
    best = max(finite, key=lambda s: (curve[s], -s))
    last = steps[-1]
    best_ck, exact = ckpt(best)
    return {
        "val_set": tag,
        "n_evals": len(steps),
        "best_step": best,
        "best_val_mrir": curve[best],
        "best_ckpt": f"model_{best_ck}.chkp" if best_ck is not None else "",
        "best_ckpt_exact": int(exact),
        "last_step": last,
        "last_val_mrir": curve[last],
        "last_ckpt": last_ckpt,
    }


# -- the runs of the note ----------------------------------------------------

def paper_runs():
    """RUNS of paper_numbers.py, next to this script."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from paper_numbers import RUNS
    return RUNS


def find_run(run, roots):
    """The directory of a run with the most checkpoints among runs/<run> and
    <root>/<run> (the first in this order on a tie)."""
    best, n = None, 0
    for root in roots:
        d = os.path.join(root, run)
        if os.path.isdir(d):
            k = len(checkpoints(d))
            if k > n:
                best, n = d, k
    return best


CURVE_COLUMNS = ["run", "variant", "train_family", "val_set", "step", "val_mrir",
                 "ckpt", "ckpt_exact", "last_ckpt"]


def curve_rows(run, variant, fam, run_dir):
    """The rows of val_curves.tsv of a run: every validation point (the value
    as written, a float32, printed so that it reads back exactly), the
    checkpoint it selects and the last checkpoint of the run."""
    ck = checkpoints(run_dir)
    last = f"model_{ck[-1]}.chkp" if ck else ""
    rows = []
    for tag, curve in validation_curve(run_dir).items():
        for s in sorted(curve):
            c, exact = ckpt_of(ck, s)
            rows.append([run, variant, fam, tag, str(s), repr(curve[s]),
                         f"model_{c}.chkp" if c is not None else "", str(int(exact)), last])
    return rows


def from_curves(path, tag=None):
    """The rows of the table rebuilt from val_curves.tsv alone."""
    import csv
    runs = {}
    with open(path, newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            d = runs.setdefault(r["run"], {"variant": r["variant"], "fam": r["train_family"],
                                           "last": r["last_ckpt"], "curves": {}, "ck": {}})
            s = int(r["step"])
            d["curves"].setdefault(r["val_set"], {})[s] = float(r["val_mrir"])
            d["ck"][s] = (r["ckpt"], bool(int(r["ckpt_exact"])))
    rows = []
    for run, d in runs.items():
        def ckpt(s, d=d):
            c, e = d["ck"][s]
            return (int(c[len("model_"):-len(".chkp")]) if c else None), e
        rows.append({"run": run, "variant": d["variant"], "train_family": d["fam"],
                     **select_curve(d["curves"], ckpt, d["last"], run, tag)})
    return rows


COLUMNS = ["run", "variant", "train_family", "val_set", "n_evals",
           "best_step", "best_val_mrir", "best_ckpt", "best_ckpt_exact",
           "last_step", "last_val_mrir", "last_ckpt"]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("run_dirs", nargs="*")
    ap.add_argument("--paper", action="store_true",
                    help="every run of RUNS in paper_numbers.py")
    ap.add_argument("--ckpt-root", action="append", default=[],
                    help="where the runs not in runs/ are (repeatable)")
    ap.add_argument("--tag", help="the validation set, when there are several")
    ap.add_argument("--out", help="write the table there too (tsv)")
    ap.add_argument("--curves", help="with --paper, write every validation point there (tsv)")
    ap.add_argument("--from-curves", help="rebuild the table from this val_curves.tsv alone")
    a = ap.parse_args()

    rows = from_curves(a.from_curves, a.tag) if a.from_curves else []
    curves = []
    if a.paper:
        here = os.path.dirname(os.path.abspath(__file__))
        roots = [os.path.join(here, "runs")] + a.ckpt_root
        for run, (variant, fam) in paper_runs().items():
            d = find_run(run, roots)
            if d is None:
                print(f"{run}: not found", file=sys.stderr)
                continue
            rows.append({"run": run, "variant": variant, "train_family": fam,
                         **select(d, a.tag)})
            if a.curves:
                curves += curve_rows(run, variant, fam, d)
    if a.curves:
        os.makedirs(os.path.dirname(a.curves) or ".", exist_ok=True)
        with open(a.curves, "w") as f:
            f.write("\n".join("\t".join(r) for r in [CURVE_COLUMNS] + curves) + "\n")
    for d in a.run_dirs:
        rows.append({"run": os.path.basename(os.path.normpath(d)), "variant": "",
                     "train_family": "", **select(d, a.tag)})

    def fmt(v):
        return f"{v:.4f}" if isinstance(v, float) else str(v)
    lines = ["\t".join(COLUMNS)] + ["\t".join(fmt(r[c]) for c in COLUMNS) for r in rows]
    print("\n".join(lines))
    if a.out:
        os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
        with open(a.out, "w") as f:
            f.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
