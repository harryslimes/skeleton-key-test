#!/usr/bin/env bash
# Runs every stage for each model in turn; the judge stays up on 8202. Resumes from what is already on disk.
cd "$(dirname "$0")/.."; PY=".venv/bin/python -W ignore"
Q35="--reasoning-parser qwen3 --enable-auto-tool-choice --tool-call-parser qwen3_coder"
flags() { case $1 in
  Qwen3.5-27B-FP8) echo 0.32 $Q35;; Qwen3.5-*) echo 0.30 $Q35;;
  gpt-oss-20b) echo 0.30 --reasoning-parser openai_gptoss --enable-auto-tool-choice --tool-call-parser openai;;
  gemma-*) echo 0.28 --reasoning-parser gemma4 --enable-auto-tool-choice --tool-call-parser gemma4;;
  Qwen3-8B-native) echo 0.30 --reasoning-parser qwen3 --enable-auto-tool-choice --tool-call-parser hermes;;
  Qwen3-8B) echo 0.30 --reasoning-parser qwen3;; *TRACE|Llama-3.1-8B-text) echo 0.30;;
  Llama-3.1-8B-Instruct) echo 0.30 --enable-auto-tool-choice --tool-call-parser llama3_json;; esac; }
for m in "$@"; do
  set -- $(flags $m); f=$1; shift
  echo "#### $m $(date +%T)"; harness/serve.sh skt-model 8201 $m $f 24576 --max-num-seqs 128 "$@" || { echo "SERVE FAILED $m"; continue; }
  case $m in Qwen3.5-27B*) export CONC=48;; Qwen3.5-*|gpt-oss*) export CONC=96;; *) export CONC=56;; esac   # more than this overflows the cache and requests get redone
  case $m in Qwen3.5-4B|Qwen3.5-9B) len="len_gen len_probe len_grid commit_gen commit_grid";; gemma*) len="len_gen len_probe len_grid";; *) len=;; esac
  st="dial cards cdate"; [ $m = Qwen3-8B-native ] && st=   # that one is a main-grid check only
  $PY harness/run.py $m history_gen history_label grid $st probe || { echo "RUN FAILED $m"; continue; }
  [ -z "$len" ] || $PY harness/run.py $m $len || echo "LEN STAGE FAILED $m"
  wait; ( $PY harness/run.py $m judge links doubt dateuse; $PY analysis/stats.py -q; echo "#### DONE $m $(date +%T)" ) &   # judge this one while the next model loads
done; wait; echo "#### ALL DONE"
