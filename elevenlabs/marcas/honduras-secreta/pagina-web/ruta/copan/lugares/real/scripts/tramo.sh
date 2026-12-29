#!/bin/bash
# de los cuadros f/ a los datos. uso: tramo.sh carpeta cfg.json   (carpeta con f/)
# 1 profundidad · 2 movimiento · 3 velocidad medida en el piso · 4 ritmo parejo · 5 datos corregidos al piso
set -e; A=$(cd "$(dirname "$0")"; pwd); cd "$1"; cp "$2" cfg.json; export OMP_NUM_THREADS=2; mkdir -p d
suelo(){ python3 $A/altura.py; if ! grep -q '"modo": *"vuelo"' cfg.json; then python3 $A/geo2.py datos.json > g2.txt; python3 $A/mide_suelo.py datos.json corrige | tail -1; fi; python3 $A/geo2.py datos.json; }
python3 $A/prof_todo.py 0 1
if [ ! -f listo ]; then python3 $A/geo1.py > g1.txt; suelo; python3 $A/ritmo.py; rm -rf f d; mv f2 f; mv d2 d; touch listo; fi
python3 $A/geo1.py > g1.txt; suelo; python3 $A/mide_suelo.py datos.json || true
