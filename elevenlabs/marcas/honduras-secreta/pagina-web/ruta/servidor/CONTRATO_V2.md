# La Gran Carrera del Corazón · contrato del servidor

SQL: `supabase/27_ruta_carrera.sql`. Se suma a `CONTRATO.md`: `ruta_state` y `ruta_seen` siguen igual. En las misiones V2 se usa `ruta_race_start` y `ruta_race_end` **en lugar de** `ruta_start` y `ruta_end`; terminar una carrera también avanza la historia (estrellas, capítulo, pedazo).

`m` = `"1-1"`… · `nivel` = `"explorador" | "aventurero" | "leyenda"` · tiempos en milisegundos · medalla: 0 ninguna, 1 bronce, 2 plata, 3 oro, 4 jade.

**Todos los números son provisionales** y se cambian sin tocar código. El juego debe leerlos de `ruta_race_state()`.

## `ruta_race_state()` — con o sin cuenta
```json
{"on":false,"levels":{"1-1":{"explorador":{"guazalo_ms":120000,"min_ms":55000,"max_ms":600000,"style_max":3000,"disc_max":6,"medals":[3500,5000,6500,8000],"jade_ms":102000}}},
 "score":{"time_pts":5000,"time_cap":8000,"disc_pts":200},"tokens":{"explorador":[1,1,2,3],"aventurero":[2,2,3,4],"leyenda":[3,3,4,6]},
 "me":{"1-1":{"explorador":{"score":6310,"ms":108200,"medal":2}}}}
```
Sin cuenta: `"guest":true` y `"me":{}`.

## `ruta_race_start({m, nivel})` — requiere cuenta
```json
{"run":"uuid","m":"1-1","nivel":"explorador"}
```
Llamarla en el instante en que arranca el cronómetro. Pide que la misión anterior esté terminada, en cualquier nivel.

## `ruta_race_end({run, ms, style, disc, track})`
`ms` = tiempo de carrera sin pausas · `style` = puntos de estilo · `disc` = cuántos descubrimientos (número) · `track` = trayectoria (abajo).
```json
{"ok":true,"ranked":true,"why":null,"score":6845,"parts":{"time":5545,"style":900,"disc":400},"ms":108200,"medal":3,"medal_best":3,"medals_new":[3],"beat_guazalo":true,
 "new_record":true,"best":6845,"tokens":2,"cacao":0,"first":false,
 "rank":{"week":{"pos":4,"total":31,"above":{"nick":"Guara 1234","av":"hero","score":6900,"ms":107000,"gap":56}},"all":{"pos":9,"total":80,"above":null}},
 "passed":{"n":3,"nicks":["Balam","Eneli","Guara 5521"]},"state":{}}
```
- **El puntaje lo calcula el servidor:** `tiempo = min(time_cap, time_pts × guazalo_ms ÷ ms)`, más estilo, más `disc × disc_pts`. La medalla sale del puntaje; la de jade pide además `ms ≤ jade_ms`.
- `ok:false` con `error` = rechazada (tiempo, estilo o descubrimientos imposibles).
- `ranked:false` con `why` = la trayectoria no cuadra: la historia avanza, pero no entra al ranking ni paga medalla. No regañar al jugador.
- `passed` = a quién rebasó en el ranking histórico con esta marca. `state` = `ruta_state()`.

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

Los errores se lanzan como en `CONTRATO.md` (`Primero termina la misión 1-1`, `Partida no válida`, `Esta partida ya terminó`, `Nivel no válido`…). La historia y la carrera nunca dan boletos del sorteo.
