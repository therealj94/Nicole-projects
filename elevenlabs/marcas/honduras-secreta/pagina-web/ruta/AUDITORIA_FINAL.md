# Auditoría de Colmillín: Ruta Catracha

31 de diciembre de 2026 (UTC). Lo último revisado en vivo es la v105 (`1b6d9a9`, hs-v105), solo la parte de Año Nuevo: **nada bloquea; queda un fallo importante abierto: atrás durante "Ver intro" saca de la página. Falta probarla en un teléfono.** De la v34 a la v104 no se revisó nada, tampoco el juego Carrera. Antes se revisó la v33 (`e9fdca2`, hs-v100). La v28 (`2dbbb54`, hs-v95) agregó Descargar app. La v27 (`ca6ab46`, hs-v94) corrigió el botón atrás. La v26 (`8dc27e4`, hs-v93) se revisó antes. La v25 (`bff5dc5`, hs-v92) se revisó antes, solo en Ruta. Revisado antes en vivo: v16 (`60224a08`, hs-v83) y, solo en parte, v17 (hs-v84). Antes, las copias `8b10218`, `e8df6b7`, `b2f00e0` y `462ddcf`.

**Resultado: v16 aprobada en lo que se puede probar sin un teléfono.** Nada impide jugar los tres lugares de principio a fin. De la v17 se vio el inicio nuevo y Oak Ridge hasta el arrecife, bien; el resto no se volvió a revisar entero. No se sabe qué sacó del juego a la usuaria en su teléfono: se corrigieron las causas encontradas.

Cómo se comprobó: **R** = reproducido en navegador; **C** = leído en el código; **V** = visto en captura o video; **M** = medido. Las pruebas son en Chromium con dibujo por software, no en un teléfono.

## Pasada en vivo

En https://hondurassecreta.online, español, 360x780, con piloto automático y bloqueando toda escritura al servidor. Cada nivel se corrió en dos partes, retomando en Copán con "Seguir donde iba".

| Prueba | Resultado |
|---|---|
| Explorador, tres lugares sin saltar escenas (v16) | Llegó al final, cero pérdidas |
| Aventurero, tres lugares saltando escenas | Llegó al final. Una pérdida en girasoles, 9,4 s, con dos navegadores a la vez; al repetir sin esa carga, ninguna. La repetición de Copán y La Mosquitia coincidió con la publicación de la v17: no se sabe qué versión le tocó |
| "Seguir donde iba", tocar un lugar en El viaje, "Otra vez" al ganar | Pasa; también en la copia a 390x844 |
| Horizontal 740x360: tarjeta y plumas | Corregido: se leen la tarjeta, los avisos y el dato |
| Inicio nuevo y Oak Ridge hasta el arrecife (v17) | Pasa |
| Partida con cuenta, tres lugares seguidos (v17) | La hizo Servidor, no esta auditoría: informa que terminó sin derrotas ni trabas y que borró las dos cuentas temporales y sus partidas |

## Versiones 19 y 20, en vivo (30 de diciembre, UTC)

| Versión | Qué se probó | Resultado |
|---|---|---|
| v19 (`c41dc28`, hs-v86) | Práctica con toques simulados desde el menú | Copán 6 de 6 pasos y La Mosquitia 5 de 5, en vertical; La Mosquitia también en inglés horizontal, esperando 9 s por paso |
| v19 | Saltar el prólogo de Copán o La Mosquitia en la historia seguida | **Bloqueaba**: la pantalla de carga quedaba encima de la oferta de práctica y no se podía tocar nada. R: 3 de 3 |
| v20 (`c7cd5c7`, hs-v87) | El mismo caso, más el viaje seguido desde Oak Ridge y con la descarga demorada 14 s | Resuelto en todos los intentos. No se probó el botón de salida de los 20 s |

## Versión 105, en vivo: Año Nuevo 2027 (31 de diciembre, UTC)

Probada antes de encenderse, con la fecha simulada en el teléfono y en la respuesta del servidor. Español a 320x568, 360x640, 360x780 y 390x844; inglés a 740x360.

| Prueba | Resultado |
|---|---|
| 30 dic, y 8 ene | Pasa: portada e inicio normales. Se apaga solo al llegar el 7 de enero, con la página abierta |
| 31 dic: cuenta regresiva en portada e inicio | Pasa: llega a cero y cambia a "¡Feliz 2027!" sin recargar |
| Reloj del teléfono adelantado dos días | Pasa: muestra la cuenta regresiva correcta |
| Saludo una sola vez | Pasa: no vuelve al recargar. Atrás y Escape cierran solo el saludo |
| Saludo con algo abierto | Pasa: no sale sobre Vuelo, su resultado ni la hoja de iniciar sesión; sale después, en el inicio. Las demás hojas se leyeron en el código |
| Reducir movimiento | Pasa: saludo quieto, cero fuegos |
| Fuegos por segundo | M: máximo 3 en cualquier segundo, también tocando 9 veces seguidas |
| Vuelo de noche | Pasa: se ven bien los obstáculos. C: hueco, velocidad y separación usan las mismas fórmulas. M: el piloto hizo 22 y 25 puntos con fiesta, 23 y 23 sin ella, a la misma fluidez |
| Fuegos en el resultado de Vuelo | Lanzados a mano, sin récord real: van detrás y los tres botones responden. En ¡Cruzá! y Ruta solo se leyó el código |

## Versión 33, en vivo: ¡Cruzá! (30 de diciembre, UTC)

Español 360x640 y 320x568, inglés 740x360, en modo práctica.

| Prueba | Resultado |
|---|---|
| Botones de ¡Cruzá! antes de jugar y durante la partida | Corregido: todos de 44 px o más, enteros y sin nada encima |
| Recorrido guiado de alguien que nunca lo vio | Corregido: no sale en 9 s dentro de ¡Cruzá! y aparece al volver a Inicio (visto en 360x640) |

## Versión 32, en vivo: tres detalles de Vuelo (30 de diciembre, UTC)

Español 360x640, inglés 740x360, sin cuenta.

| Prueba | Resultado |
|---|---|
| Atrás durante un rescate | Corregido: abre la pausa; al seguir, el rescate continúa esperando el toque |
| Título de Vuelo a 360 de ancho | Corregido: entra completo |
| Globo de la partida anterior | Corregido: ya no tapa el cartel del lugar |
| Letrero "¡Casi! Tocá para subir" | No tapa a Colmillín, en vertical ni de lado |
| Botones de la Sala | Todos de 44 px o más |

## Versiones 30 y 31, en vivo: primera partida y bases (30 de diciembre, UTC)

Español 360x640 y 390x844, inglés 740x360. Puntaje simulado, sin crear cuentas ni partidas.

| Prueba | Resultado |
|---|---|
| Dos rescates en la primera partida sin cuenta | Pasa: rebota, espera un toque y a la tercera caída termina; la segunda partida ya no los tiene |
| Terminar en 0 | Pasa: ofrece jugar otra vez y "Crear mi cuenta gratis" |
| Final de lado | Corregido: los tres botones a la vista, con 0 y con puntos |
| "Aplican bases" | Corregido: abre las bases completas y atrás vuelve a la portada |
| "Iniciar sesión" | Corregido: el título cambia al pasar de crear cuenta a iniciar sesión |
| Botones de Vuelo y del final | Corregido: 44 px o más. La Sala se midió en la v32 |
| Cartel del lugar en Vuelo | Corregido: va sobre el suelo y no tapa a Colmillín |
| Guía de inicio en español | El video publicado es el nuevo y su subtítulo dice "No te preocupés: yo te enseño". La voz no se juzgó de oído |

## Versión 29, en vivo: entrada para personas nuevas (30 de diciembre, UTC)

Español 360x640 y 740x360, inglés 390x844. El guardado del puntaje se simuló dentro del navegador: no se crearon cuentas ni partidas en el servidor.

| Prueba | Resultado |
|---|---|
| Portada sin cuenta: Jugar gratis, Ver intro, Iniciar sesión | Pasa: todo visible también de lado; saltar la intro vuelve a la portada |
| "Jugar gratis" la primera vez | Pasa: va directo a Vuelo con una sola indicación. En visitas siguientes va al inicio |
| Final de Vuelo con puesto y "Guardar mi puntaje" (respuesta simulada) | Pasa en vertical |
| Servidor sin responder | Pasa: el juego sigue y no ofrece guardar |
| Registro corto: abrir, enviar vacío, atrás | Pasa: marca el error y atrás vuelve al resultado sin perderlo |
| Confirmación al entrar (sesión simulada) | Pasa: "Guardado: 3 puntos" en la misma pantalla. La cuenta y el guardado reales los probó Juego, no esta auditoría |
| Inicio | Pasa: Ruta Catracha primero y abre su menú |
| `?ref=`, `?ruta=4`, `#juegos` | Pasa: cada enlace abre lo suyo, sin portada encima |
| aliados.html | Abre a 360 y 1280, nada desborda ni faltan imágenes. No se envió el formulario |
| Imagen de "Crear cuenta" | Corregido: en vivo ya sale con dos alas, sin manos |

## Versión 28, en vivo: Descargar app y cuenta 3-2-1 (30 de diciembre, UTC)

Cada teléfono se imitó cambiando cómo se presenta el navegador; no son teléfonos reales y no se instaló nada.

| Prueba | Resultado |
|---|---|
| Franja debajo de la barra a 360 y 390 de ancho; botón en la barra a 740, 820 y 1280 | Pasa: nada desborda y los botones miden 44 px o más |
| Hoja de pasos en iPhone (Safari, Chrome), iPad (Safari), Android (Chrome, Samsung, Firefox) | Pasa: cada uno muestra sus pasos. No se comprobó que coincidan con el menú real |
| Dentro de Instagram y TikTok (iPhone y Android) y Facebook (iPhone) | Pasa: manda a Safari o Chrome y "Copiar enlace" copia la dirección correcta |
| Computadora | Pasa: el código QR se leyó y abre https://hondurassecreta.online/ |
| ✕ de la franja | Pasa: no vuelve al recargar y reaparece pasados 3 días (fecha simulada) |
| Instalador de Android simulado | Pasa: se abre una vez; si dice que no, la franja sigue; si acepta, desaparece |
| Abierta ya como app (simulado) | Pasa: sin franja; el botón de Más lo avisa |
| Atrás con la hoja abierta | Pasa: cierra solo la hoja, en los 13 casos |
| Cuenta 3-2-1 al seguir en Vuelo, Atrapa y Ruta | Pasa: el juego queda quieto hasta terminar la cuenta; atrás durante la cuenta vuelve a la pausa |
| Recorrido y hoja de cuenta que abren solos | Corregido: quedan protegidos al abrirse (M, 2 aperturas de cada uno) |

## Versión 27, en vivo: botón atrás (30 de diciembre, UTC)

Español, 360x780, sin sesión. El navegador de pruebas no imita que un teléfono pueda saltarse entradas del historial.

| Prueba | Resultado |
|---|---|
| Sala, ranking, ¡Cruzá! con ayuda, menú y ranking | Pasa: atrás cierra una cosa a la vez y termina en el inicio |
| Billetera, avisos, cuenta, sorteo, boletos, invitar, destino, recorrido, mascota y sus cinco paneles | Pasa. Fotos, voz de la mascota y tarjetas de nivel no se probaron; el chat abre, pero no se probó cerrarlo con atrás |
| A media partida en Vuelo, Atrapa, Memoria y Trivia | Pasa: tapa el juego y pregunta, otro atrás sigue. Quieto 2,5 s en pausa; reloj detenido visto en Memoria y Trivia |
| "Salir de la partida" en Atrapa, Memoria y Trivia | Pasa: vuelve a la Sala |
| ¡Cruzá! con partida de práctica empezada | Atrás no la cierra y sigue en la misma casilla. La pregunta es del navegador: se leyó en el código, no se vio |
| Cerrar con la X (avisos, cuenta, billetera, ranking) y luego atrás | Pasa: no queda un atrás de más |
| Cambiar de sección con la billetera abierta | Pasa: vuelve a la sección anterior |
| Ruta: menú, escena, carrera y pausa | Pasa; en una escena, dos atrás seguidos llevan al menú |
| 740x360 | Corregido: Ranking de Memoria y "Toca para empezar" enteros; ningún botón del ranking por debajo de 44 px |

## Versión 26, en vivo: ranking único y Reducir movimiento (30 de diciembre, UTC)

Español 360x640 y 360x780, inglés 740x360. Se leyeron las listas reales, sin sesión y sin escribir nada.

| Prueba | Resultado |
|---|---|
| Sala, tarjeta Ranking; los 6 juegos con nombre, lugares, niveles y períodos | Pasa. Abre en Ruta, Total, Histórico; las listas salen en orden y las vacías lo explican |
| Botón de ranking en Vuelo, Atrapa, Memoria, Trivia, arriba y en el menú de ¡Cruzá!, en el menú y el final de Ruta | Pasa: cada uno abre en su juego, y Ruta en su lugar, Todos, Histórico |
| "Tu puesto" en el ranking, con respuestas simuladas (dentro y fuera de los 50 primeros) | Pasa; tocarlo lleva a la fila propia. El de las pantallas finales no se probó |
| Sin conexión | Pasa: mensaje y "Reintentar", que vuelve a cargar |
| Atrás del teléfono en Ruta (menú y final) y Escape | Pasa: cierra solo el ranking |
| Atrás del teléfono en la Sala o ¡Cruzá! con el ranking abierto | **Falló** (R, 3 de 3); corregido en la v27 |
| Reducir movimiento | Pasa: imagen quieta con voz y frase marcada, "Ver el video" y "Seguir"; pregunta una sola vez, respeta "Solo este" y "Sí, siempre", y lo recuerda al recargar. Opción en el menú vista en español |
| Oak Ridge, Explorador, saltando escenas hasta el final | Pasa, cero pérdidas |

## Versión 25, en vivo: videos guía (30 de diciembre, UTC)

| Qué se probó | Resultado |
|---|---|
| Persona nueva, "Iniciar desde el principio", viendo todo (español, 360x780) | Salen las cuatro guías en su sitio: la de inicio tras el Corazón y las de Oak Ridge, Copán y La Mosquitia justo antes de cada práctica. Carreras cortadas a los 25 s |
| Lo mismo en inglés, 390x844, con doble toque en "Saltar" | Cada doble toque salta una sola escena; no se pierde ninguna |
| Historia completa, Explorador, piloto automático, saltando escenas | Llegó al final: cero pérdidas |
| Oak Ridge terminado | Oak Ridge ya no muestra guías; Copán por primera vez sí muestra la suya y la práctica |
| "¿Cómo se juega?" en los tres lugares | Guía de inicio, guía del lugar y práctica; "Salir" vuelve al menú |
| Guía que no responde / que falla | Sigue a la práctica a los 15 s / enseguida (Copán; Oak Ridge solo la que falla) |
| Movimiento reducido, los tres lugares | Funciona. Las escenas y guías salen como imagen quieta con el texto y "Seguir", **sin video ni voz** |
| "¡Ya casi!" al inicio; SUBÍ y BAJÁ | Corregidos: el medidor empieza con "Seguí la luz verde" y las palabras quedan lejos de Colmillín |

## Versión 23, en vivo (30 de diciembre, UTC)

Español, 360x780, memoria vacía.

| Qué se probó | Resultado |
|---|---|
| Historia completa, Explorador, piloto automático, sin saltar escenas | Llegó al final: cero pérdidas, unos 17 minutos |
| La Mosquitia, Explorador, sin tocar nada | Ya no se pierde: el juego va más lento y repite el silbido. Se pausó sola a los 138 s, y "Seguir" retoma |
| Copán, Aventurero, sin tocar nada | Pierde a los 55,5 s (antes 19,5 a 23), 2 de 2 |
| La Mosquitia, del agua al vuelo, carrera seguida | Colmillín se levanta del pipante con sus alas y se ve todo el tiempo |
| Aviso de la Escalinata | Sale en la plaza y ya no aparece en la calle |
| Objetivo en Oak Ridge; postales; mano | El texto queda arriba de Colmillín; las postales tienen marco; la mano va a un lado en SALTÁ y AGACHATE |
| Hoja de Objetivos en La Mosquitia | Se lee y se cierra |

## Versión 21, en vivo, como persona nueva (30 de diciembre, UTC)

Memoria vacía, sin elegir nivel. Había otro navegador en el equipo: no se sacaron medidas de velocidad.

| Qué se probó | Resultado |
|---|---|
| Menú | Explorador ya viene marcado |
| Práctica en los tres lugares, con toques simulados | Entra sola y se completa: Oak Ridge 5 pasos, Copán 6 con derrape, La Mosquitia 5. Español 360x780 viendo el prólogo; inglés 390x844 saltándolo |
| "Saltar práctica" | Empieza la carrera en los tres |
| Viaje seguido Oak Ridge, Copán, La Mosquitia con el dedo | Las uniones entre lugares pasan. Cada carrera se cortó a los 30 a 50 s |
| Historia completa, Explorador, piloto automático, sin saltar escenas | Llegó al final: cero pérdidas, unos 17 minutos |
| Objetivo, manos y medidor | Salen los tres; ver detalles abiertos |
| Aventurero sin tocar nada | Oak Ridge pierde a los 50,8 s; La Mosquitia a los 20,9 s (antes 6,6); Copán a los 19,5 a 23 s |
| Al perder en Aventurero | Sale la razón, y "Probar más fácil" empieza en Explorador, en los tres |
| Copán, del mototaxi al vuelo | Bien: se baja y despega |


## Fallos abiertos

| Gravedad | Lugar y segundo | Qué pasa | Cómo se reproduce o medida | Responsable | Estado |
|---|---|---|---|---|---|
| Importante | Portada, "Ver intro" | Atrás del teléfono durante el video saca de la página, en vez de volver a la portada | R, v105, 360x640, 4 de 4, con y sin fecha de fiesta | Juego | Avisado |
| Detalle | Portada a 360x640 | El logo tapa el pico de Colmillín, con la imagen de fiesta y con la normal | V, v105 | Juego | Avisado |
| Detalle | Inicio de lado, 740x360 | La tarjeta "Happy 2027!" queda medio tapada por la barra de abajo hasta deslizar | V, v105 | Juego | Avisado |
| Detalle | Hoja de cuenta | "Crea tu cuenta y recibe 10 tokens" no usa voseo | V, v105 | Juego | Avisado |
| Detalle | La Mosquitia, Explorador | La pausa sola tarda 138 s sin tocar, no unos 40: solo cuenta la espera cuando ya está casi gris | R y C, v23 | Juego | Aceptado así por Juego |
| Detalle | Bases del sorteo, en inglés | El título sale en inglés, pero todo el texto está en español | V, v31 | Coordinador: decidir si se traduce | Avisado |
| Detalle | Recorrido guiado a 320 de ancho | El botón "Siguiente" tapa parte de los puntos de avance | V, v33 | Juego | Avisado |
| Detalle | Las cuatro guías | Las tomas de juego llevan grabados el reloj, la pausa y "¡Ya casi!" a mitad de carrera; en 360x780 el reloj sale cortado y "Saltar" tapa parte | V, v25 | Montaje | Avisado |
| Detalle | Al volver tras cerrar | "La vez pasada el juego se cerró a media partida / Copiar informe" sale aunque la persona haya cerrado a propósito | V, 390x844 | Juego | Avisado |
| Detalle | La Mosquitia, horizontal | Los puntos rozan el aviso, y en `mos_noche` 4,5 s las plumas tapan "Por un pelito" | V | Juego | Avisado |
| Detalle | El viaje | "Listo" tapa parte de la lista; se desliza y se llega a todo | V | Juego | Avisado |
| Detalle | Horizontal | El lugar ocupa una franja de un tercio del ancho | V, 740x360 | Juego | Abierto |
| Detalle | Copán, final | Pasa de noche a día de golpe | V en la v15; sin volver a mirar | Montaje | Abierto |
| Detalle | Leyenda, manglar 8,6 s; Copán, túnel 3,2 s | Huecos de 0,97 y 0,92: lo más angosto de cada lugar | M en la v15 | Juego | Abierto |
| Detalle | Voces e inglés | "¡Dale, mi niño!" puede sonar argentino; "Still fainted" suena raro | Texto | Audio | Abierto |
| Detalle | `mos_tercero` 8,5 s | Colmillín no sale en la toma cuando le dicen "Ya sos pana" a Don Guazalo | V | Montaje | Abierto |

## Corregidos y vueltos a probar

| Qué fallaba | Cómo se comprobó el arreglo |
|---|---|
| v21: Copán en Aventurero y La Mosquitia en Explorador se perdían en 23 s o menos sin tocar; el pipante desaparecía de golpe al volar; objetivo sobre Colmillín; aviso de la Escalinata en la calle; postales sin marco | R y V en vivo, v23 |
| Saltar el prólogo de Copán o La Mosquitia dejaba la práctica tapada (v19) | R en vivo, v20 y v21 |
| La Mosquitia en Aventurero se perdía a los 6,6 s sin contestar | R en vivo, v21: 20,9 s |
| **La melodía de la laguna no contaba ningún gesto y La Mosquitia no se podía terminar** en Aventurero (encontrado en `8b10218`) | R: con deslizadas táctiles contó las 8 notas en Explorador, Aventurero y Leyenda |
| Una versión nueva recargaba la página y perdía la partida | R: se instaló una versión nueva a media carrera; cero recargas |
| Un pedido cortado al abrir sacaba del juego | R: Oak Ridge y La Mosquitia abren igual |
| Dibujo 3D perdido, devuelto o no | R: los tres lugares siguen |
| Video del lugar muerto | R: los tres lugares se recuperan |
| "Atrás" sacaba de la página | R en Oak Ridge: pausa y sigue, hasta dos seguidos; cuatro seguidos sin tocar la pantalla sí saldrían, según Juego |
| Subtítulo detrás de los botones al perder | V en La Mosquitia |
| `oak_color`: voces 7,2 s antes de tiempo | M: Junior suena en 17,17 s, con su subtítulo |
| `mos_encuentro`: hablaba alguien que no se veía, y nadie nombraba el tercer pedazo | V y M |
| Horizontal: "Lo que descubriste" aplastada y plumas sobre los avisos | V en vivo |
| Copán en Aventurero: se perdía a los 4,4 s sin tocar nada, y 4 de 4 veces en el parque | R en vivo: pasó el parque las dos veces. Los 9 s sin poder perder los informa Juego; esa prueba no se repitió |
| Pestañas del Ranking de 40 px | Juego informa 46; sin volver a medir |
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
- iPhone y Safari, incluido el reporte de que se traba; Leyenda y horizontal en la v25; también el salto bajo del pipante.
- 390x844 completo, inglés en vertical, sonido apagado, movimiento reducido y lector de pantalla.
- Ranking con el servidor real: solo se probó con respuestas simuladas.
- Las fuentes históricas están anotadas; no se volvieron a abrir.
- Pendientes de los documentos: aprobación escrita de ElevenLabs para un producto infantil, pago de la cuenta, permisos de voz de Colmillín y de Rosa, revisión miskita y servidor de La Mosquitia.

## Matriz de botones y gestos

Corrida en español a 360x640 (parte de La Mosquitia a 360x726) y en inglés a 740x360 (menú, práctica, pausa, escena, perder y ganar). Una parte de los lugares se corrió con `e8df6b7` y otra con `b2f00e0`. En Oak Ridge en español solo se repitió lo que cambió: perder, atrás y pedido cortado, más las situaciones de abajo con `8b10218`. De lo marcado "a mano" se probó "Seguir donde iba", tocar un lugar y "Otra vez"; el doble toque en la práctica no.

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

## Prueba en el teléfono
- Abrí la página en una ventana privada, sin tu cuenta. Tocá "Jugar gratis", volá una vez y tocá "Guardar mi puntaje". ¿Se entiende todo? Si creás la cuenta, ¿te dice en qué puesto quedaste?
- Desde la medianoche: ¿sale el saludo "¡Feliz 2027!" una sola vez? Cerralo con atrás. Volá una vez: ¿se ven bien los obstáculos de noche y va fluido?
- Tocá "Descargar app" arriba y seguí los pasos. ¿Los botones están donde dice el dibujo? ¿Quedó Honduras Secreta con tus otras apps, y al abrirla ya no sale la franja?
0. En la Sala de juegos tocá "Ranking". ¿Ves los seis juegos? Tocá el botón atrás del teléfono: ¿se cierra solo el ranking y seguís en la Sala? Empezá una partida de Memoria y tocá atrás: ¿se detiene y te pregunta?
1. Abrí el juego y tocá "Iniciar desde el principio". ¿Sale el prólogo en video, y después Colmillín hablándote? Si ves imágenes quietas con texto, el teléfono tiene activado "Reducir movimiento": tocá "Ver el video" y después "Sí, siempre".
2. La práctica entra sola. ¿Se entiende qué hacer en cada paso, sin que nadie te explique? Hacela también en Copán y La Mosquitia.
3. Jugá los tres lugares seguidos. Si te saca, tomá captura y anotá el lugar.
4. Dejate atrapar una vez y tocá "Otra vez".
5. Salí a otra app un minuto y volvé.
6. Cerrá el juego a la mitad, abrilo y tocá "Seguir donde iba".
7. Al final contanos: ¿qué buscaba Colmillín y por qué se apagó el color?
8. ¿Nely y Apawsa suenan hondureñas?
