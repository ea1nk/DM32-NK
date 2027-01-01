#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (c) 2027 EA1NK
"""sb_str(b, TR(KEY, "text")) to sb_tr(b, TRN(KEY, "text")), and ui_toast the same way, in a build tree's core/ui: one
call in place of two, about 600 times (integration/current/flash-trim.patch has the functions). A script and not a patch,
which would touch all those lines and have to be made again with each new base. TRN is a mark tools/i18n.py reads too.

    tools/fold_text_calls.py TREE        run by tools/build_current.py after the patches
"""
import re
import sys
from pathlib import Path

CALL = re.compile(r'\b(sb_str\((?:&?[\w.>-]+), |ui_toast\()TR\((\w+, "(?:[^"\\\n]|\\.)*")\)\)')
NAMES = {'sb_str(': 'sb_tr(', 'ui_toast(': 'ui_toast_tr('}


def fold(text):
	"""(the text with its calls folded, how many)"""
	def one(m):
		name = m[1][:m[1].index('(') + 1]
		return NAMES[name] + m[1][len(name):] + 'TRN(' + m[2] + '))'
	return CALL.subn(one, text)


def main():
	tree, count = Path(sys.argv[1]), 0
	for path in sorted([*(tree / 'core/ui').glob('*.c'), *(tree / 'core/ui').glob('*.inc')]):
		new, n = fold(path.read_bytes().decode('utf-8'))
		if n:
			path.write_bytes(new.encode('utf-8'))
		count += n
	if count < 400:		# far fewer than there are: the source changed its ways and this no longer matches
		raise SystemExit('fold_text_calls: only %d calls in %s/core/ui' % (count, tree))
	print('fold_text_calls: %d' % count)


if __name__ == '__main__':
	main()
