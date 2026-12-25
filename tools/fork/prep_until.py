# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (c) 2026 EA1NK
# Prepare a build tree with the whole patch stack of a checkout's tools/build_current.py, stopping before the build
# or before one patch: the tree then holds everything before it, ready for a baseline commit and a rebase of that
# patch. Prints the patch that failed to apply, if one does.
#
#   python3 tools/fork/prep_until.py [--checkout DIR] [--tree DIR] [PATCH] [-- build_current.py options]
import argparse
import subprocess
import sys
from pathlib import Path

argv = sys.argv[1:]
extra = argv[argv.index('--') + 1:] if '--' in argv else []
argv = argv[:argv.index('--')] if '--' in argv else argv
ap = argparse.ArgumentParser()
ap.add_argument('--checkout', type=Path, default=Path(__file__).resolve().parents[2],
                help='the repository whose tools/build_current.py and integration/current are used')
ap.add_argument('--tree', type=Path, default=None, help='the build tree (default: <checkout>/build/current)')
ap.add_argument('patch', nargs='?', help='stop before this patch file name')
args = ap.parse_args(argv)
checkout = args.checkout.resolve()
tree = (args.tree or checkout / 'build/current').resolve()
sys.path.insert(0, str(checkout / 'tools'))
import build_current  # noqa: E402

orig = build_current.run


class Stop(Exception):
	pass


def run(*a, cwd=None):
	if args.patch and a[:2] == ('git', 'apply') and Path(str(a[-1])).name == args.patch:
		raise Stop(args.patch)
	if a and str(a[0]) == 'make' and 'stack-check' in [str(x) for x in a]:
		raise Stop('the build')	# every patch applied and the UI assets packed
	try:
		orig(*a, cwd=cwd)
	except subprocess.CalledProcessError:
		print('FAILED:', Path(str(a[-1])).name)
		raise


build_current.run = run
# A tree left on a temporary baseline commit (a rebase) goes back to the pin first, as tools/fork/check.sh does
if (tree / '.git').exists():
	subprocess.run(['git', '-C', str(tree), 'reset', '-q', '--hard', build_current.PIN], check=True)
sys.argv = ['build_current.py', '--tree', str(tree)] + extra
try:
	build_current.main()
	print('prepared all')
except Stop as e:
	print('stopped before', e)
except subprocess.CalledProcessError:
	sys.exit(1)
