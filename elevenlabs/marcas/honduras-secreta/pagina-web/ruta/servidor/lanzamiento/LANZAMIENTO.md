# Ruta Catracha · Lanzamiento de los tres lugares
**Lanzado el 29 de diciembre de 2026.** La dueña dio la orden: "Subirlo ya para todos".

| Paso | Estado (hora UTC) |
|---|---|
| Archivos 1, 2 y 3 | Aplicados antes de las 21:57 |
| App | v16 (`hs-v83`) al lanzar; v17 (`hs-v84`) desde las 22:16 |
| "Capítulos abiertos" en 3 e interruptor encendido | Hecho antes de las 21:57 |
| Prueba del servidor en vivo con cuenta temporal | Bien, 22:04 a 22:12. Los tres lugares pagaron una vez y salieron en el ranking; repetir pagó 0; abrieron los tres cofres. Cuenta borrada, sin rastro |
| Primera persona real | Terminó Oak Ridge a las 22:07 y salió en el ranking |
| Partida completa en el navegador, v17 y cuenta temporal | Bien, 22:18 a 22:28. Los tres lugares seguidos, con pago, cofre y ranking. Cuenta borrada, sin rastro |
| Archivo 4 (corte del ranking) | Corrido una vez a las 22:28. Guardó 3 marcas y 4 carreras viejas; las nuevas se quedaron |
| Vigilancia hasta las 23:27 | 3 carreras de una sola persona, todas en el ranking; ninguna rechazada |

| Lugar | Misión | Enlace oculto | Archivo | Estado al 29 de diciembre |
|---|---|---|---|---|
| Oak Ridge | 1-1 | `?ruta=3` | `1_oak_ridge_real.sql` | Listo y medido |
| Copán | 2-1 | `?ruta=4` | `2_copan.sql` | Listo y medido |
| La Mosquitia | 3-1 | `?ruta=5` | `3_mosquitia.sql` | Listo y medido |

`?ruta=3` reemplaza a `?ruta=2`. `?ruta=todo` es "Iniciar desde el principio".

## Antes: el juego tiene que estar listo
Lo hace el equipo del juego; sin esto no se aplica nada.
- [x] Misión real: los mapas traen `mis:'1-1'` y `mis:'2-1'`, que solo se usan cuando `ruta_state` responde `on: true`. Con el interruptor apagado, el enlace oculto no crea partidas ni entrega nada.
- [x] `juegos.js` abre el juego nuevo. La primera versión solo queda en `?ruta=1` mientras el interruptor esté apagado.
- [x] Paso de Oak Ridge a Copán: botón al terminar y mapa "El viaje", con los demás lugares como "Próximamente". Copán pide "Capítulos abiertos" en 2 y Oak Ridge terminado con la cuenta.
- [x] No se ofrecen retos ni modo infinito.
- [x] Números de `medido` copiados de `CONTRATO_V2.md`.
- [x] Dificultad de los tres lugares fija y medida con 219 carreras simuladas. Los mismos números están en los archivos y en `medido`. Si el juego cambia tramos, velocidad o escondites, hay que volver a medir.
- [x] La Mosquitia se juega de punta a punta, con `mis:'3-1'`, objetivos y escondites confirmados.
- [x] Versión con La Mosquitia publicada (v16).
- [x] Bloque SEGURO quitado del archivo 3.
- [ ] La dueña probó los tres lugares con los enlaces ocultos, y una partida completa de cada uno se jugó en un teléfono de verdad.

La conexión se probó en el navegador con respuestas simuladas. No se ha jugado contra el servidor real.

## "Iniciar desde el principio" no paga dos veces
Cada lugar abre y cierra su propia partida normal. Probado con siete viajes completos seguidos en los tres niveles:

| | Primera vez | Repetir el viaje |
|---|---|---|
| Terminar el lugar | 8 tokens y 20 de cacao | 0 |
| Objetivos | hasta 15 tokens | 0 |
| Medallas | hasta 7, 11 y 16 tokens según el nivel | 0; solo paga una medalla nueva |
| Cofre | uno por lugar y por día | 0 ese día |
| Boleto y cacao dorados | un sorteo por partida | mismo sorteo y mismos topes diarios que una partida suelta |

Lo máximo por lugar, una sola vez, es 57 tokens y 20 de cacao; no cuenta el cofre ni el cacao dorado.
- Si el final llega dos veces, el servidor responde "Esta partida ya terminó" y no paga de nuevo.
- Una partida abandonada no se puede cobrar después.
- No se puede saltar un lugar: Copán pide Oak Ridge y La Mosquitia pide Copán.
- "Seguir donde iba" a mitad de un lugar no abre partida. Si ese lugar aún no está terminado en la cuenta, empieza desde el inicio y cuenta normal (hecho por Juego, sin probar contra el servidor).

## Decide la dueña
| | Decisión | Recomendación |
|---|---|---|
| 1 | Lanzar los tres juntos o empezar con Oak Ridge y Copán | **Los tres juntos, como ella pidió.** La Mosquitia ya se puede jugar; solo la frena la decisión 6. Si se quiere salir antes, se puede abrir con dos y sumar el tercero otro día, sin rehacer nada. En ese caso se salta el archivo 3 y "Capítulos abiertos" queda en 2 |
| 2 | Retirar las misiones 1-2 a 1-5 de la primera versión | **Sí.** Ya no se pueden jugar, y sin retirarlas Copán nunca abriría |
| 3 | Cacao por completar capítulo: ahora cada capítulo es un solo lugar, así que son 20 por lugar, 60 en total. Antes se pedían cinco misiones por 20 | **Dejarlo en 20.** Es una vez por persona y da motivo para terminar los tres. Se baja en el panel antes de encender |
| 4 | Un cofre diario por lugar: hasta tres al día en vez de uno | **Aceptarlo.** Es la regla de hoy, cada cofre conserva sus probabilidades y hay que jugar cada lugar para abrirlo |
| 5 | Poner en cero el ranking de Oak Ridge | **Sí.** Los tiempos viejos son de un recorrido más corto |
| 6 | La frase en miskito del papá de Nely y la revisión con la comunidad | **No lanzar La Mosquitia sin resolverlo.** La historia pide una voz real; mientras tanto suena el silbido |

El boleto dorado y el cacao dorado no cambian: 1 de 25 y 1 de 6 por carrera, con los mismos topes diarios repartidos entre los tres lugares.

## Pasos
Los archivos están en `pagina-web/ruta/servidor/lanzamiento/`. Cada uno se corre entero en una sola llamada: si algo falla, no queda a medias.

1. Correr `1_oak_ridge_real.sql`.
2. Correr `2_copan.sql`. Copán queda cerrado.
3. Correr `3_mosquitia.sql`. La Mosquitia queda cerrada.
4. Publicar la app con las casillas de arriba. **Primero la base y después la app**: al revés, el juego nuevo se calificaría con los valores viejos.
5. Panel → Ruta Catracha → "Capítulos abiertos" en **3**, con el interruptor todavía apagado.
6. Con permiso de la dueña, panel → **encender** el interruptor. Desde aquí lo ve todo el mundo. No hay prueba con cuenta antes de encender, porque con el interruptor apagado el juego no crea partidas.
7. **Jugar enseguida una partida real** con una cuenta: "Iniciar desde el principio" y terminar los tres lugares.
   - La carrera debe salir en el ranking. Si no sale, el juego no mandó la trayectoria.
   - Aparecen medalla, tokens una sola vez y, si toca, el cofre.
   - Copán no debe abrir a quien no terminó Oak Ridge, ni La Mosquitia a quien no terminó Copán.
   - **Si algo falla, apagar el interruptor** y seguir la sección "Si algo sale mal".
8. Correr `4_corte_ranking.sql`, **una sola vez**, apenas pase la prueba del paso 7. Quita solo las marcas anteriores al lanzamiento; las del juego nuevo se quedan.
9. Las primeras horas, mirar en el panel "¿Dónde pierden en este nivel?", las rechazadas y las carreras sin ranking. Los límites se midieron con un jugador simulado; medallas y tiempos se pueden ajustar ahí mismo.

## Si algo sale mal
**Lo primero siempre: apagar el interruptor en el panel.** Quien ya tiene el juego abierto puede terminar su carrera.

Para volver al recorrido anterior, en este orden:
1. "Capítulos abiertos" en 1 en el panel.
2. Publicar la app anterior.
3. `volver_4.sql` (solo si se corrió el 4), `volver_3.sql`, `volver_2.sql` y `volver_1.sql`.

**Si solo falla La Mosquitia:** "Capítulos abiertos" en 2 la cierra al instante y los otros dos siguen. Para retirarla del todo, después `volver_3.sql`.

Vuelven las marcas viejas y las del juego nuevo quedan guardadas aparte. Copán y La Mosquitia se apagan sin borrarse. Nadie pierde tokens, cacao ni boletos ganados. Se probó: misiones, niveles, escondites, objetivos, postales, marcas y pagos quedaron idénticos a los de hoy.

No volver a correr las migraciones 24 a 31 después del lanzamiento: devolverían los valores viejos. Si hiciera falta, repetir después los archivos 1, 2 y 3.

## Qué pasa con las partidas de prueba que ya existen
Al 29 de diciembre hay una sola cuenta con partidas, "Papijose": 4 carreras de Oak Ridge, con marca en los tres niveles, y las cinco misiones de la primera versión.

| | Al lanzar |
|---|---|
| Marcas y repeticiones de Oak Ridge | Salen del ranking y se guardan en `ruta_viejo_best`, `ruta_viejo_ghosts` y `ruta_viejo_runs`, que nadie puede leer desde la app |
| Tokens, cacao y medallas ya pagados | Se quedan. Esas medallas no se vuelven a pagar |
| Objetivos y postales ya logrados | Se quedan. Los que ya no existen dejan de mostrarse |
| Avance | Tiene la 1-1 terminada: Copán le abre directo |
| Una carrera a medias | Se cierra sin premio |

Sin el corte, sus tiempos viejos (80 a 108 s) quedarían mezclados con los de un recorrido que dura más de 116 s.
