# DM32-NK: voz TETRA

[English](tetra-voice.md) · **Español** · [← DM32-NK](../../LEEME.md)

## Voz TETRA: las tablas de ETSI

El códec de voz de TETRA está definido en **ETSI EN 300 395-2**. Para decodificarlo hacen falta unas tablas que ETSI
publica con esa norma. **Son de ETSI y no se pueden redistribuir**, así que ninguna imagen publicada aquí las lleva: la
imagen EU y la todo en uno reciben la señalización, los grupos y las celdas de TETRA, y reproducen la voz solo cuando se
añaden las tablas.

Añádelas en tu propio ordenador, para tu propia radio:

- **En el flasher web:** en el [flasher web de DM32-NK](https://ea1nk.github.io/DM32-NK-CPS/flash/), elige
  **EU · TETRA** (o la todo en uno), abre **Voz TETRA (opcional)** y elige el ZIP de ETSI. Las tablas entran en la imagen en tu
  navegador: no se sube nada y el resultado va directo a la radio.
- **Desde la release, sin compilar:** descarga de la release la imagen EU o la todo en uno (su `.bin` y su `.json`), `tetra_tables.py` y
  `tetra_voice.py`, y de la web de ETSI el ZIP de **EN 300 395-2 V1.3.3** (`en_30039502v010303p0.zip`; lee antes sus
  condiciones). Pon los cinco archivos en una carpeta y ejecuta allí `python3 tetra_voice.py`. Crea `con-voz/` con la
  imagen, su `.json` con el SHA-256 nuevo y un `SHA256SUMS` nuevo, y se para con un error si las tablas no entraron.
  Flashea el `.bin` y el `.json` de `con-voz/` con el flasher web.
- **Al compilar:** descarga de ETSI el ZIP de **EN 300 395-2 V1.3.3** (`en_30039502v010303p0.zip`), compila la imagen
  EU y añádelas:

  ```sh
  sh tools/fork/package_eu.sh
  python3 build/eu/tools/tetra_tables.py en_30039502v010303p0.zip \
      --image build/release-local/eu/rfoundry-dm32-<versión>-eu.bin -o mia-eu.bin
  ```

  Cambian unos 8900 bytes. Su sha256 ya no es el del `.json`: pon el nuevo ahí antes de flashearla como compilación
  propia. **No compartas esa imagen.**
