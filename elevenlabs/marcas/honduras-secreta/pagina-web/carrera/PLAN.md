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
