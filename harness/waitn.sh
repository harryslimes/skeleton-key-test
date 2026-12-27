#!/usr/bin/env bash
# waitn.sh <line>: return when a DONE/FAILED/died line appears after that line of the run log, or nothing is driving the queue any more
until tail -n +$(($1+1)) results/run_all.log | grep -qE '#### DONE|FAILED|died'; do systemctl --user is-active skt-queue2 >/dev/null || { sleep 20; systemctl --user is-active skt-queue2 >/dev/null || { echo "QUEUE GONE"; break; }; }; sleep 10; done
date; wc -l < results/run_all.log; grep -nE '####|FAILED|refused_of|[1-9][0-9]* errors' results/run_all.log | tail -14 | cut -c1-240
