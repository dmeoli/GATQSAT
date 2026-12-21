#!/usr/bin/env bash
###############################################################################
#                                                                             #
#   stock_minisat.sh: the running times of MiniSat 2.2 as released, without   #
#                     the environment of the agent, on the timed families     #
#                     of the note (flat200-479, uf250-1065, uuf250-1065),     #
#                     with the restarts disabled and with the default ones    #
#                                                                             #
#   The sources are those of the last commit of MiniSat by its authors in     #
#   the history of the submodule minisat/ (37dc6c6, niklasso/minisat), taken  #
#   with git archive, or downloaded from GitHub and checked against their     #
#   SHA-256 when the submodule is a shallow clone; they are built unchanged   #
#   (-std=gnu++98 -fpermissive lets the compilers of today accept them).      #
#   The binary is the simp one, as the environment (SimpSolver, with the      #
#   preprocessing); the restarts are disabled by -rfirst=2147483647, i.e.     #
#   the first restart after 2^31-1 conflicts.                                 #
#                                                                             #
#   As times_const.sh: one thread per job, each job bound to one core and to  #
#   the memory of its node (numactl, else taskset), the jobs of a pass as a   #
#   queue on the cores of CPUS, longest family first, and a core whose queue  #
#   is empty runs untimed copies of a job (ballast) until all are done, so    #
#   that the load stays constant; PASSES passes (the second one is the A/A).  #
#   With MARKER set, that file is taken atomically before starting and        #
#   removed at the end (the queue of a shared machine).                       #
#                                                                             #
#   Output: OUT/pass<p>/<norestarts|restarts>/<family>.tsv, one line per      #
#   instance: problem, wall_sec, cpu_sec (MiniSat's), decisions, conflicts,   #
#   propagations, result, and the steps of METADATA for the same setting.     #
#                                                                             #
#   Usage: CPUS="2 4 6" NODE=0 PASSES=2 OUT=out/stock \                       #
#              bash times/stock_minisat.sh                                    #
#                                                                             #
###############################################################################

set -u
cd "$(dirname "$0")/.." || exit 1
ROOT=$PWD
CPUS="${CPUS:-0}"
NODE="${NODE:-0}"
PASSES="${PASSES:-2}"
OUT="${OUT:-$ROOT/results/times/stock}"
WORK="${WORK:-$ROOT/build-stock-minisat}"
TIMEOUT="${TIMEOUT:-3600}"
MARKER="${MARKER:-}"
FAMS="${FAMS:-uuf250-1065 uf250-1065 flat200-479}"
UPSTREAM=37dc6c67e2af26379d88ce349eb9c4c6160e8543
URL=https://github.com/niklasso/minisat/archive/$UPSTREAM.tar.gz
SHA256=3db05b02f91c4b097b7962e523225aa5e6fa9a6c0d42704a170b01b069cdfcfe
export OMP_NUM_THREADS=1

log() { echo "[$(date +%FT%T%z)] $*"; }
data() {  # family -> its directory
    case $1 in
        flat*) echo data/graph-coloring/$1 ;;
        *)     echo data/uniform-random-3-sat/$1 ;;
    esac
}
bind() {  # core command...: the command on one core and the memory of NODE
    local c=$1; shift
    if command -v numactl >/dev/null 2>&1; then
        numactl --physcpubind="$c" --membind="$NODE" "$@"
    else
        taskset -c "$c" "$@"
    fi
}

# -- the binary ---------------------------------------------------------------
BIN=$WORK/src/build/release/bin/minisat
if [ ! -x "$BIN" ]; then
    rm -rf "$WORK/src"; mkdir -p "$WORK/src"
    if git -C minisat cat-file -e "$UPSTREAM^{commit}" 2>/dev/null; then
        log "sources: git archive $UPSTREAM of minisat/"
        git -C minisat archive "$UPSTREAM" | tar x -C "$WORK/src"
    else
        log "sources: $URL"
        curl -fsSL "$URL" -o "$WORK/minisat.tar.gz" || exit 1
        echo "$SHA256  $WORK/minisat.tar.gz" | sha256sum -c - \
            || { log "SHA-256 mismatch"; exit 1; }
        tar xzf "$WORK/minisat.tar.gz" -C "$WORK/src" --strip-components=1
    fi
    make -C "$WORK/src" r CXXFLAGS="-std=gnu++98 -fpermissive -w" \
        >"$WORK/build.log" 2>&1 \
        || { log "build failed, see $WORK/build.log"; exit 1; }
fi
log "binary: $BIN"

# -- the instances ------------------------------------------------------------
# the SATLIB files of uf/uuf end with a line "%" and a line "0", on which the
# parser of stock MiniSat stops with a PARSE ERROR; the parser of the
# environment stops at the "%", so the copies run here end before that line
cnf() { echo "$WORK/cnf/$1/$2"; }  # family problem -> its copy
for f in $FAMS uuf250-1065; do
    mkdir -p "$WORK/cnf/$f"
    for pr in $(ls "$(data "$f")" | grep '\.cnf$'); do
        sed '/^%/,$d' "$(data "$f")/$pr" > "$(cnf "$f" "$pr")"
    done
done

# -- the jobs -----------------------------------------------------------------
mode_args() { [ "$1" = norestarts ] && echo "-rfirst=2147483647"; }
meta() {  # family problem mode -> its steps in METADATA
    awk -F, -v p="$2" -v m="$3" \
        '$1 == p {print (m == "norestarts" ? $2 : $3)}' "$(data "$1")/METADATA"
}
job() {  # core pass family problem mode
    local c=$1 p=$2 f=$3 pr=$4 m=$5 t0 t1 o rc res=UNKNOWN
    o=$(mktemp)
    t0=$(date +%s%N)
    bind "$c" timeout "$TIMEOUT" "$BIN" -verb=1 $(mode_args "$m") \
        "$(cnf "$f" "$pr")" >"$o" 2>&1
    rc=$?
    t1=$(date +%s%N)
    case $rc in 10) res=SAT ;; 20) res=UNSAT ;; 124) res=TIMEOUT ;; esac
    printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' "$pr" \
        "$(awk -v a="$t0" -v b="$t1" 'BEGIN {printf "%.6f", (b - a) / 1e9}')" \
        "$(awk '/^CPU time/ {print $4}' "$o")" \
        "$(awk '/^decisions/ {print $3}' "$o")" \
        "$(awk '/^conflicts/ {print $3}' "$o")" \
        "$(awk '/^propagations/ {print $3}' "$o")" \
        "$res" "$(meta "$f" "$pr" "$m")" >> "$OUT/pass$p/$m/$f.rows.$c"
    rm -f "$o"
}
worker() {  # core pass queue: pops lines "family problem mode" under a lock
    local c=$1 p=$2 q=$3 line
    while :; do
        line=$(flock "$q.lock" bash -c "head -1 '$q'; sed -i 1d '$q'")
        [ -z "$line" ] && break
        job "$c" "$p" $line
    done
    touch "$q.idle.$c"
    while [ ! -e "$q.end" ]; do  # ballast: untimed, output dropped
        bind "$c" timeout 300 "$BIN" -verb=0 \
            "$(cnf uuf250-1065 uuf250-01.cnf)" >/dev/null 2>&1
    done
}

if [ -n "$MARKER" ]; then
    until ( set -o noclobber
            echo "stock_minisat.sh PID $$ started $(date +%FT%T%z)" > "$MARKER"
          ) 2>/dev/null; do
        sleep 30
    done
    trap 'rm -f "$MARKER"' EXIT
fi
NW=$(echo $CPUS | wc -w)
for p in $(seq 1 "$PASSES"); do
    q=$OUT/queue$p; mkdir -p "$OUT"; : > "$q"; rm -f "$q".idle.* "$q.end"
    for m in norestarts restarts; do
        mkdir -p "$OUT/pass$p/$m"; rm -f "$OUT/pass$p/$m/"*.rows.*
        for f in $FAMS; do
            for pr in $(ls "$(data "$f")" | grep '\.cnf$' | sort); do
                echo "$f $pr $m" >> "$q"
            done
        done
    done
    log "pass $p: $(wc -l < "$q") jobs on $NW cores"
    for c in $CPUS; do worker "$c" "$p" "$q" & done
    while [ "$(ls "$q".idle.* 2>/dev/null | wc -l)" -lt "$NW" ]; do
        sleep 5
    done
    touch "$q.end"; wait
    for m in norestarts restarts; do for f in $FAMS; do
        { printf 'problem\twall_sec\tcpu_sec\tdecisions\tconflicts'
          printf '\tpropagations\tresult\tmetadata_steps\n'
          cat "$OUT/pass$p/$m/$f".rows.* 2>/dev/null | sort
        } > "$OUT/pass$p/$m/$f.tsv"
        rm -f "$OUT/pass$p/$m/$f".rows.*
    done; done
done
log "done: $OUT"
