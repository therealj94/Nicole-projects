# Ruta Catracha · Día del lanzamiento
**Nada de esto está aplicado.** Producción sigue con `ruta_cfg.on = false`. Los tres cambios y sus reversiones se probaron juntos en transacciones deshechas. Se necesita el **sí de la dueña** antes del paso 1.

`?ruta=3` (Oak Ridge con fondo real) reemplaza a `?ruta=2` como misión 1-1. Copán (`?ruta=4`) entra como misión 2-1, capítulo 2.

## Antes: el juego tiene que estar listo
Lo hace el equipo del juego; sin esto no se aplica nada.
- [x] Misión real: los mapas traen `mis:'1-1'` y `mis:'2-1'`, que solo se usan cuando `ruta_state` responde `on: true`. Con el interruptor apagado, el enlace oculto no crea partidas ni entrega nada.
- [x] `juegos.js` abre el juego nuevo. La primera versión solo queda en `?ruta=1` mientras el interruptor esté apagado.
- [x] Paso de Oak Ridge a Copán: botón al terminar y mapa "El viaje", con los demás lugares como "Próximamente". Copán pide "Capítulos abiertos" en 2 y Oak Ridge terminado con la cuenta.
- [x] No se ofrecen retos ni modo infinito.
- [x] Números de `medido` copiados de `CONTRATO_V2.md`.
- [ ] Una partida completa de cada lugar en un teléfono de verdad.

La conexión se probó en el navegador con respuestas simuladas: inicio, boleto, cofre, cacao, final con trayectoria, objetivos y postales de Oak Ridge, y el inicio de Copán. No se ha jugado contra el servidor real.

## Decide la dueña
1. **Abrir los dos lugares juntos o solo Oak Ridge.** Para solo Oak Ridge: saltar el archivo 2 y dejar capítulos en 1. Copán se agrega otro día con el archivo 2.
2. **El capítulo 1 pasa a ser un solo lugar.** Las misiones 1-2 a 1-5 se retiran porque ya no se pueden jugar. Los 20 de cacao por completar capítulo, que antes pedían cinco misiones, se ganan al terminar Oak Ridge; Copán da otros 20. Es una sola vez por persona. Si parece mucho, bajar "cacao por capítulo" en el panel antes de encender.
3. **Copán trae su propio cofre diario**, porque el cofre es uno por lugar y por día. Las probabilidades de cada cofre no cambian.
4. **Poner el ranking de Oak Ridge en cero** (archivo 3).

El boleto dorado y el cacao dorado no cambian: 1 de 25 y 1 de 6 por carrera, con los mismos topes diarios repartidos entre los dos lugares.

## Pasos
Los archivos están en `pagina-web/ruta/servidor/lanzamiento/`. Cada uno se corre entero en una sola llamada: si algo falla, no queda a medias.

1. Correr `1_oak_ridge_real.sql`.
2. Correr `2_copan.sql`. Copán queda cerrado.
3. Publicar la app con las casillas de arriba. **Primero la base y después la app**: al revés, el juego nuevo se calificaría con los valores viejos.
4. Panel → Ruta Catracha → "Capítulos abiertos" en **2**, con el interruptor todavía apagado.
5. Con permiso de la dueña, panel → **encender** el interruptor. Desde aquí lo ve todo el mundo. No hay prueba con cuenta antes de encender, porque con el interruptor apagado el juego no crea partidas.
6. **Jugar enseguida una partida real** con una cuenta: terminar Oak Ridge y después Copán.
   - La carrera debe salir en el ranking. Si no sale, el juego no mandó la trayectoria.
   - Aparecen medalla, tokens una sola vez y, si toca, el cofre.
   - Copán no debe abrir a quien no terminó Oak Ridge.
   - **Si algo falla, apagar el interruptor** y seguir la sección "Si algo sale mal".
7. Correr `3_corte_ranking.sql`, **una sola vez**, apenas pase la prueba del paso 6. Quita las marcas viejas de Oak Ridge, y también las que se hayan hecho en esos minutos.
8. Las primeras horas, mirar en el panel "¿Dónde pierden en este nivel?", las rechazadas y las carreras sin ranking. Los límites se midieron con un jugador simulado; medallas y tiempos se pueden ajustar ahí mismo.

## Si algo sale mal
**Lo primero siempre: apagar el interruptor en el panel.** Quien ya tiene el juego abierto puede terminar su carrera.

Para volver al recorrido anterior, en este orden:
1. "Capítulos abiertos" en 1 en el panel.
2. Publicar la app anterior.
3. `volver_3.sql` (solo si se corrió el 3), `volver_2.sql` y `volver_1.sql`.

Vuelven las marcas viejas y las del juego nuevo quedan guardadas aparte. Copán se apaga sin borrarse. Nadie pierde tokens, cacao ni boletos ganados. Se probó: misiones, niveles, escondites, objetivos, postales, marcas y pagos quedaron idénticos a los de hoy.

No volver a correr las migraciones 24 a 31 después del lanzamiento: devolverían los valores viejos. Si hiciera falta, repetir después los archivos 1 y 2.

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
