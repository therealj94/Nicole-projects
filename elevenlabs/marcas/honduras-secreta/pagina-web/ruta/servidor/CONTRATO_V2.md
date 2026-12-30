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

## Lanzamiento: Oak Ridge real (1-1), Copán (2-1) y La Mosquitia (3-1), EN VIVO desde el 29 de diciembre
`?ruta=3` reemplaza a `?ruta=2`. Los archivos, el orden y cómo volver atrás están en `lanzamiento/LANZAMIENTO.md`. Si el interruptor se apaga, el juego deja de abrir partidas (`mis` solo se usa con `on:true`).

### Números para `medido` y para el servidor
**Medición final** con la dificultad fija: 72 carreras simuladas en Oak Ridge, 75 en Copán y 72 en La Mosquitia. Las cinco postales suman 1000 puntos y están incluidas: `disc_max` es 5. `est` (`style_max`) es 3000, 4500 y 6000 en Oak Ridge y Copán, y 5500, 6500 y 8000 en La Mosquitia. `max_ms` 600000. En La Mosquitia el estilo se ajustó por cálculo al valor final de los silbidos (`eco:40`), y no se volvió a correr con la cura final de aventurero. Falta confirmarlo todo con personas.

| Lugar | Nivel | Tiempo simulado | `gz` / `jade` | `med` | `min_ms` |
|---|---|---|---|---|---|
| Oak Ridge | explorador | 131–143 s | 150000 / 140000 | 0, 8400, 8900, 9500 | 90000 |
| Oak Ridge | aventurero | 121–153 s | 140000 / 128000 | 0, 9700, 10300, 11050 | 90000 |
| Oak Ridge | leyenda | 116–162 s | 130000 / 120000 | 0, 10900, 11700, 12450 | 90000 |
| Copán | explorador | 108–120 s | 133000 / 111000 | 0, 8400, 9700, 10050 | 68000 |
| Copán | aventurero | 97–139 s | 119500 / 99500 | 0, 9700, 11200, 11500 | 68000 |
| Copán | leyenda | 90–116 s | 109000 / 92500 | 0, 11100, 12550, 12900 | 68000 |
| La Mosquitia | explorador | 137–146 s | 170000 / 142000 | 0, 9800, 11500, 12500 | 82000 |
| La Mosquitia | aventurero | 122–150 s | 158000 / 126000 | 0, 10800, 12400, 13500 | 82000 |
| La Mosquitia | leyenda | 110–130 s | 142000 / 113000 | 0, 11500, 13500, 15000 | 82000 |

En La Mosquitia no hay a quién alcanzar: `guazalo_ms` es solo el tiempo de referencia del puntaje. No mostrar "le ganaste a Don Guazalo" ni el fantasma `kind:'guazalo'`.

El jugador simulado principiante saca casi siempre plata, el bueno oro, y el jade pide ir rápido y juntar casi todas las postales.

### Escondites (orden de `esconde`)
Mínimo = 85 % de la llegada más rápida medida. Si el juego cambia un tramo o un segundo, hay que volver a medir.

| Lugar | Boleto: tramo y segundo → mínimo | Cofre → mínimo |
|---|---|---|
| Oak Ridge | canales 6 → 9, canales 21 → 19, boca 8 → 28, manglar 11 → 42, arrecife 14 → 58, vuelo 13 → 70 | canales 13 → 14, manglar 17 → 46, arrecife 17 → 60, vuelo 20 → 76 |
| Copán | parque 4,6 → 8, girasoles 7,3 → 18, cafetal 11,25 → 30, vado 5,6 → 47, vuelo 5,6 → 54, regreso 4,1 → 72 | parque 10,6 → 11, girasoles 5,3 → 17, cafetal 8,16 → 28, regreso 6,2 → 74 |
| La Mosquitia | rio 6,4 → 3, garganta 12,4 → 13, rapidos 2,2 → 17, copas 8,4 → 41, sabana 8,1 → 57, barra 1,6 → 66 | garganta 3,9 → 7, rapidos 5,9 → 19, copas 2,1 → 36, sabana 15 → 62 |

En La Mosquitia no hay escondites en los petroglifos, la laguna ni la casa.

`cacao_at` va vacío: el cacao dorado usa los escondites del cofre.

### Objetivos y postales
Los ids de objetivo empiezan con `o` y los de postal con `m`; la base rechaza otros.

| Lugar | Objetivos (tokens, una vez) | Postales |
|---|---|---|
| Oak Ridge | `o11_sin_caer` 4, `o11_aros` 3, `o11_rayo` 3, `o11_marcas` 5 (secreto) | `m1_lancha`, `m1_pilotes`, `m1_corredor`, `m1_mangle`, `m1_arrecife` |
| Copán | `o21_sin_caer` 4, `o21_aros` 3, `o21_rampas` 3, `o21_flores` 5 (secreto) | `m21_girasoles`, `m21_cafe`, `m21_rio`, `m21_guaras`, `m21_escalinata` |
| La Mosquitia | `o31_sin_caer` 4, `o31_ecos` 3 (25 silbidos), `o31_seguidos` 3 (12 seguidos), `o31_melodia` 5 (secreto) | `m31_rio`, `m31_garganta`, `m31_reserva`, `m31_pinos`, `m31_pipante` |

Ids de La Mosquitia confirmados con Juego: `lug:'mosquitia'`, `mis:'3-1'`, `clave:'hsg_ruta5'`. Metas de silbidos acordadas con Juego: con 15 y 6 salían en casi todas las carreras. `o31_sin_caer` es llegar sin que Apawsa se apague ni una vez.

### Derrotas
`lost.seg` va de 1 a 13 en Oak Ridge y de 1 a 11 en Copán (la Escalinata cuenta como tramo propio, el 10). En La Mosquitia, de 1 a 11: la olla es el 4, entre los rápidos y las piedras grabadas. El servidor ya tendrá esos nombres para el panel.

### Orden y capítulos
Copán pide haber terminado Oak Ridge y "Capítulos abiertos" en 2; La Mosquitia, Copán y 3. Si no, responde "Primero termina la misión 1-1" o "Ese capítulo todavía no está abierto". Ranking del lugar: `ruta_race_board('2-1', nivel)`; del capítulo: `ruta_race_board('c2', 'todos')`.

### Viaje seguido (`?ruta=todo`)
Cada lugar es una partida normal: `ruta_race_start` al empezar y `ruta_race_end` al terminar, antes de abrir el siguiente. Repetir el viaje no paga otra vez. Un `ruta_race_end` repetido **no devuelve el mismo resultado**: responde el error "Esta partida ya terminó"; tratarlo como ya registrado y seguir. Empezar una partida nueva cierra la que estaba abierta, que ya no se puede cobrar.

## Rankings (32_rankings.sql, en vivo)

Todas funcionan sin cuenta. `per` = `all` | `week` | `day`; `n` hasta 50; una fila por persona. Formato común `{per, total, top:[{pos,nick,av,best,me,…}], me}`; `me` = `{pos,best,gap,nick,av,…}` aunque esté fuera de `top`, o `null` si no hay cuenta o marca. `gap` = lo que falta para pasar al de arriba (0 en el puesto 1).

| Llamada | Argumentos | Extra en cada fila y en `me` |
|---|---|---|
| `ruta_race_board` | `m` `1-1`/`2-1`/`3-1`, `nivel` `todos`/`explorador`/`aventurero`/`leyenda`, `per` (por defecto `week`) | `lv`, `ms`, `score` (= `best`); arriba `name`, `above` |
| `ruta_total_board` | `per` | `lugares`, `ms` total, `marcas:[{m,lv,best,ms}]`; arriba `de` (lugares abiertos) |
| `cruza_board` | `nivel` `todos`/`facil`/`medio`/`hard`, `per` | `lv`, `title`, `frame`, `trophy`; `best` es el multiplicador (decimal) |
| `game_board` | `g` `vuelo`/`atrapa`/`memoria`/`trivia`, `per` | — |

- `per` = `day` en `ruta_race_board` solo vale para un lugar; en `cN` responde la semana.
- El histórico de `game_board` y `game_record` ahora incluye las partidas en Modo Reto, como ya hacían semana y hoy.
- Sin apodo se muestra `Jugador NNN`, nunca nombre real ni correo.
- `fichas_board` y `ruta_race_board` por nivel responden igual que antes. Volver atrás: `antes_32.sql`.

## Vuelo antes de crear cuenta (33_vuelo_invitado.sql) — PREPARADO, SIN APLICAR

| Llamada | Quién | Respuesta |
|---|---|---|
| `guest_start` `{g:'vuelo'}` | sin cuenta | `{ticket}` |
| `guest_end` `{ticket,score,lvl}` | sin cuenta | `{ok:true,score,pos,total,hoy:{pos,total},vence}` o `{ok:false,error}` |
| `guest_claim` `{ticket}` | con cuenta | `{ok:true,score,best,pos,total}` |

- `pos`/`total` son del histórico y ya la cuentan a ella; `hoy` es lo mismo para el día. Con 0 puntos `pos` es `null` y no se puede guardar.
- Un cierre por partida, un puntaje por cuenta, vence 48 h después de jugar. Repetir `guest_claim` con el mismo ticket y cuenta responde lo mismo.
- Errores (excepción): Juego no válido · La sala de juegos está cerrada · Más despacio: espera un momento · Partida no válida · Esta partida ya terminó · Ese puntaje ya venció · Ese puntaje ya se guardó en otra cuenta · Tu cuenta ya guardó un puntaje · Ese vuelo no sumó puntos.
- No da tokens, cacao, medalla, boleto, desafío ni día activo de referidos. Aplicar: borrar la línea SEGURO y correr el archivo. Volver atrás: `antes_33.sql`.
