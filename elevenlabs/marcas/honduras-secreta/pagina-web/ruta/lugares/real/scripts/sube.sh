#!/bin/bash
# sube.sh "mensaje" rutas... (solo mis rutas, relativas a pagina-web)
set -e
cd /home/user/Nicole-projects/elevenlabs/marcas/honduras-secreta/pagina-web; m="$1"; shift
git add -f -- "$@"; git commit -q -m "$m

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_019u78oW5j8Y8GCvDraajwwe" -- "$@"
# primero empuja directo; solo si el remoto va adelante trae y une (nunca rebase ni autostash: el directorio es compartido)
exec 9>/tmp/claude-0/-home-user-Nicole-projects/dd5b2fc2-184e-5514-b789-f8432119b327/scratchpad/.git_sube.lock; flock -w 120 9
for i in 1 2 3; do git push -q origin HEAD:claude/charming-bardeen-36h1rq 2>/dev/null && break
 git fetch -q origin claude/charming-bardeen-36h1rq && git merge -q --no-edit FETCH_HEAD || { git merge --abort 2>/dev/null; echo "NO SE PUDO UNIR"; exit 1; }; sleep 2; done
git status -sb | head -1; git log -1 --format=%h -- "$@"
