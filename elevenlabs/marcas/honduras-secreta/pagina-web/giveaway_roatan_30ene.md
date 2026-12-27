# Gran Giveaway Roatán con Colmillín · sorteo 30 de enero de 2027

**Premio:** sorteo de viaje a Roatán, patrocinado por **Honduras Secreta**: **ferry ida y vuelta, 3 días y 2 noches de hotel con desayuno incluido, y transporte ida y vuelta al aeropuerto**. El número de acompañantes y las fechas de uso se confirman antes de publicar las bases.

## Cómo se participa
1. Crea tu cuenta en hondurassecreta.online y adopta a Colmillín.
2. **Lleva a Colmillín al nivel 15** antes del **29 de enero a las 11:59 p. m.** (hora de Honduras).
3. Mete tus **boletos** en el premio "3 días en Roatán" (sección 🏆 Niveles → Premios de verdad).
   Los boletos por **referidos** entran solos, sin tener que meterlos.
4. **Sorteo en vivo:** 30 de enero. El sorteo se hace en el servidor y queda guardado para comprobarlo. De preferencia, con notario.

## ¿Por qué nivel 15? (se puede hacer en un mes)
- El nivel 15 pide 2 660 XP. El tope es de 150 XP al día, así que nadie llega antes de **18 días**. Eso obliga a entrar casi todos los días.
- Del 28 de diciembre al 29 de enero hay 33 días, con un promedio de unos **81 XP al día**. Se logra cuidando a Colmillín, entrando a diario, viendo episodios, cumpliendo misiones y jugando.
- **Último día para empezar y aún llegar:** 11 de enero, jugando al máximo todos los días.
- Opción más fácil: nivel 12 (1 770 XP, unos 54 XP al día).

## Boletos (más boletos = más oportunidades)
| Cómo se gana | Boletos |
|---|---|
| Llegar al nivel 5 / 10 / 15 (ya configurado) | 1 / 2 / 2 |
| Cada nivel por encima del 15 (sugerido) | +1 |
| Seguir las 4 redes con captura aprobada (una vez) | +1 |
| Misión semanal de sellos y de 3 episodios | +1 cada una |
| Compra con 3000 cacao (premio top de la tienda de cacao) | +1 |
| Medalla de oro en un juego, ruleta o primer lugar semanal | +1 (máximo 2 por semana) |
| **Tope por persona (nivel, misiones, juegos y cacao)** | 20 |
| **Referidos:** cada 10 amigos válidos | +1, directo al sorteo (máximo 6, aparte de los 20) |
| **Máximo total por persona** | **26** |

## Boletos por referidos
- Un amigo es **válido** cuando: se registró con tu código, **no** usa un teléfono tuyo (el servidor lo revisa al registrarse y al jugar) y **terminó al menos 1 partida** de cualquier juego validada por el servidor (Vuelo, Atrapa, Memoria, Trivia, Modo Reto o ¡Cruzá!).
- Cada 10 amigos válidos se entrega **automáticamente 1 boleto**, que entra directo al Giveaway (no hay que "meterlo" y no pide nivel 15). Máximo **6 boletos por referidos**, aparte de los 20.
- Se entrega una sola vez por cada tramo de 10 (10, 20, 30, 40, 50, 60), aunque el servidor lo revise varias veces.
- Solo hasta el cierre: **29 de enero de 2027, 11:59 p. m.** hora de Honduras.
- Al ganarlo, quien invita recibe una notificación push y un aviso en la app con el número del boleto.
- El tope de 2 amigos premiados por semana aplica solo a las fichas y el cacao por amigo; **no** frena el conteo para boletos. Las fichas y el cacao por amigo se siguen dando como antes.
- En "Invita amigos" se ve la barra "7/10 para tu próximo boleto", "Boletos por referidos: 2/6", la lista de amigos (solo apodo y fecha) con "✅ Ya jugó" o "⏳ Le falta jugar", y el botón "🔔 Recordarle": manda un aviso push al amigo, 1 vez cada 24 h por amigo, máximo 10 al día, y nunca a quien no tiene avisos activados.

## Números de boleto
- Cada boleto (de nivel, misiones, juegos, cacao o referidos) tiene un **número único al azar** con formato `HS-482193`. Lo genera el servidor con aleatoriedad segura (`gen_random_bytes`), no se repite y nadie lo puede elegir ni adivinar.
- Los boletos que ya existían recibieron su número con una migración (`supabase/17_referidos_boletos.sql`).
- En 🏆 Niveles → **Mis boletos** cada persona ve sus números y de dónde salió cada uno (nivel, misión, juegos, cacao o referidos) y si está en su bolsa o ya dentro del sorteo.

## Cómo se hace el sorteo (30 de enero)
1. En el panel (admin.html) → 🏆 Niveles y premios → **Sorteo del Giveaway de Roatán**. Solo una cuenta administradora, y solo después del cierre (29 de enero, 11:59 p. m. hora de Honduras).
2. Antes de sortear se ve el **total de boletos**, cuántas personas participan y de dónde salieron.
3. Botón **"Hacer sorteo"**: el servidor elige con aleatoriedad segura **1 ganador y 2 suplentes** (personas distintas) entre todos los boletos del Giveaway. Cada boleto vale lo mismo.
4. El resultado se guarda **una sola vez** (fecha, total de boletos, números ganadores, huella md5 de todos los números y los bytes de azar usados). Repetirlo exige escribir un motivo, y queda registrado junto al resultado anterior.
5. La **tómbola** muestra los números girando hasta parar en el ganador y luego en los suplentes: se puede grabar y repetir la animación con "Ver la tómbola otra vez" (no vuelve a sortear).
6. El panel muestra el apodo, nombre y correo del ganador y los suplentes (solo lo ve la administración). El ganador ve el premio en "Mis premios" y lo reclama un adulto.

## Calendario para enganchar
| Fecha | Acción |
|---|---|
| 28–30 dic | Lanzamiento con el tráiler y el anuncio del giveaway |
| 1 ene | "Año nuevo, nuevo nivel": aviso push y post |
| 10–11 ene | Fin de semana de XP doble (se cambia desde el panel) |
| 15 ene | Recordatorio: "Si empiezas hoy todavía llegas" |
| 24–25 ene | Segundo fin de semana de XP doble y top de Vuelo |
| 27–29 ene | Cuenta regresiva diaria con avisos |
| 30 ene | Sorteo en vivo en redes y anuncio en la app |

## Reglas clave (para las bases)
- Gratis, sin compra necesaria. Los boletos no se compran con dinero.
- Solo residentes de Honduras (o la zona que se decida).
- Si gana un menor, el premio lo reclama y lo acompaña su madre, padre o tutor (adulto responsable).
- Una cuenta por persona. Se anulan cuentas falsas o con trampas.
- Plazo para reclamar el premio, por ejemplo 7 días; si no, se sortea de nuevo.

## Antes de publicar (pendiente de la usuaria)
- Confirmar qué incluye el premio (patrocina Honduras Secreta).
- Permiso de rifas y sorteos promocionales ante Gobernación (Lotería y Rifas), notificar a Protección al Consumidor, y que un abogado revise las bases (menores, impuestos, datos personales).
- Cargar el premio en el panel en estado Abierto, con nivel mínimo 15 y fecha límite del 29 de enero.
