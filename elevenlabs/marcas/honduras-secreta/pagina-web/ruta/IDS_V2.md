# ⚠️ CAMBIO DE RUMBO: ver el inicio de PLAN_V2.md (Oak Ridge, movimiento libre, surf y vuelo)
**Prioridad nueva**
- **Personajes:** 1) `colmillin` con tabla (`tabla` como objeto aparte): surf_idle, surf_left, surf_right, crouch, jump, land, fall_water, climb_board, take_off, fly, glide, bank_left, bank_right, dive, win, look_back. Ya no corre a pie. 2) `guazalo` y `chatarra`. 3) `pelicano`, `garza`, `tiburon`, `delfin`, `tortuga`, gente adulta a lo lejos (`gente_a`, `gente_b`), `pescador` en cayuco.
- **Lugares:** casas de Oak Ridge sobre pilotes con detalle de cerca y versión lejana (`or_casa_a…f`, `_lod`), muelles rectos e inclinados, techo de lámina transitable, lanchas y cayucos, mangle con raíces y túnel de mangle, palmeras, pilotes, ropa tendida, iglesia de madera, colinas, arrecife y fondo visible.
- **Quedan fuera:** perro, gallina, cangrejo, barril, cocos, carreta, cayuco_tierra, red_tendida, puestos, bodega y casas de Punta Gorda (`pg_*`), salvo lo que ya esté hecho y sirva de fondo.

---
# Ids que carga el motor (borrador/m3d/ruta/<id>.glb)
Sube cada GLB apenas esté, aunque falte m3d.json. Lo que falte se dibuja con formas simples. Estos ids mandan sobre el prefijo `l_` del plan.

**Prioridad:** 1) colmillin · 2) palma_a, or_casa_a, or_casa_b, pg_casa_a · 3) guazalo · 4) lo demás.

**Personajes** (esqueleto): colmillin (1,25 m con sombrero), guazalo. Carriles a 1,7 m. Huesos con nombre que contenga head, neck, tail, wing_l, wing_r, crest/feather. Ciclos sin desplazamiento de raíz.

**Obstáculos** (origen en el suelo; el volumen real es el choque): perro (idle durmiendo, react), gallina (walk, react), cangrejo (walk), barril, nasa, cocos, carreta (puesto de pan de coco con rueda), cayuco_tierra (varado y cruzado, se salta, alto ≤ 0,65), red_tendida (entre postes, ancho 5,4, borde inferior a 1,15 m, se pasa agachado), tronco. Sueltos que caen o se lanzan: coco, olla.

**Vida:** gente_a, gente_b, gente_c (adultos con ropa diaria; idle, walk, wave), tamborero (drum), pelicano (fly, perch), lancha, cayuco (flotando).

**Kit de lugar** (instanciable, 1 malla y 1 material por pieza, atlas por lugar): palma_a, palma_b, almendro, mangle, hojas; pg_casa_a, pg_casa_b, pg_cocina, tendedero, tambores; or_casa_a, or_casa_b, or_casa_c (sobre pilotes, origen en la línea del agua); puesto_a, puesto_b, farol, hm_casa; silla_playa, bodega_cohetes, cohete.

**Los hace el motor:** suelo, camino de tablas con pilotes, arena, agua, cielo, monedas y partículas.

**Reparto:** Personajes = personajes, obstáculos, vida. Lugares = kit de lugar, lancha y cayuco flotando.

## Lugares: kit de Oak Ridge listo (para el líder del motor)
- **Mapa:** `borrador/m3d/ruta/oak_ridge.json` trae recorrido de los 5 momentos, instancias `[x,y,z,giroY,escala,tinte?]`, `lod`, `choques` y `pistas` por pieza, luz, niebla, agua, rayos del manglar, vida y puntos de voz. Trazado de ficción.
- **Piezas:** or_casa_a…f, muelle, muelle_rampa, galera (techo de lámina que sirve de rampa), iglesia, tendedero, pilotes, lancha, lancha_b, cayuco, barco_pesca, palma_a, palma_b, almendro, mangle, tunel_mangle (12 m, libre 8 × 5,5 m), monte, terreno_or. Versiones lejanas con `_lod`; las dos palmas comparten `palma_lod`.
- **Texturas:** los GLB apuntan a `l_atlas_or.webp` y `l_atlas_or_n.webp` por fuera (`l_atlas_or_s.webp` para teléfonos sencillos). Usa **un solo material por nombre**: `l_or` (Standard), `l_or_hojas` y `l_terreno` (**Lambert**; con Standard las copas salen tostadas a contraluz).
- **Atributos por vértice:** `_tinte` (color *= mix(vec3(1), tinteInstancia, _tinte)) y `_viento` (cuánto se mece, 0–1).
- **Agua:** `l_mapa_or.webp` (R profundidad, G arrecife, B distancia a la orilla) sobre `limites`. `l_fondo.webp` para el fondo.
- **Ejemplo que ya lo arma todo:** `ruta/lugares/visor.html` (reparto por distancia, tinte, viento, agua y rayos de luz). Se regenera con `piezas.py` → `oak_ridge.py` → `empaca.mjs`.

## Lugares: tanda de pulido de Oak Ridge (para el líder del motor)
- **Sin cambios de forma:** los ids y claves de `oak_ridge.json` siguen igual. El motor actual lo carga tal cual. Las texturas cambiaron con el mismo nombre: hay que subir la versión de caché.
- **Piezas nuevas** (entran solas por `instancias`): or_casa_g y h (techo a cuatro aguas), or_casa_p (corredor abierto de lado a lado), red_pesca, poste_luz (con cables), boya, gato, cayo, monte_lejos. `monte_lejos` cubre los cerros del fondo.
- **`niveles`** (explorador, aventurero, leyenda): `ruta` = tramos en orden, `linea` = [x, y, z, medio ancho libre], más `velocidad` y `obstaculos`. Están comprobadas contra los choques. `opcional` = atajo; si se salta, se sigue por el canal. Hilera de tres corredores: entra por la `muelle_rampa` en x≈-25, z≈-205.
- **`descubre_cerca`**: [{id, en:[x,y,z], radio, modo?}] para m1_gato, m1_red, m1_corredor, m1_boya y m1_barco. Los textos ya están en `ruta_lugares.json`; falta que el motor los dispare por cercanía. No tienen voz.
- **`bajo_agua`** (corales y peces): aparte de `instancias`, porque el agua del motor es opaca. Para verlos: agua con `depthWrite:false` y estas piezas con `renderOrder` mayor que el del agua, `transparent`, opacidad 0.6 y sin sombra. Ejemplo en `ruta/lugares/visor.html`.
- **Rehacer:** `atlas2.py` (parte de `ruta/lugares/fuente/`) → `piezas.py` → `oak_ridge.py` → `empaca.mjs`.
