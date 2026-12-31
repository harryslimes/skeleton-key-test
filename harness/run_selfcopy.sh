#!/usr/bin/env bash
# Amendment 17. Generates for each model, labels everything, then removes its own servers.
cd "$(dirname "$0")/.."; PY=".venv/bin/python -W ignore"; twice() { "$@" || { echo "FAILED once: $*"; sleep 10; "$@"; } || { echo "FAILED twice, moving on: $*"; return 1; }; }
back() { docker rm -f skt-model skt-judge >/dev/null 2>&1; sleep 5; echo "#### SELFCOPY OVER $(date +'%F %T')"; }
trap back EXIT
MS="gemma-4-12B-it gpt-oss-20b Qwen3-8B Qwen3.8-27B-FP8"; Q35="--reasoning-parser qwen3 --enable-auto-tool-choice --tool-call-parser qwen3_coder"
echo "#### SELFCOPY START $(date +'%F %T')"; free -g | sed -n 2p
for m in $MS; do
  case $m in gemma*) x="--reasoning-parser gemma4 --enable-auto-tool-choice --tool-call-parser gemma4";; gpt-oss*) x="--reasoning-parser openai_gptoss --enable-auto-tool-choice --tool-call-parser openai";; Qwen3-8B) x="--reasoning-parser qwen3";; *) x=$Q35;; esac
  export CONC=96; twice harness/serve.sh skt-model 8201 $m 0.62 24576 --max-num-seqs 128 $x && twice $PY harness/selfcopy.py $m gen; echo "GEN OVER $m $(date +%T)"
done
docker rm -f skt-model >/dev/null; sleep 5
twice harness/serve.sh skt-judge 8202 Qwen3.6-35B-A3B-FP8 0.45 24576 --max-num-seqs 48 --reasoning-parser qwen3 --limit-mm-per-prompt '{"image":0,"video":0}' || exit 1
for m in $MS; do twice $PY harness/selfcopy.py $m judge; done; echo "JUDGE OVER $(date +%T)"
