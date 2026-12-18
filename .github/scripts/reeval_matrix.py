#!/usr/bin/env python3
"""
The matrix of the workflow reeval.yml: one job per run and group of test
families, the families of a run being those of the note (the 8 flat families
for the runs trained on graph colouring, the 6 random families for those trained
on random 3-SAT) or, if given, the same families for every run, grouped by the
fewest families per job that keeps the matrix within GitHub's 256 jobs.

Usage: python .github/scripts/reeval_matrix.py "<runs, or all>" [max jobs] ["<families>"]
Prints matrix=<json> for $GITHUB_OUTPUT.
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from paper_numbers import FLAT_ALL, RAND, RUNS  # noqa: E402

COLOURING = {"flat50-115"}


def main():
    want = sys.argv[1].split() if len(sys.argv) > 1 else ["all"]
    max_jobs = int(sys.argv[2]) if len(sys.argv) > 2 else 256
    runs = list(RUNS) if want == ["all"] else want
    unknown = [r for r in runs if r not in RUNS]
    if unknown:
        sys.exit(f"not runs of the note: {unknown}")
    given = sys.argv[3].split() if len(sys.argv) > 3 else []
    unknown = [d for d in given if d not in FLAT_ALL + RAND]
    if unknown:
        sys.exit(f"not test families of the note: {unknown}")
    fams = {r: given or (FLAT_ALL if RUNS[r][1] in COLOURING else RAND) for r in runs}
    for k in range(1, 9):
        jobs = sum(math.ceil(len(f) / k) for f in fams.values())
        if jobs <= max_jobs:
            break
    else:
        sys.exit("too many runs for one workflow")
    include = []
    for r in runs:
        f = fams[r]
        for i in range(0, len(f), k):
            group = f[i:i + k]
            include.append({"run": r, "families": " ".join(group),
                            "tag": "+".join(group)})
    print(f"{len(include)} jobs, {k} families per job", file=sys.stderr)
    print("matrix=" + json.dumps({"include": include}))


if __name__ == "__main__":
    main()
