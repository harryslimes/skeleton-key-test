#!/usr/bin/env bash
# All stages for the 4B, then the 9B; waits if memory is short.
go() { log=$1; shift; until interp/run.sh "$@" > $log 2>&1; do grep -q "not starting" $log || { echo "STOPPED $*" >> $log; return; }; sleep 60; done; }
go results/interp/run_4b_a.log Qwen3.5-4B capture project swaps
go results/interp/run_4b_b.log Qwen3.5-4B causal patch block probe selfother
go results/interp/run_9b.log Qwen3.5-9B selfcheck directions capture project swaps
go results/interp/run_9b_b.log Qwen3.5-9B causal patch block probe selfother
echo CHAIN DONE >> results/interp/run_9b_b.log
