#!/bin/bash
# MFTE trial, step 1: a separate Python environment in WSL (~/mfte-env), the Stanza English models, and a
# 5-text pilot to check that it runs and how fast. Nothing here touches the main analysis.
# Run from Windows:  wsl.exe -e bash "<project folder as /mnt/c/...>/scripts/mfte/setup_and_pilot.sh"
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
ENV="$HOME/mfte-env"
RUN="$HOME/mfte_run"

[ -d "$ENV" ] || python3 -m venv "$ENV"
"$ENV/bin/pip" install --quiet --upgrade pip
"$ENV/bin/pip" install --quiet torch --index-url https://download.pytorch.org/whl/cpu   # CPU-only build (no GPU here)
"$ENV/bin/pip" install --quiet "MFTE==1.6.0.2"                                         # the version whose source was read
"$ENV/bin/python" -c "import stanza; stanza.download('en', processors='tokenize,pos', verbose=False)"
"$ENV/bin/pip" freeze > "$HERE/environment.txt"
echo "installed: $("$ENV/bin/python" --version), $(grep -i -E '^(mfte|stanza|torch)==' "$HERE/environment.txt" | tr '\n' ' ')"

rm -rf "$RUN/pilot" "$RUN/pilot_MFTE"; mkdir -p "$RUN/pilot"
ls "$ROOT/corpus/anthropic-2025-26/txt/alignment/"*.txt | head -5 | while read -r f; do cp "$f" "$RUN/pilot/"; done
words=$(cat "$RUN/pilot/"*.txt | wc -w)
cd "$RUN"
start=$(date +%s)
"$ENV/bin/mfte" --path "$RUN/pilot/" --parallel_md_tagging True > "$RUN/pilot.log" 2>&1
end=$(date +%s)
echo "pilot: 5 texts, $words words, $((end - start)) seconds"
ls "$RUN/pilot_MFTE/Statistics/"
head -c 600 "$RUN/pilot_MFTE/Statistics/counts_raw.csv"; echo
