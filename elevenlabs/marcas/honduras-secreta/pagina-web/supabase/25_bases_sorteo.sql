-- Bases del sorteo actualizadas (fotos, boletos dorados, máximo 35)
update public.prize_rules set body = $b$BASES DEL SORTEO DE HONDURAS SECRETA

1. ORGANIZA. Honduras Secreta (hondurassecreta.online). Participar es gratis: no se vende ni se compra ningún boleto con dinero. Los tokens y el cacao se ganan usando la app y no tienen valor en dinero.

2. EL PREMIO. Un viaje a Roatán que incluye ferry ida y vuelta, 3 días y 2 noches de hotel con desayuno incluido y transporte ida y vuelta al aeropuerto. Hay 1 ganador. Lo que no aparece en esta lista no está incluido.

3. FECHAS. Los boletos se pueden ganar y meter al sorteo hasta el 29 de enero de 2027 a las 11:59 p. m., hora de Honduras. El sorteo es el 30 de enero de 2027.

4. CÓMO SE GANAN BOLETOS.
a) Con la app: canjeando 3000 cacao por boleto (un adulto confirma el canje), subiendo de nivel a Colmillín, y con misiones, rachas y juegos. Estos boletos quedan guardados y para meterlos al sorteo Colmillín debe estar en nivel 15 o más. Máximo 20 en el sorteo por persona.
b) Invitando amigos: cada 10 amigos que entran con tu código y terminan al menos 1 partida dan 1 boleto. Máximo 6. No cuentan las cuentas creadas desde tu mismo teléfono.
c) Honduras en fotos: cada 5 fotos aprobadas de comida o lugares de Honduras dan 1 boleto. Máximo 4. El equipo revisa cada foto y puede rechazarla. No se aceptan fotos de personas, de niños ni con datos personales.
d) Boletos dorados: aparecen al azar en los juegos y en la caja misteriosa. Máximo 1 al día y 5 en total. No se garantiza que aparezcan.
Los boletos de amigos, fotos y dorados entran solos al sorteo y no piden nivel. El máximo total es de 35 boletos por persona.

5. EL SORTEO. Cada boleto tiene un número único al azar (por ejemplo HS-482193) y es una oportunidad; todos valen lo mismo. El servidor elige al azar 1 ganador y 2 suplentes, que son personas distintas, entre todos los boletos participantes. El resultado queda guardado con la fecha, el total de boletos y los números elegidos. Si hubiera que repetirlo, queda registrado el motivo.

6. MENORES DE EDAD. Si gana una persona menor de 18 años, el premio lo reclama su madre, padre o adulto responsable, con su nombre completo, teléfono y aceptación de estas bases. El menor debe viajar acompañado por un adulto responsable.

7. CÓMO SE RECLAMA. El ganador tiene 15 días para reclamar el premio. Si no lo hace, pasa a los suplentes en orden o se puede sortear otra vez. El premio no se cambia por dinero.

8. JUEGO LIMPIO. Se pueden anular los boletos obtenidos con trampas, programas automáticos o cuentas falsas.

9. DATOS PERSONALES. Los datos para reclamar el premio se usan solo para entregarlo. Las fotos enviadas son privadas: solo las ven quien las envió y el equipo de Honduras Secreta.

10. CAMBIOS. Si por una causa ajena a Honduras Secreta el premio no se puede entregar como está descrito, se avisará en la app.

11. OTROS PREMIOS. Los demás premios indican en su ficha el nivel mínimo, la cantidad disponible, el aliado y la fecha límite.$b$, updated_at = now() where id = 1;
