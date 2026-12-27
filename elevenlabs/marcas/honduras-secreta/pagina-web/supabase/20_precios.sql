-- 20 · Nuevos precios de los premios de cacao (pedido de la dueña, 27 dic 2026).
-- El boleto del sorteo del viaje a Roatán es el premio top: 3000 cacao y sale primero.
-- Peluche baja a 1500. Sticker 300 y llavero 800 no cambian.
-- Se mantienen: máximo 20 boletos por persona (más 6 por referidos), cierre el 29 de enero, existencias y máximos por persona.
-- cacao_redeem lee el precio de esta tabla, así que el cobro cambia solo.
update public.cacao_rewards set cost = 3000, sort = 1 where id = 'boleto';  -- los detalles del viaje se muestran en la tarjeta destacada de la app
update public.cacao_rewards set cost = 1500, sort = 2 where id = 'peluche';
update public.cacao_rewards set sort = 3 where id = 'llavero';
update public.cacao_rewards set sort = 4 where id = 'sticker';
