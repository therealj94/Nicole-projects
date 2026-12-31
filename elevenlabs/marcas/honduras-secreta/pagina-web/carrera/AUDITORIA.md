# Auditoría de la carrera «El último queda fuera»

31 de diciembre de 2026 (UTC). **Versión auditada: v108** (`ad43485`), la que está en vivo; comparé su código de fotos con el de mi copia y es el mismo. La carga inicial la medí en la v107. Mientras auditaba, Juego tenía cambios sin publicar para la versión siguiente; donde vi que ya tocan un hallazgo lo digo, pero **no los audité**.

**En una frase:** se ve muy cerca de la muestra aprobada y el reto se entiende, pero hoy no enseña a girar, se avanza mucho repitiendo una rampa sin mirar a nadie, y una partida dura varias veces más que una de Vuelo.

**Cómo probé.** Chromium con dibujo por software, a unos 2 cuadros por segundo. Por eso jugué con el reloj del juego controlado y un piloto automático, además de toques y arrastres simulados. **No probé en un teléfono: fluidez, calor, sonido y sensación de manejo están sin comprobar.** «Simulado» son partidas del código real sin pantalla, 40 por caso (60 o 40 en los trucos). Los niveles de jugador son los del simulador del equipo, no personas. *Bucle* es el tramo de fotos de hoy; *gira* es la vuelta de cinco lugares de 800 m que aún no tiene todas sus fotos.

## Los 12 hallazgos, por impacto

| # | Qué pasa | Prueba | Solución concreta | Tamaño |
|---|---|---|---|---|
| 1 | **Nadie dice cómo girar.** Con las fotos se salta la práctica: la primera partida solo dice «¡Dale!» | Partida nueva sin tocar (`sem=7`): último desde el segundo 4, fuera a los 22 s con 0. Avisos en toda la partida: «Tocá la pantalla para usarlo» (7,7 s) y «¡Vas último!» (16 s). En el código, `corre(!FOTO&&…)` quita la práctica | Mano que se arrastra y «Arrastrá el dedo para girar» hasta que gire de verdad, solo las primeras partidas; después, una línea la primera vez que llegue a la rampa. Juego ya tiene algo así sin publicar | Pequeño |
| 2 | **Hay truco fácil:** mantenerse cerca del centro y tocar una vez en cada rampa, sin mirar rivales ni objetos | Simulado en el bucle: mitad de las partidas con 13 puntos o más, máximo 27. Dejar el dedo fijo un poco a la derecha ya da 4. En la gira baja a 6 y 0. Sin voltereta, el jugador muy bueno cae de 28 a 5 en el bucle, y de 20 a 12 en la gira | Que la segunda voltereta en la misma rampa dé menos impulso; rampas que cambian de lado o traen caja, lodo o rival; exigir caer derecho. No calibrar nada con el bucle | Mediano |
| 3 | **Derrapar no conviene.** El control que debería dar maestría castiga al jugador normal | Simulado sin derrape contra con derrape: normal, 20 contra 12 en el bucle y 11 contra 6 en la gira. Muy bueno, casi igual: 26 contra 28 y 17 contra 20. Un arrastre a fondo de 72 px o más choca o frena cerca del segundo | Bajar lo que se abre al entrar, dar la primera carga antes y subir el impulso. Meta: que el normal gane al menos 20 % derrapando | Mediano |
| 4 | **La partida es larga y arranca lento** | Primera salida a los 22 s. Duración media simulada en la gira: principiante 82 s, normal 112 s, bueno 214 a 330 s. Vuelo: 23 s según PLAN.md. El reinicio sí es inmediato: resultado a los 0,55 s y carrera nueva sin cargar | Primera salida a los 10 s y luego cada 8. Simulado: normal 60 s y bueno 105 s, con puntos parecidos (6 y 10). Al llegar los siete nuevos, no dar otra espera larga | Pequeño, más calibrar |
| 5 | **Tarda en abrir y antes muestra otra pantalla** | v107: 5,3 MB y 98 pedidos hasta el menú; 1,3 MB y 49 pedidos son de la app normal. v108: 12,7 s con 8 Mbps y 48,6 s con 1,6 Mbps. En esa red lenta, los primeros 13,5 s se ve la portada de la app, a medio armar | Página propia (Juego ya la tiene sin publicar). Para el menú bastan Colmillín y dos rivales; los demás llegan después. Láminas: 3,1 MB es lo más pesado | Pequeño a mediano |
| 6 | **Si una foto llega tarde, el mundo se rompe** | V: al dejar una foto atrasada, de lado aparece una pared café que tapa media pantalla. Provocado al saltar cuadros, no con internet real. Cuenta: a 28 m/s pasan 7 fotos por segundo; en chico son unos 6 Mbps, y 3 usando una de cada dos | Nunca estirar una foto vieja más de 4 m: cerrar con bruma y bajar primero una versión mínima (15 a 20 KB) de todo el tramo. Probar con red limitada | Mediano |
| 7 | **Mucha memoria para un iPhone** | Cuenta por tamaños: láminas 150 MB, 14 fotos con su distancia 95 MB, sonido abierto unos 82 MB. Cerca de **325 MB** sin contar la página. 314 mil triángulos y 19 llamadas: las llamadas van bien | Colmillín usa 3072x1920: bajarlo a 2048. Rivales a la mitad. Música en mono y cargar tensión y fondo después. Meta: menos de 180 MB. Medir en teléfono | Mediano |
| 8 | **La nube vuelve en cada vuelta** y tapa el camino. Ahí tampoco hay choques | Simulado: 26 a 28 % del tiempo en la zona sin choques del humo. V: a los 4 y 7,5 s casi no se ve la calle. La vuelta es de 104 m, unos 3,5 s: se repite todo el rato | Se arregla con el mercado completo de 800 m, no puliendo el humo. Pasar a ese circuito antes de seguir afinando el bucle | En marcha |
| 9 | **Muchas derrotas vienen después de un golpe ajeno** | Simulado, nivel bueno: 21 de 40 partidas del bucle y 18 de 40 en la gira terminan menos de 10 s después de un objeto de otro o una llanta. Es coincidencia en el tiempo, no prueba de que esa fuera la causa | No recibir objetos en los últimos 3 s si vas último; flecha del lado por donde viene; recuperar el control en 0,5 s. En el resultado: «Te sacó la llanta de Dulce» | Pequeño |
| 10 | **Pegado a la orilla, la foto se peina** | V: canasto y sandía convertidos en rayas a la izquierda (segundos 0,4 y 21, `sem=7`). Por el centro, 64 cuadros seguidos a 30 por segundo no mostraron saltos entre fotos | Orilla de juego medio metro más adentro (Juego ya lo tiene sin publicar) y oscurecer lo deformado | Pequeño |
| 11 | **El tablero confunde y tapa** | V: Colmillín y Camila salen los dos con «C». A 320 px el botón de pausa tapa la última ficha, justo la del eliminado. Se va último desde los 4 s y el aviso llega a los 16. El récord no se ve al correr. Con `diag=1` el panel tapa el camino | Caras en vez de letras, etiqueta «ÚLTIMO» al instante (las dos ya sin publicar), fichas más angostas a 320 y «Récord 12» chico bajo los vencidos | Pequeño |
| 12 | **El método aguanta los cinco lugares en memoria y datos, pero limita el juego** | Mercado completo: 200 fotos, 29,4 MB. Cinco lugares: unas 1000 fotos y 147 MB. Solo se bajan dos lugares a la vez y hay unas 14 fotos en memoria, así que el largo no llena el teléfono. No permite atajos, caminos dobles ni alejarse mucho de la línea de la foto | Lanzar con dos lugares. Un solo tamaño de foto según el teléfono. Probar cada circuito al revés de izquierda a derecha para duplicar pistas sin fotos nuevas (cuidado con letreros). Más variedad en objetos y rivales, no en más metros | Grande |

## Las 5 mejoras que más harían repetir (opinión)

1. **Partida de cerca de un minuto**, con la primera salida a los 10 s. Es el cambio más barato y el que más la acerca a Vuelo.
2. **Tu récord siempre a la vista** y cuenta final: «A 2 de tu récord», «¡Uno más!».
3. **Culpable y revancha:** el resultado dice quién te sacó y cómo, y ese rival sale a tu lado en la siguiente.
4. **Riesgo que paga:** pasar rozando, rebufo y derrape limpio suman una cadena de impulso que se pierde al chocar. Da maestría y quita fuerza al truco de la rampa.
5. **La carrera del día:** la misma pista y los mismos rivales para todos, con ranking semanal. Necesita servidor y el sí de la usuaria.

## Respuestas cortas

- **¿Entiende en 10 segundos?** El objetivo, sí: el menú lo dice en una frase. Cómo girar, no. Por qué salió, a medias: «Te faltaron 102 m para salvarte» es bueno, pero cuando está a 3 o menos de su récord ese motivo desaparece. Qué es su récord, sí en el resultado; no mientras corre.
- **¿Se gana solo?** No. Sin tocar nada, 0 puntos en el bucle en las 60 partidas simuladas.
- **¿Los rivales hacen trampa?** No encontré teletransporte ni velocidad oculta en el código. Usan la misma física y los mismos objetos.
- **Contra la muestra 4 (opinión):** materiales, luz y mototaxi están muy cerca. Le faltan sombras y rayos de sol más marcados, piedra más clara y bordes sin rayas. El humo es lo que más la aleja.

## Comprobado y bien

- Atrás: corriendo pausa, en pausa o resultado va al menú y en el menú vuelve a la app. Al ocultar la página se pausa y al volver espera «Seguir».
- La app normal no baja ningún archivo de la carrera ni la enlaza: 0 de 127 pedidos.
- 320, 360, 390 y 430 de ancho y de lado: los botones de pausa y resultado miden 44 px o más y se puede jugar. Medidos en la copia con cambios de Juego; el tamaño no cambia en la v108.
- El dedo responde bien en la prueba: 30 px giran suave, 45 px cambian de carril en un segundo.

## Sin comprobar

- iPhone y Android reales: cuadros por segundo, calor, cierre por memoria, sonido y cómo se siente el dedo.
- Llamada entrante. Riesgo leído en el código: si la llamada no oculta la página, el juego no se pausa, y el sonido no vuelve hasta tocar un botón.
- La gira con fotos, sus cambios de lugar y el clima.
- Voces y música de oído.

## Fuera de la carrera

En la app normal con internet muy lento (1,6 Mbps), a los 5 segundos la portada se ve a medio armar: «Toca para empezar» y «Jugar gratis» a la vez, y botones grises sin estilo. Visto una vez.
