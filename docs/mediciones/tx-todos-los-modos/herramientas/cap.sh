#!/bin/sh
# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 EA1NK
# cap.sh NAME FREQ_HZ KEYCMD...   (captures 6 s at 2 MS/s tuned 100 kHz below FREQ while KEYCMD keys the radio)
S=${OUT:-.}	# where the captures go (OUT, else the current folder)
N=$1; F=$2; shift 2
L=${LNA:-16}; G=${VGA:-18}
hackrf_transfer -r $S/$N.iq -f $((F-${OFF:-100000})) -s ${FS:-2000000} -a 0 -l $L -g $G -n $(( ${FS:-2000000}*6 )) > $S/$N.hrf.log 2>&1 &
H=$!
sleep 1
"$@"
wait $H
tail -1 $S/$N.hrf.log
