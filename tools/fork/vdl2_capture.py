#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (c) 2026 EA1NK
"""Read the VDL2 discriminator capture from a diagnostic build (tools/build_current.py --vdl2-capture).

The radio keeps 32 kHz discriminator samples in the vocoder's code window while the VDL2 screen is open, and stops a
quarter of the ring after the first burst. This reads vdl2_cap (its address from the build's ELF), then the ring in
time order, and writes it as raw int16 little endian at 32 kHz.

  build/venv/bin/python tools/fork/vdl2_capture.py --port /dev/cu.usbserial-2130 --elf ELF out.s16
"""
import argparse
import os
import struct
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'build/current/tools'))
from rfoundry_debug import DebugLink  # noqa: E402


def symbol(elf, name):
    nm = os.path.join(ROOT, 'toolchain/bin/csky-elf-nm')
    for line in subprocess.run([nm, elf], capture_output=True, text=True, check=True).stdout.splitlines():
        p = line.split()
        if len(p) == 3 and p[2] == name:
            return int(p[0], 16)
    sys.exit(f'{name} not in {elf}: not a --vdl2-capture build')


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--port', required=True)
    ap.add_argument('--elf', default=os.path.join(ROOT, 'build/release-local/diag/diag.elf'))
    ap.add_argument('--status', action='store_true', help='only print the capture state')
    ap.add_argument('out', nargs='?')
    a = ap.parse_args()
    addr = symbol(a.elf, 'vdl2_cap')
    with DebugLink(a.port, 3.0) as link:
        buf, length, pos, left, bursts = struct.unpack('<5I', link.dump(addr, 20))
        state = 'running' if left == 0xFFFFFFFF else 'stopping' if left else 'stopped'
        print(f'buf 0x{buf:08X} len {length} pos {pos} {state} (left {left}) bursts {bursts}')
        if a.status or not a.out:
            return 0
        if not buf or not length:
            sys.exit('no capture: open Signal tools > VDL2 first')
        if left:
            print('warning: still recording, the ring may change while read', file=sys.stderr)
        raw = link.dump(buf, length * 2)
    n = len(raw) // 2
    pcm = struct.unpack(f'<{n}h', raw)
    pcm = pcm[pos:] + pcm[:pos]
    with open(a.out, 'wb') as f:
        f.write(struct.pack(f'<{n}h', *pcm))
    lo, hi = min(pcm), max(pcm)
    print(f'{n} samples ({n / 32000:.3f} s) -> {a.out}; min {lo} max {hi}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
