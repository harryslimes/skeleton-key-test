#!/usr/bin/env bash
# Finish Qwen3-8B on the loaded server one stage at a time, then start one queue with every stage for the rest.
until grep -A99 '== Qwen3-8B grid' results/run_all.log | grep -q 'transcripts.jsonl:'; do sleep 3; done
pkill -f 'run_all.sh gpt-oss-20b'; pkill -f 'run_all.sh Qwen3.5-9B'; pkill -f 'run.py Qwen3-8B'; sleep 1
CONC=56 .venv/bin/python -W ignore harness/run.py Qwen3-8B dial cards cdate probe >> results/run_all.log 2>&1
rm -f ~/.cache/skt.hold
( .venv/bin/python -W ignore harness/run.py Qwen3-8B judge links doubt dateuse >> results/run_all.log 2>&1; echo "#### DONE Qwen3-8B" >> results/run_all.log ) &
nohup harness/run_all.sh Qwen3-8B-TRACE Llama3.1-8B-TRACE Llama-3.1-8B-Instruct gpt-oss-20b gemma-4-12B-it Qwen3.5-4B Qwen3.5-9B Qwen3.5-27B-FP8 >> results/run_all.log 2>&1 &
