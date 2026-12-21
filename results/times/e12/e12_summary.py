#!/usr/bin/env python3
"""Summary of E1 and E2 from results/times/e12 (run from the repository)."""
import csv, glob, os, statistics as st, sys
R = sys.argv[1] if len(sys.argv) > 1 else "results/times/e12/out"
CONST = "results/times/const"
FAMS = ["flat200-479", "uf250-1065", "uuf250-1065"]
med = st.median


def rows(p):
    with open(p) as f:
        return list(csv.DictReader(f, delimiter="\t"))


print("== E1: MiniSat as released (wall s, median / total over 100) ==")
for fam in FAMS:
    env = {}
    for p in (1, 2):
        r = rows(f"{CONST}/pass{p}/minisat/{fam}.tsv")
        t = [float(x["sec to solve"]) for x in r]
        env[p] = (med(t), sum(t))
    m0p = f"{R}/e2/{fam.split('-')[0].rstrip('0123456789') or fam}"
    print(f"-- {fam}: env MiniSat alone (campaign) pass1 {env[1][0]:.4f}/{env[1][1]:.2f}"
          f"  pass2 {env[2][0]:.4f}/{env[2][1]:.2f}")
    for cond in ("iso", "load"):
        for mode in ("norestarts", "restarts"):
            s = []
            for p in (1, 2):
                f = f"{R}/e1/{cond}/pass{p}/{mode}/{fam}.tsv"
                if not os.path.exists(f):
                    continue
                r = rows(f)
                w = [float(x["wall_sec"]) for x in r]
                c = [float(x["cpu_sec"]) for x in r]
                bad = sum(x["result"] not in ("SAT", "UNSAT") for x in r)
                chk = ""
                if mode == "norestarts":
                    # METADATA counts the decisions of the environment but the
                    # last one on SAT; the released MiniSat also decides the
                    # variables left unassigned once every clause is satisfied
                    d = [int(x["decisions"]) - int(x["metadata_steps"]) for x in r]
                    chk = f" dec-meta {min(d)}..{max(d)}"
                s.append(f"p{p} {med(w):.4f}/{sum(w):.2f} (cpu {med(c):.4f}/{sum(c):.2f}) bad {bad}{chk}")
            print(f"   {cond:4s} {mode:10s} " + " | ".join(s))
    for nm in ("m0p", "m0"):
        key = {"flat200-479": "flat", "uf250-1065": "uf", "uuf250-1065": "uuf"}[fam]
        f = f"{R}/e2/{key}_{nm}.tsv"
        if os.path.exists(f):
            t = [float(x["sec to solve"]) for x in rows(f)]
            print(f"   env MiniSat alone today ({nm}, load 24): {med(t):.4f}/{sum(t):.2f}")

print("\n== E2: parts of a decision (ms, median over model decisions; share of the sum of means) ==")
for f in sorted(glob.glob(f"{R}/e2/*.decisions.tsv")):
    nm = os.path.basename(f).split(".")[0]
    d = rows(f)
    ep = {x["problem"]: x for x in rows(f"{R}/e2/{nm}.tsv")}
    mod = [x for x in d if x["model"] == "1"]
    tail = [x for x in d if x["model"] == "0" and x["step"] != "0"]
    reset = [x for x in d if x["step"] == "0"]
    print(f"-- {nm}: {len(mod)} model decisions, {len(tail)} tails, {len(ep)} episodes")
    if mod:
        parts = {}
        for k in ("solver_sec", "graph_sec", "tensor_sec", "forward_sec"):
            parts[k] = [float(x[k]) for x in mod]
        parts["act_other"] = [float(x["act_sec"]) - float(x["tensor_sec"]) - float(x["forward_sec"]) for x in mod]
        tot = sum(st.mean(v) for v in parts.values())
        print("   " + "  ".join(f"{k[:-4] if k.endswith('_sec') else k} {1e3*med(v):.3f} ({100*st.mean(v)/tot:.1f}%)"
                              for k, v in parts.items()) + f"  mean total {1e3*tot:.3f} ms")
        print(f"   graph size median: {med(int(x['vertices']) for x in mod)} vertices, {med(int(x['edges']) for x in mod)} edges")
    # the episode as a whole
    S = lambda rs, k: sum(float(x[k]) for x in rs if x[k] != "NA")
    wall = sum(float(x["sec to solve"]) for x in ep.values())
    comp = {"reset": S(reset, "solver_sec") + S(reset, "graph_sec"),
            "model: solver": S(mod, "solver_sec"), "model: graph": S(mod, "graph_sec"),
            "model: act": S(mod, "act_sec"),
            "tail (VSIDS, solver)": S(tail, "solver_sec"), "tail: graph": S(tail, "graph_sec")}
    comp["rest (Python loop, writes)"] = wall - sum(comp.values())
    print(f"   episodes total {wall:.2f} s: " + ", ".join(f"{k} {v:.2f} ({100*v/wall:.1f}%)" for k, v in comp.items()))
    # cost of a VSIDS decision of the environment past the cap
    vs = 0
    for x in ep.values():
        if x.get("decisions", "NA") != "NA":
            vs += int(x["decisions"]) - sum(1 for y in mod if y["problem"] == x["problem"])
    if vs > 0:
        print(f"   VSIDS decisions in the tails {vs}: {1e6*S(tail, 'solver_sec')/vs:.2f} us each")

print("\n== replay_forward ==")
for f in sorted(glob.glob(f"{R}/e2/*.replay.txt")):
    print("--", os.path.basename(f)); print(open(f).read().strip())
