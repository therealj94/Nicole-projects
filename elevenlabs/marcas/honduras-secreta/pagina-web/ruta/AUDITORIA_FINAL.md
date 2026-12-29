# Auditoría de Colmillín: Ruta Catracha

29 de diciembre de 2026. Revisada la v16 (hs-v83), rama local `ruta-trabajo-local`, copias `8b10218`, `e8df6b7` y `b2f00e0`. No está publicada.

**Resultado: en lo que se probó ya no queda nada que bloquee.** Falta corregir tres puntos importantes y probarla en un teléfono real. No se sabe qué sacó del juego a la usuaria en su teléfono: se corrigieron las causas encontradas.

Cómo se comprobó: **R** = reproducido en navegador; **C** = leído en el código; **V** = visto en captura o video; **M** = medido. Las pruebas son en Chromium con dibujo por software, no en un teléfono.

## Fallos abiertos

| Gravedad | Lugar y segundo | Qué pasa | Cómo se reproduce o medida | Responsable | Estado |
|---|---|---|---|---|---|
| Importante | Tarjeta entre lugares, horizontal | "Lo que descubriste" queda aplastada: se ve el título y ningún dato | R, V: `?ruta=todo`, 740x360, al terminar Oak Ridge y Copán. En vertical se lee bien | Juego | Avisado |
| Importante | La Mosquitia, horizontal | Las plumas de Apawsa tapan el aviso, y en `mos_rapidos` 4,8 s también un dato | R, V: `mos_rio` 2,1 s, `mos_garganta` 1,3 s, `mos_rapidos` 1,3 y 5,9 s. En 360x726 no pasó | Juego | Avisado |
| Importante | Copán, Aventurero | Es muy fácil perder al empezar y al final del parque | R: sin tocar nada pierde a los 4,4 s; el piloto automático perdió 4 de 4 veces a los 14,8 s de `cop_parque` en la historia seguida, y en Copán solo lo pasó justo. El piloto no usa el rayo | Juego | Avisado |
| Detalle | Ranking | Las pestañas miden 40 px de alto; se pidieron 44 | M | Juego | Avisado |
| Detalle | El viaje | "Listo" tapa parte de la lista; se desliza y se llega a todo | V | Juego | Avisado |
| Detalle | Horizontal | El lugar ocupa una franja de un tercio del ancho | V, 740x360 | Juego | Abierto |
| Detalle | Copán, final | Pasa de noche a día de golpe | V en la v15; sin volver a mirar | Montaje | Abierto |
| Detalle | Leyenda, manglar 8,6 s; Copán, túnel 3,2 s | Huecos de 0,97 y 0,92: lo más angosto de cada lugar | M en la v15 | Juego | Abierto |
| Detalle | Voces e inglés | "¡Dale, mi niño!" puede sonar argentino; "Still fainted" suena raro | Texto | Audio | Abierto |
| Detalle | `mos_tercero` 8,5 s | Colmillín no sale en la toma cuando le dicen "Ya sos pana" a Don Guazalo | V | Montaje | Abierto |

## Corregidos y vueltos a probar

| Qué fallaba | Cómo se comprobó el arreglo |
|---|---|
| **La melodía de la laguna no contaba ningún gesto y La Mosquitia no se podía terminar** en Aventurero (encontrado en `8b10218`) | R: con deslizadas táctiles contó las 8 notas en Explorador, Aventurero y Leyenda |
| Una versión nueva recargaba la página y perdía la partida | R: se instaló una versión nueva a media carrera; cero recargas |
| Un pedido cortado al abrir sacaba del juego | R: Oak Ridge y La Mosquitia abren igual |
| Dibujo 3D perdido, devuelto o no | R: los tres lugares siguen |
| Video del lugar muerto | R: los tres lugares se recuperan |
| "Atrás" sacaba de la página | R en Oak Ridge: pausa y sigue, hasta dos seguidos; cuatro seguidos sin tocar la pantalla sí saldrían, según Juego |
| Subtítulo detrás de los botones al perder | V en La Mosquitia |
| `oak_color`: voces 7,2 s antes de tiempo | M: Junior suena en 17,17 s, con su subtítulo |
| `mos_encuentro`: hablaba alguien que no se veía, y nadie nombraba el tercer pedazo | V y M |
| Faltaba la pregunta de cierre de Copán; práctica antes del prólogo; peso viejo del vado; voces de práctica y consejos | V, R y M |

## Bien comprobado
- **Historia completa** (`?ruta=todo`, Aventurero), sin saltar escenas, inglés y horizontal 740x360, con `b2f00e0`: 27 tramos, unos 17 minutos, llegó al final. Sin congelarse, sin expulsar, sin errores y con la memoria del programa estable. La suma de puntos cuadra.
- La misma historia en español, 360x726, con `8b10218`: bien hasta la laguna, donde apareció el bloqueo ya corregido. El tramo final en español se jugó aparte con `?ruta=5`.
- La Mosquitia entera con deslizadas táctiles: Explorador, Aventurero y Leyenda en español, y Aventurero en inglés horizontal. Cero pérdidas.
- Archivos de `8b10218`: no falta ninguna escena ni voz; duraciones y pesos coinciden con los índices.
- Subtítulos contra audio de todas las escenas, español e inglés: texto y tiempo coinciden (en `cop_libro` la segunda línea entra 0,6 s tarde). El acento hay que juzgarlo de oído.
- Un solo Colmillín, con dos alas y logo en el sombrero, en las tomas revisadas.
- Los datos salen hablados o escritos y en vertical no taparon avisos.

## Sin comprobar
- **Teléfono real**: memoria, fluidez, calor, sonido y el botón atrás de Android.
- Si las voces suenan hondureñas, y si la melodía se oye bien: solo se confirmó que cuenta y que los sonidos existen.
- Oak Ridge y Copán con el dedo de principio a fin: esas carreras las llevó un piloto automático.
- "Seguir donde iba", tocar un lugar abierto en El viaje y "Otra vez" en la pantalla de ganar.
- 390x844, inglés en vertical, sonido apagado, movimiento reducido y lector de pantalla.
- Ranking con el servidor real: solo se probó con respuestas simuladas.
- Las fuentes históricas están anotadas; no se volvieron a abrir.
- Pendientes de los documentos: aprobación escrita de ElevenLabs para un producto infantil, pago de la cuenta, permisos de voz de Colmillín y de Rosa, revisión miskita y servidor de La Mosquitia.

## Matriz de botones y gestos

Corrida en español a 360x640 (parte de La Mosquitia a 360x726) y en inglés a 740x360 (menú, práctica, pausa, escena, perder y ganar). Una parte de los lugares se corrió con `e8df6b7` y otra con `b2f00e0`. En Oak Ridge en español solo se repitió lo que cambió: perder, atrás y pedido cortado, más las situaciones de abajo con `8b10218`. Lo marcado "a mano" sigue sin probar.

| Grupo | Oak Ridge | Copán | La Mosquitia |
|---|---|---|---|
| Menú, práctica, pausa, escena, perder, ganar | Pasa | Pasa | Pasa |
| Tocar sin parar al cambiar de tramo | Sin correr en v16 | Pasa | Pasa |
| Atrás | Pasa | Sin correr | Sin correr |
| Fondo, dibujo perdido, video muerto, 35 s sin conexión | Pasa | Pasa | Pasa |
| Pedido cortado al abrir | Pasa | Sin correr | Pasa |
| Versión nueva a media carrera | Pasa | Sin correr | Sin correr |
| Ranking simulado | Sin correr en v16 | Pasa, salvo los 40 px | Pasa, salvo los 40 px |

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

## Prueba en el teléfono (cuando avisemos que está lista)
1. Abrí el juego y tocá "Iniciar desde el principio". ¿Sale el prólogo?
2. En la práctica, mové el dedo y tocá para saltar. ¿Salta siempre?
3. Jugá los tres lugares seguidos. Si te saca, tomá captura y anotá el lugar.
4. Dejate atrapar una vez y tocá "Otra vez".
5. Salí a otra app un minuto y volvé.
6. Cerrá el juego a la mitad, abrilo y tocá "Seguir donde iba".
7. Al final contanos: ¿qué buscaba Colmillín y por qué se apagó el color?
8. ¿Nely y Apawsa suenan hondureñas?
