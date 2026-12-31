#!/bin/sh
# Rehace el mototaxi 3D desde las láminas: hacer.sh carpeta_trabajo python node_modules (al final, retoca_moto.py). La carpeta lleva p_carro.jpg, p_piloto.jpg, p_rueda.jpg (láminas/) y at0.png, at2.png (hojas viejas del GLB)
cd "$(dirname "$0")" && mkdir -p "$1/out" && $2 prepara_malla.py "$1" && node hornea.mjs "$1" && $2 empaca.py "$1" "$1/out" && NM=$3 node ../ktx.mjs . "$1"/out/*.webp && $2 retoca_moto.py "$1/out/mototaxi" ./mototaxi
