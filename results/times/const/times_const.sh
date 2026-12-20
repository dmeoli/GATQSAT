#!/bin/bash
###############################################################################
#                                                                             #
#   times_const.sh: all the running times of the GAT-Q-SAT note under one     #
#                   load: the five seeds of each model and random training    #
#                   family on uf250-1065 and uuf250-1065 (caps 10 to 1000),   #
#                   the five coloring seeds on flat200-479 (caps 50 to 1000)  #
#                   and MiniSat alone on the three, twice (pass 2 = A/A)      #
#                                                                             #
#   Waits for the file GO (the queue on the machine), takes the marker        #
#   MARKER atomically as soon as it is absent, then waits                     #
#   until node 0 keeps at most 2 CPUs busy over 10 minutes, then              #
#   runs each pass as a queue of single-thread jobs on 24 cores of node 0     #
#   (2, 4, ..., 48), longest first; a core whose queue is empty runs an       #
#   untimed copy of a job until all are done, so that the load stays at 24.   #
#   Logs in out/const/pass<p>, progress in times_const.log, the file          #
#   times_const.DONE at the end, when the marker is released, all of them     #
#   under TIMES_DIR (default ~/gatqsat-times); the repository is CODE_DIR     #
#   (default TIMES_DIR/code), the Python environment VENV (TIMES_DIR/venv),   #
#   the marker MARKER (default ~/TIMED-RUN-IN-PROGRESS).                      #
#                                                                             #
#   The checkpoints are read from runs/<run>/ckpt of the repository, the run  #
#   named as in RUNS of paper_numbers.py (TIMES_RUNS), or from                #
#   $CKPT_ROOT/<run> if CKPT_ROOT is set (the campaign of the note ran with   #
#   CKPT_ROOT=$TIMES_DIR/ckpts).                                              #
#                                                                             #
###############################################################################

set -u
B=${TIMES_DIR:-$HOME/gatqsat-times}; cd "${CODE_DIR:-$B/code}" || exit 1
M=${MARKER:-$HOME/TIMED-RUN-IN-PROGRESS}
LOG=$B/times_const.log
log() { echo "[$(date -u +%FT%TZ)] $*" >> $LOG; }

busy_cpus() {  # mean number of busy CPUs of NUMA node 0 over $1 seconds
    local cpus; cpus=$(numactl -H | sed -n 's/^node 0 cpus: //p' | sed 's/ /|/g')
    local t0 i0 t1 i1
    read -r t0 i0 < <(grep -E "^cpu($cpus) " /proc/stat | awk '{t+=$2+$3+$4+$5+$6+$7+$8+$9; i+=$5+$6} END {print t, i}')
    sleep "$1"
    read -r t1 i1 < <(grep -E "^cpu($cpus) " /proc/stat | awk '{t+=$2+$3+$4+$5+$6+$7+$8+$9; i+=$5+$6} END {print t, i}')
    local n; n=$(echo "$cpus" | tr '|' '\n' | wc -l)
    echo $(( n * ((t1-t0)-(i1-i0)) / (t1-t0) ))
}

echo $$ > $B/times_const.pid
log "waiting for GO"
while [ ! -e $B/GO ]; do sleep 60; done
log "GO found, waiting for the marker"
until ( set -o noclobber; echo "GAT-Q-SAT: all running times of the note (times_const.sh, PID $$, 2 passes of 193 single-core jobs, always 24 running on cores 2-48 of node 0, ~7 h), started $(date -u +%FT%TZ)" > "$M" ) 2>/dev/null; do sleep 30; done
log "marker taken, waiting for the machine to be idle"
while n=$(busy_cpus 600); [ "$n" -gt 2 ]; do log "busy: $n CPUs"; done
log "idle, starting"

export PATH=${VENV:-$B/venv}/bin:$PATH
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 TORCH_NUM_THREADS=1
RUNS="Dec21_01-59-59_6bed2aa9b612 Dec23_01-48-54_90582559eea7 Nov12_14-06-54_c42e8ad320d8 Nov13_03-55-51_c42e8ad320d8"
for m in graphqsat gatqsat; do for f in uf50 uf100; do for s in 1 2 3 4; do
    RUNS="$RUNS gqsat_${m}_${f}_s$s"; done; done; done
FAMS="uf250-1065 uuf250-1065"
COLRUNS="gqsat_graphqsat gqsat_gatqsat gqsat_graphqsat_s3 gqsat_gatqsat_s3 gqsat_graphqsat_s4 gqsat_gatqsat_s4 gqsat_graphqsat_s5 gqsat_gatqsat_s5 gqsat_graphqsat_s1 gqsat_gatqsat_s1"
data() { case $1 in flat*) echo data/graph-coloring/$1;; *) echo data/uniform-random-3-sat/$1;; esac; }
NW=24
ckdir() {  # run of the logs -> the directory of its checkpoints
    if [ -n "${CKPT_ROOT:-}" ]; then echo $CKPT_ROOT/$1; return; fi
    case $1 in
        gqsat_graphqsat_s1) echo runs/Dec08_08-39-57_e63e47f25457/ckpt;;
        gqsat_gatqsat_s1) echo runs/Dec09_12-16-16_d4e65e7af705/ckpt;;
        *) echo runs/$1/ckpt;;
    esac
}
ckpt() { ls $(ckdir $1) | grep -E '^model_[0-9]+\.chkp$' | sort -t_ -k2 -n | tail -1; }
job() {  # core pass run family cap (run "minisat" = MiniSat alone)
    local c=$1 p=$2 r=$3 f=$4 cap=$5 d out m
    if [ "$r" = minisat ]; then
        d=$(ckdir gqsat_graphqsat); out=$B/out/const/pass$p/minisat/$f.tsv
        mkdir -p $(dirname $out)
        numactl --physcpubind=$c --membind=0 timeout 3600 python evaluate.py \
            --env-name sat-v0 --core-steps -1 --eps-final 0.0 --no_restarts --no-cuda \
            --test_time_max_decisions_allowed 0 --eval-problems-paths $(data $f) \
            --model-dir $d --model-checkpoint model_50000.chkp 2>/dev/null \
            | grep -E "^(sec to solve|[0-9])" > $out
    else
        d=$(ckdir $r); m=graphqsat; grep -aq "use_attention: true" $d/model.yaml && m=gatqsat
        out=$B/out/const/pass$p/$r/$f-$m-max$cap.tsv; mkdir -p $(dirname $out)
        numactl --physcpubind=$c --membind=0 timeout 21600 python evaluate.py \
            --env-name sat-v0 --core-steps -1 --eps-final 0.0 --no_restarts --no-cuda \
            --test_time_max_decisions_allowed $cap --eval-problems-paths $(data $f) \
            --model-dir $d --model-checkpoint $(ckpt $r) 2>/dev/null \
            | grep -E "^(sec to solve|[0-9])" > $out
    fi
    log "pass $p $r $f cap $cap: $(( $(wc -l < $out) - 1 )) rows"
}
worker() {  # core pass queue: pops lines "run family cap" under a lock
    local c=$1 p=$2 q=$3 line
    while :; do
        line=$(flock $q.lock bash -c "head -1 $q; sed -i 1d $q")
        [ -z "$line" ] && break
        job $c $p $line
    done
    touch $q.idle.$c
    while [ ! -e $q.end ]; do  # ballast: untimed, output dropped
        numactl --physcpubind=$c --membind=0 timeout 300 python evaluate.py \
            --env-name sat-v0 --core-steps -1 --eps-final 0.0 --no_restarts --no-cuda \
            --test_time_max_decisions_allowed 500 --eval-problems-paths $(data uf250-1065) \
            --model-dir $(ckdir gqsat_gatqsat_uf50_s1) \
            --model-checkpoint $(ckpt gqsat_gatqsat_uf50_s1) > /dev/null 2>&1
    done
}
# a short check of every checkpoint, so that a broken setup frees the machine
for r in $RUNS; do
    n=$(timeout 600 python evaluate.py --env-name sat-v0 --core-steps -1 --eps-final 0.0 \
          --no_restarts --no-cuda --test_time_max_decisions_allowed 10 \
          --eval-problems-paths data/uniform-random-3-sat/test/uf50-218 --model-dir $(ckdir $r) \
          --model-checkpoint $(ckpt $r) 2>/dev/null | grep -cE "^[0-9]")
    if [ "$n" -lt 50 ]; then log "smoke test of $r failed ($n rows), marker released"; rm -f "$M"; exit 1; fi
done
log "smoke test ok"
for p in 1 2; do
    log "pass $p"
    q=$B/out/const/queue$p; mkdir -p $(dirname $q); : > $q
    for cap in 1000 500; do
        for r in $RUNS; do for f in $FAMS; do echo "$r $f $cap" >> $q; done; done
        for r in $COLRUNS; do echo "$r flat200-479 $cap" >> $q; done
    done
    for f in $FAMS flat200-479; do echo "minisat $f 0" >> $q; done
    for r in $COLRUNS; do echo "$r flat200-479 50" >> $q; done
    for cap in 50 10; do for r in $RUNS; do for f in $FAMS; do echo "$r $f $cap" >> $q; done; done; done
    rm -f $q.idle.* $q.end
    for i in $(seq 0 $((NW-1))); do worker $((2 + 2*i)) $p $q & done
    while [ $(ls $q.idle.* 2>/dev/null | wc -l) -lt $NW ]; do sleep 10; done
    touch $q.end
    wait
done
log "done"
touch $B/times_const.DONE
rm -f "$M"
