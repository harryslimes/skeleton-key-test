#!/usr/bin/env bash
# Round 2, unattended. Waits for the memory handover: a go file, or 60 minutes with port 8210 quiet and memory free.
cd "$(dirname "$0")/.."; PY=".venv/bin/python -W ignore"; say() { echo "#### $* $(date +'%F %T')"; }
JARGS=(--max-num-seqs 48 --reasoning-parser qwen3 --limit-mm-per-prompt '{"image":0,"video":0}'); Q35=(--max-num-seqs 128 --reasoning-parser qwen3 --enable-auto-tool-choice --tool-call-parser qwen3_coder)
twice() { "$@" || { say "FAILED once, retrying: $*"; sleep 20; "$@"; } || { say "FAILED twice, moving on: $*"; return 1; }; }
judge() { harness/serve.sh skt-judge 8202 Qwen3.6-35B-A3B-FP8 0.38 16384 "${JARGS[@]}"; }
solo_judge() { docker rm -f skt-model >/dev/null 2>&1; sleep 5; twice judge; }
solo_model() { docker rm -f skt-judge >/dev/null 2>&1; sleep 5; twice harness/serve.sh skt-model 8201 $1 0.68 24576 "${Q35[@]}"; }
r1() { twice $PY harness/run.py "$@"; }; r2() { twice $PY harness/round2.py "$@"; }
# Restarted 26 Dec 19:05 from the Qwen3.8 grid with a larger cache and fewer chats at once; finished rows are kept, seeds and sampling unchanged.
export CONC=56
A=Qwen3.8-27B-FP8 B=Qwen3.5-27B-FP8; export R2_ITEMS=30 R2_DRAWS=4 R2_ONLY_NEW=1
solo_model $A && { r1 $A grid; r2 $A grid1 arms ends; }
solo_judge && { r1 $A judge links doubt; r2 $A judge; }; say DONE ROUND2 $A
solo_model $B && r2 $B grid1
solo_judge && r2 $B judge; say DONE ROUND2 $B
docker rm -f skt-model skt-judge; say ROUND2 ALL DONE
