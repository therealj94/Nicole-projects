#!/bin/sh
# Pone la misma versión en todos los archivos del juego (evita mezclar una versión vieja guardada con una nueva). Uso: carrera/version.sh 2
cd "$(dirname "$0")/../borrador" && sed -i -E "s#(\./carrera-[a-z]+\.js)(\?v=[0-9]+)?'#\1?v=$1'#g" js/carrera.js js/carrera-*.js && sed -i -E "s#(js/carrera\.js)\?v=[0-9]+#\1?v=$1#" carrera.html && sed -i -E "s#(borrador/js/carrera-[a-z]+\.js)(\?v=[0-9]+)?'#\1?v=$1'#" ../carrera/*.mjs && grep -ho "carrera[a-z-]*\.js?v=[0-9]*" js/carrera*.js carrera.html | sort | uniq -c
