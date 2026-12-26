# Web app Honduras Secreta · plan para la versión real

El borrador (borrador/index.html) es el prototipo de la interfaz. Ya incluye el manifest y el service worker
para instalarse en iPhone y Android. Para que funcione de verdad hace falta:

## 1. Publicarla en su dominio (HTTPS)
- Requisito para instalarla y para las notificaciones.
- Registrar el service worker (sw.js) desde index.html.

## 2. Cuentas de usuario
- Inicio de sesión con correo o Google, para que los puntos y cupones no se pierdan al cambiar de teléfono.
- Por ser contenido infantil: la cuenta la crea un adulto (padre/madre); no pedir datos a niños.

## 3. Notificaciones push
- Android (Chrome): funcionan desde el navegador o instalada.
- iPhone: solo funcionan si la app está agregada a la pantalla de inicio (iOS 16.4 o más reciente).
- Servidor que guarda las suscripciones y envía avisos por tipo: episodios nuevos, operadores turísticos, productos.
- Panel para que Honduras Secreta escriba y envíe los avisos.

## 4. Puntos por ver episodios
- Los videos deben reproducirse dentro de la app (subidos a la app o con el reproductor de YouTube incrustado),
  para poder comprobar que el episodio se vio completo.
- 10 puntos por episodio, una sola vez por episodio y por cuenta.
- Los puntos se guardan en el servidor (no en el teléfono) para evitar trampas.
- Canje: el servidor genera un cupón único que la tienda valida al pagar.

## 5. Operadores turísticos
- Base de datos de operadores (nombre, destino, tipo, WhatsApp, fotos, aliado sí/no).
- Panel para que cada operador actualice su ficha (fase 2).

## 6. Tienda
- Catálogo, carrito, pago (pasarela que funcione en Honduras, por definir) y aplicación de cupones.

## Opciones para construirla
- Lovable con su base de datos (Supabase): rápido, se puede seguir editando.
- Desarrollo propio con el mismo diseño del prototipo.

## Decisiones pendientes
- Dominio, pasarela de pago, valores de puntos y recompensas, lista inicial de operadores y productos.
