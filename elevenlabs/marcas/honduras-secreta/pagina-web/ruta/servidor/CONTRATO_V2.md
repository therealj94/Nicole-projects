# La Gran Carrera del Corazón · contrato del servidor (ya está en producción, apagado)

SQL: `supabase/27_ruta_carrera.sql`. Se suma a `CONTRATO.md`: `ruta_state` y `ruta_seen` siguen igual. En las misiones V2 se usa `ruta_race_start` y `ruta_race_end` **en lugar de** `ruta_start` y `ruta_end`; terminar una carrera también avanza la historia (estrellas, capítulo, pedazo).

`m` = `"1-1"`… · `nivel` = `"explorador" | "aventurero" | "leyenda"` · tiempos en milisegundos · medalla: 0 ninguna, 1 bronce, 2 plata, 3 oro, 4 jade.

**Todos los números son provisionales** y se cambian sin tocar código. El juego debe leerlos de `ruta_race_state()`.

## `ruta_race_state()` — con o sin cuenta
Recortado a un nivel y tres elementos por lista:
```json
{"me": {"1-1": {"explorador": {"ms": 130000, "medal": 2, "score": 5915}}}, "on": false, "gold": {"n": 0, "on": true, "day": 1, "max": 5, "open": true, "today": 0}, "cards": {"1-1": [{"en": "Mangrove: its roots rise into the air to hold it up and help it breathe.", "es": "Mangle: sus raíces salen al aire para sostenerlo y respirar.", "id": "m1_mangle", "got": false}, {"en": "Reef: it is alive. Look, don't touch.", "es": "Arrecife: está vivo. Se mira, no se toca.", "id": "m1_arrecife", "got": false}, {"en": "Skiff: in Oak Ridge it takes you to work, to shop and to visit.", "es": "Lancha: en Oak Ridge se va en ella a trabajar, a comprar y a visitar.", "id": "m1_lancha", "got": true}]}, "goals": {"1-1": [{"en": "Finish without falling", "es": "Llega sin caerte", "id": "o11_sin_caer", "done": false, "secret": false, "tokens": 4}, {"en": "Find the cat", "es": "Encuentra al gato", "id": "o11_gato", "done": true, "secret": true, "tokens": 5}, {"en": "Go under 3 houses", "es": "Pasa por debajo de 3 casas", "id": "o11_casas", "done": true, "secret": false, "tokens": 3}]}, "items": [{"id": "ptabla_pintada", "kind": "tabla", "es": "Tabla pintada", "en": "Painted board", "album": null, "got": true}], "score": {"disc_pts": 200, "time_cap": 8000, "time_pts": 5000}, "chests": ["1-2", "1-3", "1-4", "1-5"], "levels": {"1-1": {"explorador": {"max_ms": 600000, "medals": [3500, 5000, 6500, 8000], "min_ms": 55000, "jade_ms": 102000, "disc_max": 6, "style_max": 3000, "guazalo_ms": 120000}}}, "tokens": {"leyenda": [3, 3, 4, 6], "aventurero": [2, 2, 3, 4], "explorador": [1, 1, 2, 3]}}
```
- `goals` = objetivos; el secreto llega **sin texto** hasta que se cumple. `cards` = postales del álbum. `items` = piezas para Colmillín (`got` = la tiene). Guardar cuál lleva puesta es cosa del juego (en el teléfono).
- `chests` = misiones con cofre disponible hoy. `gold.open` = hoy todavía puede salirle un boleto dorado.
- Sin cuenta: `"guest":true`, `"me":{}`, `"chests":[]`, `"gold":null`.

## `ruta_race_start({m, nivel})` — requiere cuenta
```json
{"m": "1-1", "run": "9270279f-14a3-45e2-8896-69128577d9a3", "gold": null, "chest": {"at": 12, "spot": 0}, "nivel": "explorador"}
```
Llamarla en el instante en que arranca el cronómetro. Pide que la misión anterior esté terminada, en cualquier nivel.
- `chest` = dónde va el cofre de hoy (`null` si ya lo abrió). `gold` = dónde va el **boleto dorado** (casi siempre `null`): `{"spot":2,"at":30}`.
- `spot` es la posición (desde 0) en la lista de escondites de esa misión, que define el juego. `at` = segundo mínimo para poder agarrarlo. **El orden y la cantidad de escondites del mapa deben coincidir con `ruta_race_spots`** (hoy, provisional: 6 de boleto `[15,22,30,38,46,54]` y 4 de cofre `[12,25,35,48]`; se cambian en el panel).

## `golden_claim({run})` — agarrar el boleto dorado
Llamarla **al tocarlo, con la carrera abierta**, y esperar la respuesta antes de `ruta_race_end`. La tirada ya la hizo `ruta_race_start`: no hace falta `golden_roll`.
```json
{"n": 1, "ok": true, "on": true, "day": 1, "max": 5, "num": "HS-668033", "kind": "ruta", "today": 1}
```
Es el mismo boleto dorado de toda la app: misma probabilidad, 1 al día y 5 en total, y deja de salir al cerrar el sorteo. Errores: `El boleto dorado solo se agarra durante la carrera` (antes de `at` o con la carrera cerrada) · `Ya reclamaste este boleto dorado` · `Ya llegaste al máximo de boletos dorados por hoy o en total`.

## `ruta_chest({run})` — abrir el cofre
También durante la carrera y después de `at`. 1 por misión y día; el contenido lo decide el servidor:
```json
{"ok": true, "cacao": 0, "prize": {"type": "tokens", "amount": 7}, "tokens": 1007}
```
`prize` puede ser `{"type":"tokens","amount":5}`, `{"type":"cacao","amount":2}` o `{"type":"pieza","item":{"id":"ptabla_pintada","kind":"tabla","es":"…","en":"…"}}`. Las piezas están **apagadas** hasta que exista el modelo; se encienden en el panel. Errores: `El cofre solo se abre durante la carrera` · `Ya abriste el cofre de hoy en esta misión`.

## `ruta_race_end({run, ms, style, disc, track, extra})`
`ms` = tiempo de carrera sin pausas · `style` = puntos de estilo · `disc` = cuántos descubrimientos (número) · `track` = trayectoria (abajo) · `extra` = `{"goals":["o11_casas"],"cards":["m1_lancha"]}` con los objetivos cumplidos y las postales vistas.
```json
{"ms": 130000, "ok": true, "why": null, "best": 5915, "rank": {"all": {"pos": 1, "above": null, "total": 1}, "week": {"pos": 1, "above": null, "total": 1}}, "cacao": 0, "first": true, "medal": 2, "parts": {"disc": 400, "time": 4615, "style": 900}, "score": 5915, "state": "{…ruta_state()…}", "passed": {"n": 0, "nicks": []}, "ranked": true, "tokens": 18, "cards_new": ["m1_lancha", "m1_pilotes"], "goals_new": [{"en": "Go under 3 houses", "es": "Pasa por debajo de 3 casas", "id": "o11_casas", "secret": false, "tokens": 3}, {"en": "Find the cat", "es": "Encuentra al gato", "id": "o11_gato", "secret": true, "tokens": 5}], "items_new": [], "medal_best": 2, "medals_new": [1, 2], "new_record": false, "beat_guazalo": false}
```
- **El puntaje lo calcula el servidor:** `tiempo = min(time_cap, time_pts × guazalo_ms ÷ ms)`, más estilo, más `disc × disc_pts`. La medalla sale del puntaje; la de jade pide además `ms ≤ jade_ms`.
- `ok:false` con `error` = rechazada (tiempo, estilo o descubrimientos imposibles):
```json
{"ok": false, "cacao": 0, "error": "Tiempo imposible para esta misión", "medal": 0, "score": 0, "state": "{…ruta_state()…}", "ranked": false, "tokens": 0}
```
- `ranked:false` con `why` = la trayectoria no cuadra: la historia avanza y las postales se guardan, pero no entra al ranking ni paga medallas u objetivos. No regañar al jugador.
- `goals_new`, `cards_new`, `items_new`, `medals_new` = lo ganado por primera vez ahora; ya viene sumado en `tokens`. Cada cosa paga una sola vez. Completar las postales de una misión da su tabla especial (`items_new`, si la pieza está encendida).
- `passed` = a quién rebasó en el ranking histórico con esta marca. `rank.*.above` = quién está justo arriba:
```json
{"pos": 3, "above": {"av": "hero", "ms": 118000, "gap": 931, "pos": 2, "nick": "Explorador", "score": 6384}, "total": 3}
```

## Ronda 3: perder, cacao dorado y nombres (`supabase/30_ruta_cacao.sql`)
Todo es aditivo: lo anterior sigue igual.

### Cacao dorado escondido
`ruta_race_start` trae además `cacao` (casi siempre `null`):
```json
{"run":"…","m":"1-1","nivel":"aventurero","chest":null,"gold":null,"cacao":{"spot":1,"at":31,"list":"chest"}}
```
- `list` = en qué lista de escondites está: `"chest"` (los del cofre) o `"cacao"` (lista propia `cacao_at`, si se llena en el panel). Nunca coincide con el escondite del cofre de esa carrera ni sale junto a un boleto.
- Al tocarlo, con la carrera abierta: `ruta_cacao({run})`. Esperar la respuesta antes de `ruta_race_end`.
```json
{"ok":true,"amount":5,"cacao":46,"left":3}
```
`cacao` = saldo · `left` = cuántos más puede encontrar hoy. Errores: `El cacao dorado solo se agarra durante la carrera` · `No hay cacao dorado en esta carrera` · `Ya agarraste este cacao dorado` · `Ya encontraste todo el cacao dorado de hoy`.
- 1 de cada 6 carreras, 3 a 6 de cacao, hasta 4 al día. Después de 40 carreras empezadas en el día ya no sale.

### Perder
Llamar **una vez por cada derrota**:
```js
rpc('ruta_race_end',{run,ms,style:0,disc:0,extra:{lost:{seg:2,why:'escapo',keep:true}}})
```
```json
{"ok":true,"lost":true,"open":true,"ranked":false,"seg":2,"fails":3,"score":0,"medal":0,"tokens":0,"cacao":0,"state":{}}
```
- `keep:true` = la carrera **sigue abierta** para repetir desde el punto de control. Úsenlo siempre al mostrar la derrota: si la persona vuelve a empezar, `ruta_race_start` cierra la anterior sola. Sin `keep` se cierra (`"open":false`).
- `seg` = tramo donde perdió, desde 1 (1-1: 1 Canales, 2 Manglar, 3 La ola, 4 Bahía). `why` = palabra corta en minúsculas (`escapo`, `caidas`, `ola`, `tiempo`, `tiburon`…).
- No entra al ranking, no da medallas ni objetivos y no avanza la historia. Lo que ya agarró (boleto, cofre, cacao) se queda.
- **El tiempo no se reinicia:** al ganar tras repetir desde un punto de control, `ms` y la trayectoria incluyen todos los intentos de esa carrera. El tiempo en la pantalla de derrota es pausa: no se cuenta ni se graba. Cada derrota avisada suma un salto permitido a la trayectoria. Volver a empezar desde el inicio es otra carrera, con el reloj en cero.
- El tiempo máximo del nivel se alarga una vez por cada derrota avisada (hasta 5), así la victoria siempre cuenta. La trayectoria sigue siendo de 450 muestras como mucho: si la carrera se alarga, suban `dt` (hasta 2000).
- Las postales se mandan al ganar.
- Al ganar, `ruta_race_end` trae `fails` = derrotas en esa carrera.

### Nombres de las carreras
`ruta_race_state().names` = `{"1-1":{"es":"Oak Ridge","en":"Oak Ridge","segs":["Canales","Manglar","La ola","Bahía"]}}` y `ruta_race_board` trae `"name":{"es":"Oak Ridge","en":"Oak Ridge"}`. `ruta_state().missions` conserva los nombres de la V1. `ruta_race_state().cacao_gold` = `{"on":true,"left":4,"max":4}`.

## Trayectoria (`track`)
```json
{"v":1,"dt":250,"d":[0,0,40,0,0,0, 31,12,40,-610,2,0]}
```
`d` es una sola lista de enteros, de 6 en 6 por muestra: `p, x, y, z, giro, a`.
- `p` avance de 0 a 10000 · `x,y,z` en centímetros (±200000) · `giro` en grados (−180 a 180) · `a` postura de 0 a 9 (la define el juego: 0 surf, 1 vuelo, …).
- `dt` en ms, fijo, de 100 a 2000. Máximo 450 muestras: usar `dt = max(250, ceil(ms/440))`.
- La primera muestra es en t=0 y la última al llegar, con `p ≥ 9800`. `(muestras − 1) × dt` debe coincidir con `ms` (± 1 `dt` + 250). Las pausas no se graban.
- Caerse y volver a un punto de control puede retroceder; más de 12 saltos imposibles la dejan fuera del ranking.

## `ruta_ghost({m, nivel})`
```json
{"rival":{"kind":"player","nick":"Balam","av":"hero","score":6900,"ms":107000,"track":{"v":1,"dt":250,"d":[]}},
 "mine":{"score":6310,"ms":108200,"track":{"v":1,"dt":250,"d":[]}},"guazalo_ms":120000}
```
`rival` = quien está justo arriba de mí con repetición guardada. Si no hay, o todavía no tengo marca: `{"kind":"guazalo","ms":120000}`, sin `track`. `mine` puede ser `null`. Son repeticiones, no juego en vivo.

## `ruta_race_board({m, nivel, per, n})` — con o sin cuenta
`per` = `"week" | "all"` · `n` hasta 50. **Capítulo:** `m:"c1"` (suma de mis mejores) con un `nivel`, o `nivel:"todos"` para sumar los tres.
```json
{"m":"1-1","nivel":"explorador","per":"week","total":31,"top":[{"pos":1,"nick":"Balam","av":"hero","score":8120,"ms":95000,"me":false}],
 "me":{"pos":4,"score":6845,"ms":108200},"above":{"pos":3,"nick":"Eneli","av":"hero","score":6900,"ms":107000,"gap":56}}
```
En el capítulo, `ms` es la suma de tiempos. `me` y `above` pueden ser `null`.

Los errores se lanzan como en `CONTRATO.md` (`Primero termina la misión 1-1`, `Partida no válida`, `Esta partida ya terminó`, `Nivel no válido`…). Ranking, medallas, objetivos y cofres no dan boletos del sorteo; solo el boleto dorado, que es una sorpresa y puede no salir (decirlo así en el juego).

## Ids
- **Objetivos 1-1** (provisionales): `o11_casas`, `o11_rasante`, `o11_sin_caer`, `o11_gato` (secreto). Las demás misiones se agregan como filas en `ruta_objectives`.
- **Postales:** los `id` de `descubre` en `borrador/data/ruta_lugares.json`. 1-1: `m1_lancha`, `m1_pilotes`, `m1_iglesia`, `m1_mangle`, `m1_arrecife`.
- **Piezas:** `ptabla_oak_ridge` (álbum 1-1), `ptabla_pintada`, `psombrero_pescador`, `pestela_jade`.

## Oak Ridge V3: valores vigentes (`supabase/31_oak_ridge_v3.sql`)
Medidos con carreras simuladas del juego publicado. El juego usa lo que diga `levels`.

| Nivel | `guazalo_ms` | `jade_ms` | Bronce, plata, oro, jade |
|---|---|---|---|
| explorador | 115000 | 110000 | 0, 7500, 8800, 9800 |
| aventurero | 120000 | 112000 | 0, 6500, 8000, 10000 |
| leyenda | 112000 | 110000 | 0, 6500, 8000, 10500 |

- **Ganar siempre da bronce** (su puntaje es 0). `min_ms` = 75000.
- Los 9 400–11 300 puntos de Explorador se midieron con `gz:150000`, el valor local de `LV` en `ruta2.js`. Con los 115000 pedidos bajan unos 1 600 puntos y el jade en 11 500 no se podía alcanzar; por eso cambian las medallas propuestas. Conviene copiar esta tabla a `LV` (`gz`, `jade`, `med`), que se usa cuando no hay servidor.
- **Escondites:** mismo orden y cantidad que `boletos` y `cofres`. `gold_at` = `[5,8,27,38,49,57]`, `chest_at` = `[9,30,54,58]`, `cacao_at` vacío (usa los del cofre). Si cambia el recorrido, hay que volver a medir.
- **Pieza `ptabla_oak_ridge`:** ahora se llama "Tabla cayuco / Cayuco board".
- `extra.el` (`"jade" | "olla"`): se puede mandar sin error, pero todavía no se guarda.

## Oak Ridge con fondo real (`?ruta=3`): mediciones y propuesta, SIN APLICAR
Medido el 29 de diciembre sobre 126ba00: 120 carreras simuladas (40 por nivel), sin cines, más 6 con trayectoria pasadas por el servidor en transacciones deshechas. El jugador simulado recoge casi todo el jade, así que su estilo siempre topa el máximo; hay que confirmar con personas. **La 1-1 en producción sigue con los valores de la V3 (`?ruta=2`).**

| Nivel | Tiempo del jugador simulado | Hoy en el servidor | Propuesta: `guazalo_ms` / `jade_ms` | Propuesta: bronce, plata, oro, jade |
|---|---|---|---|---|
| explorador | 133–150 s | todos bronce, jade imposible | 150000 / 140000 | 0, 8000, 8300, 8500 |
| aventurero | 124–161 s | todos oro, jade imposible | 140000 / 128000 | 0, 9300, 9700, 10050 |
| leyenda | 116–157 s | todos oro, jade imposible | 130000 / 120000 | 0, 10500, 11100, 11450 |

- **Límites:** `min_ms` 75000 y `max_ms` 600000 no rechazan a nadie. Propuesta: `min_ms` 90000. `style_max` (3000, 4500, 6000) queda igual.
- **Los 10663 puntos** de la prueba (2:35.0) salen del `gz` local (237534): el servidor de hoy daría 6709, bronce. Con los valores locales de `ruta3.js` (`Z(...)`) las 120 carreras sacan jade. Al llegar `levels`, esos valores se reemplazan solos; conviene igualarlos a esta tabla.
- **`?ruta=2` y `?ruta=3` no pueden compartir la 1-1 a la vez:** mezclarían ranking, medallas y tramos. Los valores se cambian el día que la 3 reemplace a la 2.

### Escondites propuestos
Mismo orden que las listas del servidor. `t` = segundo del video del tramo. Mínimo = 85 % de la llegada más rápida medida en cualquier nivel. No se ponen en la bahía porque su video se repite.

| Boleto | Tramo, `t` | Llegada más rápida | Mínimo | | Cofre | Tramo, `t` | Llegada más rápida | Mínimo |
|---|---|---|---|---|---|---|---|---|
| 0 | canales 6 | 11,3 s | 9 | | 0 | canales 13 | 16,7 s | 14 |
| 1 | canales 21 | 22,8 s | 19 | | 1 | manglar 17 | 54,9 s | 46 |
| 2 | boca 8 | 33,2 s | 28 | | 2 | arrecife 17 | 71,2 s | 60 |
| 3 | manglar 11 | 50,3 s | 42 | | 3 | vuelo 20 | 89,7 s | 76 |
| 4 | arrecife 14 | 68,9 s | 58 | | | | | |
| 5 | vuelo 13 | 83,4 s | 70 | | | | | |

`gold_at` = `[9,19,28,42,58,70]`, `chest_at` = `[14,46,60,76]`, `cacao_at` vacío. Los mínimos vigentes no bloquean a nadie en este recorrido, solo quedan flojos. Falta que el equipo del juego ponga lado y altura (`x`, `h`) sin chocar con los peligros.

### Lo que falta en `ruta3` para conectarse
1. `m:'1-1'` en `ruta3-oakridge.js`.
2. `traza(ms)`: hoy no existe, y sin trayectoria la victoria **no entra al ranking ni paga medallas ni objetivos**. Las coordenadas del mundo vuelven a cero en cada tramo y contarían como saltos. Sirve usar el recorrido: `p = s / s final × 10000`, `x` = lado, `y` = alto, `z` = −`s` (en cm), giro 0. Así probadas, las 6 trayectorias entraron al ranking.
3. `sorpresas(x)`: hoy no existe, así que no se dibuja boleto, cofre ni cacao.
4. `metas()`: devuelve vacío; ninguno de los 4 objetivos se puede cumplir. Casas, vuelo rasante y gato son del recorrido anterior: decir cuáles quedan o cuáles se cambian.
5. Postales: `descubre:/^$/` las apaga; así no se completa el álbum ni se gana la Tabla cayuco.
6. `lost.seg` llega de 1 a 13 y el servidor tiene 4 nombres. Al cambiar: `segs` = La llegada, Los canales, Las casas, El muelle, La boca, El manglar, El laberinto, El barco hundido, El arrecife, La ola, El vuelo, La vuelta, La bahía.
