# DM32-NK: TETRA voice

**English** · [Español](voz-tetra.md) · [← DM32-NK](../../README.md)

## TETRA voice: ETSI's tables

TETRA's voice codec is defined in **ETSI EN 300 395-2**. Decoding it needs tables that ETSI publishes with that
standard. They are **ETSI's copyright and may not be redistributed**, so no image published here carries them: the EU
and all-in-one images receive TETRA's signalling, groups and cells, and play the voice only once the tables are added.

Add them on your own computer, for your own radio:

- **In the web flasher:** in the [DM32-NK web flasher](https://ea1nk.github.io/DM32-NK-CPS/en/flash/), choose
  **EU · TETRA** (or the all-in-one), open **TETRA voice (optional)** and pick ETSI's ZIP. The tables go into the image in your browser:
  nothing is uploaded, and the result goes straight to the radio.
- **From the release, no build:** download the EU or all-in-one image (its `.bin` and `.json`), `tetra_tables.py` and
  `tetra_voice.py` from the release, and ETSI's ZIP of **EN 300 395-2 V1.3.3** (`en_30039502v010303p0.zip`, from
  ETSI's site; read its terms first). Put the five files in one folder and run `python3 tetra_voice.py` there. It
  writes `con-voz/` with the image, its `.json` with the new SHA-256 and a new `SHA256SUMS`, and stops with an error
  if the tables did not go in. Flash the `.bin` and `.json` in `con-voz/` with the web flasher.
- **When building:** download the ZIP of **EN 300 395-2 V1.3.3** from ETSI (`en_30039502v010303p0.zip`), build the EU
  image and fill them in:

  ```sh
  sh tools/fork/package_eu.sh
  python3 build/eu/tools/tetra_tables.py en_30039502v010303p0.zip \
      --image build/release-local/eu/rfoundry-dm32-<version>-eu.bin -o mine-eu.bin
  ```

  The result changes about 8900 bytes. Its sha256 is no longer the one in the `.json`: put the new one there before
  flashing it as your own build. **Don't share that image.**
