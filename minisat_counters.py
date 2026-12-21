#!/usr/bin/env python3
"""The counters of MiniSat alone on the test instances of a family, written to
results/minisat_counters: MiniSat runs as add_metadata.py runs it
(MiniSATAgent, dummy steps, at least one step per problem), with the
environment at cap 0 so that no graph is built; per instance the decisions,
conflicts and propagations of the solver, then the steps of the episode and
those of METADATA for the same setting (always equal).  paper_numbers.py
--reeval divides the conflicts and propagations of the baseline by those of
the episode of the model.

Usage: python minisat_counters.py <family dir> <0|1 restarts> <out.tsv>
e.g.   python minisat_counters.py data/graph-coloring/flat30-60 1 \
           results/minisat_counters/flat30-60-restarts.tsv
"""
import os, sys
sys.path.insert(0, os.getcwd())
from minisat.minisat.gym.MiniSATEnv import gym_sat_Env

d, rst, out = sys.argv[1], sys.argv[2] == "1", sys.argv[3]
env = gym_sat_Env(problems_paths=d, args=None, test_mode=True, with_restarts=rst)
rows, pr = [], 0
while env.test_to != 0 or pr == 0:
    env.reset(max_decisions_cap=0)
    done = False
    while not done:
        _, _, done, _ = env.step(-1, dummy=True)
    pdir, pname = os.path.split(env.curr_problem)
    meta = env.metadata[pdir][pname][1 if rst else 0] if env.metadata else "NA"
    dec, con, prop = env.solver_counters()
    rows.append((pname, dec, con, prop, env.step_ctr, meta))
    pr += 1
env.close()
with open(out + ".part", "w") as f:
    f.write("instance\tdecisions\tconflicts\tpropagations\tsteps\tmetadata_steps\n")
    for r in sorted(rows):
        f.write("\t".join(map(str, r)) + "\n")
os.rename(out + ".part", out)
