# Carrera nueva (nombre por definir). PROPUESTA, sin aprobar
Pedido: juego de carreras con rivales CPU, difícil, bien hecho, en Honduras, con carros, motos y mototaxis; que rete como Vuelo. Referencia: anuncio de "Tiny Ride" (vehículo chiquito, mundo gigante fotorrealista, cámara trasera, rampas y volteretas). Se toma la idea, no su carro, escenarios ni marca.

## Por qué funciona Vuelo (datos al 31 dic 2026)
2324 partidas, 32 personas, ~73 por persona, 23 s de mediana, récord 68. Un número, partida corta, reinicio inmediato, la culpa es de uno mismo.

## Reto: "El último queda fuera"
- 8 corredores. Cada 15 s queda eliminado el último. Si vas último cuando llega a cero, se acaba.
- Cada rival eliminado mientras sigues = 1 punto. Al quedar solo, entran 7 nuevos sin parar: siguiente ronda.
- No hay final. El récord es un número: "rivales vencidos".
- Reintentar en menos de 1 s, sin cargar.

## Dificultad
Ronda 1 aprendible; 2 rivales que cierran el paso y llantas rodando; 3 lluvia, menos agarre; 4 noche y puentes angostos; 5+ más velocidad, eliminación cada 12 s y luego 10 s.
Sin trampa: los rivales no se teletransportan ni reciben velocidad oculta que no se vea; chocan y se equivocan; menos errores por ronda.
Meta a calibrar con datos: mediana 5 a 8, muy bueno 25+, récord alto pero alcanzable.

## Control
Un dedo: arrastrar para girar, acelera solo. Derrape al girar fuerte; soltarlo a tiempo da impulso. Rebufo detrás de un rival. Tocar usa el objeto. Sin carriles.

## Objetos hondureños (cajas de sorpresa)
Llanta que rueda, cáscara de plátano, lodo, cohete (impulso), escudo de jícara, bocina que aparta. Siempre se ve de dónde viene el golpe.

## Corredores y vehículos
Colmillín mototaxi; Don Guazalo chatarra; Kevin moto; Camila buggy; Lucía busito; Apawsa pickup de selva; luego Dulce y Moski, Beto. Diferencias pequeñas y claras. Los vehículos se ganan jugando, no dan ventaja que decida.

## Pistas (mundo gigante)
Mercado, patio de la abuela, cafetal, quebrada en la selva, playa, calle empedrada. Se encadenan sin cortes.

## Técnica
Un video de fondo no alcanza para rebasar, derrapar y frenar con 7 rivales. Pista y vehículos en 3D real con texturas y luces horneadas de aspecto fotográfico; primero una pista. Presupuesto para iPhone y Android medio, 60 cuadros con calidad automática. Es la parte con más riesgo: se prueba primero.

## Ranking y premios
Ranking por rivales vencidos, validado en servidor, y fantasma del récord. Premios como los otros juegos; probabilidades y boletos no se tocan sin orden de la usuaria.

## Orden
1. Muestra jugable: 1 pista, Colmillín, 7 rivales, eliminación. Enlace oculto. La prueba la usuaria en su teléfono.
2. Con su sí: objetos, más pistas, corredores, voces, ranking. 3. Video de presentación y tráiler. 4. Lanzamiento.

# APROBADO por la usuaria (31 dic 2026)
"Si, arma la pista del mercado y todo los demas que se sients larga y bien hecha". Se arma el juego completo; el mercado va primero y es la vara de calidad. Imágenes guía: `muestras/`.

## Contrato entre equipos
Unidades: 1 unidad = 1 m de juego. Y arriba, avance hacia -Z, vehículo mirando a -Z, origen en el suelo al centro de las ruedas. Mototaxi ~1.5 de ancho, 2.2 de largo. Pista 9 a 14 de ancho. Mundo gigante: un mango mide 3 a 4, un canasto 6 a 8, un puesto 25 o más.
Rutas: código `borrador/js/carrera*.js`, `borrador/css/carrera.css`; modelos `borrador/m3d/carrera/*.glb`; sonidos `borrador/snd/carrera/`; imágenes `borrador/img/carrera/`. Fuentes de modelos: `carrera/m3d/`.

### Modelos (equipo Modelos)
- `veh_{colmillin,guazalo,kevin,camila,lucia,apawsa,dulce,beto}.glb`: 8 corredores con su vehículo. Nodos: `cuerpo`, `rueda_di`, `rueda_dd`, `rueda_ti`, `rueda_td` (moto: `rueda_d`, `rueda_t`; mototaxi: `rueda_d`, `rueda_ti`, `rueda_td`), `piloto`, `cabeza`. Las ruedas giran en X; la delantera dirige en Y. Dos niveles: jugador hasta 15 mil triángulos y rival hasta 5 mil (`_lod1`).
- Diseños propios: nada que parezca Bajaj, Jeep, Yamaha ni otra marca. Aves con dos alas y sin manos. Niños con casco, cinturón y ropa modesta. Logo de Honduras Secreta solo en el mototaxi y la gorra.
- Kits por pista, piezas repetibles con una sola textura compartida (atlas 2048) y sombras horneadas: `kit_mercado`, `kit_cafetal`, `kit_selva`, `kit_playa`, `kit_calle`. Cada uno: suelo, bordes, 12 a 20 objetos gigantes, rampa, túnel, portal de entrada y fondo lejano. Un nodo por pieza, con nombre claro.
- Objetos: `obj_{caja,llanta,platano,lodo,cohete,jicara,bocina}`.
- Peso: vehículo hasta 600 KB, kit hasta 2.5 MB.

### Juego (equipo Carrera)
- Primero la manejada: con cajas grises tiene que ser divertida antes de vestirla.
- Lógica separada del dibujo, con semilla, para poder simular miles de partidas sin pantalla y calibrar.
- Pista por curva (spline) con tramos que cambian de ancho, altura, peralte, atajos con riesgo, rampas y desvíos. Larga: mínimo 90 s de mercado sin repetir un tramo; en carrera infinita los tramos se barajan y cambia el lugar.
- Rivales con personalidad (agresivo, limpio, tramposo, rápido en recta), errores humanos visibles. Sin teletransporte ni velocidad oculta.
- Límites: 60 cuadros en iPhone medio con calidad automática; menos de 120 llamadas de dibujo; primera carga hasta 8 MB, el resto en segundo plano.
- Entrada OCULTA: `?carrera=1`. Nada en la Sala ni en menús hasta que la usuaria diga que se lance. Sin premios, tokens ni cambios de probabilidades. Récord local por ahora.

## Estilo definitivo (aprobado por la usuaria, 31 dic 2026)
"Si, así se debe ver el juego", sobre `muestras/4_estilo_en_movimiento.mp4`. Los modelos 3D en tiempo real (`m3d/fichas/`) quedaron rechazados por poco realistas. Método en prueba: fotos por posición sobre geometría simple, vehículos como láminas en muchos ángulos. No se produce la pista completa hasta que el tramo jugable llegue a esa vara.

# V2 · GRAN PREMIO CATRACHO (manda sobre todo lo anterior que contradiga)
La usuaria jugó la v111 en su teléfono: "Súper sencillo y se siente estoy dando vueltas el mercado y rápido los saca, no se siente una carrera, falta lugares y inicio como Mario Kart, el mercado todo pegado no se sabe cómo va todo. Está bien empezar pero no es lo que busco es hacer una pista bien hecha y carrera se sienta. Los regalos no sé qué hacen, tiene que ser como Mario Kart, tira cosas o acelera o cosas así".

## Qué cambia
1. **Carrera de verdad:** 8 corredores, circuito cerrado, 3 vueltas, meta, podio y tiempos. Nadie sale a media carrera. Se acaba "cada 8 segundos".
2. **Un circuito que pasa por varios lugares** (~1200 m por vuelta, ~45 s; carrera de ~2:15):
   salida en plaza colonial con arco y gente de fondo → mercado abierto → cuesta y cafetal → puente sobre la quebrada y selva → playa con agua que salpica → calle empedrada con túnel → recta de meta. Cada zona se reconoce en 1 segundo (color, sonido, obstáculo propio).
3. **Pista ancha y legible:** 14 a 18 m, orillas claras, flechas en curvas, horizonte y siguiente curva siempre visibles, rectas para rebasar, curvas para derrapar, saltos, 2 atajos con riesgo.
4. **Inicio con emoción:** toma corta de la pista y los corredores (se salta con un toque), parrilla de salida, 3-2-1-¡YA! con semáforo propio y arranque turbo si se toca a tiempo.
5. **Se sabe cómo va todo:** mapita con los 8, posición grande, vuelta 1/3, "¡Última vuelta!" con música más rápida, nombre y cara de quien te pasa.
6. **Cajas sorpresa que se entienden:** ruleta con dibujo grande y UN botón grande con dibujo + verbo.
   | Objeto | Verbo | Qué hace |
   |---|---|---|
   | Café catracho | ACELERAR | turbo 2 s |
   | Mango | TIRAR | sale adelante y hace girar al primero que toca |
   | Llanta | RODAR | rueda y rebota por la pista |
   | Cáscara de guineo | SOLTAR | queda atrás |
   | Jícara | PROTEGER | escudo, un golpe |
   | Lodo | SALPICAR | ensucia la vista de los que van adelante |
   | Abejas | MANDAR | persiguen al primer lugar (solo a los de atrás) |
   La primera vez, cada objeto se explica con una tarjeta animada de 1 s y voz. Se ve salir, viajar y pegar, con sonido y aviso "¡Le diste a Kevin!". Los rivales también tiran, y se avisa con flecha y sonido para poder esquivar.
7. **El reto que engancha, sin sacar gente a media carrera: la Copa.** Para pasar a la siguiente carrera hay que quedar entre los primeros 4, luego 3, luego 2, luego ganar. Cada carrera cambia hora, clima, obstáculos y nivel de rivales. Récord = carreras pasadas seguidas; además, mejor tiempo de vuelta y fantasma.

## Técnica V2 (a probar primero)
El método de fotos por posición obliga a pasillo angosto, sin atajos, con humo y peso alto. Propuesta: **suelo 3D real** con texturas de foto (adoquín mojado, tierra, arena, madera, agua) + **entorno con recortes fotorrealistas** (puestos, ollas, matas, casas, palmeras) en su lugar real dentro del espacio, los grandes con varios ángulos + **panorama de foto** al fondo + sombras y bruma. Los vehículos ya son láminas y se conservan. Da ancho libre, atajos, vuelta sin costura y piezas que se repiten con poco peso.
Vara visual: `muestras/4_estilo_en_movimiento.mp4`. Si no llega, se dice antes de producir.
Rechazado: modelos 3D con acabado de plástico (`m3d/fichas/`).
Nada de Mario Kart: ni nombres, ni formas, ni sonidos, ni objetos suyos.

## Referencias V2 (APROBADAS por la usuaria: "Si, así la quiero, haganla bien hecha")
`muestras/6_salida.jpg` (parrilla), `7_circuito.jpg` (recorrido y atajo), `8_objetos.jpg` (cajas, mango, llanta, escudo). Son ilustraciones, no capturas del juego. Corregir al producir: el busito y el carro verde se parecen a marcas reales, usar las láminas propias; Colmillín con el logo en el sombrero; suelo de la 7 con adoquín, tierra y arena según la zona, no todo asfalto.

## V2 · Contrato de datos (equipo Carrera)
La carrera entera ya corre con piezas sencillas en `?carrera=1&v2=1` (sin publicar). El circuito sale de `borrador/js/carrera-gp-pista.js`; `node carrera/v2/exporta.mjs [plano.svg]` lo escribe en `carrera/v2/circuito.json` y avisa si algo quedó fuera de la pista. No se edita el .json a mano. `carrera/v2/pista.json` es otro archivo: los 150 m de la prueba visual de Modelos.

Medidas en metros, `y` hacia arriba, la salida avanza hacia -z. `s` = metros desde la meta; `x` = metros a la derecha del centro (izquierda negativa).

| Campo | Contenido |
|---|---|
| `cerrada`, `largo`, `meta` | anillo de 1300 m, meta en s=0 |
| `puntos` | uno cada 4 m: `[x, y, z, ancho, peralte]`. Peralte = metros que sube el suelo por metro a la derecha |
| `orillas` | uno cada 4 m: `[s, izquierda, derecha]`. Lo libre es izquierda < x < derecha; se abre en los atajos |
| `zonas` | `{id, de, a}`: plaza, mercado, cafetal, puente, selva, playa, calle |
| `islas` | `{de, a, x, ancho, atajo}`: jardinera que separa el atajo; termina en punta los 13 m de cada extremo; `atajo` = ancho del camino corto |
| `rampas` | `{s, x, ancho, largo, alto}`; sube con (avance/largo)^1.3 |
| `tuneles`, `aguas` | `{de, a}` y `{de, a, x, ancho}` (lenguas de mar en la playa) |
| `juego` | lo que choca o se toma: `{t, s, x, radio, cruza?}`; `cruza` = metros que se mueve a cada lado |
| `cosas` | adornos por posición: `{t, s, x, giro, esc}`; siempre fuera de las orillas, nunca chocan |

- **Láminas de `cosas`:** `<t>.webp` + `<t>.json` con `cols, rows, cel, ppm, pie, yaw` (igual que los vehículos) y `caja:[ancho, fondo]`. El frente mira a la pista; a la izquierda se refleja.
- **Tipos de `cosas`:** casa_colonial, iglesia, publico, farol, puesto_fruta, puesto_ropa, puesto_ollas, olla_barro, canasto_fruta, sacos, mata_cafe, casita_finca, baranda_puente, arbol_ceiba, helecho, piedra_maya, palmera, champa, cayuco, sombrilla, maceta_grande, flecha_curva.
- **Tipos de `juego` y su radio:** caja 1.35, cajon_vacio, tomate, raiz 1.1, cangrejo 1, gallina .75, maceta 1, pad 1.9, charco. Proyectiles: mango, llanta, cascara, bola de lodo, abeja, burbuja de jícara.
- **Suelos que se repiten:** plaza, mercado y calle = piedra; cafetal, selva y playa = tierra o arena; puente = tablas. En `MundoGP.mundo()` cada zona es una franja con uv en metros: cambiar la textura no toca las reglas.
- **Dónde se enchufa:** `MundoGP.mundo()` suelos, `adorna()` cosas de orilla, `arco()` salida, `tunel_()` túnel, `cielos()` fondo.
- **No se puede romper:** desde cualquier punto se ve la siguiente curva (nada alto por dentro de una curva a menos de 2.5 m de la orilla), flechas y bordillo rojo y blanco visibles de noche y con lluvia.
- **Pruebas sin pantalla:** `carrera/v2/sim.mjs` (jugadores automáticos, no gente) y `carrera/v2/objetos.mjs` (los 7 objetos tirados, recibidos y esquivados).

## Respuesta de la usuaria al clip de 150 m
"Movimientos de el carro no se ve bien y los otros participantes deben ser avatar de honduras secrets pero la carretera se ve bien".
- Carretera y entorno: aprobados.
- Vehículos: dejar las láminas; 3D real articulado con materiales realistas.
- Corredores: los 8 personajes, grandes, en vehículos abiertos y con la cara visible desde atrás. Proporciones: `muestras/9_personajes.jpg` (enviada, falta su sí). Faltan ahí Beto y Dulce con Moski; el busito debe ser abierto y de diseño propio.

## Salida: "En sus marcas… listos… ¡FUERA!" (pedido de la usuaria)
Reemplaza al 3-2-1-¡YA!. Lo dice Doña Mina, la abuela de Beto (que corre), parada al lado del arco con una bandera a cuadros que baja en "¡FUERA!". Luces: ámbar, ámbar, verde. Letrero grande con cada frase, sin tapar el logo ni las caras. El arranque turbo se toca en "¡FUERA!". Inglés: "On your marks… get set… GO!".

## Nivel visual final (pedido de la usuaria)
"Si, sigue con la playa y los personajes y terminar todo, ve más allá en lo visual, cómo se ve, necesito realismo tipo Mario Kart". Voz de Doña Mina: aprobada.
Meta: acabado de juego de consola, con diseño propio (nada de nombres, formas, objetos ni sonidos de otros juegos).
1. **Luz con dirección:** sol claro, sombras de color, rebote cálido, brillo en pintura y agua; cada lugar con su paleta y cambio suave entre uno y otro.
2. **Todo vivo:** palmeras y banderas con viento, olas que rompen, público que salta cuando pasás, aves que salen volando, frutas que ruedan, hojas y polvo.
3. **Vehículos expresivos:** se aplastan y estiran un poco al caer y al turbo, chispas de derrape que cambian de color por nivel, humo de llanta, barro que se pega y se lava en el agua, marcas en el suelo.
4. **Personajes que actúan:** miran al que rebasan, celebran, se enojan; gesto propio al ganar y al perder; podio en 3D con los tres primeros.
5. **Objetos con peso:** caja que se rompe en pedazos, mango que revienta en pulpa, llanta que rebota, café con vapor y estela, abejas en enjambre, lodo que escurre en pantalla. Sin tapar la pista más de 1 s.
6. **Cámara:** se abre con la velocidad, tiembla poco en golpes, baja en los saltos, cámara lenta corta en la meta.
7. **Un momento grande por lugar:** plaza (cohetes y público), mercado (puesto que se derrumba), cafetal (salto sobre los patios), puente (cascada), selva (guacamayas), playa (ola que moja la pista), túnel (luces y eco), calle (papel picado y recta final).
8. **Limpio:** nada flota, nada atraviesa, orillas y siguiente curva siempre claras, letras legibles.
Se prueba en niveles: alto, medio y bajo; la meta en teléfono mediano es 30 cuadros estables como mínimo. Si algo no cabe, se quita primero lo que menos se nota.

## Medida en teléfono real (prueba-v2, 18 de 60 s)
Android de gama alta (gráficos Xclipse 960, 8 GB): mediana 61 cuadros por segundo, 5 % peor 57, sin bajar calidad, 1,2 ms de proceso, 51 llamadas, 81 MB de texturas + 56 de trabajo, abrió en 4,1 s, sin errores. Dibujaba a 576x1072 en pantalla de 360x670 @3. Hay margen: subir nitidez y detalle en nivel alto. No dice nada de teléfonos medianos ni de calor (la prueba no llegó al minuto).
Queja de la usuaria: "el carro se mueve a los lados no bien" (ahí todavía va en láminas; revisar igual el movimiento lateral con el 3D).

## Segunda medida real: iPhone (60 s completos)
Pantalla 428x781 @3, dibujo 684x1250. Mediana 30, 5 % peor 29, inicio 30 y final 30, 2 ms de proceso, 80 llamadas, 71 mil triángulos, 81 MB de texturas, abrió en 10,7 s, sin errores. El medidor marca "30 fijos por ahorro de batería": el tope lo pone el teléfono, así que no dice cuánto más aguanta. Estable y sin bajar por calor en un minuto.
"bajó 5": probó bajar calidad cinco veces antes de reconocer el tope; que lo reconozca de una vez y no baje.

## Derrape con saltito (pedido de la usuaria tras manejar)
"Ya se mueve mejor, termina la carrera completa. Para deslizar normalmente es un salto". Manejo lateral: aprobado.
- Botón grande SALTAR abajo a la izquierda (el objeto queda a la derecha). Tocar: saltito corto con aplaste y sonido. Mantener y girar: al caer entra en derrape hacia ese lado. Soltar: turbo según el nivel de chispas (celeste, anaranjado, morado; colores y forma propios).
- Durante el derrape, arrastrar abre o cierra la curva.
- Con un solo dedo también se puede: girar a fondo hace el saltito y entra solo al derrape; soltar da el turbo.
- El saltito sirve además para esquivar cáscara y tronco, y tocar en el borde de una rampa da la voltereta.
- La primera carrera lo enseña en la primera curva con una mano animada: "Saltá", "Mantené y girá", "¡Soltá!".
- Los rivales también saltan antes de derrapar.
