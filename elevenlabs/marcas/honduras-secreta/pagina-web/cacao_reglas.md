# Tokens y cacao: cómo funciona, fórmulas y reglas oficiales

Este documento cubre "¡Cruzá, Colmillín!", el Modo Reto, los tokens y el cacao de la web app de Honduras Secreta.
El código está en `supabase/15_cacao.sql`, `16_referidos.sql`, `17_referidos_boletos.sql` y `18_tokens_cacao.sql` (aplicar en ese orden; después `19_sin_topes.sql`, `20_precios.sql`, `21_invitar.sql` y `23_fotos_boletos_dorados.sql`), `borrador/js/cacao.js` y `borrador/css/cacao.css`.

## 1. La idea en simple

Solo hay **dos saldos**. Funciona como las máquinas de tickets: **juegas, ganas y lo cambias por premios**.

> **Tokens para jugar y para tu Colmillín. Cacao para premios de verdad. Juntas tokens, los cambias por cacao y con 3000 cacao sacas un boleto para el sorteo de Roatán.**

- **Tokens**: para todo lo de la app. Se usan en ¡Cruzá, Colmillín! y en el Modo Reto (cada partida usa como mínimo 2 tokens; si ganas recuperas tus tokens multiplicados, si pierdes pierdes los de esa partida), para cuidar a Colmillín, en su tienda y vestidor, la caja, la ruleta y los premios de la app (títulos, marcos, ropa y cuartos legendarios, trofeo "Cacao de Oro").
- **Cacao**: son los "tickets". Sirve para premios físicos de bajo valor que regala Honduras Secreta y para los descuentos de la tienda. **El cacao nunca se usa para jugar y nunca se pierde jugando.** No vuelve a ser tokens ni dinero.
- **Cambio de tokens por cacao**: en la billetera y en Premios. Una sola dirección. Por defecto **10 tokens = 1 cacao**, **sin tope semanal** (decisión de la usuaria; se puede volver a poner desde el panel) (la semana empieza el lunes, hora de Honduras). Se cambia de 10 en 10.
- Nada se compra con dinero real.

### Unión de monedas y fichas (diciembre 2026)

Antes había monedas, fichas y cacao. Ahora monedas y fichas son lo mismo: **1 moneda = 1 token y 1 ficha = 1 token**. Nadie pierde nada: el saldo de tokens es la suma de lo que cada persona tenía. No se movieron datos; las funciones viejas (`my_points`, `points_of`, `fichas_of`) devuelven el saldo de tokens, así que todo lo que daba monedas ahora da tokens. Se quitó el cambio de monedas por fichas.

Precios que cambiaron una sola vez al unir (porque 1 ficha valía 2 monedas):

- Premios de la app que costaban fichas: precio × 2 (por ejemplo, trofeo "Cacao de Oro" 2500 → 5000 tokens).
- Descuentos de la tienda: ahora se pagan con cacao: 10 % = 150 cacao, stickers gratis = 300, 20 % = 500, 30 % = 800 (antes 30 / 60 / 100 / 160 monedas; × 5). Los cupones ya canjeados siguen valiendo.
- Lo de Colmillín (comida, ropa, caja, ruleta) mantiene su precio en tokens.

### Cambio de tokens por cacao: cómo se eligió la tasa

Con 10 tokens = 1 cacao y tope de 150 cacao por semana, el cambio suma como mucho unos 21 cacao al día: ayuda a quien juega mucho, pero el cacao sigue saliendo sobre todo de jugar y participar. Con tasas más bajas (5 = 1) o sin tope, un jugador muy bueno sacaba el peluche en menos de 2 semanas, demasiado rápido. Funciones: `tokens_to_cacao(tokens, req)` (atómica, con bloqueo por persona, solo enteros positivos múltiplos de la tasa, solo tokens que la persona tiene, protegida contra doble envío con `req` y con el tope semanal) y `tc_info`. La tasa, el tope y el interruptor se editan en admin.html, pestaña "Tokens y cacao" (`tc_admin_save`, tasa de 1 a 1000; tope de 0 a 100 000). **Tope 0 = sin límite**: no se recomienda, porque un jugador muy bueno podría pedir muchos premios físicos.

Todo el azar, los saldos, los topes y la validación de puntajes los calcula el servidor (funciones RPC `security definer`). El navegador solo dibuja.

## 2. ¡Cruzá, Colmillín!

Colmillín cruza Honduras casilla por casilla: bulevar de Tegucigalpa (rapiditos y mototaxis), Río Plátano (troncos y cocodrilos), Roatán (botes), Copán (pelotas de piedra) y carnaval de La Ceiba (carrozas). El jugador elige nivel y tokens, salta casilla por casilla y puede **Guardar** en cualquier momento. Si lo atropellan, pierde los tokens de esa partida y no gana cacao.

### Algoritmo

1. `cruza_start(nivel, tokens)`: el servidor descuenta los tokens y sortea con `gen_random_bytes` un número seguro `u` en (0,1]. La casilla donde falla es `crash = min(n, floor(ln u / ln p))`. Así, la probabilidad de **pasar** la casilla k es exactamente `p^k`. El crash queda guardado en `fichas_runs` y ningún cliente lo puede leer.
2. `cruza_step(partida, k)`: solo acepta la casilla siguiente (no se puede repetir ni saltar), con un mínimo de 350 ms entre pasos. Si `k > crash`, la partida termina perdida.
3. `cruza_cash(partida)`: paga una sola vez. Las partidas abiertas más de 30 minutos se guardan solas en la casilla alcanzada.
4. Límites: 20 partidas por minuto y 200 al día por persona, una partida abierta a la vez, máximo 100 tokens por partida.

### Multiplicador y retorno

`M_k = floor( (1 − 0.04) / p^k × 100 ) / 100`

El retorno esperado de tokens en cualquier casilla es `p^k × M_k ≈ 96 %` (ventaja de la casa 4 %, para que los tokens no crezcan sin fin). Como el pago se redondea hacia abajo a tokens enteras, con pocas tokens el retorno real es algo menor (ver simulación).

| Nivel | p (pasar cada casilla) | Casillas | Mínimo de tokens | Premio máximo |
|---|---|---|---|---|
| Fácil | 90 % | 16 | 2 | ×5.18 |
| Medio | 78 % | 12 | 4 | ×18.92 |
| Hardcore | 60 % | 8 | 6 | ×57.15 |

Probabilidad de llegar a cada casilla (se muestra también en la app, botón "Probabilidades"):

| Casilla | Fácil | × | Medio | × | Hardcore | × |
|---|---|---|---|---|---|---|
| 1 | 90.0 % | 1.06 | 78.0 % | 1.23 | 60.0 % | 1.6 |
| 2 | 81.0 % | 1.18 | 60.8 % | 1.57 | 36.0 % | 2.66 |
| 3 | 72.9 % | 1.31 | 47.5 % | 2.02 | 21.6 % | 4.44 |
| 4 | 65.6 % | 1.46 | 37.0 % | 2.59 | 13.0 % | 7.4 |
| 5 | 59.0 % | 1.62 | 28.9 % | 3.32 | 7.8 % | 12.34 |
| 6 | 53.1 % | 1.8 | 22.5 % | 4.26 | 4.7 % | 20.57 |
| 7 | 47.8 % | 2 | 17.6 % | 5.46 | 2.8 % | 34.29 |
| 8 | 43.0 % | 2.23 | 13.7 % | 7 | 1.7 % | 57.15 |
| 9 | 38.7 % | 2.47 | 10.7 % | 8.98 | | |
| 10 | 34.9 % | 2.75 | 8.3 % | 11.51 | | |
| 11 | 31.4 % | 3.05 | 6.5 % | 14.76 | | |
| 12 | 28.2 % | 3.39 | 5.1 % | 18.92 | | |
| 13 | 25.4 % | 3.77 | | | | |
| 14 | 22.9 % | 4.19 | | | | |
| 15 | 20.6 % | 4.66 | | | | |
| 16 | 18.5 % | 5.18 | | | | |

### Cacao de ¡Cruzá!

Al **Guardar** en la casilla k se ganan granos de cacao (10 granos = 1 cacao; los granos sobrantes se acumulan):

`granos = min( cap × 10 × k , floor( tokens × t × k ) )`

| Nivel | t | cap (cacao máximo por casilla) |
|---|---|---|
| Fácil | 0.07 | 1 |
| Medio | 0.16 | 2 |
| Hardcore | 0.36 | 4 |

El máximo por partida es proporcional a lo que se avanzó. No hay tope diario de cacao en ¡Cruzá! (lo limitan las 20 partidas por minuto, una partida abierta a la vez y la pérdida de tokens; desde `19_sin_topes.sql` no hay máximo de partidas al día). Si atropellan a Colmillín: 0 cacao.

### Simulación (100 000 partidas por nivel)

Script `sim.py` con la misma fórmula del servidor; cada partida elige al azar tokens entre el mínimo y 20 y una casilla objetivo para guardar.

| Nivel | Retorno real de tokens | Partidas ganadas | Cacao por partida | Cacao por token perdida |
|---|---|---|---|---|
| Fácil | 93.47 % | 45.7 % | 0.199 | 0.28 |
| Medio | 94.93 % | 28.0 % | 0.196 | 0.32 |
| Hardcore | 93.61 % | 18.4 % | 0.193 | 0.23 |

El retorno real queda bajo el 96 % teórico por el redondeo a tokens enteras con apuestas pequeñas.

## 3. Modo Reto (habilidad, sin azar)

En Vuelo, Trivia, Memoria y Atrapa se elige Fácil, Medio o Hardcore y los tokens. El servidor fija la meta, entrega las preguntas de Trivia (`reto_trivia_q`, `reto_answer`) y revisa en `reto_end` que el puntaje sea posible en el tiempo jugado. Si cumple la meta gana `ceil(tokens × m)` tokens y un bono de cacao `min(cap, floor(tokens × c), cacao de retos que queda hoy)`; si no, pierde los tokens del reto. Salir a medio reto cuenta como no cumplido.

| Nivel | m | Tokens | c | Bono máx. de cacao |
|---|---|---|---|---|
| Fácil | ×1.4 | 2–10 | 0.5 | 4 |
| Medio | ×2 | 4–15 | 0.8 | 8 |
| Hardcore | ×3.5 | 6–20 | 1.2 | 16 |

Topes: 30 cacao de retos al día. Desde `19_sin_topes.sql` no hay máximo de retos al día (`day_max` = 0 = sin límite).

| Juego | Fácil | Medio | Hardcore |
|---|---|---|---|
| Vuelo | 10 puntos desde la zona 1 | 15 desde la zona 4 | 20 desde la zona 7 |
| Atrapa | nivel 3: 39 puntos en 40 s | nivel 6: 60 puntos | nivel 9: 81 puntos |
| Memoria | nivel 2 (6 parejas, 60 s) | nivel 5 (12 parejas, 120 s) | nivel 8 (12 parejas, 85 s, 24 movimientos) |
| Trivia | 3 de 5, 16 s | 4 de 5, 12 s | 5 de 5, 9 s (un error y pierdes) |

## 4. De dónde salen los tokens

Todo lo que antes daba monedas o fichas: premio del día, bienvenida, episodios, misiones, cuidar a Colmillín, sellos del Pasaporte, juegos, metas del día de ¡Cruzá!, logros, niveles, seguir las redes sociales e invitar amigos.

**Sin topes diarios de tokens jugando** (`19_sin_topes.sql`): cada partida de Vuelo, Atrapa, Memoria y Trivia da tokens según el puntaje (máximo por partida de cada juego), sin tope de tokens al día ni de partidas premiadas. Tampoco hay máximo de retos ni de partidas de ¡Cruzá! al día, ni tope diario de tokens por misiones. Se mantienen: validación de puntajes en el servidor, una partida abierta a la vez, 20 partidas por minuto, los topes de cacao y el tope semanal de 150 cacao del cambio. Otros topes que no son de jugar siguen igual (episodios, cuidados de Colmillín).

## 5. De dónde sale el cacao

| Fuente | Cantidad |
|---|---|
| Premio del día | 6 (+1 por día de racha, hasta 13) |
| Hitos de racha | 7 días: 20 · 14 días: 40 · 30 días: 100 |
| Episodio completo | 6 (hasta 3 al día) |
| Misión | 3 (hasta 3 al día) |
| Subir de nivel con Colmillín | 15 por nivel |
| Superar tu récord en un juego | 3 (hasta 4 al día) |
| Subir de nivel en un juego | 2 (hasta 5 al día) · medalla de oro 10 |
| Metas de la semana | 5 premios del día: 40 · 8 misiones: 30 · 3 episodios: 30 |
| ¡Cruzá, Colmillín! | ver fórmula de granos |
| Modo Reto | bono por reto, máximo 30 al día |
| Invita amigos | amigo activo: 20 para ti y 15 para tu amigo · amigo en nivel 10: 40 y 25 · meta de 10 amigos activos: 50 |

### Invita amigos

- Al registrarse con el código: 20 tokens para cada uno.
- Cuando el amigo juega 3 días distintos o llega al nivel 3: cacao para los dos.
- Cuando llega al nivel 10: más cacao para los dos.
- Metas de quien invita: 3 amigos activos dan el título "Embajador catracho"; 5 dan un sombrero exclusivo; 10 dan un marco y 50 cacao.
- Protección: no se puede usar el código propio; solo hay premios cuando el amigo es activo de verdad; máximo 2 amigos premiados por semana (los demás esperan a la semana siguiente). Cada teléfono tiene un identificador local al azar, del que el servidor solo guarda la huella (sha256). Si el amigo se registra desde un teléfono que ya usó quien invita, o si un teléfono tiene más de 2 cuentas, el referido queda marcado y no da premios.
- Topes del sistema anterior que siguen vigentes (solo para los tokens por invitar): 5 referidos al mes y 20 en total.
- **Boletos del Giveaway por referidos** (`17_referidos_boletos.sql`): cada 10 amigos válidos (entró con tu código, no comparte teléfono contigo y terminó al menos 1 partida validada por el servidor) dan 1 boleto que entra directo al sorteo de Roatán, hasta 6, aparte del máximo de 20 (total 26). El tope semanal de 2 amigos aplica solo a tokens y cacao, no a este conteo. Se entrega automático, una sola vez por tramo, hasta el 29 de enero a las 11:59 p. m. hora de Honduras, con aviso push y en la app.
- **Recordatorio:** quien invita puede mandar un aviso push a un amigo que todavía no juega: 1 vez cada 24 h por amigo, máximo 10 al día, solo si el amigo tiene avisos activados.

- **Honduras en fotos** (`23_fotos_boletos_dorados.sql`): cada foto aprobada de comida o de un lugar de Honduras da **20 cacao** y 1 sello 📸; cada 5 sellos dan 1 boleto directo al sorteo de Roatán (máximo 4, aparte de los 20). Máximo 3 fotos por día. Se ajusta en el panel → 📸 Fotos de usuarios.

### Boleto dorado escondido
- En Vuelo, Atrapa, Memoria, Trivia, Modo Reto y ¡Cruzá! el servidor decide al empezar cada partida si aparece un boleto dorado (por defecto 1 de cada 120 partidas). Se reclama solo si el servidor validó la partida (en ¡Cruzá!, al llegar a la casilla del boleto; en Trivia, acertando la pregunta bonus dorada).
- En la caja misteriosa hay una rareza nueva, **Boleto dorado** (por defecto 1 de cada 150 cajas). La caja se abre con los mismos tokens de siempre, ganados gratis; nunca con dinero.
- Máximo 1 boleto dorado al día y 5 en total por persona, directo al sorteo, aparte de los 20. Se ajusta en el panel → 📸 Fotos de usuarios → Boleto dorado.

## 6. En qué se gasta

**Premios de verdad (cacao):**

| Premio | Cacao | Existencias | Máximo por persona |
|---|---|---|---|
| **Boleto para el sorteo del viaje a Roatán (premio top)** | **3000** | sin límite | hasta 20 boletos por persona (más hasta 6 por referidos, 4 por fotos y 5 dorados: 35 en total), hasta el 29 de enero |
| Peluche de Colmillín | 1500 | 20 | 1 |
| Llavero o pin | 800 | 50 | 2 |
| Stickers de Colmillín | 300 | 100 | 5 |

El boleto es el premio top y sale primero en Premios, en una tarjeta grande con el viaje (ferry ida y vuelta, 3 días y 2 noches de hotel con desayuno, transporte ida y vuelta al aeropuerto, sorteo el 30 de enero), el texto "Compra boletos con cacao: más boletos, más chances" y cuántos boletos tienes. Precios desde `20_precios.sql` (antes: boleto 1500 y peluche 3000).

**Descuentos de la tienda (cacao):** 10 % = 150 · stickers gratis = 300 · 20 % = 500 · 30 % = 800.

**Premios de la app (tokens):** títulos (120 a 800), marcos (240 a 900), corona, sombrero, traje, capa, mirador y casa grande de Colmillín (1000 a 3000) y trofeo "Cacao de Oro" (5000).

### Tiempo para cada premio (simulación de 150 días, mediana, con el cambio a 10 = 1, tope de 150 cacao por semana y sin topes diarios de tokens)

Supone que la persona cambia todos los tokens que le sobran. Es un límite superior: no cuenta lo que gasta en Colmillín.

| Perfil | Días para stickers (300) | Días para el peluche (1500) | Días para el boleto (3000) |
|---|---|---|---|
| Juega a diario, de forma normal (objetivo) | 6 | 25 | 50 |
| Típico (85 % de los días) | 8 | 37 | 73 |
| A diario y muy activo | 4 | 16 | 31 |
| Muy bueno (máximo razonable) | 2 | 8 | 16 |
| Casual | 26 | ~117 | más de 150 |

Ojo: del 28 de diciembre al cierre (29 de enero) hay unos 33 días, así que solo los perfiles "muy activo" y "muy bueno" alcanzan a comprar boletos con cacao antes del cierre. Quitar los topes diarios de tokens casi no cambia estos tiempos, porque el límite real es el tope semanal de 150 cacao del cambio.

Sin el cambio, el jugador diario normal tardaba 6 / 29 / 57 días para 300 / 1500 / 3000 cacao: el tope semanal hace que el cambio acelere poco.

Los referidos suman como máximo (20 + 40) × 2 = 120 cacao por semana para quien invita.

## 7. Anti trampa (probado contra la base de datos)

Se rechaza todo lo siguiente:

- jugar con más tokens de los que tienes o con menos del mínimo del nivel
- cambiar tokens que no tienes, cantidades negativas, en cero, con decimales o que no son múltiplo de la tasa, pasarse del tope semanal o cobrar dos veces el mismo cambio (doble toque)
- abrir una segunda partida
- pedir otra vez la misma casilla o saltarse una casilla
- guardar en la casilla 0 o guardar dos veces
- tocar la partida de otra persona
- leer el crash desde el navegador (permiso denegado)
- puntajes imposibles o demasiado rápidos en los retos
- pedir otra vez las preguntas de un reto, o contestar preguntas ajenas o repetidas
- pasarse de los topes de cacao (retos, récords, niveles de juego)
- usar el código de referido propio o desde el mismo teléfono

Para pedir premios de verdad se exige un inicio de sesión hecho en los últimos 5 minutos: un adulto vuelve a escribir la contraseña.

## 8. Reglas oficiales (borrador para revisión legal)

1. **Sin compra.** Los tokens y el cacao no se venden ni se compran con dinero real. Se reciben gratis usando la app. No se necesita comprar nada para participar ni para ganar.
2. **Naturaleza.** Los tokens sirven para jugar dentro de la app, cuidar a Colmillín y comprar premios digitales de la app. El cacao sirve para pedir premios físicos de bajo valor que Honduras Secreta regala y descuentos en la tienda. Ninguno tiene valor en dinero, no se reembolsa y no se puede transferir ni vender.
3. **Cómo se gana el cacao.** Guardando en ¡Cruzá, Colmillín! (según las casillas avanzadas y con máximo por partida), cumpliendo retos de habilidad, viendo episodios, con misiones, racha diaria, niveles, logros, metas semanales, invitando amigos activos y **cambiando tokens por cacao** (en una sola dirección, con la tasa y el máximo semanal que muestra la app; hoy 10 tokens = 1 cacao, hasta 150 cacao por semana). En resumen: juntas tokens, los cambias por cacao y con 1500 cacao sacas un boleto para el viaje a Roatán. Las cantidades vigentes se muestran en la app y en este documento.
4. **Premios.** Stickers, llavero o pin, boleto extra para el Giveaway y peluche, mientras haya existencias. Los precios en cacao pueden cambiar y se muestran antes de canjear. El boleto extra respeta el máximo de 20 boletos por persona (contando los que tienes guardados y los que ya metiste al sorteo; los hasta 6 por referidos, 4 por fotos y 5 dorados van aparte) y la fecha de cierre del Giveaway (29 de enero de 2027, 11:59 p. m. hora de Honduras). El viaje del Giveaway (sorteo de viaje a Roatán: ferry ida y vuelta, 3 días y 2 noches de hotel con desayuno incluido, y transporte ida y vuelta al aeropuerto) también se puede ganar sin cacao, llegando al nivel 15 con Colmillín o invitando amigos.
5. **Boletos por referidos.** Cada 10 amigos que se registran con tu código, no usan un teléfono tuyo y terminan al menos 1 partida validada por el servidor dan 1 boleto que entra automáticamente al sorteo de Roatán. Máximo 6 boletos por referidos, aparte del máximo de 20; en total, contando fotos y boletos dorados, máximo 35 boletos por persona. Solo cuentan los amigos hasta el cierre (29 de enero de 2027, 11:59 p. m. hora de Honduras). Las cuentas repetidas, falsas o desde el mismo teléfono no cuentan y pueden anularse.
5b. **Boletos por fotos y boletos dorados.** Cada foto aprobada de comida o de un lugar de Honduras (sin personas, sin niños y sin datos personales) da 1 sello; cada 5 sellos dan 1 boleto directo al sorteo, hasta 4. Los boletos dorados aparecen al azar en los juegos y en la caja misteriosa; el servidor decide si aparecen y valida cada uno; máximo 1 al día y 5 en total. Las fotos son privadas y la administración puede rechazarlas o borrarlas. Los valores vigentes se muestran en la app.
6. **Números de boleto y sorteo.** Cada boleto tiene un número único al azar (por ejemplo HS-482193) generado por el servidor; nadie lo elige y no se repite. Cada persona ve sus números en "Mis boletos". El sorteo lo hace la administración en el servidor, con aleatoriedad segura, después del cierre: 1 ganador y 2 suplentes (personas distintas) entre todos los boletos del Giveaway, cada boleto con la misma oportunidad. El resultado (fecha, total de boletos y números ganadores) se guarda una sola vez; si hubiera que repetirlo, queda registrado con el motivo.
7. **Edad y permiso de un adulto.** Los menores juegan con permiso de su madre, padre o tutor. Cada canje de un premio físico lo confirma un adulto con la contraseña de la cuenta, su nombre, teléfono y la dirección de entrega. El adulto declara ser mayor de edad y responsable de la cuenta. Estos datos solo los ve el equipo de Honduras Secreta para entregar el premio.
8. **Verificación.** El equipo revisa cada pedido antes de enviarlo. Las partidas que el servidor no puede validar no cuentan. Ante trampas, cuentas repetidas o abuso, Honduras Secreta puede anular saldos y pedidos.
9. **Entrega.** Los premios se entregan en Honduras, en la dirección indicada, en un plazo razonable. Si un premio se agota, se devuelve el cacao.
10. **Cambios y fin.** Honduras Secreta puede cambiar o terminar esta dinámica avisando en la app. El cacao ya canjeado se respeta o se devuelve.
11. **Contacto.** Dudas y reclamos por los canales oficiales de Honduras Secreta.

> Pendiente de revisar con un abogado: requisitos locales sobre promociones con premios para menores, protección de datos del adulto y bases del Giveaway.

## 9. Pendiente conocido

Comprar en la tienda de Colmillín y empezar una partida de ¡Cruzá! al mismo tiempo, desde dos pestañas, usan bloqueos distintos; en un caso muy raro el saldo de tokens podría quedar un poco por debajo de cero. No afecta al cacao ni a los premios físicos.

La misión existente `sg_comenta` (de `10_misiones.sql`) premia comentar en redes. Se había recomendado desactivarla (las reglas de Facebook e Instagram no permiten premiar comentarios), pero **la usuaria decidió dejarla activa**.

Para que los avisos de referidos (boleto ganado y "Recordarle") salgan como notificación push hay que **volver a desplegar la función `push-send`** (`supabase/functions/push-send/index.ts`, modo `queue`). Mientras tanto quedan en la tabla `push_queue` y el aviso dentro de la app sí funciona.
