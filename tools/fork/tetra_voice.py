#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (c) 2026 EA1NK
"""TETRA voice for the EU or all-in-one image: ETSI's tables into the image you downloaded, on your own computer.

Put these in one folder and run the script there (python3 tetra_voice.py):

    rfoundry-dm32-<version>-eu.bin and .json    the EU image (or -universal, the all-in-one), from the release
    tetra_tables.py                             from the release, beside this script
    en_30039502v010303p0.zip                    from ETSI (or V1.3.1); read ETSI's terms on its site first:
    https://www.etsi.org/deliver/etsi_en/300300_300399/30039502/01.03.03_60/en_30039502v010303p0.zip

It writes con-voz/ with the same file names: the image with the tables, its .json with the new SHA-256 and a new
SHA256SUMS. Flash those. The tables are ETSI's: the result is for your own radio, not to pass on.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tetra_tables  # noqa: E402  (shipped beside this script)

MIN_CHANGED = 8000	# the tables are about 8.9 KB of an empty block: fewer changed bytes means they did not go in


def pick(folder, patterns, what):
	found = sorted(p for pattern in patterns for p in folder.glob(pattern))
	if len(found) != 1:
		raise SystemExit(f"error: {len(found) or 'no'} {what} in {folder} ({', '.join(patterns)}); leave exactly one")
	return found[0]


def main():
	ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
	ap.add_argument("folder", nargs="?", default=".", help="where the image, its .json and ETSI's .zip are")
	a = ap.parse_args()
	folder = Path(a.folder).resolve()
	manifest_path = pick(folder, ("rfoundry-dm32-*-eu.json", "rfoundry-dm32-*-universal.json"),
	                     "EU or all-in-one image manifests")
	manifest = json.loads(manifest_path.read_text())
	image_path = folder / manifest["image"]["file"]
	image = image_path.read_bytes()
	if hashlib.sha256(image).hexdigest() != manifest["image"]["sha256"]:
		raise SystemExit(f"error: {image_path.name} does not match its .json: download both again")
	archives = [p for p in folder.glob("*.zip") if hashlib.sha256(p.read_bytes()).hexdigest() in tetra_tables.KNOWN]
	if len(archives) != 1:
		raise SystemExit("error: put ETSI's en_30039502v010303p0.zip (or v010301p0) in the folder, once" if not archives
		                 else "error: more than one ETSI archive in the folder; leave one")
	try:
		filled = tetra_tables.merge(image, tetra_tables.from_archive(archives[0].read_bytes()))
	except tetra_tables.TablesError as e:
		raise SystemExit(f"error: {e}")
	changed = sum(x != y for x, y in zip(image, filled))
	if len(filled) != len(image) or changed < MIN_CHANGED:
		raise SystemExit(f"error: only {changed} bytes changed: the tables did not go in (is it the EU or all-in-one image?)")
	out = folder / "con-voz"
	out.mkdir(exist_ok=True)
	(out / image_path.name).write_bytes(filled)
	manifest["image"]["sha256"] = hashlib.sha256(filled).hexdigest()
	text = json.dumps(manifest, indent=2) + "\n"
	(out / manifest_path.name).write_text(text)
	sums = "".join(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n"
	               for p in (out / image_path.name, out / manifest_path.name))
	(out / "SHA256SUMS").write_text(sums)
	print(f"{out}/{image_path.name}: {changed} bytes of TETRA tables written ({archives[0].name})")
	print("Flash the .bin and .json in con-voz/. ETSI's tables: for your own radio, not to pass on")
	return 0


if __name__ == "__main__":
	sys.exit(main())
