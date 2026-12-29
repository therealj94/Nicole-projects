#!/bin/bash
# tramo sobre agua: sin medir el piso (los reflejos engañan). uso: tramo_agua.sh carpeta cfg.json   (carpeta con f/ y d/)
set -e; A=$(cd "$(dirname "$0")"; pwd); cd "$1"; cp "$2" cfg.json; export OMP_NUM_THREADS=2
if [ ! -f listo ]; then python3 $A/geo1.py > g1a.txt; python3 $A/altura.py; python3 $A/ritmo.py; rm -rf f d; mv f2 f; mv d2 d; rm -f suelo_ok.npy; touch listo; fi
python3 $A/geo1.py > g1.txt; python3 $A/altura.py; python3 $A/geo2.py datos.json
