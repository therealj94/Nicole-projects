# Ids que carga el motor (borrador/m3d/ruta/<id>.glb)
Sube cada GLB apenas esté, aunque falte m3d.json. Lo que falte se dibuja con formas simples. Estos ids mandan sobre el prefijo `l_` del plan.

**Prioridad:** 1) colmillin · 2) palma_a, or_casa_a, or_casa_b, pg_casa_a · 3) guazalo · 4) lo demás.

**Personajes** (esqueleto): colmillin (1,25 m con sombrero), guazalo. Carriles a 1,7 m. Huesos con nombre que contenga head, neck, tail, wing_l, wing_r, crest/feather. Ciclos sin desplazamiento de raíz.

**Obstáculos** (origen en el suelo; el volumen real es el choque): perro (idle durmiendo, react), gallina (walk, react), cangrejo (walk), barril, nasa, cocos, carreta (puesto de pan de coco con rueda), cayuco_tierra (varado y cruzado, se salta, alto ≤ 0,65), red_tendida (entre postes, ancho 5,4, borde inferior a 1,15 m, se pasa agachado), tronco. Sueltos que caen o se lanzan: coco, olla.

**Vida:** gente_a, gente_b, gente_c (adultos con ropa diaria; idle, walk, wave), tamborero (drum), pelicano (fly, perch), lancha, cayuco (flotando).

**Kit de lugar** (instanciable, 1 malla y 1 material por pieza, atlas por lugar): palma_a, palma_b, almendro, mangle, hojas; pg_casa_a, pg_casa_b, pg_cocina, tendedero, tambores; or_casa_a, or_casa_b, or_casa_c (sobre pilotes, origen en la línea del agua); puesto_a, puesto_b, farol, hm_casa; silla_playa, bodega_cohetes, cohete.

**Los hace el motor:** suelo, camino de tablas con pilotes, arena, agua, cielo, monedas y partículas.

**Reparto:** Personajes = personajes, obstáculos, vida. Lugares = kit de lugar, lancha y cayuco flotando.
