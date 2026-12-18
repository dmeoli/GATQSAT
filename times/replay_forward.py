#!/usr/bin/env python3
"""
The networks of several runs timed on the same graphs: the states of one
trajectory saved by evaluate.py --dump_states (one <problem>.npz per problem)
are given, in the same order, to each network, so that the difference of the
times comes from the networks alone and not from the decisions they take.

Each state is converted to tensors and passed to the network as
GraphAgent.forward does; the two parts are timed separately.  The networks take
turns on every state (A, B, A, B, ...), after a warm-up pass over all the
states, so that a drift of the machine weighs on both alike.  One thread
unless --threads says otherwise.

Usage:
  python times/replay_forward.py --states flat200-1.npz \\
      --model runs/<run A>/ckpt:model_50000.chkp \\
      --model runs/<run B>/ckpt:model_50000.chkp [--reps 5] [--out replay.tsv]
"""
import argparse
import os
import statistics
import sys
import time

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)


def load_states(path):
    """The states of an npz written by --dump_states, in order: arrays named
    s<i>_<k>, k = 0..3 (vertices, edges, connectivity, global)."""
    z = np.load(path)
    n = 1 + max(int(k[1:].split("_")[0]) for k in z.files)
    return [tuple(z[f"s{i}_{k}"] for k in range(4)) for i in range(n)]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--states", required=True)
    ap.add_argument("--model", action="append", required=True,
                    help="<model dir>:<checkpoint> (repeatable)")
    ap.add_argument("--reps", type=int, default=5)
    ap.add_argument("--threads", type=int, default=1)
    ap.add_argument("--core-steps", type=int, default=-1)
    ap.add_argument("--out", help="the times of every pass, as tsv")
    a = ap.parse_args()

    import torch
    torch.set_num_threads(a.threads)
    from evaluate import load_net
    from minisat.minisat.gym.MiniSATEnv import VAR_ID_IDX

    dev = torch.device("cpu")
    nets = []
    for m in a.model:
        d, ck = m.rsplit(":", 1)
        net = load_net(d, ck, dev, a.core_steps)
        net.eval()
        nets.append((m, net))
    states = load_states(a.states)

    def once(net, s):
        t0 = time.perf_counter()
        v, e, c, u = s
        v = torch.tensor(v, device=dev)
        e = torch.tensor(e, device=dev)
        u = torch.tensor(u, device=dev)
        c = torch.tensor(c, device=dev)
        t1 = time.perf_counter()
        vout, _, _ = net(x=v, edge_index=c, edge_attr=e, u=u)
        vout[v[:, VAR_ID_IDX] == 1].flatten().argmax().item()
        return t1 - t0, time.perf_counter() - t1

    rows = []
    with torch.no_grad():
        for s in states:  # warm-up, not recorded
            for _, net in nets:
                once(net, s)
        for r in range(a.reps):
            for i, s in enumerate(states):
                for name, net in nets:
                    tt, tf = once(net, s)
                    rows.append((name, r, i, s[0].shape[0], s[1].shape[0], tt, tf))

    if a.out:
        with open(a.out, "w") as f:
            f.write("model\trep\tstate\tvertices\tedges\ttensor_sec\tforward_sec\n")
            for row in rows:
                f.write("\t".join(str(x) for x in row[:5])
                        + f"\t{row[5]:.9f}\t{row[6]:.9f}\n")
    print(f"{len(states)} states of {os.path.basename(a.states)}, {a.reps} passes, "
          f"{a.threads} thread(s)")
    print("model\tmedian forward ms\tmedian tensor ms\ttotal forward s per pass")
    for name, _ in nets:
        fw = [x[6] for x in rows if x[0] == name]
        tc = [x[5] for x in rows if x[0] == name]
        print(f"{name}\t{1e3 * statistics.median(fw):.3f}\t"
              f"{1e3 * statistics.median(tc):.3f}\t{sum(fw) / a.reps:.3f}")


if __name__ == "__main__":
    main()
