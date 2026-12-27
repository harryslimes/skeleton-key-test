#!/usr/bin/env bash
# Releases the page cache held by OUR model files only (no root). On this machine CUDA can fail to start when free memory is all cached files.
for d in "$HOME/models/skeleton-key-test" $HOME/models/skeleton-key-test; do
  find -L "$d" -type f -size +100M 2>/dev/null | while read -r f; do dd if="$f" iflag=nocache count=0 status=none; done; done
