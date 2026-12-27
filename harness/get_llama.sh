#!/usr/bin/env bash
# Official gated repo; retry every 5 min for up to an hour while the licence clears.
for i in $(seq 1 13); do r=$("$(dirname "$0")/download.sh" meta-llama/Llama-3.1-8B-Instruct); echo "$(date +%T) $r"; [[ $r == OK* ]] && exit 0; grep -oE '403|401|awaiting|gated' ~/models/skeleton-key-test/Llama-3.1-8B-Instruct.err | sort | uniq -c; sleep 300; done; exit 1
