#!/bin/bash
# puente.sh nombre clip cuadro : saca un cuadro y lo publica como arranque del siguiente tramo
P=/home/user/Nicole-projects/elevenlabs/marcas/honduras-secreta/pagina-web; cd $(dirname $(realpath $0))
ffmpeg -v error -y -i cl/$2.mp4 -vf "select=eq(n\,$3)" -frames:v 1 -q:v 2 $P/ruta/islas/puentes/$1.jpg
bash sube.sh "Islas: cuadro puente $1" ruta/islas/puentes/$1.jpg 2>/dev/null | tail -2
