# Fichas y cacao: cómo funciona, fórmulas y reglas oficiales

Este documento cubre "¡Cruzá, Colmillín!", el Modo Reto, las fichas y el cacao de la web app de Honduras Secreta.
El código está en `supabase/15_cacao.sql`, `supabase/16_referidos.sql` (aplicar siempre **después** del 15), `borrador/js/cacao.js` y `borrador/css/cacao.css`.

## 1. La idea en simple

Funciona como las máquinas de tickets: **juegas, ganas cacao y lo cambias por premios**.

- **Fichas**: sirven para jugar. Se usan en ¡Cruzá, Colmillín! y en el Modo Reto. Cada partida usa como mínimo 2 fichas. Si ganas, recuperas tus fichas multiplicadas; si pierdes, pierdes las fichas de esa partida. También compran premios dentro de la app (títulos, marcos, ropa y cuartos legendarios de Colmillín, trofeo "Cacao de Oro").
- **Cacao**: son los "tickets". Sirve para pedir premios físicos de bajo valor que regala Honduras Secreta. **El cacao nunca se usa para jugar y nunca se pierde jugando.** No se convierte en fichas, monedas, dinero ni descuentos.
- Nada se compra con dinero real. No hay manera de pasar fichas a cacao directamente: el cacao solo se gana jugando bien, participando y con metas.
- Las monedas de siempre se pueden cambiar por fichas (2 monedas = 1 ficha, máximo 50 monedas al día). Es en una sola dirección.

Todo el azar, los saldos, los topes y la validación de puntajes los calcula el servidor (funciones RPC `security definer`). El navegador solo dibuja.

## 2. ¡Cruzá, Colmillín!

Colmillín cruza Honduras casilla por casilla: bulevar de Tegucigalpa (rapiditos y mototaxis), Río Plátano (troncos y cocodrilos), Roatán (botes), Copán (pelotas de piedra) y carnaval de La Ceiba (carrozas). El jugador elige nivel y fichas, salta casilla por casilla y puede **Guardar** en cualquier momento. Si lo atropellan, pierde las fichas de esa partida y no gana cacao.

### Algoritmo

1. `cruza_start(nivel, fichas)`: el servidor descuenta las fichas y sortea con `gen_random_bytes` un número seguro `u` en (0,1]. La casilla donde falla es `crash = min(n, floor(ln u / ln p))`. Así, la probabilidad de **pasar** la casilla k es exactamente `p^k`. El crash queda guardado en `fichas_runs` y ningún cliente lo puede leer.
2. `cruza_step(partida, k)`: solo acepta la casilla siguiente (no se puede repetir ni saltar), con un mínimo de 350 ms entre pasos. Si `k > crash`, la partida termina perdida.
3. `cruza_cash(partida)`: paga una sola vez. Las partidas abiertas más de 30 minutos se guardan solas en la casilla alcanzada.
4. Límites: 20 partidas por minuto y 200 al día por persona, una partida abierta a la vez, máximo 100 fichas por partida.

### Multiplicador y retorno

`M_k = floor( (1 − 0.04) / p^k × 100 ) / 100`

El retorno esperado de fichas en cualquier casilla es `p^k × M_k ≈ 96 %` (ventaja de la casa 4 %, para que las fichas no crezcan sin fin). Como el pago se redondea hacia abajo a fichas enteras, con pocas fichas el retorno real es algo menor (ver simulación).

| Nivel | p (pasar cada casilla) | Casillas | Mínimo de fichas | Premio máximo |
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

`granos = min( cap × 10 × k , floor( fichas × t × k ) )`

| Nivel | t | cap (cacao máximo por casilla) |
|---|---|---|
| Fácil | 0.07 | 1 |
| Medio | 0.16 | 2 |
| Hardcore | 0.36 | 4 |

El máximo por partida es proporcional a lo que se avanzó. No hay tope diario de cacao en ¡Cruzá! (lo limitan las 200 partidas diarias y la pérdida de fichas). Si atropellan a Colmillín: 0 cacao.

### Simulación (100 000 partidas por nivel)

Script `sim.py` con la misma fórmula del servidor; cada partida elige al azar fichas entre el mínimo y 20 y una casilla objetivo para guardar.

| Nivel | Retorno real de fichas | Partidas ganadas | Cacao por partida | Cacao por ficha perdida |
|---|---|---|---|---|
| Fácil | 93.47 % | 45.7 % | 0.199 | 0.28 |
| Medio | 94.93 % | 28.0 % | 0.196 | 0.32 |
| Hardcore | 93.61 % | 18.4 % | 0.193 | 0.23 |

El retorno real queda bajo el 96 % teórico por el redondeo a fichas enteras con apuestas pequeñas.

## 3. Modo Reto (habilidad, sin azar)

En Vuelo, Trivia, Memoria y Atrapa se elige Fácil, Medio o Hardcore y las fichas. El servidor fija la meta, entrega las preguntas de Trivia (`reto_trivia_q`, `reto_answer`) y revisa en `reto_end` que el puntaje sea posible en el tiempo jugado. Si cumple la meta gana `ceil(fichas × m)` fichas y un bono de cacao `min(cap, floor(fichas × c), cacao de retos que queda hoy)`; si no, pierde las fichas del reto. Salir a medio reto cuenta como no cumplido.

| Nivel | m | Fichas | c | Bono máx. de cacao |
|---|---|---|---|---|
| Fácil | ×1.4 | 2–10 | 0.5 | 4 |
| Medio | ×2 | 4–15 | 0.8 | 8 |
| Hardcore | ×3.5 | 6–20 | 1.2 | 16 |

Topes: 10 retos al día y 30 cacao de retos al día.

| Juego | Fácil | Medio | Hardcore |
|---|---|---|---|
| Vuelo | 10 puntos desde la zona 1 | 15 desde la zona 4 | 20 desde la zona 7 |
| Atrapa | nivel 3: 39 puntos en 40 s | nivel 6: 60 puntos | nivel 9: 81 puntos |
| Memoria | nivel 2 (6 parejas, 60 s) | nivel 5 (12 parejas, 120 s) | nivel 8 (12 parejas, 85 s, 24 movimientos) |
| Trivia | 3 de 5, 16 s | 4 de 5, 12 s | 5 de 5, 9 s (un error y pierdes) |

## 4. De dónde salen las fichas

Premio del día (10 fichas, +2 por día de racha, hasta 20), bienvenida (30), episodio completo (3, hasta 3 al día), misiones (2, hasta 6 al día), cuidar a Colmillín (2), seguir cada red social una vez con captura (15), metas del día de ¡Cruzá! (5 cada una), logros (5 a 100), invitar amigos (20) y cambio de monedas (2 monedas = 1 ficha, hasta 50 monedas al día).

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

- Al registrarse con el código: 20 fichas para cada uno.
- Cuando el amigo juega 3 días distintos o llega al nivel 3: cacao para los dos.
- Cuando llega al nivel 10: más cacao para los dos.
- Metas de quien invita: 3 amigos activos dan el título "Embajador catracho"; 5 dan un sombrero exclusivo; 10 dan un marco y 50 cacao.
- Protección: no se puede usar el código propio; solo hay premios cuando el amigo es activo de verdad; máximo 2 amigos premiados por semana (los demás esperan a la semana siguiente). Cada teléfono tiene un identificador local al azar, del que el servidor solo guarda la huella (sha256). Si el amigo se registra desde un teléfono que ya usó quien invita, o si un teléfono tiene más de 2 cuentas, el referido queda marcado y no da premios.
- Topes del sistema anterior que siguen vigentes (solo para las monedas por invitar): 5 referidos al mes y 20 en total.
- **Boletos del Giveaway por referidos** (`17_referidos_boletos.sql`): cada 10 amigos válidos (entró con tu código, no comparte teléfono contigo y terminó al menos 1 partida validada por el servidor) dan 1 boleto que entra directo al sorteo de Roatán, hasta 6, aparte del máximo de 20 (total 26). El tope semanal de 2 amigos aplica solo a fichas y cacao, no a este conteo. Se entrega automático, una sola vez por tramo, hasta el 29 de enero a las 11:59 p. m. hora de Honduras, con aviso push y en la app.
- **Recordatorio:** quien invita puede mandar un aviso push a un amigo que todavía no juega: 1 vez cada 24 h por amigo, máximo 10 al día, solo si el amigo tiene avisos activados.

## 6. En qué se gasta

**Premios de verdad (cacao):**

| Premio | Cacao | Existencias | Máximo por persona |
|---|---|---|---|
| Stickers de Colmillín | 300 | 100 | 5 |
| Llavero o pin | 800 | 50 | 2 |
| Boleto extra para el Giveaway de Roatán | 1500 | sin límite | hasta 20 boletos por persona (más hasta 6 por referidos: 26 en total), hasta el cierre del Giveaway |
| Peluche de Colmillín | 3000 | 20 | 1 |

**Premios de la app (fichas):** títulos (60 a 400), marcos (120 a 450), corona, sombrero, traje, capa, mirador y casa grande de Colmillín (500 a 1500) y trofeo "Cacao de Oro" (2500).

### Tiempo para cada premio (simulación de 120 días, mediana)

| Perfil | Cacao por día | Días para stickers | Días para peluche |
|---|---|---|---|
| Juega a diario, de forma normal (objetivo) | 53 | 7 | 56 |
| Típico (85 % de los días) | 37 | 10 | 82 |
| A diario y muy activo | 84 | 5 | 35 |
| Muy bueno (máximo razonable) | ~165 | 3 | 21 |
| Casual | ~12 | 26 | más de 120 |

Los referidos suman como máximo (20 + 40) × 2 = 120 cacao por semana para quien invita.

## 7. Anti trampa (probado contra la base de datos)

Se rechaza todo lo siguiente:

- jugar con más fichas de las que tienes o con menos del mínimo del nivel
- abrir una segunda partida
- pedir otra vez la misma casilla o saltarse una casilla
- guardar en la casilla 0 o guardar dos veces
- tocar la partida de otra persona
- leer el crash desde el navegador (permiso denegado)
- puntajes imposibles o demasiado rápidos en los retos
- pedir otra vez las preguntas de un reto, o contestar preguntas ajenas o repetidas
- pasarse de los topes diarios
- usar el código de referido propio o desde el mismo teléfono

Para pedir premios de verdad se exige un inicio de sesión hecho en los últimos 5 minutos: un adulto vuelve a escribir la contraseña.

## 8. Reglas oficiales (borrador para revisión legal)

1. **Sin compra.** Las fichas y el cacao no se venden ni se compran con dinero real. Se reciben gratis usando la app. No se necesita comprar nada para participar ni para ganar.
2. **Naturaleza.** Las fichas sirven para jugar dentro de la app y comprar premios digitales de la app. El cacao sirve para pedir premios físicos de bajo valor que Honduras Secreta regala. Ninguno tiene valor en dinero, no se reembolsa y no se puede transferir ni vender.
3. **Cómo se gana el cacao.** Guardando en ¡Cruzá, Colmillín! (según las casillas avanzadas y con máximo por partida), cumpliendo retos de habilidad (con máximo por reto y por día), viendo episodios, con misiones, racha diaria, niveles, logros, metas semanales e invitando amigos activos. Las cantidades vigentes se muestran en la app y en este documento.
4. **Premios.** Stickers, llavero o pin, boleto extra para el Giveaway y peluche, mientras haya existencias. Los precios en cacao pueden cambiar y se muestran antes de canjear. El boleto extra respeta el máximo de 20 boletos por persona y la fecha de cierre del Giveaway. El viaje del Giveaway (sorteo de viaje a Roatán: ferry ida y vuelta, 3 días y 2 noches de hotel con desayuno incluido, y transporte ida y vuelta al aeropuerto) también se puede ganar sin cacao, llegando al nivel 15 con Colmillín o invitando amigos.
5. **Boletos por referidos.** Cada 10 amigos que se registran con tu código, no usan un teléfono tuyo y terminan al menos 1 partida validada por el servidor dan 1 boleto que entra automáticamente al sorteo de Roatán. Máximo 6 boletos por referidos, aparte del máximo de 20; en total, máximo 26 boletos por persona. Solo cuentan los amigos hasta el cierre (29 de enero de 2027, 11:59 p. m. hora de Honduras). Las cuentas repetidas, falsas o desde el mismo teléfono no cuentan y pueden anularse.
6. **Números de boleto y sorteo.** Cada boleto tiene un número único al azar (por ejemplo HS-482193) generado por el servidor; nadie lo elige y no se repite. Cada persona ve sus números en "Mis boletos". El sorteo lo hace la administración en el servidor, con aleatoriedad segura, después del cierre: 1 ganador y 2 suplentes (personas distintas) entre todos los boletos del Giveaway, cada boleto con la misma oportunidad. El resultado (fecha, total de boletos y números ganadores) se guarda una sola vez; si hubiera que repetirlo, queda registrado con el motivo.
7. **Edad y permiso de un adulto.** Los menores juegan con permiso de su madre, padre o tutor. Cada canje de un premio físico lo confirma un adulto con la contraseña de la cuenta, su nombre, teléfono y la dirección de entrega. El adulto declara ser mayor de edad y responsable de la cuenta. Estos datos solo los ve el equipo de Honduras Secreta para entregar el premio.
8. **Verificación.** El equipo revisa cada pedido antes de enviarlo. Las partidas que el servidor no puede validar no cuentan. Ante trampas, cuentas repetidas o abuso, Honduras Secreta puede anular saldos y pedidos.
9. **Entrega.** Los premios se entregan en Honduras, en la dirección indicada, en un plazo razonable. Si un premio se agota, se devuelve el cacao.
10. **Cambios y fin.** Honduras Secreta puede cambiar o terminar esta dinámica avisando en la app. El cacao ya canjeado se respeta o se devuelve.
11. **Contacto.** Dudas y reclamos por los canales oficiales de Honduras Secreta.

> Pendiente de revisar con un abogado: requisitos locales sobre promociones con premios para menores, protección de datos del adulto y bases del Giveaway.

## 9. Pendiente conocido

La misión existente `sg_comenta` (de `10_misiones.sql`) premia comentar en redes. Se había recomendado desactivarla (las reglas de Facebook e Instagram no permiten premiar comentarios), pero **la usuaria decidió dejarla activa**.

Para que los avisos de referidos (boleto ganado y "Recordarle") salgan como notificación push hay que **volver a desplegar la función `push-send`** (`supabase/functions/push-send/index.ts`, modo `queue`). Mientras tanto quedan en la tabla `push_queue` y el aviso dentro de la app sí funciona.
