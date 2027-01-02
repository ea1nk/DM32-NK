# DM32-NK comparado con equipos comerciales

[English](comparisons.md) · **Español** · [← DM32-NK](../../LEEME.md)

## Comparado con equipos comerciales

Un Yaesu FT1D, un Icom ID-92, un Icom IC-F3161D, un Kenwood NX-3220/3320, un Motorola XTS 2500, un Kenwood NX-220E
dPMR y un Hytera PD785: lo que hace cada equipo en YSF, D-STAR, NXDN, P25, dPMR y DMR. ✅ sí · 🟡 en parte · ❌ no. *En el aire* quiere decir probado en el aire con un
equipo o hotspot real; *en banco*, probado solo con señales generadas o pruebas en el PC.

### YSF: Yaesu FT1D y DM-32UV

| Función | FT1D | DM-32UV | Notas sobre la DM-32UV |
|---|:---:|:---:|---|
| Voz DN (V/D) | ✅ | ✅ | En el aire, con un FT1D |
| Voz VW (Voice FR, velocidad completa) | ✅ | ✅ | También en la imagen EU |
| FM analógica en el mismo equipo | ✅ | ✅ | |
| AMS (contesta en el modo oído) | ✅ | ✅ | V/D-1, DN o VW; manda el modo elegido en Rápido |
| Silenciador digital (DG-ID) | ✅ | ✅ | Por canal. Probado en los dos sentidos con un FT1D: solo suena el mismo DG-ID; el 00 y los demás códigos, no |
| Tu posición GPS en las llamadas DN | ✅ | ✅ | Se envía si se activa; se ve la distancia del que llama. En el aire, con un FT1D |
| Lista de Group Monitor | ✅ | ✅ | Con distancia y rumbo, y marca los que están fuera de alcance. En el aire, con un FT1D |
| Baliza de Group Monitor (los demás nos ven) | ✅ | ✅ | Desactivada de serie |
| Mensajes de texto | ✅ | ✅ | A todos o a un indicativo, 80 caracteres, con acuse en los dos sentidos. En el aire, con un FT1D |
| Smart Navigation (brújula hacia una estación, backtrack) | ✅ | ✅ | La brújula desde APRS, Group Monitor y AIS, y Regreso con tres puntos |
| WIRES-X: conectar, lista y búsqueda de salas | ✅ | ✅ | En el aire con un hotspot Pi-Star; los nodos de Yaesu, solo simulados |
| Noticias de WIRES-X (news stations) | ✅ | ❌ | |
| Fotos (micrófono con cámara, Data FR) | ✅ | ❌ | Data FR se recibe, pero sus fotos no se muestran |

### D-STAR: Icom ID-92 y DM-32UV

| Función | ID-92 | DM-32UV | Notas sobre la DM-32UV |
|---|:---:|:---:|---|
| Voz DV, recepción y transmisión | ✅ | ✅ | AMBE por software. En el aire, a través de un hotspot Pi-Star |
| Encaminamiento: MY, UR, RPT1, RPT2, CQCQCQ, eco | ✅ | ✅ | Por canal, desde el CPS |
| Memorias de indicativos (listas UR y RPT) | ✅ | 🟡 | Una ruta por canal; cualquier estación del registro de llamadas como UR |
| Respuesta rápida al último que llamó (RX→CS) | ✅ | ✅ | En el aire |
| Llamadas oídas (historial de RX) | ✅ | ✅ | MY, UR, RPT1, RPT2 y hora. En el aire |
| Respuestas del repetidor (UR?, RPT?) | ✅ | ✅ | En banco, con una respuesta generada |
| Emergencia y break-in, al recibir | ✅ | ✅ | En banco |
| Emergencia y break-in, al transmitir | ✅ | ✅ | **Ajustes > Modos > D-STAR**. Transmitido por la radio y decodificado con un HackRF |
| Mensajes cortos (20 caracteres), enviar y recibir | ✅ | ✅ | En el aire |
| Memorias de mensajes (5 × 20 caracteres) | ✅ | ✅ | En banco |
| Respuesta automática | ✅ | ✅ | **Ajustes > Modos > D-STAR > Respuesta automática**. La radio contestó a una llamada generada; su respuesta, decodificada con un HackRF |
| Detección de FM en un canal DV | ✅ | ✅ | **Ajustes > Modos > D-STAR > Detectar FM**. En la radio, con una portadora generada |
| Posición GPS (GPS-A / D-PRS) | 🟡 | ✅ | El ID-92 necesita un GPS externo por cable; la DM-32UV lleva el suyo |
| Silenciador digital por indicativo y por código (DSQL, CSQL) | ✅ | ✅ | **Ajustes > Modos > D-STAR**. Probado en la radio (TX y RX); aún no contra un Icom |
| Pocket beep | ✅ | ✅ | Con DSQL y CSQL. Probado en la radio |
| Datos de baja velocidad al PC por el cable | ✅ | ❌ | No previsto (lo usa D-RATS) |

### NXDN: Icom IC-F3161D, Kenwood NX-3220/3320 y DM-32UV

El Icom necesita su placa UT-119 / UT-126 para cualquier función digital. ? = no confirmado en la documentación del
fabricante. El Kenwood también hace DMR.

| Función | IC-F3161D | NX-3220/3320 | DM-32UV | Notas sobre el DM-32UV |
|---|:---:|:---:|:---:|---|
| Voz, NXDN48 y NXDN96 | ✅ | ✅ | ✅ | |
| RAN, llamadas a grupo y a unidad, emergencia | ✅ | ✅ | ✅ | |
| Scrambler de 15 bits | ✅ | ✅ | ✅ | |
| Posición (GPS) | ❓ | ✅ | ✅ | Se envía tras la voz en el formato de Icom, y se recibe en ese formato: en la radio, desde una señal generada |
| Recibir llamadas de datos | ✅ | ✅ | 🟡 | Paquetes enteros con su CRC, en la radio; se leen las posiciones de Icom y los textos planos |
| Mensajes de estado | ✅ | ✅ | ✅ | Se envían, se reciben y se contestan. Probado en la radio con señales generadas |
| Mensajes cortos de datos | ✅ | ✅ | 🟡 | Texto plano en llamada de datos, se envía y se recibe en la radio. Aún no contra un Icom |
| Aviso de llamada / paging | ✅ | ? | ✅ | El estado de paging, se envía y se recibe. Probado en la radio con señales generadas |
| Radio check | ✅ | ? | ✅ | Se envía y se contesta (contestar viene apagado). Probado en la radio con señales generadas |
| Bloqueo, anulación y escucha remotos | ✅ | ? | ❌ | De flota: no previsto |
| Trunking | ? | ✅ | 🟡 | Tipo C; el Tipo D solo se escucha |
| MDC1200 (analógico) | ? | ✅ | ✅ | ID PTT enviado y decodificado; comprobado en el aire con el HackRF |
| Cifrado AES / DES | ? | ✅ | ✅ | AES de NXDN con una clave cargada en la radio |
| Bluetooth, sensor de movimiento (hombre caído) | ❌ | ✅ | ❌ | |

### P25: Motorola XTS 2500 y DM-32UV

El XTS 2500 es el portátil P25 fase 1 de Motorola de su generación. Descatalogado. ? = no consta en la página del
producto de Motorola ni en su manual de usuario. Todas las imágenes de DM32-NK con P25 (normal y todo en uno) tienen lo que dice la columna del
DM-32UV. † en el código desde el 2-1-2027, todavía en ninguna versión publicada; en canales convencionales, probado en la
radio con un HackRF y un decodificador en el PC, aún no contra un equipo de otro fabricante.

| Función | XTS 2500 | DM-32UV | Notas sobre el DM-32UV |
|---|:---:|:---:|---|
| Voz P25 fase 1 convencional (IMBE), recepción y transmisión | ✅ | ✅ | El transmisor medido en el aire ([C4FM](../mediciones/p25/LEEME.md)) |
| Trunking P25 fase 1 | ✅ | 🟡 | La recepción sigue el canal de control y sus asignaciones. La transmisión (registro, afiliación, llamadas) es experimental, con el interruptor Trunk TX del canal: solo en banco |
| P25 fase 2 (TDMA) | ? | ❌ | No está en las imágenes de DM32-NK |
| Trunking SmartZone y SMARTNET de Motorola | ✅ | ❌ | |
| FM analógica en el mismo equipo | ✅ | ✅ | |
| Cifrado AES-256 | ✅ | ✅ | Claves cargadas en la radio. Sigue el formato de la norma (TIA-102.AAAD-A, las máscaras de OP25); solo en banco, aún no contra un equipo de otro fabricante |
| DES-OFB | ✅ | ✅ | Como AES-256 |
| ADP (el ARC4 de Motorola) | ✅ | ✅ | Como AES-256 |
| Emergencias recibidas, mostradas | ? | ✅ | |
| Alarma y llamada de emergencia, enviadas | ✅ | ✅ † | La alarma hasta diez veces hasta que la confirman; después, nuestras llamadas llevan la marca de emergencia. Hace falta una tecla asignada a Emergencia; de fábrica no hay ninguna |
| Llamadas privadas (a unidad) | ✅ | ✅ | En convencional |
| Aviso de llamada (call alert) | ✅ | ✅ † | Enviado y recibido; también el radio check. Contestar solo viene apagado |
| Llamadas telefónicas (trunking) | ✅ | ❌ | |
| Mensajes de texto | ✅ | 🟡 † | Hasta 80 caracteres, en el formato de texto de Motorola y en paquetes sin confirmar, enviados dos veces; nunca cifrados, sin aviso de entrega. No se sabe si un XTS 2500 los muestra |
| Nombre de quien llama (Soft ID) | ? | ✅ † | Recibido y enviado |
| Posición GPS por P25 | ? | ✅ † | Dentro de la llamada de voz, recibida y enviada; el envío viene apagado |
| Hombre caído | opción | ❌ | Sin sensor de movimiento |
| Programación por el aire (OTAP) | ✅ | ❌ | |
| Bandas | VHF, UHF, 700/800 MHz | VHF, UHF | |

### dPMR: Kenwood NX-220E dPMR y DM-32UV

El NX-220E (VHF) y su gemelo de UHF NX-320E son equipos profesionales con el firmware dPMR de Kenwood. Descatalogado.
? = no consta en la documentación de Kenwood. Los dos están descatalogados. ? = no
consta en la documentación de Kenwood.

| Función | NX-220E dPMR | DM-32UV | Notas sobre el DM-32UV |
|---|:---:|:---:|---|
| Voz en modo 1 (directo), AMBE+2, 6,25 kHz | ✅ | ✅ | Transmisión con el filtro de la norma, medida. Aún no probada contra un equipo de otro fabricante |
| Modo 2 (por repetidor) | ✅ | ❌ | |
| Los 32 canales dPMR446 | ❌ | ✅ | Se eligen de la lista en el editor de codeplug, con el código de canal automático. **No homologado para PMR446** |
| FM analógica en el mismo equipo | ✅ | ✅ | |
| FM y dPMR en un mismo canal, con detección | ✅ | ❌ | |
| Llamadas individuales, de grupo y a todos | ✅ | ✅ | ISF (IDs comunes) y CSF (siete cifras, grupos con comodines) |
| Código de canal ("colour code") | ✅ | ✅ | 0 a 63; solo suenan las llamadas del canal |
| Marcación con el teclado ("Dialing Enter", "Prefix Call" de Kenwood) | ✅ | ✅ | Marcación abreviada del anexo A de TS 102 490. Probada en la radio |
| Entrada tardía | ✅ | ✅ | Se pierden los primeros 80 ms de la llamada |
| Quién llama, emergencias recibidas | ? | ✅ | |
| Bloqueo por canal ocupado | ✅ | ✅ | Escucha antes de transmitir: no transmite si hay cualquier actividad |
| Escaneo | ✅ | ✅ | |
| VOX | ✅ | 🟡 | Solo en FM |
| Cifrado de voz | ❌ | ❌ | El de Kenwood es propio: no está en las normas de ETSI. El scrambler del NX-220E es solo analógico |
| Mensajes de estado y de datos cortos | ? | ❌ | |

### DMR: Hytera PD785 y DM-32UV

El PD785G añade GPS. Descatalogado: su sucesor es el HP785.

| Función | PD785 | DM-32UV | Notas sobre el DM-32UV |
|---|:---:|:---:|---|
| Voz, Tier II, los dos slots; llamadas a grupo, privadas y a todos | ✅ | ✅ | |
| Mensajes de texto | ✅ | ✅ | Formatos ETSI y Motorola TMS |
| Aviso de llamada, radio check | ✅ | ✅ | Se envían y se contestan |
| Emergencia | ✅ | ✅ | |
| Posición GPS | PD785G | ✅ | De serie; contesta a las peticiones de posición (LRRP) |
| Talker alias | ? | ✅ | |
| Privacidad básica | ✅ | ✅ | |
| Privacidad mejorada (ARC4), AES | opción | ✅ | Claves cargadas en la radio |
| Trunking | ? | ✅ | Tier III, roaming entre sitios |
| Hombre caído, trabajador solitario | opción | ❌ | Sin sensor de movimiento |
| Hotspot, red por USB | ❌ | ✅ | Hotspot MMDVM, PPP |

Datos de Kenwood, Motorola y Hytera: [Motorola XTS 2500](https://www.motorolasolutions.com/en_us/products/two-way-radios/project-25-radios/discontinued/xts2500.html),
[manual de usuario del XTS 2500](https://www.manualslib.com/manual/258894/Motorola-Xts2500.html),
[Kenwood NX-220E dPMR](https://kenwood.it/comm/digitale/dpmr/portatili/NX-220E%20dPMR/?view=details),
[Kenwood NX-3220/3320](https://www.kenwood.com/ca/com/lmr/nx-3220_3320),
[folleto de Kenwood](https://kenwoodcommunications.co.uk/files/file/comms/uk/brochures/nx/NX-3220_3320_portable_E_221220.pdf),
[Hytera PD785](https://hytera-europe.com/products/pd785),
[hoja de datos Hytera PD7](https://radiotronics.co.uk/pdf/hytera/pd7/hytera-pd7-series-data-sheet.pdf).
