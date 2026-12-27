#!/bin/bash
# run.sh OUT TMP LIST WORKERS : LIST = run_order.csv (2,100 pairs; set RUNSTART; run.py is the better way for it), later copies.csv (planted copies). Searches every pair of LIST not finished yet, in order. Start again with the same line after a stop. Prints only counts.
# Closed folder with keys: $HP_KEYS (default ~/.lostlight). Needs POSTED + CODE_SHA256 in this folder for the contest list (see guard.py).
set -u; HERE=$(cd "$(dirname "$0")" && pwd); O=$(realpath -m "$1")/; T=$(realpath -m "$2")/; LIST=$(realpath "$3"); W=${4:-6}; PY=${PY:-python3}; WIN=${WIN:-/mnt/c}; MIN=${MIN:-14}
export HP_HOME="$O" HP_TMP="$T" HP_GAIA="${HP_GAIA:-$O/gaia}" HP_KEYS="${HP_KEYS:-$HOME/.lostlight}" OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PY WIN MIN HERE LIST
ENDSEC=9999999999; case "$LIST" in */run_order.csv) [ -n "${RUNSTART:-}" ] || { echo "set RUNSTART=YYYY-MM-DD, the day the run starts"; exit 1; }; ENDSEC=$(date -u -d "$RUNSTART + 15 days" +%s);; esac; export ENDSEC          # no new pair after 24:00 UTC of day 14
mkdir -p "$O"/{res,plates,src} "$T" "$HP_GAIA" "$HP_KEYS"; chmod 700 "$O" "$HP_KEYS"; cp "$HERE/ngc_s.csv" "$O/"
grep -qE "^[0-9a-f]{64}([[:space:]]|$)" "$HERE/seed_sha.txt" 2>/dev/null || { echo "seed_sha.txt is missing: the posted SHA-256 of the seed for the hidden flashes. The seed itself is not needed now"; exit 1; }
export HP_LOCK="$O/dl.lock"
find "$T" -maxdepth 1 -type f \( -name '*.fz' -o -name '*.part' -o -name '*.json' \) -delete; find "$O/src" -type f -delete
free_gb(){ df -BG --output=avail "$WIN" | tail -1 | tr -dc 0-9; }; export -f free_gb
"$PY" "$HERE/prefetch.py" "$LIST" >> "$O/gaia.log" 2>&1 || true
one(){ [ "$(free_gb)" -lt "$MIN" ] && { echo "stopped: less than $MIN GB free"; exit 255; }
  if [ "${2:0:1}" = X ]; then C="$HP_HOME/copies/$2/"; [ -e "$C/res/$2.bin" ] && return 0; mkdir -p "$C" "$HP_TMP/$2"; [ -e "$C/ngc_s.csv" ] || cp "$HERE/ngc_s.csv" "$C"      # copies: one folder each, same program
    HP_HOME="$C" HP_TMP="$HP_TMP/$2/" nice "$PY" -u "$HERE/search.py" "$LIST" "$1" $(($1+1)) >> "$HP_HOME/log.txt" 2>&1; r=$?; rm -rf "${HP_TMP:?}/$2"; [ $r = 75 ] && exit 255; return 0; fi
  [ -e "$HP_HOME/res/$2.bin" ] && return 0
  [ "$(date -u +%s)" -ge "$ENDSEC" ] && { echo "last search day is over: no new pair starts"; exit 255; }
  nice "$PY" -u "$HERE/search.py" "$LIST" "$1" $(($1+1)) >> "$HP_HOME/log.txt" 2>&1; [ $? = 75 ] && exit 255; return 0; }; export -f one
"$PY" "$HERE/listcheck.py" "$HP_GAIA" > "$O/listcheck_start.txt" || { cat "$O/listcheck_start.txt"; echo "a star list is not whole: delete it and start again"; exit 1; }
for pass in 1 2 3; do tail -n +2 "$LIST" | cut -d, -f1 | awk '{print NR-1, $1}' | xargs -P "$W" -L 1 bash -c 'one "$0" "$1"' || break; done      # two more passes for pairs that failed
echo "finished: $(cut -d, -f1 "$LIST" | tail -n +2 | while read n; do [ -e "$O/res/$n.bin" -o -e "$O/copies/$n/res/$n.bin" ] && echo x; done | wc -l) of $(($(wc -l < "$LIST")-1))"
"$PY" "$HERE/listcheck.py" "$HP_GAIA" || echo "WARNING: star lists are not whole; results must not be used"
