# Modo mantenimiento (27 dic 2026)

Para volver a abrir la app:
1. Copiar `index.html`, `aliados.html`, `sitio_v2.html` y `sw.js` de esta carpeta a `../borrador/`, y subir el caché `hs-vN` de sw.js (era hs-v54 → usar hs-v55).
2. Restaurar `borrador/aliados/index.html` (redirigía a `../aliados.html`).
3. Supabase: reactivar las notificaciones (`select cron.alter_job(1,active:=true)`, igual con 2 y 3) y volver a permitir registros (Auth → disable_signup = false).
