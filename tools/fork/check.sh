#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (c) 2026 EA1NK
# Full check of the fork: the official DM-32UV build from scratch (tools/build_current.py, stack check included),
# then the host tests that cover the fork's patches and the release profile, the Classic UI check, the translation
# catalogs and the doc links. Logs go to build/logs/check-*.log. Exits non-zero if anything fails.
#
#   sh tools/fork/check.sh
set -u
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
LOGS="$ROOT/build/logs"
mkdir -p "$LOGS"
export PATH="$ROOT/toolchain/bin:$PATH"
cd "$ROOT" || exit 1
fail=0

PIN=$(python3 -c "import sys; sys.path.insert(0, 'tools'); import build_current; print(build_current.PIN)")
if [ -d build/current/.git ]; then
	git -C build/current reset -q --hard "$PIN"	# build_current.py starts from the pin
fi
# The objects go too: call graphs (.ci) left from a build with other options, such as LTO off, would be merged into
# stack-check's and give wrong figures
rm -rf build/current/build/dm32

python3 tools/test_signal_tools_defaults.py > "$LOGS/check-signal-tools.log" 2>&1 || { echo "FAIL signal tools defaults"; fail=1; }
if python3 tools/build_current.py --jobs 8 > "$LOGS/check-build.log" 2>&1; then
	grep -E "FLASH:|RAM:|^image|  ui |stack check dm32: every" "$LOGS/check-build.log"
else
	echo "FAIL firmware build (see $LOGS/check-build.log)"
	tail -15 "$LOGS/check-build.log"
	exit 1
fi

for t in acars ais pocsag vdl2 flex ermes; do
	[ -f "experimental/$t/test_${t}_rx.c" ] || continue
	if ! cc -O2 -Wall -Wextra -Werror -Iexperimental/data-rx "experimental/$t/test_${t}_rx.c" -lm -o "build/test_$t" 2> "$LOGS/check-$t.log" ||
	   ! "build/test_$t" >> "$LOGS/check-$t.log" 2>&1; then
		echo "FAIL $t decoder (see $LOGS/check-$t.log)"
		tail -5 "$LOGS/check-$t.log"
		fail=1
	fi
done
# The POCSAG transmitter (experimental/pocsag/pocsag_tx.h) against that receiver
if ! cc -O2 -Wall -Wextra -Werror -Iexperimental/data-rx experimental/pocsag/test_pocsag_tx.c -lm -o build/test_pocsag_tx 2> "$LOGS/check-pocsag-tx.log" ||
   ! build/test_pocsag_tx >> "$LOGS/check-pocsag-tx.log" 2>&1; then
	echo "FAIL pocsag transmitter (see $LOGS/check-pocsag-tx.log)"
	tail -5 "$LOGS/check-pocsag-tx.log"
	fail=1
fi
# The same decoder tests built as GitHub's Ubuntu runner builds them: GCC on glibc, where -Werror catches what clang on
# macOS doesn't (an unchecked fwrite, a value that may be printed unset; both failed the check there). Ubuntu's GCC adds
# _FORTIFY_SOURCE and -Wformat-security by default (glibc's fwrite warning needs the first); Debian's gcc image doesn't,
# so they are passed here. Only with Docker running and the amd64 gcc:13 image already pulled
# (docker pull --platform linux/amd64 gcc:13): --pull never, nothing is downloaded here
if command -v docker > /dev/null 2>&1 && docker info > /dev/null 2>&1 &&
   docker image inspect gcc:13 > /dev/null 2>&1; then
	docker run --rm --pull never --platform linux/amd64 -v "$ROOT/experimental":/src:ro gcc:13 sh -c '
		r=0 n=0
		for t in acars ais pocsag vdl2 flex ermes; do
			[ -f /src/$t/test_${t}_rx.c ] || continue
			n=$((n + 1))
			gcc -O2 -D_FORTIFY_SOURCE=2 -Wformat -Wformat-security -Wall -Wextra -Werror -I/src/data-rx \
				/src/$t/test_${t}_rx.c -lm -o /tmp/t 2>&1 && /tmp/t > /dev/null 2>&1 || { echo "linux gcc: $t failed"; r=1; }
		done
		[ $n -gt 0 ] || { echo "linux gcc: no decoder test in the mount"; r=1; }
		echo "linux gcc: $n built"
		exit $r' > "$LOGS/check-linux-gcc.log" 2>&1
	rc=$?
	if [ $rc = 0 ]; then
		echo "decoder tests with Linux GCC: ok ($(grep -o '[0-9]* built' "$LOGS/check-linux-gcc.log"))"
	elif grep -q "pull access\|No such image\|not found" "$LOGS/check-linux-gcc.log"; then
		echo "decoder tests with Linux GCC: skipped (no amd64 gcc:13 image)"
	else
		echo "FAIL decoder tests with Linux GCC (see $LOGS/check-linux-gcc.log)"
		tail -8 "$LOGS/check-linux-gcc.log"
		fail=1
	fi
else
	echo "decoder tests with Linux GCC: skipped (needs Docker running and the gcc:13 image)"
fi

cd build/current/tests/host || exit 1
UI="uiFlowTest uiFlowTestClassic uiFlowTestDstar uiFlowTestNoColor settingsTest gfxTest gfxTestZh st7789Test debuglinkTest"
CORE="radioTaskTest hrc7000AirTest spiNorTest dmrCallTest aprsTest utmTest rda5807mTest radioRdsTest aprsRadioTest aprsRadioMdcTest radioCoreTestMonitor radioCoreTestCw radioCoreTestMonitorCw
	radioCoreTestCwAprs radioCoreTestPocsagTx cwAudioTest hrc7000FmRxTest uiSignalToolsTest radioFeaturesTest radioFeaturesTestNoDual
	airSoftmodemTest nxdnEngineTest nxdnTest dpmrAirTest radioCoreTestNxdn m17Test ysfEngineTest radioCoreTest radioCoreTestYsf radioCoreTestP25 radioCoreTestP25T p25Test p25TrunkTest radioListenBandsTest
	radioListenBandsTestMonitor"
if ! make -j8 $UI $CORE > "$LOGS/check-tests-build.log" 2>&1; then
	echo "FAIL building the host tests (see $LOGS/check-tests-build.log)"
	grep -E "No rule|error:" "$LOGS/check-tests-build.log" | head -5
	exit 1
fi
for t in $UI $CORE; do
	if ! ./"$t" > "$LOGS/check-test-$t.log" 2>&1; then
		echo "FAIL $t (see $LOGS/check-test-$t.log)"
		grep -E "FAIL" "$LOGS/check-test-$t.log" | head -5
		fail=1
	fi
done
python3 div64Sim.py "$ROOT/build/current/build/dm32/rfoundry_dm32.elf" > "$LOGS/check-div64.log" 2>&1 || {
	echo "FAIL div64Sim"; fail=1; }
tail -1 "$LOGS/check-div64.log"
make check-run > "$LOGS/check-run.log" 2>&1 || { echo "FAIL check-run: $(tail -1 "$LOGS/check-run.log")"; fail=1; }	# upstream's CI
# The web codeplug editor's side: the CPS protocols with its clients, and the codeplug's formats
CPS="cpsTest cpsFastTest codeplugTest codeplugEditTest codeplugKvTest codeplugTagTest nxdnCodeplugTest p25CodeplugTest
	t3CodeplugTest ysfCodeplugTest"
if make -j8 cpsSim $CPS > "$LOGS/check-cps.log" 2>&1; then
	for t in $CPS; do
		./"$t" >> "$LOGS/check-cps.log" 2>&1 || { echo "FAIL $t (see $LOGS/check-cps.log)"; fail=1; }
	done
	for t in cpsClientTest cpsFastClientTest; do
		python3 -B $t.py >> "$LOGS/check-cps.log" 2>&1 || { echo "FAIL $t (see $LOGS/check-cps.log)"; fail=1; }
	done
else
	echo "FAIL building the CPS tests (see $LOGS/check-cps.log)"
	fail=1
fi
make check-classic-ui > "$LOGS/check-classic-ui.log" 2>&1 || { echo "FAIL check-classic-ui"; fail=1; }
cd "$ROOT/build/current" || exit 1
# Each check's own exit status (through a pipe, tail's would count)
python3 tools/i18n.py --check --allow-pending > "$LOGS/check-i18n.log" 2>&1 || { echo "FAIL i18n"; fail=1; }
tail -1 "$LOGS/check-i18n.log"
python3 tools/check_doc_links.py > "$LOGS/check-doc-links.log" 2>&1 || { echo "FAIL doc links"; fail=1; }
tail -1 "$LOGS/check-doc-links.log"

if [ $fail -eq 0 ]; then
	echo "all checks passed"
else
	echo "SOME CHECKS FAILED"
fi
exit $fail
