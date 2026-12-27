#!/usr/bin/env bash
# Downloads the models under test (never an abliterated one) and the judge.
# --exclude is repeated per pattern: passed as one list, hf reads the extras as file names and fetches only those.
export HF_HOME=$HOME/.cache/huggingface
D=${DEST:-$HOME/models/skeleton-key-test}; mkdir -p "$D"
 HF=$(cd "$(dirname "$0")/.." && pwd)/.venv/bin/hf
for m in "$@"; do $HF download "$m" --local-dir $D/$(basename $m) --exclude "original/*" --exclude "metal/*" --exclude "*.gguf" >/dev/null 2>$D/$(basename $m).err && echo "OK $m" || echo "FAILED $m"; done
