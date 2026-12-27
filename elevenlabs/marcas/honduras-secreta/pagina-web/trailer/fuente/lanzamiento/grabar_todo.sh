#!/bin/bash
# Graba todas las pantallas de la app (sesión simulada en el navegador; no escribe en el servidor)
cd "$(dirname "$0")"
node js/rec_pet.js || exit 1
node js/rec_games.js sala,reto,trivia,memoria,atrapa,rank || exit 1
for i in 1 2 3 4 5 6; do s=$(node js/rec_games.js vuelo 2>&1 | grep -o 'vuelo score [0-9]*' | grep -o '[0-9]*$'); echo "vuelo intento $i: $s"; [ "${s:-0}" -ge 15 ] && break; done
node js/rec_cruza.js && node js/rec_econ.js && node js/rec_tur.js && node js/rec_lead.js
