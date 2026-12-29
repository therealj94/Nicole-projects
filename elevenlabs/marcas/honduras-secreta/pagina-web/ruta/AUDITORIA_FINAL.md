# Auditoría de Colmillín: Ruta Catracha (primera parte)

29 de diciembre de 2026. Revisado: v15 (hs-v82, la que estaba en línea) y las escenas de La Mosquitia. La Mosquitia dentro del juego todavía no se ha probado.

**Resultado: todavía no está para publicar.** Hay dos formas reproducidas de quedar fuera del juego. No se sabe cuál le pasó a la usuaria en su teléfono.

Cómo se comprobó: **R** = reproducido; **C** = leído en el código, sin reproducir; **V** = visto en video o captura.

## Fallos

| Gravedad | Lugar y segundo | Qué pasa | Cómo se reproduce o medida | Responsable | Estado |
|---|---|---|---|---|---|
| Bloquea | Todo el juego | Al publicarse una versión nueva, la página se recarga sola y se pierde la partida | R: con el menú del juego abierto, cambiar la versión de `sw.js`; recargó 57 s después, tras pedir la actualización a mano. `index.html` 1494-1496 | Juego | Avisado |
| Bloquea | Al abrir un lugar | Un solo pedido de red cortado saca del juego y dice que el teléfono no puede con el 3D; no hay "Reintentar" | R: cortar una vez `boca.json` al abrir Oak Ridge. `ruta3.js` 17 y 22 | Juego | Avisado |
| Bloquea | Durante la carrera | Si el teléfono quita el dibujo 3D y no lo devuelve en 7 s, saca del juego | C: `ruta-reglas.js` 226 | Juego | Avisado |
| Bloquea | Durante la carrera | Si el video del lugar muere, la carrera queda congelada sin aviso | C: `ruta3.js` 253 | Juego | Avisado |
| Bloquea | "Otra vez" | Si falla al reabrir el tramo puede quedar quieto sin mensaje | C: `ruta3.js` 225 | Juego | Avisado |
| Bloquea | Oak Ridge, final (`oak_color`), español e inglés | Las voces de Miss Ivy, Junior y los vecinos suenan 7,2 s antes de su imagen y su subtítulo, encima de Don Guazalo | Medido comparando cada grabación con la mezcla: Junior suena en 9,87 s y su subtítulo e imagen van en 17,05 s | Audio | Avisado |
| Importante | Al abrir | Una descarga colgada deja "Preparando el viaje…" sin límite | C: `baja()` en `ruta3-fondo.js` | Juego | Avisado |
| Importante | Historia seguida | Los tramos bajados se guardan en memoria y hay varios videos abiertos a la vez; riesgo de que Chrome cierre la pestaña | C: falta medirlo en un teléfono | Juego | Avisado |
| Importante | Botón atrás del teléfono | No pausa: en una corrida la carrera siguió y en otra salió de la página | R, más código: el juego no escucha ese botón | Juego | Avisado |
| Importante | Copán, final | No sale su pregunta de cierre | C en la v15 | Juego | Dice que va en la v16; sin verificar |
| Importante | La Mosquitia, `mos_encuentro` 5,2 a 10,5 s | Habla Don Guazalo, que no está en escena, mientras Apawsa abre el pico: parece que habla Apawsa | V | Montaje y Audio | Avisado a Audio |
| Importante | La Mosquitia, historia | Nadie dice que Apawsa lleva el tercer pedazo de jade; solo se ve | V, y guion de las escenas | Montaje y Audio | Abierto |
| Importante | La Mosquitia, práctica y consejos | Faltan las voces de las 4 frases de práctica y los 5 consejos; los 10 datos curiosos ya la tienen | `voces.json` contra `ruta5-mosquitia.js` | Audio | Avisado; volver a medir al integrar |
| Importante | Copán, vado del río | El índice tiene el peso viejo; quien ya lo guardó en alta o media puede ver el video anterior | Índice 5356851 y 1936679; archivos 5352792 y 1959075 | Copán (a87d5b9ef5c48a4df) | Avisado |
| Detalle | `?ruta=todo`, menú | Dice "unos 39 MB", que es solo Oak Ridge | V | Juego | Dice que va en la v16; sin verificar |
| Detalle | Copán, minuto 2:06 a 2:14 | Pasa de noche a día de golpe | V | Montaje | Abierto |
| Detalle | Perder y final | El subtítulo anterior se trasluce detrás de los botones | V, 360x640 y horizontal | Juego | Abierto |
| Detalle | Leyenda, manglar 8,6 s | La red deja un hueco de 0,97 y no se salta; es lo más angosto de Oak Ridge | Medido | Juego | Abierto |
| Detalle | Copán, túnel 3,2 s | Un peligro gris deja un hueco de 0,92 y no se salta (Aventurero y Leyenda) | Medido | Juego | Abierto |
| Detalle | "Iniciar desde el principio" | Ofrece practicar antes del prólogo, cuando aún no se explicó el jade | V | Juego | Abierto |
| Detalle | Horizontal | El lugar ocupa una franja angosta al centro; se juega, pero chico | V, 740x360 | Juego | Abierto |
| Detalle | Voces de ánimo | "¡Dale, mi niño!" y "¡Dale otra vez, vos podés!" pueden sonar argentinas | Texto | Audio | Abierto |
| Detalle | Inglés | "Use my mama's POT!" pierde el eco de la frase anterior; "Still fainted" suena raro | Texto | Audio | Abierto |

## Bien comprobado
- Los 856 archivos de Oak Ridge y Copán que pide la v15 responden en línea, con el tamaño de git.
- Historias de Oak Ridge y Copán: se entienden lo de la abuela, la olla y el color (un cuadro cada 2 s).
- Un solo Colmillín, con dos alas y logo en el sombrero en las tomas de frente. En el cierre de Rosa no sale el niño (video completo).
- Obstáculos de Oak Ridge y Copán: en los tres niveles, los que cierran el paso se pueden saltar; los demás dejan hueco. Es cálculo, no juego con dedo.
- Oak Ridge 360x640 en español y Copán 740x360 en inglés: menú, objetivos, el viaje, mandar la app al fondo, perder, reintentar y pantalla final. El botón de pausa funcionó en Copán; en Oak Ridge el toque no entró en 4 s con el equipo cargado y hay que repetirlo.
- No se encontró "chivo" en los textos.
- Subtítulos contra audio de las 18 escenas de Oak Ridge y Copán, español e inglés: el texto coincide con lo que se oye. El único fallo de tiempo grave es `oak_color`. Los acentos del voseo ("aguantá", "llevátelo") hay que confirmarlos de oído: la transcripción no los distingue bien.

## A medias o sin comprobar
- Ninguna carrera completa de principio a fin: el equipo se quedó sin memoria. La más larga llegó al arrecife de Oak Ridge.
- Teléfono real, memoria real, fluidez y qué sacó del juego a la usuaria.
- La Mosquitia dentro del juego y las voces nuevas de Nely y Apawsa.
- Subtítulos contra audio de La Mosquitia.
- Práctica con dedo, "Seguir donde iba", mala conexión a media carrera, 360x726, 390x844, sonido apagado, movimiento reducido y lector de pantalla.
- El niño junto a Rosa en la portada y la versión liviana del cierre.
- Las fuentes históricas están anotadas en los documentos; no se volvieron a abrir.
- Pendientes de los documentos: aprobación escrita de ElevenLabs para un producto infantil, pago atrasado de la cuenta, permisos de voz de Colmillín y de Rosa, revisión miskita y servidor de La Mosquitia.

## Matriz de botones y gestos

**Estado: preparada, sin correr.** Se corre en Oak Ridge, Copán y La Mosquitia, en español e inglés, a 360x640, 390x844 y 740x360. En todas las pantallas se revisa además: botones de 44 px o más, sin encimarse ni salirse, y un solo idioma.

| Pantalla | Botón o gesto | Qué debe pasar | Prueba |
|---|---|---|---|
| Menú | Iniciar desde el principio | Prólogo de Oak Ridge y los tres lugares seguidos | historia completa |
| Menú | Seguir donde iba | Solo sale si hay avance; vuelve al lugar y tramo guardados | a mano |
| Menú | Explorador, Aventurero, Leyenda | Empieza ese nivel; en `?ruta=todo` solo lo elige | menu, carrera |
| Menú | Objetivos, El viaje, Ranking | Abre una hoja; "Listo" la cierra; los lugares cerrados no responden | menu |
| Menú | ¿Cómo se juega? | Abre la práctica | practica |
| Menú | Ver la historia | Pasa las escenas y vuelve al menú | menu, escena |
| Menú | Ver en alta / Usar menos datos | Cambia y recuerda la calidad | menu |
| Menú | Volver a los juegos | Sale a la sala | menu |
| Oferta de práctica | Practicar / Ya sé jugar | Abre la práctica / empieza la carrera | practica, carrera |
| Práctica | Guiar, saltar, rayo o silbidos | Avanza un paso cuando se hace, no antes | practica |
| Práctica | Saltar práctica, Salir, Empezar la carrera | Va a donde dice; un doble toque no se pasa de largo | practica; doble toque a mano |
| Carrera | Dedo a los lados | Colmillín sigue el dedo | carrera |
| Carrera | Toque, deslizar arriba, segundo dedo | Salta con cualquiera de los tres | carrera |
| Carrera | Rayo | Listo: vuela. Apagado: el toque salta | carrera |
| La Mosquitia | Izquierda, derecha, arriba, abajo | Contesta el silbido y mueve el pipante; el gesto equivocado no castiga dos veces | carrera y a mano |
| La Mosquitia | Melodía de la laguna | Se repite completa y sigue la historia | historia completa |
| Carrera | Pausa | Se detienen reloj, video y sonido | pausa |
| Pausa | Seguir, Volver a empezar, Cambiar de nivel, Salir | Continúa, reinicia, va al menú, va a la sala | pausa |
| Escena | Saltar | Pasa a la siguiente; doble toque no pausa la carrera | escena |
| Escena | Tocar el video | No la rompe ni la detiene | escena |
| Perder | Otra vez desde… | Reanuda en el mismo tramo, también con doble toque | perder |
| Perder | Desde el inicio, Cambiar de nivel | Reinicia, va al menú | perder |
| Ganar | Seguir a… | Abre el próximo lugar | ganar |
| Ganar | Otra vez, Nivel | Reinicia, va al menú | ganar; "Otra vez" a mano |
| Ganar | Lo que descubrí, Ranking, Próximo lugar | Abre su hoja y se cierra | ganar |
| El viaje | Tocar un lugar abierto | Abre ese lugar | a mano |
| Ranking | Niveles, Semana / Histórico | Cambia la lista; sin servidor lo explica. Solo sale con el juego abierto a todos | con respuestas simuladas en el navegador; no prueba el servidor real |

**Situaciones**

| Situación | Qué debe pasar | Prueba |
|---|---|---|
| Tocar sin parar al cambiar de tramo | No pausa, no sale y sigue corriendo | transicion |
| Botón atrás de Android | Pausa; un segundo toque no saca de la página | atras |
| Ir a otra app y volver | Queda en pausa y espera | fondo |
| 35 s sin conexión en carrera | No saca; sigue al volver la red | red |
| Un pedido cortado al abrir | Reintenta | corte1 |
| Dibujo 3D perdido, devuelto o no | Sigue, u ofrece reintentar | webgl |
| Video del lugar muerto | Se recupera solo | video |
| Versión nueva a media carrera | La carrera sobrevive | version |

**Historia completa** (`?ruta=todo`): sin saltar escenas, guardando cuadros de cada unión, escena y subtítulo, para mirar cortes bruscos y texto sobre caras. Los subtítulos se comparan con el audio aparte.

## Prueba en el teléfono (cuando avisemos que está lista)
1. Abrí el juego y tocá "Iniciar desde el principio". ¿Sale el prólogo?
2. En la práctica, mové el dedo y tocá para saltar. ¿Salta siempre?
3. Jugá los tres lugares seguidos. Si te saca, tomá captura y anotá el lugar.
4. Dejate atrapar una vez y tocá "Otra vez".
5. Salí a otra app un minuto y volvé.
6. Cerrá el juego a la mitad, abrilo y tocá "Seguir donde iba".
7. Al final contanos: ¿qué buscaba Colmillín y por qué se apagó el color?
8. ¿Nely y Apawsa suenan hondureñas?
