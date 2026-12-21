#!/bin/bash
###############################################################################
#                                                                             #
#   e12.sh: E1 (MiniSat as released) and E2 (the parts of a decision of     #
#           the guided solver) of IMPL.md, on flat200-479, uf250-1065 and     #
#           uuf250-1065, under the conditions of times_const.sh               #
#                                                                             #
#   Waits for the build PID WAIT_PID, then for no marker and node 0 idle     #
#   (at most 2 busy CPUs over 10 minutes), takes the marker atomically, and  #
#   runs on the cores 2, 4, ..., 48 of node 0:                                #
#     E1 iso:  times/stock_minisat.sh on core 2 alone, 2 passes;              #
#     E1 load: the same with the ballast of times_const.sh on the other 23;   #
#     E2:      14 evaluations, one per core, with --time_decisions (and       #
#              --dump_states for the models), and MiniSat of the environment  #
#              (cap 0) untimed by parts, under a load of 24 (ballast);        #
#     replay:  times/replay_forward.py on the dumped states, load of 24.      #
#   The marker is removed at the end, also on failure (trap).                 #
#                                                                             #
###############################################################################

set -u
E=$HOME/gatqsat-times/e12; C=$E/code; CK=$HOME/gatqsat-times/ckpts
M=$HOME/TIMED-RUN-IN-PROGRESS; LOG=$E/e12.log; O=$E/out
WAIT_PID=${WAIT_PID:-3293149}
log() { echo "[$(date -u +%FT%TZ)] $*" >> $LOG; }
cd $C || exit 1
echo $$ > $E/e12.pid
export PATH=$E/venv/bin:$PATH
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 TORCH_NUM_THREADS=1
ulimit -v 16000000  # 16 GB per process

busy_cpus() {  # mean number of busy CPUs of NUMA node 0 over $1 seconds
    local cpus; cpus=$(numactl -H | sed -n 's/^node 0 cpus: //p' | sed 's/ /|/g')
    local t0 i0 t1 i1
    read -r t0 i0 < <(grep -E "^cpu($cpus) " /proc/stat | awk '{t+=$2+$3+$4+$5+$6+$7+$8+$9; i+=$5+$6} END {print t, i}')
    sleep "$1"
    read -r t1 i1 < <(grep -E "^cpu($cpus) " /proc/stat | awk '{t+=$2+$3+$4+$5+$6+$7+$8+$9; i+=$5+$6} END {print t, i}')
    local n; n=$(echo "$cpus" | tr '|' '\n' | wc -l)
    echo $(( n * ((t1-t0)-(i1-i0)) / (t1-t0) ))
}
data() { case $1 in flat*) echo data/graph-coloring/$1;; *) echo data/uniform-random-3-sat/$1;; esac; }
ckpt() { ls $CK/$1 | grep -E '^model_[0-9]+\.chkp$' | sort -t_ -k2 -n | tail -1; }
EV="python evaluate.py --env-name sat-v0 --core-steps -1 --eps-final 0.0 --no_restarts --no-cuda"
bind() { local c=$1; shift; numactl --physcpubind=$c --membind=0 "$@"; }

# -- ballast: the untimed job of times_const.sh, one loop per core, each in
# its own process group (so that only these processes are stopped) ----------
BPG=""
ballast_on() {  # cores...
    local c
    for c in "$@"; do
        setsid bash -c "while :; do numactl --physcpubind=$c --membind=0 timeout 300 \
            $EV --test_time_max_decisions_allowed 500 \
            --eval-problems-paths $(data uf250-1065) --model-dir $CK/gqsat_gatqsat_uf50_s1 \
            --model-checkpoint $(ckpt gqsat_gatqsat_uf50_s1) > /dev/null 2>&1; done" &
        BPG="$BPG $!"
    done
    log "ballast on cores $*"
}
ballast_off() {
    local g; for g in $BPG; do kill -- -$g 2>/dev/null; done
    for g in $BPG; do while kill -0 $g 2>/dev/null; do sleep 1; done; done
    BPG=""; log "ballast off"
}
cleanup() {
    touch $O/e2/end 2>/dev/null
    for p in $O/e2/*.bpid; do [ -e $p ] && kill $(cat $p) 2>/dev/null; done
    ballast_off; grep -q "PID $$" "$M" 2>/dev/null && rm -f "$M"; log "marker released"; }

# -- smoke test (untimed, before the marker): the four networks -------------
for r in gqsat_graphqsat gqsat_gatqsat gqsat_graphqsat_uf50_s1 gqsat_gatqsat_uf50_s1; do
    n=$(nice -n 19 timeout 600 $EV --test_time_max_decisions_allowed 10 \
          --eval-problems-paths data/uniform-random-3-sat/test/uf50-218 --model-dir $CK/$r \
          --model-checkpoint $(ckpt $r) 2>/dev/null | grep -cE "^[0-9]")
    [ "$n" -lt 50 ] && { log "smoke test of $r failed ($n rows)"; exit 1; }
done
log "smoke test ok"

# -- the queue ----------------------------------------------------------------
log "waiting for PID $WAIT_PID"
while kill -0 $WAIT_PID 2>/dev/null; do sleep 30; done
while :; do
    while [ -e "$M" ]; do sleep 60; done
    n=$(busy_cpus 600)
    if [ "$n" -gt 2 ]; then log "busy: $n CPUs"; continue; fi
    ( set -o noclobber; echo "f0 GAT-Q-SAT E1/E2, then: b5, e4, 24, e8, a5 (~/gatqsat-times/e12/e12.sh, PID $$, node 0 cores 2-48, ~1.5 h), started $(date -u +%FT%TZ)" > "$M" ) 2>/dev/null && break
done
trap cleanup EXIT
trap 'exit 1' INT TERM HUP
log "marker taken, node 0 idle ($n CPUs)"

# -- E1 -----------------------------------------------------------------------
log "E1 iso"
env CPUS=2 NODE=0 PASSES=2 TIMEOUT=600 OUT=$O/e1/iso bash times/stock_minisat.sh >> $E/e1_iso.log 2>&1
log "E1 load"
ballast_on $(seq 4 2 48)
sleep 30  # the ballast past its loading
env CPUS=2 NODE=0 PASSES=2 TIMEOUT=600 OUT=$O/e1/load bash times/stock_minisat.sh >> $E/e1_load.log 2>&1
ballast_off

# -- E2 -----------------------------------------------------------------------
log "E2"
# lines: name run family cap mode (td: --time_decisions [+ dump], plain: none)
JOBS="flat_g500 gqsat_graphqsat flat200-479 500 td
flat_a500 gqsat_gatqsat flat200-479 500 td
flat_g50 gqsat_graphqsat flat200-479 50 td
flat_a50 gqsat_gatqsat flat200-479 50 td
uf_g50 gqsat_graphqsat_uf50_s1 uf250-1065 50 td
uf_a50 gqsat_gatqsat_uf50_s1 uf250-1065 50 td
uuf_g50 gqsat_graphqsat_uf50_s1 uuf250-1065 50 td
uuf_a50 gqsat_gatqsat_uf50_s1 uuf250-1065 50 td
flat_m0 gqsat_graphqsat flat200-479 0 td
uf_m0 gqsat_graphqsat uf250-1065 0 td
uuf_m0 gqsat_graphqsat uuf250-1065 0 td
flat_m0p gqsat_graphqsat flat200-479 0 plain
uf_m0p gqsat_graphqsat uf250-1065 0 plain
uuf_m0p gqsat_graphqsat uuf250-1065 0 plain"
mkdir -p $O/e2
c=2; PIDS=""
while read -r nm r f cap mode; do
    if [ "$mode" = td ]; then
        x="--time_decisions $O/e2/$nm.decisions.tsv"
        [ "$cap" -gt 0 ] && x="$x --dump_states $O/e2/$nm.states"
    else x=""; fi
    ck=$(ckpt $r); [ "$cap" = 0 ] && ck=model_50000.chkp
    ( bind $c timeout 3600 $EV --test_time_max_decisions_allowed $cap \
        --eval-problems-paths $(data $f) --model-dir $CK/$r --model-checkpoint $ck $x \
        2> $O/e2/$nm.err | grep -E "^(sec to solve|[0-9])" > $O/e2/$nm.tsv
      log "E2 $nm done: $(( $(wc -l < $O/e2/$nm.tsv) - 1 )) rows"
      touch $O/e2/$nm.idle.$c
      while [ ! -e $O/e2/end ]; do  # ballast on the freed core
          bind $c timeout 300 $EV --test_time_max_decisions_allowed 500 \
              --eval-problems-paths $(data uf250-1065) --model-dir $CK/gqsat_gatqsat_uf50_s1 \
              --model-checkpoint $(ckpt gqsat_gatqsat_uf50_s1) > /dev/null 2>&1 &
          echo $! > $O/e2/$nm.bpid; wait $!
      done ) &
    PIDS="$PIDS $!"; c=$((c + 2))
done <<< "$JOBS"
ballast_on $(seq $c 2 48)
NJ=$(echo "$JOBS" | wc -l)
while [ $(ls $O/e2/*.idle.* 2>/dev/null | wc -l) -lt $NJ ]; do sleep 10; done
touch $O/e2/end
for p in $O/e2/*.bpid; do kill $(cat $p) 2>/dev/null; done
wait $PIDS; rm -f $O/e2/*.bpid
log "E2 timed jobs done"

# -- replay: both networks on the states of each trajectory -----------------
log "replay"
c=2; PIDS=""
for s in flat_g500:flat200-479:gqsat_graphqsat:gqsat_gatqsat flat_a500:flat200-479:gqsat_graphqsat:gqsat_gatqsat \
         uf_g50:uf250-1065:gqsat_graphqsat_uf50_s1:gqsat_gatqsat_uf50_s1 uf_a50:uf250-1065:gqsat_graphqsat_uf50_s1:gqsat_gatqsat_uf50_s1 \
         uuf_g50:uuf250-1065:gqsat_graphqsat_uf50_s1:gqsat_gatqsat_uf50_s1 uuf_a50:uuf250-1065:gqsat_graphqsat_uf50_s1:gqsat_gatqsat_uf50_s1; do
    IFS=: read -r nm f a b <<< "$s"
    st=$(ls $O/e2/$nm.states/*.npz | head -1)
    bind $c timeout 1800 python times/replay_forward.py --states $st \
        --model $CK/$a:$(ckpt $a) --model $CK/$b:$(ckpt $b) --reps 5 \
        --out $O/e2/$nm.replay.tsv > $O/e2/$nm.replay.txt 2>&1 &
    PIDS="$PIDS $!"; c=$((c + 2))
done
ballast_off; ballast_on $(seq $c 2 48)
wait $PIDS
ballast_off
log "done"
touch $E/e12.DONE
