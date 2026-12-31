#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (c) 2026 EA1NK
# Build the EU image (tools/build_current.py --eu: TETRA receive in place of P25) from the committed HEAD and package it
# for the web flasher ("Use my own firmware build"): build/release-local/eu/rfoundry-dm32-<date>-<sha8>-eu.bin, its
# .json manifest and SHA256SUMS. The previous EU pair is removed; the normal image in build/release-local stays. The
# checksums and the modes in the manifest are checked: TETRA in, P25 out, the rest as the normal image.
#
#   sh tools/fork/package_eu.sh
set -u
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
LOGS="$ROOT/build/logs"
OUT="$ROOT/build/release-local/eu"
mkdir -p "$LOGS" "$OUT"
export PATH="$ROOT/toolchain/bin:$PATH"
cd "$ROOT"

if [ -n "$(git status --porcelain --untracked-files=no)" ]; then
	echo "uncommitted changes: commit first, the image is named after HEAD" >&2
	exit 1
fi
PIN=$(python3 -c "import sys; sys.path.insert(0, 'tools'); import build_current; print(build_current.PIN)")
if [ -d build/eu/.git ]; then
	git -C build/eu reset -q --hard "$PIN"
fi
# Call graphs (.ci) left from a build with other options would be merged into stack-check's
rm -rf build/eu/build/dm32
python3 tools/build_current.py --eu --jobs 8 > "$LOGS/package-eu-build.log" 2>&1 || {
	echo "firmware build failed (see $LOGS/package-eu-build.log)" >&2
	tail -15 "$LOGS/package-eu-build.log" >&2
	exit 1
}
grep -E "FLASH:|RAM:|^image|stack check dm32: every" "$LOGS/package-eu-build.log"

SHA=$(git rev-parse HEAD)
VERSION="$(date +%Y.%m.%d)-$(echo "$SHA" | cut -c1-8)-eu"
NEW="$OUT/new"
rm -rf "$NEW"
mkdir -p "$NEW"
git -C build/eu fetch -q --depth=1 "$ROOT" "$SHA"
(cd build/eu && MAKEFLAGS="CROSS=$ROOT/toolchain/bin/csky-elf- CONFIG_M17=y CONFIG_MDC1200=y CONFIG_P25=n \
	CONFIG_TETRA=y CONFIG_SATELLITE_TLE=n CONFIG_SMART_NAV=y CONFIG_NXDN_STATUS=y" python3 tools/release.py --board dm32 --version "$VERSION" --git "$SHA" \
	--bin build/dm32/rfoundry_dm32.bin --out "$NEW") > "$LOGS/package-eu-release.log" 2>&1 || {
	echo "packaging failed (see $LOGS/package-eu-release.log)" >&2
	exit 1
}

# Checked where it was made: a pair that fails its checksums or its modes never replaces the published one
cd "$NEW"
shasum -a 256 -c SHA256SUMS || { echo "checksums do not match" >&2; exit 1; }
python3 - "rfoundry-dm32-$VERSION.json" <<'PY'
import json, sys
d = json.load(open(sys.argv[1]))
on, off = set(d['features'].split(',')), set(d['off'].split(','))
need = {'DMR', 'TETRA', 'NXDN', 'YSF', 'M17', 'DSTAR', 'MDC1200', 'MONITOR_SCAN', 'CW', 'BCAST_FM', 'UI_KAWAII', 'APRS',
        'GPS_SKY', 'SMART_NAV', 'NXDN_STATUS'}
missing = sorted((need - on) | (need & off))
p25 = 'P25' in on
sat = 'SATELLITE_TLE' in on
print('version', d['version'], '| missing features:', missing or 'none', '| P25 left out:', 'no' if p25 else 'yes',
      '| satellites left out:', 'no' if sat else 'yes')
sys.exit(1 if missing or p25 or sat else 0)
PY
if [ $? -ne 0 ]; then
	echo "the image does not have the modes it should" >&2
	exit 1
fi
cd "$ROOT"
rm -f "$OUT"/rfoundry-dm32-*.bin "$OUT"/rfoundry-dm32-*.json "$OUT"/SHA256SUMS
mv "$NEW"/* "$OUT"/
rmdir "$NEW"
echo "$OUT/rfoundry-dm32-$VERSION.json"
echo "$OUT/rfoundry-dm32-$VERSION.bin"
