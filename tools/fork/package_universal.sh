#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (c) 2026 EA1NK
# Build the all-in-one image (tools/build_current.py --universal: the EU image with P25 kept) from the committed HEAD
# and package it for the web flasher: build/release-local/universal/rfoundry-dm32-<date>-<sha8>-universal.bin, its
# .json manifest and SHA256SUMS. The previous pair is removed; the other images stay. The checksums and the modes in
# the manifest are checked: TETRA and P25 in, the rest as the normal image. Experimental: the flash is nearly full, so
# a later change may not fit; the build then fails and this script exits 1 (the release workflow goes on without it).
#
#   sh tools/fork/package_universal.sh
set -u
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
LOGS="$ROOT/build/logs"
OUT="$ROOT/build/release-local/universal"
mkdir -p "$LOGS" "$OUT"
export PATH="$ROOT/toolchain/bin:$PATH"
cd "$ROOT"

if [ -n "$(git status --porcelain --untracked-files=no)" ]; then
	echo "uncommitted changes: commit first, the image is named after HEAD" >&2
	exit 1
fi
PIN=$(python3 -c "import sys; sys.path.insert(0, 'tools'); import build_current; print(build_current.PIN)")
if [ -d build/universal/.git ]; then
	git -C build/universal reset -q --hard "$PIN"
fi
# Call graphs (.ci) left from a build with other options would be merged into stack-check's
rm -rf build/universal/build/dm32
python3 tools/build_current.py --universal --jobs 8 > "$LOGS/package-universal-build.log" 2>&1 || {
	echo "firmware build failed (see $LOGS/package-universal-build.log)" >&2
	tail -15 "$LOGS/package-universal-build.log" >&2
	exit 1
}
grep -E "FLASH:|RAM:|^image|stack check dm32: every" "$LOGS/package-universal-build.log"

SHA=$(git rev-parse HEAD)
VERSION="$(date +%Y.%m.%d)-$(echo "$SHA" | cut -c1-8)-universal"
NEW="$OUT/new"
rm -rf "$NEW"
mkdir -p "$NEW"
git -C build/universal fetch -q --depth=1 "$ROOT" "$SHA"
(cd build/universal && MAKEFLAGS="CROSS=$ROOT/toolchain/bin/csky-elf- CONFIG_M17=y CONFIG_MDC1200=y CONFIG_P25=y \
	CONFIG_TETRA=y CONFIG_SATELLITE_TLE=n CONFIG_SMART_NAV=y CONFIG_NXDN_STATUS=y" python3 tools/release.py --board dm32 --version "$VERSION" --git "$SHA" \
	--bin build/dm32/rfoundry_dm32.bin --out "$NEW") > "$LOGS/package-universal-release.log" 2>&1 || {
	echo "packaging failed (see $LOGS/package-universal-release.log)" >&2
	exit 1
}

# Checked where it was made: a pair that fails its checksums or its modes never replaces the published one
cd "$NEW"
shasum -a 256 -c SHA256SUMS || { echo "checksums do not match" >&2; exit 1; }
python3 - "rfoundry-dm32-$VERSION.json" <<'PY'
import json, sys
d = json.load(open(sys.argv[1]))
on, off = set(d['features'].split(',')), set(d['off'].split(','))
need = {'DMR', 'TETRA', 'P25', 'NXDN', 'YSF', 'M17', 'DSTAR', 'MDC1200', 'MONITOR_SCAN', 'CW', 'BCAST_FM', 'UI_KAWAII', 'APRS',
        'GPS_SKY', 'SMART_NAV', 'NXDN_STATUS'}
missing = sorted((need - on) | (need & off))
sat = 'SATELLITE_TLE' in on
print('version', d['version'], '| missing features:', missing or 'none', '| satellites left out:', 'no' if sat else 'yes')
sys.exit(1 if missing or sat else 0)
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
