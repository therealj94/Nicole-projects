#!/bin/sh
# Copia el motor de la prueba a la página oculta (borrador/prueba-v2.html), con las rutas de allá
cd "$(dirname "$0")" && D=../../borrador/pruebav2 && for f in mundo tramo;do sed "s#../../borrador/js/vendor/#../js/vendor/#;s#../../borrador/pruebav2/#./#" $f.js > $D/$f.js;done
