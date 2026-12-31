# DM32-NK: building

**English** · [Español](compilar.md) · [← DM32-NK](../../README.md)

## Build

On Linux, macOS or WSL, with the C-SKY toolchain ([how to set it up](../build.md)):

```sh
sh tools/fork/check.sh      # builds from scratch and runs every test
sh tools/fork/package.sh    # leaves the .bin and its .json in build/release-local/
sh tools/fork/package_eu.sh # the EU image (TETRA instead of P25), in build/release-local/eu/, without ETSI's tables
sh tools/fork/package_universal.sh # the experimental all-in-one (P25 and TETRA), in build/release-local/universal/
```

`python3 tools/build_current.py` builds without packaging; `--help` lists the modules that can be left out. The languages
included are English and Spanish.

The base is [RadioFoundry](https://github.com/RadioFoundry/RadioFoundry), at the commit pinned in `tools/build_current.py`,
plus the patches in `integration/current/`.
