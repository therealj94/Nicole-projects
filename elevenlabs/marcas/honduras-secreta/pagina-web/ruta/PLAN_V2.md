# Ruta Catracha V2 · Plan (manda sobre la biblia donde choquen)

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
