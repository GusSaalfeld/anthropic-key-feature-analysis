#!/bin/bash
# MFTE trial, step 2: tag all six corpora with MFTE 1.6.0.2 (extended tagset, Stanza POS tagging on CPU) and copy
# the results to MFTE results/output/<corpus>/. Works on copies in WSL (~/mfte_run); the corpus folders are
# only read. Run after setup_and_pilot.sh:
#   wsl.exe -e bash "<project folder as /mnt/c/...>/MFTE results/run_all.sh"
set -uo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"        # the project folder (this script is in "MFTE results")
EARLIER="$ROOT/corpus 2024-25"
OUT="$ROOT/MFTE results/output"
ENV="$HOME/mfte-env"
RUN="$HOME/mfte_run"
mkdir -p "$RUN" "$OUT"

stage () {   # stage <name> <source folder>... : copies the top-level .txt files of each folder
    local name=$1; shift
    rm -rf "$RUN/$name"; mkdir -p "$RUN/$name"
    for d in "$@"; do find "$d" -maxdepth 1 -name '*.txt' -exec cp {} "$RUN/$name/" \; ; done
    echo "$name: $(ls "$RUN/$name" | wc -l) texts, $(cat "$RUN/$name/"*.txt | wc -w) words"
}
stage deepmind "$ROOT/comparison/deepmind/txt"
stage papers "$ROOT/comparison/papers/txt"
stage anthropic "$ROOT/txt/alignment" "$ROOT/txt/economics" "$ROOT/txt/frontier red team" "$ROOT/txt/interpretability" \
                "$ROOT/txt/societal impacts" "$ROOT/txt/science" "$ROOT/txt/engineering"
stage anthropic_2024_25 "$EARLIER/txt"
stage micusp "$ROOT/comparison/micusp"
stage spr "$ROOT/comparison/eurekalert"

cd "$RUN"
for name in deepmind papers anthropic anthropic_2024_25 micusp spr; do
    if [ -f "$OUT/$name/Statistics/counts_raw.csv" ]; then echo "$name: already done"; continue; fi
    start=$(date +%s)
    "$ENV/bin/mfte" --path "$RUN/$name/" --parallel_md_tagging True > "$RUN/$name.log" 2>&1
    status=$?
    end=$(date +%s)
    echo "$name: MFTE exit $status, $(( (end - start) / 60 )) min $(( (end - start) % 60 )) s, $(ls "$RUN/${name}_MFTE/MFTE_Tagged" 2>/dev/null | wc -l) tagged files"
    if [ $status -eq 0 ] && [ -f "$RUN/${name}_MFTE/Statistics/counts_raw.csv" ]; then
        mkdir -p "$OUT/$name"
        cp -r "$RUN/${name}_MFTE/Statistics" "$RUN/${name}_MFTE/MFTE_Tagged" "$OUT/$name/"
        cp "$RUN/$name.log" "$OUT/$name/mfte.log"
    else
        tail -20 "$RUN/$name.log"
    fi
done
echo "all done"
