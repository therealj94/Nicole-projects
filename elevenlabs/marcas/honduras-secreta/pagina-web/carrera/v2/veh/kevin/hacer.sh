#!/bin/sh
# Rehace a Kevin desde las láminas: hacer.sh carpeta_trabajo python node_modules. Antes: enlazar la carpeta de trabajo como pagina-web/_t (ln -sfn) y quitar el enlace al final
cd "$(dirname "$0")" && mkdir -p "$1/out" && cp laminas/p_*.jpg "$1" && $2 modela.py "$1" && node hornea.mjs "$1" && $2 empaca.py "$1" "$1/out" && NM=$3 node ../../ktx.mjs . "$1"/out/*.webp && cp "$1"/out/kevin.* .
