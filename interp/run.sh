#!/usr/bin/env bash
# run.sh <model> <stage...> [options]      e.g. interp/run.sh Qwen3.5-4B all
# TEST=1 interp/run.sh Qwen3.5-4B          CPU tests with a tiny random model, no GPU
# Reads the repo and the models read-only; writes only results/interp. Refuses to start on the GPU if memory is short, so it can't crash the queue.
set -e
R=$(cd "$(dirname "$0")/.." && pwd); M=$HOME/models/skeleton-key-test; O=${OUT:-$R/results/interp}; mkdir -p "$O" "$R/results/interp"
[ -e "$O/.gitignore" ] || printf '*.npz\n' > "$O/.gitignore"
A=(--rm --name "skt-interp${TEST:+-test}" --entrypoint python3 --user "$(id -u):$(id -g)" -e HOME=/h -e USER=interp -e HF_HOME=/tmp/hf -e HF_HUB_OFFLINE=1 -e TRANSFORMERS_OFFLINE=1 -e PYTHONDONTWRITEBYTECODE=1 -e INTERP_GPU_FRAC -e INTERP_TOKENS
   -v "$M:/h/models/skeleton-key-test:ro" -v "$R:/repo:ro" -v "$O:/repo/results/interp" -w /tmp)
if [ -n "$TEST" ]; then
  C=(--memory 3g --memory-swap 3g --cpus 4 -e OMP_NUM_THREADS=4 -e CUDA_VISIBLE_DEVICES=)
  [ "$TEST" = stages ] && exec docker run "${A[@]}" "${C[@]}" vllm/vllm-openai:nightly /repo/interp/run_interp.py "$@" --tiny
  exec docker run "${A[@]}" "${C[@]}" vllm/vllm-openai:nightly /repo/interp/test_tiny.py "$@"
fi
FREE=$(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo); NEED=${NEED_GB:-30}
[ "$FREE" -ge "$NEED" ] || { echo "only $FREE GB available, want $NEED; not starting"; exit 1; }
harness/dropcache.sh || true
exec docker run "${A[@]}" --gpus all --ipc=host vllm/vllm-openai:nightly /repo/interp/run_interp.py "$@"
