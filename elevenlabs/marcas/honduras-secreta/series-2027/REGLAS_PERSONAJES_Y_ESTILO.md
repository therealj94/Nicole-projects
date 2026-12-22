# Honduras Secreta 2027 · Reglas fijas de personajes, estilo y voces

Revisar ESTE archivo antes de generar cualquier cuadro, animación o voz. Si algo no coincide, no se entrega.

## 1. Estilo de animación (uno solo)
- Animación 3D estilizada de película familiar: el mismo estilo de los cuadros de la Parte 1 de Roatán y de Garífunas Parte 2.
- **Cuadros: siempre Seedream 5.5 (`bytedance-seedream-5.5`) en el canvas de ElevenLabs Flows, 9:16, 2K.**
- **Animación: Kling 4.0 en el canvas.**
- No usar Gemini, GPT Image ni otros modelos para cuadros de la serie, ni siquiera en moodboards o visual boards. Con otros modelos el estilo cambia: sale más plano, tipo ilustración 2D o libro de cuentos.
- Otro modelo (GPT Image, Gemini, etc.) solo se usa para retoques puntuales que no cambian el estilo, por ejemplo pegar el logo o corregir una zona pequeña, y únicamente con el visto bueno de Nicole.
- La referencia de estilo va siempre conectada como imagen 1: un cuadro aprobado del mismo episodio. En Rutas Secretas · Roatán es el fotograma de Kevin y la guara en el muelle (Parte 1, 0:05).
- Antes de entregar, revisar cada cuadro junto a la referencia de estilo. Si uno se ve plano, de otra técnica o con franjas o paneles, se repite.

## 2. La guara: Colmillín (antes «José»)
- **Nombre oficial desde ahora: Colmillín**, la guacamaya de Aventura Secreta.
- Referencias obligatorias en cada cuadro donde aparece:
  - `marcas/honduras-secreta/jose_guitarra_estilo_oficial.png` (estilo oficial).
  - Un cuadro aprobado del episodio.
- Guacamaya roja con cara blanca y líneas de plumas rojas, ojos grandes y redondos.
- Exactamente **dos alas** con plumas amarillas y azules: **sin manos, sin dedos y sin dientes**. Exactamente dos patas.
- Tamaño real y constante: pequeña al lado de Kevin, como en la Parte 1.
- **Sombrero:** pescador (bucket hat) beige con el parche rectangular crema al frente.
- **Logo del parche:** es SOLO el logo oficial, `marcas/honduras-secreta/logo_honduras_secreta_oficial.png`:
  - «HONDURAS» en letras de colores con líneas.
  - «Secreta» en cursiva verde.
  - «más de lo que imaginas!».
  - La guacamaya volando a la derecha.
- **Paso obligatorio:** la IA casi nunca dibuja bien el logo. En cada cuadro final se pega el logo oficial sobre el parche, ajustado a la perspectiva y a la luz del cuadro, y se revisa con zoom. En video se usa `logo_track.py` (sigue el sombrero desde cuadros clave y pega el logo oficial cuadro por cuadro; se revisa con zoom en varias tomas).
- **Referencia oficial de Colmillín (desde dic 2026):** `Colmillin_ref_logo_blanco.png`, con el logo oficial ya impreso en el parche (nodo "HS Colmillín ref con logo oficial", 2t2zlmcQcUMqmAofx81O). Se usa en todos los cuadros nuevos en lugar de la referencia vieja. Igual se sigue pegando el logo en el cuadro y reforzándolo en el video con `logo_track2.py`.
- **Voz:** solo «José latam» (`5rpOswWClIYBLr0xKelj`).
  - **Modelo obligatorio: eleven_v4** (`--model eleven_v4`). Con eleven_v3 suena más pausado y menos dinámico; Nicole lo rechazó (dic 2026).

- **Logo en el sombrero: método aprobado (dic 2026).** Ya no se pega el logo con código. En cada cuadro donde Colmillín sale de frente se redibuja el sombrero con Seedream 5.5 (edición), conectando el cuadro + el logo oficial sobre fondo blanco (nodo `N99Dc63LvmSqfX7E7pCm`): parche crema bordado con costura, curvado con la copa, logo más grande. Prompt base: ver nodo `vpJDZBaE8VmrUKli4pAw`. Costo ~430 créditos por cuadro.
- **Logo en el sombrero: aprobación previa.** Antes de animar cualquier escena con Colmillín, mandar a Nicole el acercamiento del sombrero con el logo ya pegado en cada cuadro y esperar su aprobación (pedido de Nicole, dic 2026).
  - Acento latinoamericano y hondureño, nunca de España.
  - Sin etiquetas de tono en femenino; frases no demasiado cortas; natural, sin estirar el audio ni usar cambiador de voz.
  - Antes de usar cada frase, comparar el timbre con frases ya aprobadas (correlación espectral ≥ 0,97). Si no llega, se regenera.
  - La sincronía se ajusta moviendo el VIDEO a la voz, nunca el audio.
- Pico siempre sin dientes cuando habla.

## 3. Kevin
- Niño hondureño de 10 años, pelo negro en picos, piel morena.
- En Rutas Secretas · Roatán: camisa de licra azul de manga corta y short de baño azul estampado. Se usa el cuadro de la Parte 1 como referencia.
- Voz: `H2VB6CdqpxIvCmfeEgjO` (opción 2).

## 4. Personajes de Roatán Parte 3
- **Samuel:** ficha aprobada en `rutas-secretas/ref/samuel/Samuel_ficha.png` y `Samuel_cara.png`.
  - 12 años, pelo castaño ondulado más liso, nariz refinada de rasgos ingleses.
  - Voz: Ricky Morales (`NcsYuFDomtPipTwqZ4Dc`), Eleven v4, tono subido 10 % (rubberband pitch=1.10). Juvenil, no añiñada.
- **Keila:** ficha aprobada en `rutas-secretas/ref/keila/Keila_ficha.png`.
  - Adulta, pelo rubio platinado ondulado, blusa verde lima con cuello en V, pantalón de lino blanco, sandalias, aretes y collar de colores, libro de cuero sin título.
  - Voz: LUCIA - SUAVE, CÁLIDA, PLACENTERA (`pPM4mM2SeUKR5pdrzgwS`), Eleven v4.
- **La goleta:** ficha en `rutas-secretas/ref/samuel/Barco_goleta_ficha.png`.

## 4b. Personajes de La Mosquitia (Ciudad Blanca)
- **Dulce:** niña pech de 10 años de Dulce Nombre de Culmí. Ficha `ciudad-blanca/Ficha_Dulce_y_Moski.pdf`, referencia `ciudad-blanca/referencias/Ref_Dulce.jpg`.
  - Voz: Blue (`xYrwTY3IRh6VBodoZUNN`), tono subido 8 % (rubberband pitch=1.08). Opción 2, aprobada por Nicole.
- **Moski:** jaguarcito con manchas de piedra tallada que brillan cerca de las ruinas y collar de semillas. Referencia `ciudad-blanca/referencias/Ref_Moski.jpg`. No habla: solo sonidos de cachorro.
- **Don Amapo:** la Isla del Tigre (Amapala) como volcán-abuelo dormilón con cara (ojos de claros en la selva, cejas de árboles, sonrisa de roca oscura, nubecita de vapor; sin lava). Referencia `amapala/referencias/Ref_DonAmapo.jpg` (nodo S05foW2YpFuzg20zEPuF). Voz: «Oslo - Grandpa Storyteller» (`2lj4aExF052KSi14NJCI`) con eleven_v4.
- **Apawsa:** guacamaya verde mayor (*Ara ambiguus*), narrador del episodio del Río Plátano. Pañuelo de tela de tuno con una guacamaya pintada y la pluma roja de su mamá Pankira en el nudo. Referencia `ciudad-blanca/referencias/Ref_Apawsa.jpg` (nodo zyq6h0XN81UTQLSLZ3rk base; final wa0lC3EoQaN1IwAETJaY). Voz: WOY6pnQ1WCg0mrOZ54lM, pitch 1.06, acelerada un poco (sale lenta). Es primo de Colmillín. Enseña palabras sueltas en misquito (diccionario Matamoros, CIDCA 1996); nunca frases completas.

## 5. Otras reglas
- No tapar caras con texto. Dejar libre de caras el 15 % superior del cuadro, que es donde van los subtítulos.
- Sin logos de marcas en productos.
- Cada personaje lleva su ficha aprobada conectada como referencia. No cambiar el diseño ni la voz de un personaje sin preguntar.
- Voces de cada serie: `rutas-secretas/VOCES.md` y `kevin-y-las-estatuas/VOCES.md`.

## 6. Animación fluida (pedido de Nicole, dic. 2026)
Omoa y La Esperanza se vieron menos fluidos que Yoro, Marimba y Pulhapanzak. Al medirlo, los clips tenían cerca de 40 % menos movimiento (mucha "cámara fija" y personajes parados hablando) y varios clips de solo 3 segundos. Desde ahora:
- Clips de Kling de 5 segundos como mínimo (nunca 3 s). Las tomas largas, de 8 a 10 s.
- Siempre algo en movimiento: un movimiento de cámara suave (acercarse, alejarse, deslizarse o girar alrededor) y acción continua de los personajes (caminar, gesticular, el pelo y la ropa moviéndose, el viento o la neblina pasando). No escribir "Static camera" salvo que se pida.
- El clip debe durar más que el tramo que se usa en el montaje, para que no se congele el último cuadro.
- Cuando cambia de golpe el lugar o la dirección en que caminan, usar un fundido suave entre tomas en vez de un corte seco.
- La duración de cada clip se elige a partir de lo que dura de verdad la voz de esa escena, más un margen.

## 7. Logo en todos los personajes nuevos (pedido de Nicole, 22 dic. 2026)
- Desde ahora, **todo personaje nuevo que creemos lleva el logo de Honduras Secreta** en su ropa o accesorio (parche bordado, estampado, gorra, etc.), para protegerlo de plagio.
- Se pone desde la referencia (ficha) y se pide en cada cuadro donde salga el personaje.
- Primer personaje con la regla: Rosita (artesana de Trinidad), con parche en el bolsillo del overol.
- Personajes nuevos recientes: Rosita (navidad-3-maneras), Miss Ivy y Junior (pueblos-honduras/afro-islas), Yeyo y abuelo Fermín (wanaragua).
