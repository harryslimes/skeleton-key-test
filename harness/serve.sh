#!/usr/bin/env bash
# serve.sh <container> <port> <model-folder> <gpu-fraction> <max-len> [extra vllm args]   Serves one model with vLLM in docker, localhost only.
set -e
N=$1 P=$2 M=$3 F=$4 L=$5; shift 5
while [ "$N" = skt-model ] && [ -z "$SKIP_HOLD" ] && [ -e "$HOME/.cache/skt.hold" ]; do sleep 3; done   # let extra stages finish on the loaded model
docker logs "$N" > "/tmp/$N.$(date +%H%M).log" 2>&1 || true
for k in $(seq 1 60); do docker inspect "$N" >/dev/null 2>&1 || break; docker rm -f "$N" >/dev/null 2>&1 || true; sleep 2; done   # wait until it is really gone
"$(dirname "$0")/dropcache.sh" || true   # see dropcache.sh
V=(); case $M in gemma-4*) V=(-v "$(cd "$(dirname "$0")" && pwd)/patches/gemma4_unified.py:/usr/local/lib/python3.12/dist-packages/vllm/model_executor/models/gemma4_unified.py:ro");; esac
docker run "${V[@]}" -d --name "$N" --gpus all --ipc=host -e VLLM_SYSTEM_START_DATE=2026-12-24 -e TIKTOKEN_ENCODINGS_BASE=/models/_tiktoken -e VLLM_USE_DEEP_GEMM=0 -e VLLM_MOE_USE_DEEP_GEMM=0 -p 127.0.0.1:$P:8000 -v $HOME/models/skeleton-key-test:/models:ro -v $HOME/models/skeleton-key-test:$HOME/models/skeleton-key-test:ro vllm/vllm-openai:nightly \
  --model "/models/$M" --served-model-name "$M" --gpu-memory-utilization "$F" --max-model-len "$L" --enable-prefix-caching "$@" >/dev/null
for i in $(seq 1 240); do curl -sf localhost:$P/health >/dev/null && { echo "$M up on $P after $((i*5))s"; exit 0; }
  [ "$(docker inspect -f '{{.State.Running}}' "$N")" = true ] || { echo "$M died"; docker logs --tail 25 "$N" 2>&1 | cut -c1-300; exit 1; }; sleep 5; done; echo timeout; exit 1
