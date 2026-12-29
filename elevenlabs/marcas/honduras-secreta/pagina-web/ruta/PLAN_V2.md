# Ruta Catracha V2 · Plan (manda sobre la biblia donde choquen)

## ⚠️ CAMBIO DE RUMBO (esto manda sobre todo lo de abajo)
La usuaria mandó dos videos de referencia y dijo: "eso es lo que busco, tal vez más libre el movimiento y no carriles o tutorial".
Míralos: hojas `<scratchpad>/ref1.jpg` y `ref2.jpg`; videos `/root/.claude/uploads/dd5b2fc2-184e-5514-b789-f8432119b327/9be93648-212412.mp4` y `82b28de0-212411.mp4`.

**Qué tienen y hay que lograr (nivel y sensación, no copia):**
- Personaje pequeño en un lugar enorme y creíble. La escala y el lugar son los protagonistas.
- **Movimiento libre y continuo** con el dedo: deriva, se inclina, traza curvas y estelas. Sin carriles, sin filas de obstáculos.
- Surfea por el agua, sube por una rampa, techo o muelle, sale volando, planea entre edificios, baja y cae al agua con un gran salpicón. Todo seguido, sin cortes.
- Luz natural, bruma, colores sobrios, materiales mojados. Parece foto, no caricatura saturada. El agua es lo mejor de la imagen: oscura, con reflejos, ondas y estela larga de espuma.
- Pantalla casi limpia: sin letreros grandes, sin barras, sin tutorial.
- Pocos obstáculos, grandes y propios del lugar: muros, troncos, arcos, túneles. Al chocar, el personaje se cae de la tabla al agua con gracia y vuelve a salir.
- Sorpresas: columnas de agua, túnel oscuro que abre a la luz, vista de toda la ciudad desde arriba.

**No copiar:** su personaje, el ala delta, los bloques rosados con flechas, los capibaras apilados, Venecia, el nombre ni sus niveles. Lo nuestro: Colmillín surfea en una tabla de madera y **vuela con sus propias alas**; lugares de Honduras; historia.

**Control:** un dedo. Tocas y arrastras a cualquier lado y él va hacia allá, con peso e inercia; en el aire también subes y bajas. Soltar = sigue recto y suave. Salto al deslizar hacia arriba con fuerza. Se aprende solo en los primeros 5 segundos porque el lugar te guía; sin textos ni manos animadas.
**Sin:** carriles, correr a pie, filas de monedas que tapan la vista, vaca, carreta, y obstáculos sueltos en medio.
Las monedas son pocas y marcan rutas interesantes (la curva buena, el techo, el arco).

**Vehículo según el lugar** (la usuaria: "puede ser tabla o está volando o un carro o mototaxi, depende del lugar"). El mismo control libre sirve para todos; cambia el peso, el agarre y el sonido. Se cambia de uno a otro sin cortar la acción.
| Lugar | Vehículo |
|---|---|
| Oak Ridge / arrecife de Roatán | Tabla y alas |
| Río Plátano, La Mosquitia | Cayuco con motor (pipante) y alas |
| Tegucigalpa, cuestas y callejones | Mototaxi |
| Copán y sus calles empedradas | Mototaxi, y alas sobre las ruinas |
| Pico Bonito, río Cangrejal | Balsa y alas |
| Lago de Yojoa | Lancha y alas |
| Isla del Tigre (Amapala) | Carro viejo descapotable cuesta abajo y tabla |
La muestra usa solo tabla y alas. El motor debe dejar `vehiculo` como dato (velocidad, giro, inercia, agarre, salto, flota/rueda/vuela, modelo, sonidos), para no reescribir nada después.

## Misión de muestra nueva: Oak Ridge, Roatán (75–100 s, un solo recorrido)
Oak Ridge es un pueblo isleño de casas de madera sobre pilotes a la orilla del agua, con canales entre manglares: nuestro lugar ideal para esto. Lugares confirma con fuentes nombre, historia y rasgos.
1. **Llegada aérea** al amanecer con bruma: se ve el pueblo sobre el agua, el arrecife y las colinas. La cámara baja hasta Colmillín en su tabla.
2. **Canales del pueblo:** surfea entre casas sobre pilotes, lanchas amarradas, ropa tendida, un pelícano que levanta vuelo; pasa por debajo de una casa, trepa por un muelle inclinado y un techo de lámina.
3. **Túnel de manglar:** oscuro, raíces, rayos de luz, garzas; se abre de golpe al mar.
4. **Vuelo:** una ola lo lanza y abre las alas; planea sobre todo el pueblo y el arrecife turquesa, esquiva mástiles y copas de palmera, roza el agua.
5. **La Chatarra de Don Guazalo** aparece adelante y corta por la bahía; persecución corta; **el tiburón** salta en cámara lenta; caída al agua y horizonte abierto.
Colmillín cuenta del lugar en 4–6 frases mientras pasa. La historia sigue siendo la misma.

---

## Lo que dijo la usuaria al jugar la V1
"No me gustó mucho lugares y físicas de cosas: una vaca en el aire o llantas y ollas en el aire; el slide derecha izquierda se pasa de un solo, a veces quiero en medio y se va de un solo; la guacamaya no se ve pro; los lugares tienen que ser más dinámicos; de La Mosquitia hable del lugar y educar con el juego; la voz de Don Guazalo parece que cambia; se siente muy básico, todo las imágenes; lugares que sean famosos, inspirados por los lugares que existen de verdad; siento que no es un juego cinemático, le hace falta mucho."

## Decisiones
1. **3D de verdad.** Se acaban los recortes planos para personaje, rival, obstáculos y elementos cercanos. Modelos GLB con luz, sombras y animación de esqueleto. Lo pintado queda solo para cielo y montañas lejanas.
2. **Física creíble.** Todo pesa y toca el suelo o el agua. Nada flota sin motivo: lo que vuela tiene alas o viento; lo que se lanza hace parábola, rebota, rueda, salpica y se queda quieto. Fuera la vaca voladora y las ollas o llantas colgadas en el aire. El chiste sale de la animación, no de cosas absurdas flotando.
3. **Control preciso.** Un deslizamiento = un carril, siempre. (En la V1 cada 20 px volvía a disparar otro cambio en el mismo gesto.) Pasar por el medio y quedarse ahí tiene que ser fácil.
4. **Lugares reales y reconocibles**, con cosas que se mueven: gente a lo lejos, lanchas, aves, humo de cocinas, ropa al viento, agua viva. El camino sube, baja, curva y cambia de escenario dentro de la misma misión.
5. **Educa jugando.** Colmillín cuenta el lugar mientras se recorre y hay cosas que descubrir. Todo dato con fuente.
6. **Cine en el motor.** Cámara que se mueve con intención, entradas de lugar con toma aérea, transiciones sin corte, momentos grandes en 3D.
7. **Primero una misión de muestra impecable** (M1). No se rehacen las otras 4 hasta que la usuaria apruebe esa.

## Misión de muestra: M1 "Noche de feria" (Roatán), 75–90 s
Recorrido por lugares reales de la isla, inspirado en ellos y sin copiar negocios ni marcas. El equipo de Lugares confirma y ordena los tramos con fuentes. Propuesta: comunidad garífuna de Punta Gorda (tambores, casas de colores, cayucos) → casas de madera sobre pilotes de la costa → muelle y playa de West Bay / West End al atardecer → bodega de cohetes y salida al mar.

## Contratos de archivos
- Modelos: `borrador/m3d/ruta/<id>.glb` (malla comprimida con meshopt o Draco, texturas WebP), índice `m3d.json` = `{id:{file,tris,kb,anims:[…],size:[x,y,z],foot:0}}`. Unidades en metros de juego, +Y arriba, mira hacia -Z, origen en el suelo.
- Colmillín: ≤ 9 000 triángulos, 1 textura 1024, esqueleto. Animaciones: `idle, run, run_left, run_right, jump, fall, land, slide, fly, glide, bank_left, bank_right, spin, paddle, surf, hit, dizzy, win, look_back`. Escala de juego actual en `ruta.js`.
- Don Guazalo: ≤ 8 000. `idle, run, look_back, laugh, throw, trip, play_dead, drive`. La Chatarra: ≤ 8 000, piezas separadas para romperse (llantas, ollas, ventilador, hamaca, tablas).
- Obstáculos y vida: ≤ 2 500 cada uno (animales con esqueleto simple). Kit de lugar: piezas modulares ≤ 1 500, instanciables, un atlas de textura por lugar.
- Presupuesto en pantalla: ≤ 120 000 triángulos y ≤ 80 llamadas en calidad alta, y niveles para teléfonos sencillos. Descarga por misión ≤ 8 MB.
- Lugares y textos: `ruta/LUGARES_CAP1.md` (con fuentes) y `borrador/data/ruta_lugares.json`.

## Herramientas
Blender 5.3 como módulo de Python: `<scratchpad>/bl/bin/python script.py` (probado: exporta GLB y renderiza con Cycles en CPU). three.js r188 en `borrador/js/vendor/`.

---
## Aprobado por la usuaria: estilo Oak Ridge. Pidió además:
"que se vea más detallado, más limpio, y que tenga su dificultad, igual ranking en la historia; buscar cómo armar esto, que sea competencia dentro de la historia".

### Competencia dentro de la historia: "La Gran Carrera del Corazón"
En la historia, quien llegue primero a cada pedazo se lo queda. Don Guazalo corre por él, y los demás exploradores también. Así el ranking es parte del cuento.
- **Cada misión es una carrera con tiempo y puntaje.** Puntaje = tiempo + estilo (roces, vueltas, vuelo rasante, rutas atrevidas) + descubrimientos. Se puede ganar yendo rápido o yendo con estilo.
- **Fantasmas:** corres viendo la silueta transparente de otro jugador que quedó un poco arriba de ti, con su apodo; también tu mejor intento. No estorban ni chocan. Al pasarlo: "¡Rebasaste a [apodo]!". Son repeticiones guardadas, no juego en vivo, y se dice así.
- **Rival de la historia:** Don Guazalo tiene un tiempo por vencer en cada nivel.
- **Ranking por misión** (semanal e histórico) y **ranking del capítulo** (suma de tus mejores). Se ve tu puesto y a quién tienes justo arriba.
- **Tres niveles por misión:** Explorador (para conocer la historia; cualquiera la termina), Aventurero, Leyenda (rápido, rutas estrechas, menos ayudas; difícil de verdad). Cada nivel con su ranking. La historia avanza con cualquiera de los tres.
- **Medallas** bronce, plata, oro y jade por misión y nivel. La de jade exige ritmo casi perfecto.
- **Final:** resumen corto con puntaje, puesto, medalla, a quién rebasaste y "Otra vez" en un toque.
- Dificultad justa: siempre hay ruta visible con tiempo para reaccionar; caerse cuesta segundos, no la partida entera (en Leyenda, tres caídas y se repite desde el último punto de control).
- Sin boletos del sorteo por ranking de historia. Solo apodos en pantalla.

### Más detallado y más limpio
- **Limpio:** nada en pantalla salvo tiempo pequeño y pausa; bordes suaves, sin parpadeo de texturas ni dientes, sombras estables, sin objetos que aparecen de golpe, espuma y agua sin manchas.
- **Detallado:** cosas que se descubren de cerca (ventanas con cortinas y luz, redes, boyas, plantas en latas, gatos en el corredor, ropa que se mueve, peces bajo el agua, gente saludando), concentradas junto al recorrido.

### Sorpresas y objetivos en la historia (pedido de la usuaria)
"En la historia se pueden encontrar boletos sorpresa, objetivos o cosas así."
- **Boleto dorado escondido:** puede aparecer en una carrera de historia, en un lugar al que cuesta llegar (bajo una casa, sobre un techo, tras el túnel, en la copa de una palma). Brilla y suena de lejos; hay que ir por él y agarrarlo. **Usa el sistema de boletos dorados que ya existe, con su misma probabilidad y sus mismos topes** (1 al día, 5 por persona, hasta el 29 de enero, un solo total para toda la app). El lugar cambia en cada partida. Si no lo agarra, puede volver a salir otro día. Cuando cierre el sorteo, deja de salir solo.
- **Objetivos por misión** (3 visibles y 1 secreto): p. ej. "pasa bajo 3 casas", "vuela rozando el agua 5 segundos", "encuentra al gato", "llega sin caerte". Pagan una sola vez.
- **Cofres sorpresa** (1 por misión y día): tokens, un poco de cacao o una pieza para Colmillín (tabla pintada, sombrero, estela de color).
- **Piezas de colección:** postales del lugar para el álbum "Lo que descubrí"; completar el lugar da una tabla especial.
- Ranking y medallas siguen sin dar boletos. Se dice claro que el boleto dorado es una sorpresa y puede no salir.
