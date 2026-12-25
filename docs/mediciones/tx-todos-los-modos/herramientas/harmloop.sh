#!/bin/sh
# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 EA1NK
# harmloop.sh TAG SECONDS: captures in a loop (1.2 s each) at the fundamental, H2 and H3, two gains each, for SECONDS
D=${BENCH:-.}/harm
T=$1; END=$(( $(date +%s) + $2 )); r=0
while [ $(date +%s) -lt $END ]; do
  r=$((r+1))
  for c in "F 433475000 0 10" "H2a 866950000 16 20" "H2b 866950000 24 20" "H3a 1300425000 16 20" "H3b 1300425000 24 20"; do
    set -- $c
    hackrf_transfer -r $D/${T}_${1}_$r.iq -f $(($2-100000)) -s 2000000 -a 0 -l $3 -g $4 -n 2400000 >/dev/null 2>&1
  done
done
echo "rondas $r"
