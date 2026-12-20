#!/usr/bin/env bash
# Re-evaluate the trained checkpoints, logging both MiniSat baselines per problem
# (see gqsat/utils.py): the resulting .tsv can then be read against the run with
# restarts or against the one without, with no further evaluation.
#
# The logs go to runs/<run>/reeval/, next to those written before the port, which are left alone.
# Already written files are skipped, so the script can be stopped and resumed.
#
# Locally:  bash reeval.sh tables
# On Colab: OUT_ROOT=/content/gdrive/MyDrive/GATQSAT_ckpts/reeval DEVICE_FLAG= \
#               MIN_FREE_MB=0 THREADS=4 bash reeval.sh tables
#
# Usage: bash reeval.sh <phase>
#   tables    : what the tables and the bar figures need, i.e. cap 500 everywhere
#               plus the two further caps of the budget table
#   colouring : the colouring-trained runs on the flat families, every cap
#   transfer  : the random-trained runs on the flat families, cap 500
#   random    : the random-trained runs on the random families, every cap
#   cross     : the colouring-trained Graph-Q-SAT and GAT-Q-SAT (five seeds
#               each) on the random families, cap 500; retrained checkpoints
#               under CKPT_ROOT
#   seeds     : the retrained colouring runs (the pair retrained on the
#               current stack, the seeds 3 to 5, the two controls and the
#               gatpool variant of train.sh),
#               with what "tables" asks of them; runs not trained yet, or still
#               training, are skipped;
#               the checkpoints are read from CKPT_ROOT, i.e. the Drive folder
#   depth     : the control on depth (train.sh graphdeep, five seeds), with
#               what "seeds" asks of the other runs; checkpoints under CKPT_ROOT
#   curves    : the seeds 2 to 5 of Graph-Q-SAT and GAT-Q-SAT on the flat
#               families at every cap, for the bands of the curves against the
#               cap (the first seed being in "colouring"); checkpoints under
#               CKPT_ROOT
#   one R D C : the single evaluation of run R on dataset D at cap C, so that
#               a driver can run many of them side by side
#   (CKPT=val evaluates the checkpoint with the best validation MRIR instead
#   of the last one, writing <dataset>-<model>-max<cap>-val.tsv, and
#   CKPT_SUBDIR=ckpt reads the runs from runs/<run>/ckpt, as pack_ckpts.py
#   writes them; both need the file CHECKPOINTS there)
#   aa        : the timing noise, i.e. the colouring pair on flat200-479 at cap 500
#               evaluated again into OUT_ROOT/aa, to be compared with the log of
#               the same evaluation in OUT_ROOT (same model, same instances)
set -u

PY="${PY:-../.venv/bin/python}"
# OUT_ROOT: where the logs go; empty means runs/<run>/reeval, which is what one
# wants locally, while on Colab it should point into the mounted Drive, the
# runtime being thrown away at the end of the session.
OUT_ROOT="${OUT_ROOT:-}"
# DEVICE_FLAG: --no-cuda on a machine without a GPU, empty to use the GPU.
DEVICE_FLAG="${DEVICE_FLAG:---no-cuda}"
# one thread and the lowest priority: the machine is shared, and an evaluation
# that is killed halfway costs more than one that takes longer
# seconds given to one log: past the cap MiniSat runs with no restarts and no
# limit, and on some formulas it does not end; a log over the limit is marked
# (<log>.timeout, removed to try again) and left out
EVAL_TIMEOUT="${EVAL_TIMEOUT:-3600}"
export OMP_NUM_THREADS=${THREADS:-2} MKL_NUM_THREADS=${THREADS:-2} \
       OPENBLAS_NUM_THREADS=${THREADS:-2} TORCH_NUM_THREADS=${THREADS:-2}
FLAT="flat30-60 flat50-115 flat75-180 flat100-239 flat125-301 flat150-360 flat175-417 flat200-479"
RAND="uf50-218 uf100-430 uf250-1065 uuf50-218 uuf100-430 uuf250-1065"
CAPS="10 50 100 300 500 1000"
COLOURING_RUNS="Dec08_08-39-57_e63e47f25457 Dec09_12-16-16_d4e65e7af705"
# second seed: same configuration, retrained, kept under CKPT_ROOT
SEED_RUNS="gqsat_graphqsat gqsat_gatqsat gqsat_graphqsat_s3 gqsat_gatqsat_s3 \
           gqsat_graphwide_s1 gqsat_graphwide_s2 gqsat_attnagg_s1 gqsat_attnagg_s2 \
           gqsat_graphqsat_s4 gqsat_gatqsat_s4 gqsat_graphqsat_s5 gqsat_gatqsat_s5 \
           gqsat_gatpool_s1 gqsat_gatpool_s2 gqsat_gatpool_s3"
# the control on depth: the layers of GAT-Q-SAT with no attention, five seeds
DEPTH_RUNS="gqsat_graphdeep_s1 gqsat_graphdeep_s2 gqsat_graphdeep_s3 \
            gqsat_graphdeep_s4 gqsat_graphdeep_s5"
CKPT_ROOT="${CKPT_ROOT:-}"
# CKPT: last (the checkpoint of the logs of the note) or val (the one with the
# best validation MRIR, named in CHECKPOINTS); CKPT_SUBDIR: a subdirectory of
# runs/<run> holding the checkpoints, e.g. ckpt
CKPT="${CKPT:-last}"
CKPT_SUBDIR="${CKPT_SUBDIR:-}"
RANDOM_RUNS="Dec21_01-59-59_6bed2aa9b612 Dec21_14-55-50_5eccdc34d583 \
             Dec23_01-48-54_90582559eea7 Dec23_14-42-44_90582559eea7 \
             Nov12_14-06-54_c42e8ad320d8 Nov12_20-35-32_c42e8ad320d8 \
             Nov13_03-55-51_c42e8ad320d8 Nov14_03-26-36_54337a27a809"

data_path() {  # dataset -> directory under data
    case "$1" in
        flat50-115) echo "data/graph-coloring/test/flat50-115" ;;
        flat*)      echo "data/graph-coloring/$1" ;;
        u*250-1065) echo "data/uniform-random-3-sat/$1" ;;
        u*)         echo "data/uniform-random-3-sat/test/$1" ;;
    esac
}

run_dir() {  # run -> its directory: runs/<run> in the repository, else under CKPT_ROOT
    local d="runs/$1${CKPT_SUBDIR:+/$CKPT_SUBDIR}"
    if [ -d "$d" ]; then echo "$d"; else echo "${CKPT_ROOT:?CKPT_ROOT not set}/$1"; fi
}

model_of() {  # run -> graphqsat | gatqsat | graphwide | attnagg | gatpool | graphdeep
    local y; y="$(run_dir "$1")/model.yaml"
    if grep -aq "global_pool: attention" "$y"; then echo gatpool
    elif grep -aq "extra_layers: sum" "$y"; then echo graphdeep
    elif grep -aq "use_attention: true" "$y"; then echo gatqsat
    elif grep -aq "e2v_agg: attention" "$y"; then echo attnagg
    elif grep -aqE "hidden_size: 104$" "$y"; then echo graphwide
    else echo graphqsat; fi
}

last_checkpoint() {  # run -> its last checkpoint, the one of the logs before the port
    ls "$(run_dir "$1")" | grep -E '^model_[0-9]+\.chkp$' | sort -t_ -k2 -n | tail -1
}

chosen_checkpoint() {  # run -> the checkpoint asked by CKPT
    if [ "$CKPT" = val ]; then
        awk '$1 == "val" {print $2}' "$(run_dir "$1")/CHECKPOINTS" 2>/dev/null
    else
        last_checkpoint "$1"
    fi
}

trained() {  # run -> true when its training is over: a run of the repository, or
              # one on Drive whose last checkpoint has reached the batch updates of
              # its status.yaml (a run still training is not evaluated, since its
              # log would count as complete and never be redone)
    [ -d "runs/$1" ] && return 0
    local d n s
    d="$(run_dir "$1")"
    n=$(grep -m1 -oE '^[[:space:]]*batch_updates:[[:space:]]*[0-9]+' "$d/status.yaml" 2>/dev/null | grep -oE '[0-9]+$')
    s=$(last_checkpoint "$1" | grep -oE '[0-9]+')
    [ -n "$n" ] && [ -n "$s" ] && [ "$s" -ge "$n" ]
}

n_problems() {  # dataset -> number of formulas to evaluate
    ls "$(data_path "$1")" | grep -c '\.cnf$'
}

n_rows() {  # log -> number of evaluated problems (the header excluded)
    [ -f "$1" ] && echo $(( $(wc -l < "$1") - 1 )) || echo 0
}

wait_for_memory() {  # the machine is shared: do not start if it is already tight
    local need="${MIN_FREE_MB:-2500}" avail
    [ "$need" -eq 0 ] && return 0
    while :; do
        avail=$(awk '/MemAvailable/ {print int($2/1024)}' /proc/meminfo)
        [ "$avail" -ge "$need" ] && return 0
        echo "[$(date +%H:%M:%S)] only ${avail} MB available, waiting"
        sleep 60
    done
}

one() {  # run dataset cap
    local run="$1" ds="$2" cap="$3"
    local model out
    # a run of the list that has not been trained (yet) is skipped
    if [ ! -f "$(run_dir "$run")/model.yaml" ] || [ -z "$(last_checkpoint "$run")" ]; then
        echo "[$(date +%H:%M:%S)] $run: no checkpoint, skipped"; return 0
    fi
    if ! trained "$run"; then
        echo "[$(date +%H:%M:%S)] $run: still training ($(last_checkpoint "$run")), skipped"; return 0
    fi
    model="$(model_of "$run")"
    local dir="runs/$run/reeval"
    [ -n "$OUT_ROOT" ] && dir="$OUT_ROOT/$run"
    out="$dir/$ds-$model-max$cap.tsv"
    if [ "$CKPT" = val ]; then
        out="$dir/$ds-$model-max$cap-val.tsv"
        if [ -z "$(chosen_checkpoint "$run")" ]; then
            echo "[$(date +%H:%M:%S)] $run: no CHECKPOINTS with a val line, skipped"; return 0
        fi
    fi
    # a log is done only when every problem is in it: a crashed evaluation
    # leaves the header alone, or part of the rows
    [ "$(n_rows "$out")" -ge "$(n_problems "$ds")" ] && return 0
    if [ -f "$out.timeout" ]; then
        echo "[$(date +%H:%M:%S)] $run $ds cap $cap: over the time limit, skipped"; return 0
    fi
    mkdir -p "$dir"
    wait_for_memory
    echo "[$(date +%H:%M:%S)] $run $ds cap $cap"
    timeout "$EVAL_TIMEOUT" nice -n 10 "$PY" evaluate.py \
        --env-name sat-v0 --core-steps -1 --eps-final 0.0 --no_restarts $DEVICE_FLAG \
        --test_time_max_decisions_allowed "$cap" \
        --eval-problems-paths "$(data_path "$ds")" \
        --model-dir "$(run_dir "$run")" --model-checkpoint "$(chosen_checkpoint "$run")" \
        2> "$out.err" | grep -E "^(sec to solve|[0-9])" > "$out.part"
    if [ "${PIPESTATUS[0]}" -eq 124 ]; then
        echo "$EVAL_TIMEOUT" > "$out.timeout"; rm -f "$out.part" "$out.err"
        echo "[$(date +%H:%M:%S)] $run $ds cap $cap: over ${EVAL_TIMEOUT} s, left out" >&2
        return 0
    fi
    if [ "$(n_rows "$out.part")" -ge "$(n_problems "$ds")" ]; then
        mv "$out.part" "$out"; rm -f "$out.err"
    else
        # the stderr of the evaluator, kept in <log>.err, tells why
        echo "[$(date +%H:%M:%S)] $run $ds cap $cap: incomplete, discarded; the end of $out.err:" >&2
        tail -n 30 "$out.err" >&2
        rm -f "$out.part"
        return 1
    fi
}

case "${1:?usage: reeval.sh <tables|colouring|transfer|random|cross|seeds|depth|curves|one|aa>}" in
    tables)
        for r in $COLOURING_RUNS; do for d in $FLAT; do one "$r" "$d" 500; done; done
        for r in $COLOURING_RUNS; do for c in 50 1000; do one "$r" flat200-479 "$c"; done; done
        for r in Dec21_01-59-59_6bed2aa9b612 Dec23_01-48-54_90582559eea7 \
                 Nov12_14-06-54_c42e8ad320d8 Nov13_03-55-51_c42e8ad320d8; do
            for d in $FLAT; do one "$r" "$d" 500; done
        done ;;
    colouring) for r in $COLOURING_RUNS; do for d in $FLAT; do for c in $CAPS; do one "$r" "$d" "$c"; done; done; done ;;
    transfer)  for r in $RANDOM_RUNS;    do for d in $FLAT; do one "$r" "$d" 500; done; done ;;
    cross)
        for r in $COLOURING_RUNS gqsat_graphqsat gqsat_gatqsat gqsat_graphqsat_s3 gqsat_gatqsat_s3 \
                 gqsat_graphqsat_s4 gqsat_gatqsat_s4 gqsat_graphqsat_s5 gqsat_gatqsat_s5; do
            for d in $RAND; do one "$r" "$d" 500; done
        done ;;
    seeds)
        for r in $SEED_RUNS; do for d in $FLAT; do one "$r" "$d" 500; done; done
        for r in $SEED_RUNS; do for c in 50 1000; do one "$r" flat200-479 "$c"; done; done ;;
    depth)
        for r in $DEPTH_RUNS; do for d in $FLAT; do one "$r" "$d" 500; done; done
        for r in $DEPTH_RUNS; do for c in 50 1000; do one "$r" flat200-479 "$c"; done; done ;;
    aa)
        [ -n "$OUT_ROOT" ] || { echo "aa needs OUT_ROOT" >&2; exit 1; }
        OUT_ROOT="$OUT_ROOT/aa"
        for r in $COLOURING_RUNS; do one "$r" flat200-479 500; done ;;
    curves)
        for r in gqsat_graphqsat gqsat_gatqsat gqsat_graphqsat_s3 gqsat_gatqsat_s3 \
                 gqsat_graphqsat_s4 gqsat_gatqsat_s4 gqsat_graphqsat_s5 gqsat_gatqsat_s5; do
            for d in $FLAT; do for c in $CAPS; do one "$r" "$d" "$c"; done; done
        done ;;
    one) one "${2:?run}" "${3:?dataset}" "${4:?cap}" || exit 1 ;;
    random)    for r in $RANDOM_RUNS;    do for d in $RAND; do for c in $CAPS; do one "$r" "$d" "$c"; done; done; done ;;
    *) echo "unknown phase: $1" >&2; exit 1 ;;
esac
echo "done."
