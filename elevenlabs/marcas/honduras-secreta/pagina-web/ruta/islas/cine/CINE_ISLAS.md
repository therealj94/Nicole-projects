# Islas de la Bahía · cinemáticas "La olla"

14 escenas, 720x1280 a 24 cuadros, en español e inglés. Publicadas en `borrador/vid/ruta/isl_*` con sus subtítulos en `cines.json`.
Los isleños hablan inglés en las dos versiones; en la española van con subtítulo.

Orden: `isl_olla` → `isl_we_entra`, `_mision`, `_cierra` (West End) → `isl_gu_*` (Guanaja) → `isl_pg_*` (Punta Gorda) → `isl_ut_*` (Utila) → `isl_mesa`.
Después de `isl_mesa` va la pregunta "¿Qué se cocina en tu casa cuando están todos?" (en el video completo ya sale; en el juego la pone la pantalla).

## Cómo se rehace
1. `logos.py TOMAS SALIDA`: repone el logo oficial en sombreros y ropa (Seedance deforma las letras). Marcas en `logos.json`.
2. `edl.py` escribe `edl.json` (cortes, voces, sonidos y música).
3. `montar.py SALIDA TRABAJO [ids]`: monta, mezcla, publica y agrega las entradas `isl_` a `cines.json` sin tocar las demás. `SOLO_AUDIO=1` rehace solo el sonido.
4. `corte_islas.py TRABAJO`: `islas_historia_es.mp4` y `revision_islas.jpg`.

`lento.py` hace la cámara lenta suave.

## Tomas (Seedance 2.6, 720p)
| Toma | Segundos | Generación | Nodo |
|---|---|---|---|
| olla | 12 | 9mNZLgTWfYGI6b0aDszx | uaS4pnteEmebl6tgvUwd |
| we_entra | 11 | JfZNvtBdy9CqCrTYHnOD | e85pmiSigxTtBYKD8Iyp |
| we_mision | 5 | VGKpeCcJGTz7nCdq2FtY | Z1jF5CHnjbnjLh9sFCnz |
| we_cierra_a | 4 | rqS5gwhlbE2rHYo8MKPk | ujBroJBtn1YYVnBd67wH |
| we_cierra_b | 8 | UHR937rAHKSqovnAV3d7 | bjt5xoxOsijBmF52TOZ4 |
| gu_entra | 12 | KRaRKfzkd1vzXl8jOGg2 | pJzNeyrdiHfzFaxLtk4f |
| gu_mision | 5 | xqwNW7xuVQP2KO1AHYe4 | XDCnAG5Z04OnZEbQhaW0 |
| gu_cierra | 11 | EPRW9qrhu7FqvNS0dtix | JVUT7ra5lyLruIySm1xh |
| pg_entra | 12 | vMM3eKAZxhZ4xD1u6Vtg | vKPtmR1Odsy6HwB5Wwhi |
| pg_mision | 5 | AgKzD3qwq9fv1KsJwJU8 | 6JTtCnW8V2b5jyqvJH5B |
| pg_cierra | 10 | pOJRr4wSP0yKdML4jR7M | LPM83QKSW5Lu8Ijxt3Wx |
| ut_entra | 10 | HtWf4FJvKzyCDjzsFO5t | PgsfLeKsw51GsWAOXa1w |
| ut_mision | 5 | a45FlJjmFCsh938v9vjU | oVKxMbRtXc40EFXXNbR2 |
| ut_cierra (segunda toma, tiburón hundido) | 9 | zFvAS35xkjiIVY6Gen9a | Gs6SzPOQ9Ugbxj2jQR5X |
| mesa_a | 6 | 8tdhHTsSmITMfimT0pUP | JJVNW1rJnQT008qvGlBn |
| mesa_b | 12 | wsc0cO2ydNwzjRYRaaGO | vDhq5aVMUppyHuiq5eJI |

## Pendiente
- `[FRASE EN GARÍFUNA]` en Punta Gorda: la da y la graba una persona hablante. Hoy esa escena va solo en español.
- **Empalme con el juego:** ninguna escena termina con la cámara detrás de Colmillín, avanzando. En las cuatro de misión él mira a cámara, y `isl_ut_mision` muestra a Old Tom de lado. Falta un puente corto por parada, o un corte a negro, antes del primer tramo.
- La voz de `isl_ut_mision` ("Siempre a su lado, nunca enfrente") vale si Old Tom nada en paralelo y el jugador solo avanza.
