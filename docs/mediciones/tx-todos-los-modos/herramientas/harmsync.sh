#!/bin/sh
# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 EA1NK
D=${BENCH:-.}
for r in 1 2 3 4; do
  ($D/d ptt --seconds 9 >/dev/null 2>&1 &)
  sleep 0.8
  for c in "F 433475000 0 10" "H2a 866950000 16 20" "H2b 866950000 24 20" "H3a 1300425000 16 20" "H3b 1300425000 24 20"; do
    set -- $c
    hackrf_transfer -r $D/harm/DM32_${1}_$r.iq -f $(($2-100000)) -s 2000000 -a 0 -l $3 -g $4 -n 2400000 >/dev/null 2>&1
  done
  sleep 2
done
