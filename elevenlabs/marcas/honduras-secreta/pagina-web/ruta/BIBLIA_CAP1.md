# Ruta Catracha · Biblia del capítulo 1 (contrato entre equipos)

Este archivo manda. Si un equipo necesita cambiar un id o un nombre, lo cambia aquí y avisa.

## La historia
> **Manda `HISTORIA_CORAZON.md`.** El giro y las escenas de abajo quedan reemplazados por ese archivo.

**El Corazón de Jade** (fantasía) guarda la luz de Honduras. La noche de una feria en Roatán, **Don Guazalo** lo roba, se le resbala y el Corazón estalla en **6 pedazos** que cruzan el cielo hacia seis lugares. Los colores empiezan a apagarse. Colmillín sale tras ellos.

**Colmillín:** valiente, bromista, algo presumido; habla catracho ("púchica", "macizo", "vos", "cipotes").

**Don Guazalo:** el rival. Un guazalo (tacuazín) bajito, elegante y torpe: hocico blanco, orejas negras, cola pelada, chaleco verde remendado con el logo de Honduras Secreta bordado, sombrero de junco abollado y gafas de aviador. Se cree un genio. Cuando se asusta se hace el muerto. Maneja **La Chatarra**, máquina casera hecha de hamaca, ventilador de techo, llantas y ollas, que sirve en aire, agua y tierra y siempre se le cae una pieza. Frase: "¡Todo fríamente calculado!".

**Giro guardado para el final de la historia (no revelar):** Don Guazalo era el guardián del Corazón. Lo robó para salvarlo de una sombra que venía por él.

## Capítulo 1: "La noche que se rompió el cielo" (Roatán → La Mosquitia)
| # | Misión | Modo y lugar | Meta | Momento grande |
|---|---|---|---|---|
| 1 | Noche de feria | Tierra, muelle y playa de Roatán, atardecer | Perseguir a Don Guazalo por la feria; enseña a jugar | Explota la bodega de cohetes: el cielo se llena de luces |
| 2 | ¡Tiburón! | Agua, en tabla, arrecife de Roatán | Juntar 3 chispas de jade en orden | El tiburón salta por encima en cámara lenta |
| 3 | El cielo roto | Aire, tormenta sobre el Caribe | Cruzar la tormenta por los anillos de viento antes de que se cierre | Un rayo parte un mástil; giro dentro de una tromba |
| 4 | Pasitos al mar | Tierra, playa de La Mosquitia, amanecer | Llevar 12 tortuguitas al agua sin perder el ritmo | Ola gigante que las recibe |
| 5 | La Chatarra | Agua → aire → tierra, Río Plátano; el jugador elige ruta en 2 puntos | Persecución final en 3 fases; Don Guazalo suelta ollas, llantas y hamacas con patrones | Se parte el tronco gigante, La Chatarra explota en piezas y nadie sale herido |

Estrellas: ⭐ terminar · ⭐⭐ meta de habilidad (sin chocar más de N / tiempo) · ⭐⭐⭐ reto oculto a la vista (todas las monedas de jade, 5 roces seguidos, camino secreto…).
Dificultad: 1 fácil, 2 media, 3 media alta, 4 de ritmo, 5 difícil. Punto de control por fase.

**Capítulos 2–6 en el mapa (siluetas, "Próximamente"):** Pico Bonito, Copán, Lago de Yojoa, Tegucigalpa, isla del Tigre (Amapala).

## Cinemáticas (720×1280, H.264, sin texto dentro)
Archivos: `borrador/vid/ruta/<id>.mp4` + `<id>.jpg` (póster y respaldo) + audio mezclado en el mp4 por idioma: `<id>_es.mp4`, `<id>_en.mp4`. Subtítulos en `borrador/vid/ruta/cines.json`: `{id:{dur,subs:[{t0,t1,es,en}]}}`.
- `c1_apertura` (10–15 s, antes de M1): feria de noche en el muelle; el Corazón brilla en un pedestal; pata de Don Guazalo; se resbala; estalla en 6 luces; cara de Colmillín iluminada. Termina con Colmillín corriendo visto desde atrás en el muelle, hora dorada-violeta (= primer cuadro de M1).
- `c1_rival` (6–8 s, después de M1): Don Guazalo arranca La Chatarra sobre el agua, se ríe, se le cae una olla. Termina en el mar turquesa.
- `c1_antes` (6–8 s, antes de M5): niebla en el río; un ojo de luz de jade; La Chatarra sale de la niebla.
- `c1_final` (10–12 s, después de M5): el primer pedazo encaja y vuelve el color; Don Guazalo, tirado haciéndose el muerto, abre un ojo y susurra; una sombra enorme pasa sobre la selva. Corte a negro.

## Voces: `borrador/snd/ruta/<id>_<es|en>.mp3` y `borrador/snd/ruta/voces.json` = `{id:{who,es,en,dur_es,dur_en}}`
C = Colmillín (`5rpOswWClIYBLr0xKelj`). G = Don Guazalo (`Qhbp8SQ9mTHPRWTDOvBm`, voz diseñada "Don Guazalo - Ruta Catracha", ronca y malvada con gracia, elegida por la usuaria; la misma en ES y EN).

**Cinemáticas**
- `c1_ap_1` C: "Dicen que Honduras tiene un corazón… y que brilla más que el sol."
- `c1_ap_2` G: "¡Todo fríamente calculado! Ups."
- `c1_ap_3` C: "¡No, no, no! ¡El Corazón de Jade!"
- `c1_ri_1` G: "¡Alcanzame si podés, plumero con sombrero!"
- `c1_ri_2` C: "¿Plumero? ¡Ahora sí te pasaste, guazalo!"
- `c1_an_1` C (susurro): "Shhh… ahí está. Y hoy no se me escapa."
- `c1_fi_1` C: "¡Uno! Faltan cinco."
- `c1_fi_2` G (susurro, serio): "No entendés, pajarito… yo lo estaba escondiendo."
- `c1_fi_3` C: "¿Escondiendo… de quién?"

**Misiones** (inicio `mN_ini`, final `mN_fin`)
- `m1_ini` C: "¡Alto ahí, Don Guazalo! ¡Eso no es suyo!" · `m1_fin` C: "¡Púchica! Se fue por el mar. ¡Pasame la tabla!"
- `m2_ini` C: "Tres chispas de jade. En orden, y sin mojarme el sombrero." · `m2_fin` C: "¿Vieron ese animalón? ¡Casi soy ceviche!"
- `m3_ini` C: "Esa tormenta no es normal. ¡Alas, no me fallen!" · `m3_fin` C: "¡Tierra! La Mosquitia… qué cosa más linda."
- `m4_ini` C: "Tortuguitas, síganme los buenos pasos. ¡Al mar!" · `m4_fin` C: "¡Todas al agua! Creo que tengo arena en el ojo…"
- `m5_ini` C: "¡Se acabó el paseo, Don Guazalo!" · `m5_f2` G: "¡Fase dos! ¡Bueno… la inventé ahorita!" · `m5_f3` G: "¡La olla de mi mamá no!" · `m5_fin` C: "¡Ese pedazo vuelve a casa!"

**Momentos:** `tiburon` C (muy estirado, para cámara lenta): "¡Púúúchicaaa… un tiburóóón!" · `cohetes` C: "¡Mi madre, qué luces!" · `rayo` C: "¡Ay, mis plumas!" · `ola` C: "¡Agárrense, que ahí viene!" · `tronco` C: "¡Tronco va!"

**Reacciones** (3 variantes cada una, `_1 _2 _3`): `pelito` ("¡Por un pelito!"), `choque`, `combo`, `iman`, `turbo`, `escudo`, `lento`, `estrella`, `perder` (anima, nunca regaña), `record`; de G: `burla`.

## Sonidos: `borrador/snd/ruta/fx/<id>.mp3` · música `borrador/snd/ruta/mus/<id>.mp3` (en bucle limpio)
fx: moneda, jade, salto, aterriza, desliza, aleteo, remo, olas_loop, viento_loop, selva_loop, trueno, rayo, cohete_sube, cohete_revienta, explosion, bum_grave, tiburon_salta, chapuzon, vaca, claxon, perro, cangrejos, pelicano, choque, roce, combo_1..5, poder, slowmo_in, slowmo_out, corazon, latido, estrella, victoria, derrota, chatarra_loop, olla.
música: feria (M1), arrecife (M2), tormenta (M3), tortugas (M4), persecucion (M5, 3 capas de intensidad: persecucion_1.._3), mapa, infinito.

**Cómo usar el audio (listo):**
- Reacciones: `<id>_<1|2|3>_<es|en>.mp3` (ej. `pelito_2_es.mp3`). Textos y duraciones en `voces.json`.
- Bucles (`*_loop` y toda la música): cada archivo trae 0,1 s repetido antes y después. Usar Web Audio con `source.loop=true`, `loopStart=loop_start`, `loopEnd=loop_end` y arrancar en `start(0, loop_start)`. Datos en `mus/loops.json` y `fx.json` (este en `snd/ruta/fx.json`). No usar `<audio loop>`: repetiría el margen.
- `persecucion_1` (marimba, metales, percusión ligera), `_2` (bajo y guitarra), `_3` (tambores): arrancar las tres a la vez con el mismo `start(t)` y subir el volumen de cada capa por fase. Sumadas dan el tema completo.
- **Oak Ridge (V2):** `mus/oakridge_1` (agua en calma: guitarra y bajo), `_2` (agua rápida: tambores), `_3` (vuelo: cuerdas, cornos, marimba y steel pan). Las tres arrancan juntas; la 3 sube en 1–2 s al despegar y baja al tocar agua.
- **Oak Ridge, bucles por velocidad:** mezclar `tabla_loop` ↔ `tabla_rapida_loop` y `planeo_suave_loop` ↔ `planeo_rapido_loop` según velocidad; `muelle_loop` y `techo_lamina_loop` mientras la tabla toca esa superficie; `manglar_loop` y `pueblo_loop` por zona.
- **Oak Ridge, golpes:** `giro`, `salpicon_grande`, `salpica`, `despegue`, `alas_abre`, `alas_bate`, `techo_golpe`, `muelle_golpe`, `roce_agua`, `tunel_sale`, `gaviotas`, `pelicano_vuela`, `garza`, `lancha_pasa`, `madera_cruje`.
- **Oak Ridge (V3), color del pueblo:** `mus/oakridge_gris` arranca junto con `oakridge_1..3` y dura igual. Al perder color, bajar la capa 3, luego la 2 y luego la 1, y dejar sola la gris; al recuperarlo, al revés. `latido_loop` avisa peligro.
- **Piratas:** `mus/piratas` y `pirata_manglar_loop` en el laberinto y el barco.
- **Tonada** (`mus/tonada_*`, una sola pasada, sin bucle): `tarareo_manglar` en la cortina, `tarareo` seco para posicionarlo en 3D, `caja` o `guitarra` después de La voz, `completa` en El color. No poner música encima de la voz de la mamá.
- **`voces.json`:** `borrador:true` = no publicar sin revisión de una persona isleña (o, en `cor_mama_*`, sin que la usuaria elija). `retirada:true` = no usar. `lengua` = se oye igual en ES y EN; `es` y `en` son los subtítulos.

## Servidor (migración `supabase/24_ruta.sql`, aditiva)
- `ruta_state()` → `{on, chapter_open, stars:{"1-1":3,…}, pieces:[1], best_inf, seen:[ids]}`; invitado → `{guest:true,on,…}`.
- `ruta_start(m text)` → `{run}`; `m` = `"1-1"`…`"1-5"` o `"inf"`. Si es `"inf"`, también sirve como juego `ruta` del ranking.
- `ruta_end(run uuid, ok bool, stars int, score int, stats jsonb)` → `{ok, stars, first, tokens, new_record, rank, state}`; valida dueño, duración mínima, puntaje posible, orden de misiones. Recompensa **una sola vez por misión y estrella**.
- `ruta_seen(id text)` marca cinemática vista.
- Ajuste `ruta_cfg` = `{"on":false,"chapters":1}`: **el interruptor de lanzamiento**. Oculto salvo `?ruta=1`.
- Modo Reto y boleto dorado solo en `inf`, con las funciones existentes.

## Estilo visual
Realista y cálido, luz de cine, niebla con profundidad. M1 atardecer dorado-violeta, M2 mediodía turquesa, M3 tormenta azul acero con relámpagos, M4 amanecer rosado, M5 selva verde con niebla que se abre. Sin armas, sangre ni heridos; sin parpadeos rápidos. Colmillín: sombrero beige con el logo, dos alas, dos patas, sin manos.
