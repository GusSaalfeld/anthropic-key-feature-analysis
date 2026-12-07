#!/bin/bash
# MFTE trial, step 2c: tag a corpus in batches of files, each batch in a fresh MFTE process.
# Why: MFTE's Stanza step keeps growing in memory with every 10-file chunk it tags, whatever the file length,
# so a corpus of many short texts (the press releases: 2,943 files) runs out of WSL's 3.7 GB after ~38 chunks.
# A fresh process per batch frees that memory. Each batch's counts are per text, so merging the batches
# (split_and_aggregate.py merge: union of columns, missing tags = 0) gives exactly the one-run table.
# Long texts are split into parts first, as in run_split.sh. POS-tagged files already made by an earlier,
# killed run (in ~/mfte_run/<name>_parts_MFTE/POS_Tagged) are reused: MFTE skips files already tagged.
# File names may contain spaces (fixed 2026-11-30: the loops split names on spaces before).
# Usage:  wsl.exe -e bash ".../scripts/mfte/run_batches.sh" spr 150
set -uo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"     # the repository root (this script is in scripts/mfte/)
HERE="$ROOT/scripts/mfte"; OUT="$ROOT/corpus/tagger-output/mfte"; ENV="$HOME/mfte-env"; RUN="$HOME/mfte_run"
name="$1"; size="${2:-150}"
B="$RUN/${name}_batches"; PREV="$RUN/${name}_parts_MFTE/POS_Tagged"
if [ ! -d "$B" ]; then                     # build the batches once; a rerun resumes the existing ones
    rm -rf "$RUN/${name}_parts"; mkdir -p "$B"
    python3 "$HERE/split_and_aggregate.py" split "$RUN/$name" "$RUN/${name}_parts"
    i=0; n=0
    while IFS= read -r f; do                # one name per line: file names may contain spaces
        if [ $((n % size)) -eq 0 ]; then i=$((i + 1)); mkdir -p "$B/$(printf 'b%02d' $i)"; fi
        cp "$RUN/${name}_parts/$f" "$B/$(printf 'b%02d' $i)/"; n=$((n + 1))
    done < <(ls "$RUN/${name}_parts" | sort)
    echo "$n files in $i batches of up to $size"
    reused=0
    for d in "$B"/b??; do
        mkdir -p "${d}_MFTE/POS_Tagged"
        while IFS= read -r f; do
            if [ -s "$PREV/$f" ]; then cp "$PREV/$f" "${d}_MFTE/POS_Tagged/"; reused=$((reused + 1)); fi
        done < <(ls "$d")
    done
    echo "reused $reused POS-tagged files from the earlier run"
fi
i=$(ls -d "$B"/b?? | wc -l)
start_all=$(date +%s); stats=()
for d in "$B"/b??; do
    b=$(basename "$d")
    if [ -f "${d}_MFTE/Statistics/counts_raw.csv" ]; then stats+=("${d}_MFTE/Statistics"); continue; fi   # finished earlier
    for attempt in 1 2 3; do                   # later attempts resume where a killed one stopped
        if [ $attempt -eq 3 ]; then            # MFTE's own one-file-at-a-time fallback (see tag_one_by_one.py)
            (cd "$HERE" && "$ENV/bin/python" tag_one_by_one.py "$d")
        fi
        start=$(date +%s)
        cd "$B" && "$ENV/bin/mfte" --path "$d/" --parallel_md_tagging True > "$B/$b.log" 2>&1
        status=$?
        echo "$name $b attempt $attempt: exit $status, $(( ($(date +%s) - start) / 60 )) min, $(ls "${d}_MFTE/MFTE_Tagged" 2>/dev/null | wc -l)/$(ls "$d" | wc -l) tagged"
        [ $status -eq 0 ] && [ -f "${d}_MFTE/Statistics/counts_raw.csv" ] && break
    done
    if [ -f "${d}_MFTE/Statistics/counts_raw.csv" ]; then stats+=("${d}_MFTE/Statistics"); else echo "$b FAILED"; tail -20 "$B/$b.log"; fi
done
if [ ${#stats[@]} -eq "$i" ]; then
    rm -rf "$OUT/$name"; mkdir -p "$OUT/$name/MFTE_Tagged" "$OUT/$name/logs"
    python3 "$HERE/split_and_aggregate.py" merge "$OUT/$name/Statistics" "${stats[@]}"
    for d in "$B"/b??; do cp "${d}_MFTE/MFTE_Tagged/"* "$OUT/$name/MFTE_Tagged/"; done
    cp "$B"/b??.log "$OUT/$name/logs/"
    echo "merged $i batches into $OUT/$name/Statistics"
else
    echo "not merged: ${#stats[@]} of $i batches finished; rerun this script to resume"
fi
echo "batch run done in $(( ($(date +%s) - start_all) / 60 )) min"
