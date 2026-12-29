# Ruta Catracha · contrato del servidor (ya está en producción)

SQL: `supabase/24_ruta.sql`. Las respuestas de abajo son reales, sacadas de pruebas. Todas se llaman con `supabase.rpc(nombre, args)`.

## `ruta_state()` — con o sin cuenta
```json
{"on": false, "pay": {"star": 4, "cacao": 20, "mission": 8}, "reto": {"hard": {"goal": 800}, "facil": {"goal": 200}, "medio": {"goal": 450}}, "seen": ["c1_apertura"], "cacao": 46, "stars": {"1-1": 2, "1-2": 1, "1-3": 2, "1-4": 2, "1-5": 3}, "pieces": [1], "tokens": 1090, "best_inf": 950, "chapters": 1, "missions": [{"en": "Fair Night", "es": "Noche de feria", "id": "1-1", "min_s": 30}, {"en": "Shark!", "es": "¡Tiburón!", "id": "1-2", "min_s": 30}, {"en": "The Broken Sky", "es": "El cielo roto", "id": "1-3", "min_s": 30}, {"en": "Little Steps to the Sea", "es": "Pasitos al mar", "id": "1-4", "min_s": 30}, {"en": "The Junk Machine", "es": "La Chatarra", "id": "1-5", "min_s": 60}], "chapter_open": 1}
```
- Sin cuenta: lo mismo con `"guest":true`, todo vacío y sin `tokens` ni `cacao`.
- `on` = interruptor de lanzamiento. Con `on:false` todo funciona igual; el juego solo se muestra con `?ruta=1`.
- `chapters` = capítulos publicados · `chapter_open` = hasta dónde puede jugar esta persona · `pieces` = capítulos completos.
- `pay`, `reto` y `missions[].min_s` salen de los ajustes: no los escriban fijos en el juego.

## `ruta_start({m})` — `m` = `"1-1"`…`"1-5"` o `"inf"`; requiere cuenta
```json
{"m": "1-1", "run": "09f70cc0-7cae-4e87-a51d-a48d2628b459", "min_s": 30}
```
`"inf"`:
```json
{"run": "b7886dfc-9edc-457c-aa2b-1c8c24f26bbf", "prize": true, "plays_left": null, "started_at": "2026-12-29T02:23:52.739456+00:00"}
```
Llamarla cuando empieza a correr la partida, **no** antes de la cinemática. Empezar otra misión cierra la que estaba abierta. Un punto de control sigue siendo la misma partida.

## `ruta_end({run, ok, stars, score, stats})`
Misión terminada por primera vez (y capítulo completo):
```json
{"ok": true, "win": true, "rank": null, "cacao": 20, "first": true, "stars": 2, "state": "{…ruta_state()…}", "tokens": 12, "stars_now": 2, "new_record": false}
```
Misión perdida (`ok:false`):
```json
{"ok": true, "win": false, "rank": null, "cacao": 0, "first": false, "stars": 0, "state": "{…ruta_state()…}", "tokens": 0, "stars_now": 0, "new_record": false}
```
Rechazada:
```json
{"ok": false, "rank": null, "cacao": 0, "error": "La misión terminó demasiado rápido", "first": false, "stars": 0, "state": "{…ruta_state()…}", "tokens": 0, "new_record": false}
```
Infinito (mandar `ok:false`, `stars:0`; `stats.lvl` = zonas visitadas):
```json
{"ok": true, "dur": 100.0, "lvl": 4, "best": 420, "rank": 1, "bonus": 0, "coins": 6, "first": false, "medal": 2, "prize": true, "score": 420, "stars": 0, "state": "{…ruta_state()…}", "lvl_up": true, "points": 1066, "ticket": false, "tokens": 6, "lvl_now": 4, "coins_cap": 0, "medal_now": 2, "new_record": false, "coins_today": 6}
```
- **`ok` en la respuesta = el servidor aceptó la partida. `win` = misión superada** (solo historia). Miren los dos.
- `stars` = mejor resultado guardado · `stars_now` = las de esta vez · `first` = primera vez que la termina · `rank` = puesto semanal (solo `inf`).
- `tokens` y `cacao` = lo ganado ahora. Repetir da 0; subir de estrellas paga solo las nuevas.
- `stats` es un objeto libre de hasta 4000 caracteres.

**Límites:** duración mínima 30 s (M1–M4) y 60 s (M5); máximo 45 min abierta; puntaje máximo `25 × segundos + 50`. Infinito: `14 × segundos + 3`, 25 min, tokens = puntaje ÷ 30 (máximo 6 y al menos 10 s). Si una misión real puede durar o puntuar distinto, avisen: es solo un dato en `ruta_missions` o `games_ruta`.
**El reloj del servidor no se pausa.**

## `ruta_seen({id})`
```json
{"ok": true, "seen": ["c1_apertura"]}
```
El id debe ser como `c1_apertura`.

## Infinito: Reto, dorado y ranking (funciones que ya existían, con `g:"ruta"`)
- `golden_roll({run, g:"ruta"})` justo después de `ruta_start("inf")` → `{"hit":false}` o:
```json
{"q": null, "at": 9, "hit": true, "cell": null}
```
  Después de `ruta_end` aceptado: `golden_claim({run})`. En la historia no hay boleto dorado (responde error).
- `reto_start({g:"ruta", tier:"facil|medio|hard", bet})`:
```json
{"cfg": {"g": "ruta", "m": 1.4, "bet": 6, "goal": 200, "tier": "facil", "cacao": 3}, "run": "8e5609cb-709d-4b33-88ab-2efd58244b82", "reto": "e50e0db4-6684-45c0-ba5c-61cf1a1089b7", "cacao": 3, "prize": 9, "fichas": 1066}
```
  Se termina con **`reto_end({run, score, lvl:0})`**, no con `ruta_end`:
```json
{"ok": true, "bet": 6, "win": true, "game": "ruta", "goal": 200, "mult": 1.4, "need": null, "tier": "facil", "cacao": 42, "error": null, "score": 460, "fichas": 1090, "payout": 9, "rewards": [{"en": "Complete a Challenge Mode in any game", "es": "Cumplí un Modo Reto en cualquier juego", "id": "reto1", "type": "goal", "fichas": 5}, {"id": "retador", "type": "ach", "fichas": 10}], "cacao_won": 3}
```
- `game_board({g:"ruta", per:"week|all|day", n:50})`:
```json
{"me": {"gap": 0, "pos": 1, "best": 950, "nick": "Explorador"}, "per": "week", "top": [{"av": "hero", "me": true, "pos": 1, "best": 950, "nick": "Explorador"}], "total": 1}
```

## Errores que lanza (mostrar `error.message`)
- Sin cuenta: `permission denied for function ruta_start`. Revisen la sesión antes de llamar.
- `Primero termina la misión 1-2` · `Misión no válida` · `Ese capítulo todavía no está abierto`
- `Partida no válida` (no existe o es de otra persona) · `Esta partida ya terminó`
- `Muchas partidas seguidas: espera un minuto` (20 por minuto) · `Escena no válida` · `Esta partida es un reto: termina con reto_end`
- Solo `inf`: `Más despacio` (menos de 0,8 s entre partidas) · `La sala de juegos está cerrada`

## Capítulos 2–6
Insertar filas en `ruta_missions` (`2-1`, …) y subir "Capítulos abiertos" en el panel. No hay que tocar funciones.
