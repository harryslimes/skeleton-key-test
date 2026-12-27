#!/usr/bin/env bash
# The interpretability work left over from round 1, once round 2 is done: the 4B's last stages, then the 9B without the slowest one.
while systemctl --user is-active -q skt-2x2; do sleep 20; done
go() { log=$1; shift; until interp/run.sh "$@" > $log 2>&1; do grep -q "not starting" $log || { echo "STOPPED $*" >> $log; return; }; sleep 60; done; }
go results/interp/run_4b_c.log Qwen3.5-4B probe selfother
go results/interp/run_4b_d.log Qwen3.5-4B block --items 10
go results/interp/run_9b.log Qwen3.5-9B selfcheck directions capture project swaps
echo CHAIN2 DONE >> results/interp/run_9b.log
