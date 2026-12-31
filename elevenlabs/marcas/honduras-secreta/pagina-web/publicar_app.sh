#!/bin/bash
# Publica la app: pasa lo que YA está en un commit dentro de borrador/ a la rama app-honduras-secreta,
# que es la que lee Render (tarda ~2 min). Uso: bash publicar_app.sh "qué cambió"
# Hacer commit en la rama de trabajo YA NO publica nada: hay que correr esto.
set -e
cd "$(git rev-parse --show-toplevel)"; D=elevenlabs/marcas/honduras-secreta/pagina-web/borrador; R=app-honduras-secreta
[ -n "$(git status --porcelain -- $D)" ] && echo "Aviso: hay cambios sin commit en borrador/, no se publican"
git fetch -q origin $R; V=$(git rev-parse FETCH_HEAD); T=$(git rev-parse HEAD:$D)
[ "$(git rev-parse "$V^{tree}")" = "$T" ] && { echo "Nada nuevo que publicar"; exit 0; }
C=$(printf '%s\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_019u78oW5j8Y8GCvDraajwwe\n' "${1:-Actualiza la app} (desde $(git rev-parse --short HEAD))" | git commit-tree "$T" -p "$V")
git push -q origin "$C:refs/heads/$R"; echo "Subido $C: Render lo publica solo"
