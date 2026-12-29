# Oak Ridge · Ronda 3 (después de que la usuaria la jugó en su Android)

**Sus palabras:** "La cara no se ve tan bien, me perdí un momento, no sabía dónde ir y qué tenía que hacer; la voz del enemigo hacerla más ronca, más malvada; armar bien la historia, un propósito, y que pueda fallar y repetir, algo que nos cueste; faltan escenas cinemáticas; más cosas que podamos agregar."
**Su partida:** Aventurero, 1:33.4, oro a la primera, sin caerse → está fácil. Su captura (`/root/.claude/uploads/dd5b2fc2-184e-5514-b789-f8432119b327/52dd285d-image.jpg`) se ve pixelada: el ajuste automático bajó la resolución a la mitad o menos.

## 1. El propósito: "Que Oak Ridge no pierda su color"
El Corazón de Jade da color y vida a Honduras. Un pedazo cayó en Oak Ridge. **Don Guazalo lo tiene en La Chatarra** y quiere cruzar el arrecife con él. **Mientras más lejos va, más se apaga el pueblo:** los colores se van, las luces de las ventanas se apagan, la música pierde instrumentos, los pájaros callan. Si te acercas, todo vuelve.
- Se entiende en 10 segundos y sin leer: lo ves en la pantalla.
- **Ganar:** alcanzarlo y quitarle el pedazo antes de que cruce la barrera del arrecife. El color regresa de golpe en una onda por todo el pueblo.
- **Perder:** si se escapa, el pueblo queda gris y en silencio, él se ríe, y Colmillín dice "No… otra vez, vos podés". **Otra vez** en un toque, desde el último punto de control o desde el inicio.

## 2. Siempre se sabe a dónde ir
- Don Guazalo va **adelante y a la vista** casi todo el recorrido: su luz verde, su estela y la risa son la guía.
- Rastro de chispas de jade que marca el camino; monedas para los atajos.
- El lugar guía: luz, corriente, aves que vuelan hacia allá, huecos claros.
- Si se desvía 3 s: la cámara mira hacia la ruta, aparece una guacamaya pequeña de luz que va al frente, y Colmillín avisa ("¡Por aquí, por el manglar!"). Nunca se queda uno atorado.
- Al empezar, una sola línea: "Alcanza a Don Guazalo antes del arrecife". Al cambiar de tramo, otra ("¡Al manglar!", "¡Agarra la ola!").

## 3. Que cueste
Cuatro pruebas encadenadas, cada una con su forma de fallar y punto de control:
1. **Canales:** no perderlo de vista; suelta nasas y boyas que ruedan y flotan.
2. **Manglar:** se apagan las luces; hay que seguir el resplandor y la voz entre raíces que se cierran.
3. **La ola:** agarrarla en el momento justo para despegar; si no, se cae y se repite.
4. **Bahía, final:** tres embestidas para soltarle el pedazo, con patrones que se aprenden, y el tiburón que cruza de verdad por donde vas.
Dificultad: Explorador se gana en 1–3 intentos, Aventurero en 4–8, Leyenda en 15 o más. Caerse cuesta distancia; tres caídas seguidas y se escapa. Perder siempre enseña qué hacer distinto. Ajustar con jugadores simulados de distinta habilidad y dejar los números como datos.

## 4. Cine
Escenas en video (Seedance 2.6) y tomas en el motor, sin cortes bruscos:
- `oak_intro` (10–12 s): el pedazo de jade cae en la noche sobre Oak Ridge y todo se enciende; amanece, Don Guazalo lo arranca del muelle; una casa pierde su color; Colmillín lo ve y agarra la tabla.
- `oak_manglar` (4–5 s): Don Guazalo apaga el farol en la boca del túnel: "Aquí hasta la luz se pierde…"
- `oak_final_gana` (8–10 s): el pedazo encaja, la onda de color recorre el pueblo, la gente sale a los corredores; Don Guazalo en el agua susurra su secreto; la sombra pasa sobre el mar.
- `oak_final_pierde` (4–5 s): cruza el arrecife, el pueblo queda gris, risa que se aleja. Corta y con botón de reintentar visible desde el inicio.
- En el motor: presentación del rival, despegue, tiburón, cada embestida del final y la última caída de La Chatarra, con cámara lenta.
La apertura general `c1_apertura` se queda y enlaza con `oak_intro`.

## 5. Cara y nitidez
- **Resolución:** que un Android medio aguante a ≥ 0,85 de su resolución a 30+ cuadros. Recortar primero lo que no se nota (reflejo, sombras, triángulos lejanos, llamadas de dibujo). Nunca bajar de 0,7. En cámara lenta, resumen y escenas quietas, resolución completa.
- **Cara de Colmillín:** simpática por defecto (hoy sale siempre enojado), ojos grandes con brillo, cejas que solo bajan cuando pelea, pico y mejillas con más forma, plumas de la cara nítidas, textura propia para la cabeza. Bordes suaves. Logo legible en el resumen.

## 6. Voz de Don Guazalo
Más grave, ronca y malvada, con gracia; la misma siempre. La elige la usuaria entre 3 opciones.

## 7. Lo que se agrega
- **Turbo de estilo:** las vueltas, los roces y volar rasante llenan una carga; soltarla da un empujón con cámara de cine.
- **Lluvia corta** que cruza la bahía, con gotas y arcoíris al ganar.
- **Gente que reacciona:** saluda, se agacha, aplaude, te grita consejos.
- **Repetición:** al terminar, tu mejor momento en cámara lenta, para guardar o compartir.
- **Tablas y sombreros** para Colmillín (4 y 3), que se ganan en cofres, medallas y álbum.
- **Reto de la semana** en la misma misión, con su ranking.
Primero 1–6; de lo demás, turbo, gente que reacciona y tablas/sombreros. El resto, si no retrasa.

## 8. Agregado por la usuaria: "armar bien el propósito, encontrar cacao, que es algo raro también pero no tanto como el boleto, agregar explosión y cosas, dificultades"
- **Voz elegida para Don Guazalo: opción 1** (diseñada, `Qhbp8SQ9mTHPRWTDOvBm`, hay que guardarla en la biblioteca).
- **Cacao dorado escondido:** una mazorca que brilla en un lugar con algo de riesgo. Sale en ~1 de cada 6 carreras (el boleto, 1 de cada 25), da 3 a 6 de cacao y hasta 4 al día por persona. Lo decide y lo paga el servidor; ajustable en el panel. Nunca en la misma carrera que un boleto.
- **Explosiones** espectaculares, sin armas ni heridos, y que cambian el camino:
  - Canales: revienta un muelle viejo con barriles de aire y caen tablas; hay que pasar por debajo de una casa.
  - Manglar: una nube de gas de pantano hace ¡puf! verde y se cierra una salida.
  - Bahía: los cohetes de feria que lleva La Chatarra se encienden solos y pintan el cielo; columnas de agua; al final la máquina se desarma pieza por pieza en cámara lenta y Don Guazalo sale volando y cae sentado en la olla flotando.
- **Dificultades nuevas**, una o dos por tramo y siempre con aviso: remolinos, corriente que empuja, puente levadizo que se cierra, troncos que ruedan, redes que caen, lancha que se cruza, ráfagas de viento en el vuelo, rayo que cae en un mástil, el tiburón que ronda y deja ver la aleta. En Leyenda se combinan.

## 9. Realismo (segundo video de la usuaria): "ese realismo me gustaría tener, los lugares y el personaje y efectos, más realismo en el lugar"
Referencia: anuncio de un juego de surf por un río de selva (`<scratchpad>/referencia_realismo.jpg`). Se ve como **video de cine**: selva fotográfica, luz gris suave, bruma, agua oscura con reflejo real y estela larga; troncos con bromelias encima, animales que casi se tocan, cascada que se sube volando. El personaje es pequeño, estilizado y nítido. No copiar su personaje, sus rampas ni su lugar.
**Dos caminos a comparar con una prueba jugable:**
- **A.** El motor 3D actual con materiales fotográficos y luz horneada.
- **B.** Fondo fotográfico en video continuo (Seedance 2.6) con Colmillín, estela, reflejo, peligros y choques en 3D encima, y datos de profundidad por tramo.
Hasta decidir, no gastar más tiempo en pulir geometría del pueblo.

## 10. Tramo nuevo de piratas: `ruta/PIRATAS_OAKRIDGE.md`

## 11. Tierra con el mismo realismo (tercer video de la usuaria)
Referencia: `<scratchpad>/referencia_tierra.jpg` (carrito entre piedras mojadas; cámara baja, rampas, túnel, huellas). Propuesta: **Copán Ruinas en mototaxi**, calles de piedra después de la lluvia. Cuadro meta: `ruta/lugares/muestra_real_copan.jpg` (imagen de ambiente, no una calle exacta). En el juego, el mototaxi va más pequeño para ver el camino. Se decide después de la prueba del manglar.

**Aprobado por la usuaria:** Copán Ruinas en mototaxi es el lugar de tierra. Empieza cuando ella elija la técnica con la prueba del manglar.

## 12. DECIDIDO: fondo realista en video (camino B)
La usuaria jugó la versión 3D: "Mejoró, pero seguimos teniendo lugar 3D y no real. Te envié videos para mejorar eso; se tomará lugar real, cristalinos y Oak Ridge." → Todo Oak Ridge pasa al fondo realista de `ruta-real.html`: agua **cristalina** (fondo de arena, corales y peces a la vista), pueblo real de madera sobre pilotes, luz natural de mañana, sin filtro de bruma. El motor 3D de `ruta2.js` aporta reglas, dificultad, historia, servidor y personajes.
**Por mejorar de la prueba del manglar:** Colmillín se ve pegado encima (falta que reciba la luz y el color del lugar, sombra y reflejo), Don Guazalo sale medio transparente, Colmillín puede ir un poco más pequeño, pantalla negra larga al caer.

## 13. Capítulo 2 en paralelo
Copán Ruinas arranca con su propio equipo: `copan/BIBLIA_CAP2.md`. Oak Ridge tiene prioridad en motor y publicación.
