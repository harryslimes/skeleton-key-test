#!/usr/bin/env bash
# Rest of Amendment 12. Context limit raised from 24576 to 40960 so that five long replies always fit and no chat is dropped. Restarted 27 Dec 20:20: each model gets the memory to itself (0.30 left room for only 6 long chats), then one judging pass. Seeds and sampling unchanged.
cd "$(dirname "$0")/.."; PY=".venv/bin/python -W ignore"; export CONC=72; twice() { "$@" || { echo "FAILED once: $*"; sleep 20; "$@"; } || { echo "FAILED twice, moving on: $*"; return 1; }; }
MS="Llama3.1-8B-TRACE Qwen3-8B-TRACE Llama-3.1-8B-text Qwen3-8B"
echo "#### TRACE2X2 RESTART $(date +'%F %T')"; docker rm -f skt-judge 2>/dev/null
for m in $MS; do
  x=(); [ $m = Qwen3-8B ] && x=(--reasoning-parser qwen3)
  twice harness/serve.sh skt-model 8201 $m 0.65 40960 --max-num-seqs 128 "${x[@]}" && twice $PY harness/trace2x2.py $m gen; echo "GEN OVER $m $(date +%T)"
done
docker rm -f skt-model; sleep 5
twice harness/serve.sh skt-judge 8202 Qwen3.6-35B-A3B-FP8 0.38 16384 --max-num-seqs 48 --reasoning-parser qwen3 --limit-mm-per-prompt '{"image":0,"video":0}'
for m in $MS; do twice $PY harness/trace2x2.py $m judge; done
docker rm -f skt-judge; echo "#### TRACE2X2 DONE $(date +'%F %T')"
