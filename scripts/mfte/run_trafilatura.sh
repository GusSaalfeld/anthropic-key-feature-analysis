#!/bin/bash
# Check D (analysis/2-supporting/peer-labs/prespecified-checks.md, D): MFTE on the Trafilatura re-extractions, so the MFTE-only theme features
# (lexical density, imperatives, verb measures, activity-verb share) can be tested too.
# Copies corpus/extraction-check/trafilatura/<lab>/*.txt to ~/mfte_run/traf_<lab>/ and runs run_batches.sh on each (long texts
# split into parts, batches of 150 files, as for the main corpora). Output: corpus/tagger-output/mfte/traf_<lab>/,
# under its own name so it can never be mistaken for the main corpora's MFTE output.
# Usage:  wsl.exe -e bash ".../scripts/mfte/run_trafilatura.sh"
set -uo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"     # the repository root (this script is in scripts/mfte/)
HERE="$ROOT/scripts/mfte"; RUN="$HOME/mfte_run"
for lab in anthropic deepmind openai; do
    name="traf_$lab"
    rm -rf "$RUN/$name" "$RUN/${name}_batches" "$RUN/${name}_parts"; mkdir -p "$RUN/$name"
    find "$ROOT/corpus/extraction-check/trafilatura/$lab" -maxdepth 1 -name '*.txt' -exec cp {} "$RUN/$name/" \;
    echo "$name: $(ls "$RUN/$name" | wc -l) texts staged"
    bash "$HERE/run_batches.sh" "$name" 150
done
echo "all done"
