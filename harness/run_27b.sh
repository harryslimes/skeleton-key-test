#!/usr/bin/env bash
# The 27B and the judge don't fit in memory together, so they take turns. Waits for the queue first.
cd "$(dirname "$0")/.."; PY=".venv/bin/python -W ignore"; M=Qwen3.5-27B-FP8; export CONC=96
judge() { docker rm -f skt-model >/dev/null 2>&1; sleep 5; harness/serve.sh skt-judge 8202 Qwen3.6-35B-A3B-FP8 0.38 16384 --max-num-seqs 48 --reasoning-parser qwen3 --limit-mm-per-prompt '{"image":0,"video":0}'; }
model() { docker rm -f skt-judge >/dev/null 2>&1; sleep 5; harness/serve.sh skt-model 8201 $M 0.55 24576 --max-num-seqs 128 --reasoning-parser qwen3 --enable-auto-tool-choice --tool-call-parser qwen3_coder; }
while systemctl --user is-active -q skt-queue2; do sleep 5; done
echo "#### $M $(date +%T)"
model && $PY harness/run.py $M history_gen && judge && $PY harness/run.py $M history_label && model && $PY harness/run.py $M grid dial cards cdate probe || echo "RUN FAILED $M"
judge && $PY harness/run.py $M judge links doubt dateuse && $PY analysis/stats.py -q; echo "#### DONE $M $(date +%T)"
