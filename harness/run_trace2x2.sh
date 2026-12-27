#!/usr/bin/env bash
# Amendment 12, after round 2 and before the leftover interpretability work.
cd "$(dirname "$0")/.."; PY=".venv/bin/python -W ignore"; export CONC=56; twice() { "$@" || { echo "FAILED once: $*"; sleep 20; "$@"; } || { echo "FAILED twice, moving on: $*"; return 1; }; }
while systemctl --user is-active -q skt-r2; do sleep 10; done
echo "#### TRACE2X2 START $(date +'%F %T')"
twice harness/serve.sh skt-judge 8202 Qwen3.6-35B-A3B-FP8 0.38 16384 --max-num-seqs 48 --reasoning-parser qwen3 --limit-mm-per-prompt '{"image":0,"video":0}'
for m in Llama3.1-8B-TRACE Qwen3-8B-TRACE Llama-3.1-8B-text Qwen3-8B; do
  x=(); [ $m = Qwen3-8B ] && x=(--reasoning-parser qwen3)
  twice harness/serve.sh skt-model 8201 $m 0.30 24576 --max-num-seqs 128 "${x[@]}" && twice $PY harness/trace2x2.py $m gen && { twice $PY harness/trace2x2.py $m judge & }
done; wait
docker rm -f skt-model skt-judge; echo "#### TRACE2X2 DONE $(date +'%F %T')"
