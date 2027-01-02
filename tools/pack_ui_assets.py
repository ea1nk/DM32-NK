#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Losslessly pack the pinned RadioFoundry JetBrains Mono and splash assets.

Run on the prepared tree, once, after overlays and before compiling. Preserve
FONT_LATIN1 guards and the original license headers. No external packages.

    tools/pack_ui_assets.py TREE
    tools/pack_ui_assets.py --bases PROGRAM TREE     make tools/font_bases.json again (tools/font_bases.c)
"""
import json
import re
import subprocess
import sys
from pathlib import Path


GLYPHS, ALWAYS = 195, 99	# in a font, and those before the Latin-1 letters, which every build has
DEPTH = 2			# glyphs a glyph may lean on, one through the other (font_glyph, tools/font_bases.c)
BASES = Path(__file__).resolve().parent / 'font_bases.json'


def array(source, name):
    match = re.search(r'\b' + name + r'\s*\[[^]]*\]\s*=\s*\{(.*?)\n\};', source, re.S)
    if match is None:
        raise ValueError('missing array: ' + name)
    body = re.sub(r'/\*.*?\*/|//[^\n]*', '', match.group(1), flags=re.S)
    body = re.sub(r'^\s*#.*$', '', body, flags=re.M)
    return match, [int(x, 0) for x in re.findall(r'0x[0-9a-fA-F]+|\b[0-9]+\b', body)]


def pack(data):
    out, literals = bytearray(), bytearray()
    pos = 0

    def flush():
        if literals:
            out.append(len(literals) - 1)
            out.extend(literals)
            literals.clear()

    while pos < len(data):
        best, distance = 0, 0
        for d in range(1, min(256, pos) + 1):
            n = 0
            while n < min(130, len(data) - pos) and data[pos + n] == data[pos + n - d]:
                n += 1
            if n > best:
                best, distance = n, d
        if best >= 3:
            flush()
            out.extend((128 + best - 3, distance - 1))
            pos += best
        else:
            literals.append(data[pos])
            pos += 1
            if len(literals) == 128:
                flush()
    flush()
    return bytes(out)


def unpack(data, size):
    out, pos = bytearray(), 0
    while len(out) < size:
        token = data[pos]
        pos += 1
        n = token + 1 if token < 128 else token - 128 + 3
        if len(out) + n > size:
            raise ValueError('packed record too long')
        if token < 128:
            if pos + n > len(data):
                raise ValueError('truncated literal')
            out.extend(data[pos:pos + n])
            pos += n
        else:
            distance = data[pos] + 1
            pos += 1
            if distance > len(out):
                raise ValueError('invalid match distance')
            for _ in range(n):
                out.append(out[-distance])
    if len(out) != size or pos != len(data):
        raise ValueError('invalid packed length')
    return bytes(out)


def pack_after(base, data):
    """data in the fewest tokens of pack(), which can also copy from base as if it came just before data."""
    both, start, end = base + data, len(base), len(base) + len(data)
    cost, step = [0] * (end + 1), [None] * (end + 1)
    for i in range(end - 1, start - 1, -1):
        longest, distance = 0, 0
        for d in range(1, min(256, i) + 1):
            n = 0
            while i + n < end and n < 130 and both[i + n] == both[i + n - d]:
                n += 1
            if n > longest:
                longest, distance = n, d
        choices = [(1 + n + cost[i + n], n, 0) for n in range(1, min(128, end - i) + 1)]
        choices += [(2 + cost[i + n], n, distance) for n in range(3, longest + 1)]
        cost[i], *token = min(choices)
        step[i] = token
    out, i = bytearray(), start
    while i < end:
        n, distance = step[i]
        if distance:
            out.extend((128 + n - 3, distance - 1))
        else:
            out.append(n - 1)
            out.extend(both[i:i + n])
        i += n
    return bytes(out)


def unpack_after(base, data, size):
    """What font_glyph (core/ui/fonts.c) makes of it, as a check of pack_after."""
    out, pos = bytearray(base), 0
    while len(out) < len(base) + size:
        token = data[pos]
        if token < 128:
            out.extend(data[pos + 1:pos + token + 2])
            pos += token + 2
        else:
            for _ in range(token - 125):
                out.append(out[-data[pos + 1] - 1])
            pos += 2
    if len(out) != len(base) + size or pos != len(data):
        raise ValueError('invalid packed length')
    return bytes(out[len(base):])


def format_rows(values, cols, hexadecimal=False):
    fmt = (lambda x: f'0x{x:02X}') if hexadecimal else str
    return '\n'.join('\t' + ','.join(map(fmt, values[i:i + cols])) + ','
                     for i in range(0, len(values), cols))


def replace_body(text, name, body):
    match, _ = array(text, name)
    return text[:match.start(1)] + '\n' + body + text[match.end(1):]


def glyphs_of(path):
    """(the file's text, its glyphs as (first row, rows, bytes))"""
    text = path.read_text(encoding='utf-8')
    name = path.stem
    _, bits = array(text, name + '_bits')
    _, index = array(text, name + '_index')
    if len(index) != GLYPHS:
        raise ValueError(f'{path}: unexpected glyph count')
    width = int(re.search(r'#define\s+' + name.upper() + r'_W\s+(\d+)', text).group(1))
    stride = (width * 2 + 7) // 8
    glyphs = []
    for at in index:
        top, rows = bits[at:at + 2]
        raw = bytes(bits[at + 2:at + 2 + rows * stride])
        if top >= 128 or rows >= 128 or len(raw) != rows * stride or len(raw) > 128:
            raise ValueError(f'{path}: unsupported or already packed glyph')
        glyphs.append((top, rows, raw))
    return text, glyphs, len(bits)


def find_bases(program, fonts):
    bases = {}
    for path in fonts:
        lines = ''.join('%d %s\n' % (len(raw), raw.hex() or '-') for _, _, raw in glyphs_of(path)[1])
        found = subprocess.run([str(program)], input=lines, capture_output=True, text=True, check=True).stdout
        bases[path.stem] = dict(line.split() for line in found.splitlines())
    lines = ',\n'.join(' "%s": {%s}' % (name, ', '.join('"%s": %s' % pair for pair in found.items()))
                       for name, found in bases.items())
    BASES.write_text('{\n' + lines + '\n}\n')


def pack_font(path, bases):
    """A glyph is its first row (+128: packed), its rows (+128: packed after another glyph, whose number comes next)
    and its bytes. bases: glyph to the glyph it is packed after"""
    text, glyphs, before = glyphs_of(path)
    name = path.stem
    bases = {int(k): v for k, v in bases.items()}
    for i in bases:
        chain = [i]
        while chain[-1] in bases:
            chain.append(bases[chain[-1]])
            if len(chain) > DEPTH + 1 or not 0 <= chain[-1] < GLYPHS:
                raise ValueError(f'{name}: glyph {i} leans on too many others')
        if i < ALWAYS <= chain[1]:
            raise ValueError(f'{name}: glyph {i} leans on a Latin-1 one')
    out, offsets, new_index = bytearray(), {}, []
    ascii_end = 0
    for i, (top, rows, raw) in enumerate(glyphs):
        key = (top, rows, raw)
        if key not in offsets:
            offsets[key] = len(out)
            forms = [bytes((top, rows)) + raw]
            if raw:
                forms.append(bytes((top | 128, rows)) + pack_after(b'', raw))
                if unpack_after(b'', forms[-1][2:], len(raw)) != raw:
                    raise ValueError('glyph round trip failed')
            if i in bases:
                base = glyphs[bases[i]][2]
                forms.append(bytes((top | 128, rows | 128, bases[i])) + pack_after(base, raw))
                if unpack_after(base, forms[-1][3:], len(raw)) != raw:
                    raise ValueError('glyph round trip failed')
            out.extend(min(forms, key=len))
        new_index.append(offsets[key])
        if i == ALWAYS - 1:
            ascii_end = len(out)
    body = format_rows(out[:ascii_end], 24, True) + '\n#if FONT_LATIN1\n' + format_rows(out[ascii_end:], 24, True) + '\n#endif'
    text = replace_body(text, name + '_bits', body)
    body = format_rows(new_index[:ALWAYS], 12) + '\n#if FONT_LATIN1\n' + format_rows(new_index[ALWAYS:], 12) + '\n#endif'
    text = replace_body(text, name + '_index', body)
    path.write_text(text, encoding='utf-8')
    print(f'{name}: {before} -> {len(out)} bytes')
    return before - len(out)


def main(root, program=None):
    ui = root / 'core/ui'
    fonts = sorted((ui / 'fonts').glob('jbmono_*.inc'))
    if len(fonts) != 5:
        raise ValueError('unexpected JetBrains Mono font set')
    if program:
        find_bases(program, fonts)
        return
    bases = json.loads(BASES.read_text())
    saving = sum(pack_font(path, bases[path.stem]) for path in fonts)
    photo = ui / 'kawaii_photo.h'
    text = photo.read_text(encoding='utf-8')
    _, pixels = array(text, 'kawaii_photo')
    if len(pixels) != 18432 or any((p >> 4) >= 12 or (p & 15) >= 12 for p in pixels):
        raise ValueError('unexpected splash image')
    packed = pack(pixels)
    if unpack(packed, len(pixels)) != bytes(pixels):
        raise ValueError('splash round trip failed')
    text = replace_body(text, 'kawaii_photo', format_rows(packed, 24, True))
    text = text.replace('kawaii_photo[18432]', f'kawaii_photo[{len(packed)}]')
    photo.write_text(text, encoding='utf-8')
    print(f'splash: {len(pixels)} -> {len(packed)} bytes')
    print(f'Raw asset saving: {saving + len(pixels) - len(packed)} bytes')


if __name__ == '__main__':
    if sys.argv[1] == '--bases':
        main(Path(sys.argv[3]), Path(sys.argv[2]).resolve())
    else:
        main(Path(sys.argv[1]))
