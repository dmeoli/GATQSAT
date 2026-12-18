#!/usr/bin/env python3
"""
Put in runs/<run>/ckpt/ what an evaluation of a run of the note needs: its
model.yaml, its status.yaml without the state of the optimizer and of the
scheduler (evaluate.py reads only the arguments of the training from it), the
last checkpoint (the one of the logs of the note) and the checkpoint with the
best validation MRIR (results/val_ckpt.tsv, from select_val_ckpt.py).  The file
CHECKPOINTS names the two, one per line ("last <file>", "val <file>"), for the
scripts that evaluate them.

The runs are looked up as select_val_ckpt.py does: runs/<run>, then each
--ckpt-root, where the most checkpoints are.  The replay buffer is never copied.

Usage:
  python pack_ckpts.py --ckpt-root DIR [--ckpt-root DIR ...] [--max-mb 60] [--force]
"""
import argparse
import csv
import os
import shutil
import sys

from select_val_ckpt import checkpoints, find_run, paper_runs

HERE = os.path.dirname(os.path.abspath(__file__))
# the top-level keys of status.yaml that evaluate.py does not need: the state
# of the optimizer holds a tensor per parameter and makes most of the file
# the paths of the machine of the training are dropped too, and args.logdir
# (which evaluate.py overrides with --logdir) is set to runs/<run>
DROP = {"optimizer_class", "optimizer_state_dict",
        "scheduler_class", "scheduler_state_dict",
        "buffer_path", "latest_model_name", "logdir"}


def strip_status(src, dst, run):
    """Copy status.yaml without the blocks of DROP.  yaml.dump writes the keys
    of the dictionary at column 0 and everything inside them indented, with no
    anchors, so the blocks are cut on the text, without loading the tensors."""
    out, keep = [], True
    with open(src) as f:
        for line in f:
            if line and not line[0].isspace() and ":" in line:
                keep = line.split(":", 1)[0] not in DROP
            if keep:
                if line.startswith("  logdir: "):
                    line = f"  logdir: runs/{run}\n"
                out.append(line)
    with open(dst, "w") as f:
        f.write("# status.yaml of the training without the state of the optimizer "
                "and of the scheduler, nor the paths of the training (pack_ckpts.py)\n")
        f.writelines(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--ckpt-root", action="append", default=[])
    ap.add_argument("--val-table", default=os.path.join(HERE, "results", "val_ckpt.tsv"))
    ap.add_argument("--max-mb", type=float, default=60.0)
    ap.add_argument("--force", action="store_true",
                    help="copy even when the total exceeds --max-mb")
    a = ap.parse_args()

    with open(a.val_table, newline="") as f:
        best = {r["run"]: r["best_ckpt"] for r in csv.DictReader(f, delimiter="\t")}

    roots = [os.path.join(HERE, "runs")] + a.ckpt_root
    plan = []  # (run, source dir, [(src, dst name, strip)], CHECKPOINTS text)
    for run in paper_runs():
        d = find_run(run, roots)
        if d is None:
            sys.exit(f"{run}: not found under {roots}")
        ck = checkpoints(d)
        last = f"model_{ck[-1]}.chkp"
        val = best.get(run)
        if not val or not os.path.exists(os.path.join(d, val)):
            sys.exit(f"{run}: no best-validation checkpoint in {a.val_table}")
        files = [(os.path.join(d, "model.yaml"), "model.yaml", False),
                 (os.path.join(d, "status.yaml"), "status.yaml", True),
                 (os.path.join(d, last), last, False)]
        if val != last:
            files.append((os.path.join(d, val), val, False))
        plan.append((run, d, files, f"last {last}\nval {val}\n"))

    # the size: the checkpoints and model.yaml as they are, status.yaml stripped
    # (bounded by its size without the dropped blocks, measured after copying);
    # files of a run already in the repository add no object to git
    total = new = 0
    for run, d, files, _ in plan:
        for src, _, strip in files:
            if strip:
                continue
            n = os.path.getsize(src)
            total += n
            if not os.path.realpath(d).startswith(os.path.join(HERE, "runs")):
                new += n
    if total > a.max_mb * 2 ** 20 and not a.force:
        sys.exit(f"the checkpoints take {total / 2 ** 20:.1f} MB, over {a.max_mb} MB: "
                 "nothing copied (--force to copy anyway)")

    stripped = 0
    for run, d, files, text in plan:
        out = os.path.join(HERE, "runs", run, "ckpt")
        os.makedirs(out, exist_ok=True)
        for src, name, strip in files:
            dst = os.path.join(out, name)
            if strip:
                strip_status(src, dst, run)
                stripped += os.path.getsize(dst)
            else:
                shutil.copyfile(src, dst)
        with open(os.path.join(out, "CHECKPOINTS"), "w") as f:
            f.write(text)
        print(f"{run}\t{d}\t{text.split()[1]}\t{text.split()[3]}")
    total += stripped
    new += stripped
    print(f"total {total / 2 ** 20:.1f} MB in {len(plan)} runs "
          f"({new / 2 ** 20:.1f} MB of files not already in runs/)")


if __name__ == "__main__":
    main()
