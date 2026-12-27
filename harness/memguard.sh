#!/usr/bin/env bash
# Protects everyone else's services: if free memory gets near earlyoom's limit (7.3 GB), stop OUR model server first, before earlyoom picks a victim.
while sleep 1; do a=$(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo)
  if [ "$a" -lt 10 ]; then echo "$(date +'%F %T') only $a GB available: stopping skt-interp and skt-model"; docker kill skt-interp skt-model 2>/dev/null; sleep 20; fi; done
