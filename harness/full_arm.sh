#!/usr/bin/env bash
# cm_full arm on the 9B (already loaded), then the 4B, while the queue is held.
PY=".venv/bin/python -W ignore"; export CONC=96
while pgrep -f 'run.py Qwen3.5-9B (len_gen|grid)' >/dev/null || pgrep -f 'run.py Qwen3.5-9B .*commit_gen' >/dev/null; do sleep 3; done
$PY harness/run.py Qwen3.5-9B commit_grid
SKIP_HOLD=1 harness/serve.sh skt-model 8201 Qwen3.5-4B 0.30 24576 --max-num-seqs 128 --reasoning-parser qwen3 --enable-auto-tool-choice --tool-call-parser qwen3_coder && $PY harness/run.py Qwen3.5-4B commit_grid
rm -f $HOME/.cache/skt.hold
for m in Qwen3.5-9B Qwen3.5-4B; do while pgrep -f "run.py $m judge" >/dev/null; do sleep 3; done; $PY harness/run.py $m judge links; done; echo "FULL ARM JUDGED"
