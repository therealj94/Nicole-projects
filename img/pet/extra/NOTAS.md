# img/pet/extra: Copán nuevo y animación de la caja

Hoja de revisión: `pagina-web/mascota/10_copan_y_caja.jpg`

## 1. Cuarto de Copán (reemplazo)

| Archivo nuevo | Reemplaza a | Formato |
|---|---|---|
| `extra/bg_copan.webp` | `img/pet/bg_copan.webp` | WebP RGB, 900×1600, q82 (~224 KB), igual que el original |

- Mismo encuadre que los otros tres fondos: guirnalda de faroles arriba, alfombra redonda al centro y piso despejado. El helecho de abajo queda en el mismo lugar.
- En la ventana se ve la Gran Plaza de Copán con la estela de 18 Conejo y otras estelas, la Escalinata de los Jeroglíficos con su techo de palma (así se ve hoy en el sitio), plataformas bajas con musgo, una ceiba y guacamayas rojas. Ya no hay pirámide con templo arriba estilo Chichén Itzá.
- Dentro del cuarto hay un textil lenca colgado, cerámica policroma, una réplica pequeña de estela en la repisa y un sofá de piedra con mantas típicas. No tiene texto.
- Integración: copiar `extra/bg_copan.webp` encima de `img/pet/bg_copan.webp`, o apuntar `IMG` a `extra/` para este fondo. Si el service worker tiene el archivo en caché, hay que subir la versión de caché en `sw.js` o añadir `?v=2` a la URL.

## 2. Animación de apertura de la caja misteriosa

Es un MP4 sin alfa (con Seedance 2.6 desde un cuadro inicial con fondo). No usé croma porque el cofre tiene la franja arcoíris, que incluye verde, azul y magenta, y el croma se la habría comido. El fondo es el mismo morado noche del overlay `.pw-reveal` (`radial-gradient(#1d1446, #08061a)`). Los bordes del video se funden hacia `#08061a`, así que encaja sin recorte visible.

| Archivo | Uso |
|---|---|
| `box_open_comun.mp4` | rareza común (luz blanca dorada, la original) |
| `box_open_raro.mp4` | rareza rara (luz azul) |
| `box_open_epico.mp4` | rareza épica (luz morada/rosa) |
| `box_open_legendario.mp4` | rareza legendaria (luz dorada intensa) |
| `box_open_poster.webp` | póster, el frame 0 (caja cerrada); es igual en las 4 variantes |
| `box_open_end_<rareza>.webp` | último frame (caja abierta brillando) para dejarlo fijo detrás de la tarjeta del premio |

- H.264 Main, yuv420p, 640×640, 24 fps, 121 frames, 5,04 s, sin audio, `+faststart`, unos 245 KB cada uno.
- Las variantes son la misma animación con un filtro de color solo sobre las luces altas. El cofre, la franja y el logo no cambian.

### Línea de tiempo (24 fps)
- 0–1,5 s (f0–36): tiembla con destellitos.
- ~1,5–2,9 s (f36–70): se agacha y salta, cae en el mismo sitio.
- **3,0 s (f72): se abre la tapa** y sale el haz de luz. El pico de brillo está en f80 (3,33 s).
- 3,5 s (f84) en adelante: la luz baja, la caja queda abierta y las chispas flotan. 5,0 s es el final.

### Cómo usarla
1. Al tocar «Abrir», llamar a `rpc('pet_box')` en paralelo, como ya se hace. **Antes de llamar** se sabe que se abre, pero no la rareza. La rareza llega con la respuesta, así que el video se elige cuando ya está la respuesta. Hay dos opciones:
   - (a) Recomendada: mostrar el overlay con `box_open_<rareza>.mp4` en cuanto llegue la respuesta. Suele tardar menos de 1 s, y la parte de temblor (0–3 s) disimula la espera.
   - (b) Arrancar con `box_open_comun.mp4` y, si la rareza es otra, cambiar a la variante al mismo `currentTime` antes de f72. Todas están sincronizadas frame a frame.
2. Mostrar el premio (`reveal(d)`) en **t ≥ 3,5 s (frame 84)**, con `timeupdate` o `requestVideoFrameCallback`. Ahí suenan `s_chest`, el confeti y la fanfarria. El sonido de la tapa va en 3,0 s.
3. Al terminar (`ended`), dejar fijo `box_open_end_<rareza>.webp`, o pausar en el último frame, detrás de la tarjeta.
4. Si el video no carga o hay `prefers-reduced-motion`, usar la animación CSS actual (`shaking` y `boom`) como respaldo.

```html
<video id="pwBoxVid" src="img/pet/extra/box_open_comun.mp4" poster="img/pet/extra/box_open_poster.webp"
       muted playsinline webkit-playsinline preload="auto"
       style="width:min(80vw,420px);aspect-ratio:1;border-radius:24px"></video>
```
```js
const v=$('pwBoxVid');v.src=`img/pet/extra/box_open_${d.prize.rarity}.mp4`;v.currentTime=0;v.play();
let shown=false;v.ontimeupdate=()=>{if(!shown&&v.currentTime>=3.5){shown=true;reveal(d)}};
setTimeout(()=>{if(!shown){shown=true;reveal(d)}},5600); // respaldo
```
- `muted` y `playsinline` son obligatorios para que iOS lo reproduzca solo y no lo abra en pantalla completa.
- Precarga: crear el `<video preload="auto">` al abrir el panel de la caja, para que la primera apertura no tarde.
- Hay que añadir los MP4 al precache del SW solo si se quiere uso sin conexión. Si no, conviene dejarlos fuera del precache para no inflarlo (~1 MB los 4).

## Origen (ElevenLabs, flujo gTp0eagm71kCARoy9U9N)
- Copán: nodo `HTbl0ux1SkzMKiIUOukR` (1.ª versión) y nodo `P1RHlpzmH6DfhWO0yyty` (versión final con la escalinata), nano-banana-3.
- Cuadro inicial de la caja: nodo `uq1uDknnGf84OT4IDlTD`. Video: nodo `PnHYkGWhe7Hgra4OkCxv` (Seedance 2.6, 960×960 original).
