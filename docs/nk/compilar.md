# DM32-NK: compilar

[English](building.md) · **Español** · [← DM32-NK](../../LEEME.md)

## Compilar

En Linux, macOS o WSL, con el toolchain C-SKY ([cómo prepararlo](../build.md)):

```sh
sh tools/fork/check.sh      # compila desde cero y pasa todas las pruebas
sh tools/fork/package.sh    # deja el .bin y su .json en build/release-local/
sh tools/fork/package_eu.sh # la imagen EU (TETRA en lugar de P25), en build/release-local/eu/, sin las tablas de ETSI
sh tools/fork/package_universal.sh # la todo en uno experimental (P25 y TETRA), en build/release-local/universal/
```

`python3 tools/build_current.py` compila sin empaquetar; `--help` muestra los módulos que se pueden quitar. Los idiomas
incluidos son inglés y español.

La base es [RadioFoundry](https://github.com/RadioFoundry/RadioFoundry), en el commit fijado en `tools/build_current.py`,
más los parches de `integration/current/`.
