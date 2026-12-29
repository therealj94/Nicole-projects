# Ruta Catracha · Día del lanzamiento
**Nada de esto está aplicado.** Producción sigue con `ruta_cfg.on = false`. Los tres cambios y sus reversiones se probaron juntos en transacciones deshechas. Se necesita el **sí de la dueña** antes del paso 1.

`?ruta=3` (Oak Ridge con fondo real) reemplaza a `?ruta=2` como misión 1-1. Copán (`?ruta=4`) entra como misión 2-1, capítulo 2.

## Antes: el juego tiene que estar listo
Lo hace el equipo del juego; sin esto no se aplica nada.
- [ ] `m:'1-1'` en `ruta3-oakridge.js` y `m:'2-1'` en `ruta4-copan.js` (hoy `null`), en una versión preparada pero sin publicar.
- [ ] `juegos.js` abre el juego nuevo para todos. **Hoy, al encender, abriría la primera versión (`ruta.js`)**: solo la dirección con `?ruta=3` abre la nueva. `?ruta=2` debe abrir la nueva o quitarse.
- [ ] Cómo se pasa de Oak Ridge a Copán dentro del juego, sin escribir direcciones.
- [ ] El juego nuevo no tiene modo infinito. Los retos y el juego `ruta` del servidor eran de la primera versión: no ofrecerlos.
- [ ] Copiar en `medido` los números de `CONTRATO_V2.md`.
- [ ] Una partida completa de cada lugar en un teléfono de verdad.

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
5. Probar con una cuenta, entrando con `?ruta=3`: terminar Oak Ridge y después Copán.
   - La carrera debe salir en el ranking. Si no sale, el juego no mandó la trayectoria.
   - Aparecen medalla, tokens una sola vez y, si toca, el cofre.
   - Copán no debe abrir a quien no terminó Oak Ridge.
6. Correr `3_corte_ranking.sql`, **una vez y al final**. Así también salen las pruebas de Oak Ridge del paso 5. Las de Copán quedan en su ranking: si estorban, usar "Quitar" en el panel, que esconde a esa persona de todos los rankings de carrera.
7. Panel → **encender** el interruptor. Desde aquí lo ve todo el mundo.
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
