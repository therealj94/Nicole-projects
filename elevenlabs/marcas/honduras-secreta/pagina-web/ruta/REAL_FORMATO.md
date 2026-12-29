# Fondo real · formato por tramo (acordado con Juego)

**Lugares** entrega video, profundidad, luz, agua y datos. **Juego** (`js/ruta3.js`) pone reglas, rivales, peligros, caídas, voces y servidor, y no toca `ruta-real.html`: copia el dibujo a `js/ruta3-fondo.js`.
Ejemplo completo y jugable: `borrador/ruta-real.html` + `borrador/data/ruta_real.json` (tramo `manglar`).

## 1. Índice: `data/ruta_real/indice.json`
`{lugar, tramos:[{id, nombre, json, video:{a,b}, peso:{a,b}, sigue}]}`. Se baja el tramo actual y el siguiente.
- `sigue`: lista de `{id, x0, x1}`. Se va al tramo cuyo rango contiene la `x` del jugador (metros de cámara) al llegar a `fin`. Con una sola salida, un solo elemento sin rango. Vacío = último.
- Los siete tramos de Oak Ridge están hechos y encadenados (sección 6).

## 2. Video
- MP4 H.264, 24 cuadros por segundo, sin sonido. `a`: 864 de ancho, 0,48 MB por segundo. `b`: 540 de ancho, 0,17 MB por segundo.
- Cada cuadro lleva **la foto arriba y la profundidad abajo, girada**, para que siempre vayan juntas. `vc` = parte del alto que ocupa la foto; `pu`, `pv` = parte útil de la profundidad. Valor 0–1 = 3 / distancia en metros (0,33 = 9 m).
- **No hacen falta máscaras aparte:** con la profundidad, raíces y postes tapan solos a los personajes.
- Avanza solo hacia adelante. Velocidad natural: 0,85 a 1,25; en caída, 0,5 se ve bien. No hay marcha atrás ni parada larga (el agua se congela).
- Dos copias del mismo archivo: una corre y la otra espera en el punto de control. Se cambia solo cuando la que espera ya tiene su imagen; así no hay negro.

## 3. JSON del tramo
| Campo | Qué es |
|---|---|
| `id`, `n`, `fps`, `t0`, `fin` | nombre, cuadros, inicio y fin útil en segundos |
| `W`, `Hp`, `f`, `H` | tamaño de la foto, lente en píxeles y altura de la cámara en metros |
| `yh`, `px`, `pz`, `pa` | por cuadro: horizonte, posición (m) y giro de la cámara. Cada tramo empieza en 0, 0, 0 |
| `g`, `agua`, `vuelo` | rejilla 8 veces por segundo (`x0,dx,nx,z0,dz,nz,hz,nt`), un bit por casilla en base64: 1 = choque en el agua / en el aire |
| `guia` | `[x,z]` en metros de cámara, 8 por segundo: camino seguro |
| `libre` | `[izquierda, derecha]` de la guía, metros libres, 8 por segundo |
| `estrecho` | 1 donde algún lado tiene menos de 1,2 m. Ahí no va ningún peligro |
| `anclas` | `[{tipo, t, x, z, r, lado}]`: sitios donde cabe una pieza. `x, z` en metros del **mundo** del tramo; `t` = cuándo pasa el jugador; `lado` = metros respecto a la guía. Tipos: `refugio`, `cofre`, `remolino`, `tronco`, `red`, `marca` |
| `control` | `[t, x, z]` puntos de control |
| `modo`, `modos` | modo con que empieza (`agua`, `vuelo`, `tierra`) y cambios `[[t, modo]]`. En `tierra` y `vuelo` no hay estela ni reflejo |
| `Hz` | altura de la cámara por cuadro, en metros. Solo si cambia; si falta, vale `H`. Héroe y rival suben `Hz - H`; las chispas ya lo traen sumado |
| `muelle` | segundo en que la tabla debe saltar al muelle (`canales`) |
| `ola` | segundo en que empieza a crecer la ola (`arrecife`) |
| `lazo` | 1 = al llegar a `fin` vuelve a 0 sin corte. El camino cierra en el mismo punto y `pa` da una vuelta entera (`bahia`) |
| `texto` | título, intro, sonido de ambiente y cierre de la prueba |
| `luz` | color de `cielo`, `suelo`, `fondo` y `lados`, 4 por segundo, para iluminar los personajes |

`chispas`, `guazalo`, `saltos` y `avisos` son de la prueba; Juego puede ignorarlos. `ollas` va vacío.
**Aviso:** el tramo `manglar` es estrecho en 11,2–11,8 s, 17,8–18,8 s y 19,6–20,6 s (dentro del barco hay de 2,2 a 3,2 m en total). En los demás tramos pediré al menos 5 m libres.

## 4. De un tramo a otro
- El último cuadro de uno es el primero del siguiente. Al cambiar se pasa la pose: lo que siga vivo (estela, gotas, rival) se convierte de mundo a cámara con el tramo viejo y de cámara a mundo con el nuevo.
- La luz se mezcla durante 0,5 s.
- **Bifurcación:** la foto muestra las dos bocas; cada lado es otro video que empieza con ese mismo cuadro y gira hacia su boca. Hay que tener bajados los dos. Mejor pocas: cada una duplica videos y peso.
- `fin` es el último cuadro, (n-1)/24. Si se corta antes, se nota un brinco.
- **Muelle:** la cámara sigue a 2,4 m sobre la madera; la rejilla ya trae libre su ancho.

## 5. Pueblo gris y regreso del color
Ya funciona sobre el mismo video, sin grabar otro. Imagen: `ruta/lugares/real/gris_y_onda.jpg`. Verlo: `ruta-real.html?gris=0` (todo gris) o `?gris=9` (color hasta 9 m).
- `gris` (0 a 1): cuánto color perdió el lugar. Propuesta: sube con la distancia a Don Guazalo, con cambios de 1 a 2 s.
- `onda` (metros desde la cámara): hasta dónde ha vuelto el color. Usa la distancia real de cada cosa, así que el color **corre por el agua, sube a las casas y llega al cerro**, con un borde dorado. Para ganar: de 0 a 80 m en unos 2,5 s.
- Colmillín, Don Guazalo y el jade nunca pierden su color: por eso siempre se ven.
- Personas y ventanas encendidas no pueden aparecer solas en el video: eso va en las escenas de cine.

## 6. Recorrido (cuadros en `ruta/lugares/oak_real_cuadros.jpg`)
| Tramo | Cuadros | Qué se juega | Segundos | MB (`a` / `b`) |
|---|---|---|---|---|
| `llegada` | 1 → 2 | bajar volando y tocar el agua | 9,8 | 7,1 / 2,4 |
| `canales` | 2 → 3 → 4 | persecución entre casas, por debajo, salto en el muelle | 25,7 | 13,3 / 4,5 |
| `boca` | 4 → 5 | del muelle al manglar; el agua pasa de clara a oscura | 19,3 | 10,4 / 3,5 |
| `manglar` | (antes) | laberinto y barco | 21,4 | 10,2 / 3,6 |
| `arrecife` | 6 → 7 | paso entre mangles, se abre el cielo, corales y la ola | 19,1 | 11,2 / 3,7 |
| `vuelo` | 7 → 8 → 9 | la ola levanta a Colmillín, vuelo sobre el pueblo y bajada | 22,5 | 15,4 / 5,0 |
| `bahia` | 9, a ras del agua | final contra Don Guazalo; se repite sin corte | 16,7 | 8,5 / 2,9 |

Total: 134 s; 77 MB con `a` y 26 MB con `b`, bajados por partes.

Versión liviana para el celular: `vid/ruta_n/*.mp4` (576 de ancho, `lig.sh id bytes`).

## 7. Islas de la Bahía: `data/ruta_real/indice_islas.json`
Mismo formato. Ids `isl_we_1..3` (West End), `isl_gu_1..3` (Guanaja), `isl_pg_1..3` (Punta Gorda), `isl_ut_1..3` (Utila). Cada parada es una sola toma continua: el paso de un tramo a otro ocurre dentro de la imagen (rama, loma, bruma o burbujas), sin velo aparte.
- Punta Gorda: la bruma ya viene en la toma al final de 1, al inicio de 2 y a la mitad de 2. El agua cercana siempre se ve. Ahí no van peligros.
- Utila: la zambullida ocupa el final de 2 y el inicio de 3. Bajo el agua no hay fondo ni choques: la profundidad es un plano vacío y todo lo que se esquiva lo pone Juego.
- **Estado: los doce tramos están hechos y en git, en pausa hasta cerrar los tres primeros capítulos.** No están montados en el juego.

| Parada | Dura (s) | Modo | Cuidado |
|---|---|---|---|
| West End 1 · 2 · 3 | 11,1 · 7,9 · 9,9 | agua | 1: muelle a la derecha de 2,1 a 2,8 s, 4,6 m libres |
| Guanaja 1 · 2 · 3 | 10,9 · 22,6 · 11,0 | vuelo | 2: se pasa entre pinos de 8,5 a 9 s y de 11,1 a 12,2 s |
| Punta Gorda 1 · 2 · 3 | 8,6 · 10,9 · 7,0 | agua | bruma: 1 desde 6,6 s; 2 de 0 a 1,2 s y de 6,3 a 8,2 s |
| Utila 1 · 2 · 3 | 11,4 · 19,9 · 25,3 | agua; 3 vuelo (bajo el agua) | 2: burbujas desde 19,1 s, conviene pasar ahí al 3. 3: vacío, hay que ponerle vida |

Cómo se hace un tramo: `ruta/lugares/real/scripts/` (orden: `junta`, `prof_todo` o `prof_rapido`, `geo1`, `ritmo`, `arma.sh`).
