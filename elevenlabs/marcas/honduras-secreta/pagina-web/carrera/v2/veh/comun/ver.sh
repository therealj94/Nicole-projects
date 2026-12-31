#!/bin/bash
# bash ver.sh personaje carpeta_trabajo python : modela y saca las tres láminas guía (necesita el enlace pagina-web/_t a la carpeta de trabajo)
cd "$(dirname "$0")/.."; $3 $1/modela.py $2 || exit 1; for l in ${4:-veh per cara}; do node ../corre.mjs "carrera/v2/veh/comun/guia.html?p=$1&l=$l" $2/g_$1_$l.png 2752 1536 | grep -v GPU; done
