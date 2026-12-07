#!/bin/bash
# MFTE trial, step 2b: re-run the corpora that ran out of memory, with long texts split into parts (see
# split_and_aggregate.py). Usage:  wsl.exe -e bash ".../scripts/mfte/run_split.sh" papers anthropic ...
set -uo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"     # the repository root (this script is in scripts/mfte/)
HERE="$ROOT/scripts/mfte"; OUT="$ROOT/corpus/tagger-output/mfte"; ENV="$HOME/mfte-env"; RUN="$HOME/mfte_run"
for name in "$@"; do
    rm -rf "$RUN/${name}_parts" "$RUN/${name}_parts_MFTE"
    python3 "$HERE/split_and_aggregate.py" split "$RUN/$name" "$RUN/${name}_parts"
    start=$(date +%s)
    cd "$RUN" && "$ENV/bin/mfte" --path "$RUN/${name}_parts/" --parallel_md_tagging True > "$RUN/${name}_parts.log" 2>&1
    status=$?; end=$(date +%s)
    echo "$name (split): MFTE exit $status, $(( (end - start) / 60 )) min, $(ls "$RUN/${name}_parts_MFTE/MFTE_Tagged" 2>/dev/null | wc -l) tagged parts"
    if [ $status -eq 0 ] && [ -f "$RUN/${name}_parts_MFTE/Statistics/counts_raw.csv" ]; then
        rm -rf "$OUT/$name"; mkdir -p "$OUT/$name"
        python3 "$HERE/split_and_aggregate.py" aggregate "$RUN/${name}_parts_MFTE/Statistics" "$OUT/$name/Statistics"
        cp -r "$RUN/${name}_parts_MFTE/MFTE_Tagged" "$OUT/$name/"; cp "$RUN/${name}_parts.log" "$OUT/$name/mfte.log"
    else
        tail -20 "$RUN/${name}_parts.log"
    fi
done
echo "split runs done"
