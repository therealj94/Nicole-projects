#!/bin/bash
# Rehace un corredor desde sus láminas: bash hacer.sh personaje carpeta_trabajo python node_modules. Antes: ln -sfn carpeta_trabajo pagina-web/_t; al final, unlink
set -e; cd "$(dirname "$0")/.."; q=$1; S=$2; mkdir -p $S/out; for l in veh per cara; do [ -f $q/laminas/p_$l.jpg ] && cp $q/laminas/p_$l.jpg $S/p_${q}_$l.jpg; done
[ -f $S/${q}_vistos.json ] && unlink $S/${q}_vistos.json; $3 $q/modela.py $S >/dev/null; node comun/hornea.mjs $q $S vistos | grep -v GPU || true; $3 $q/modela.py $S; node comun/hornea.mjs $q $S | grep -v GPU || true; $3 comun/empaca.py $q $S $S/out; Q=${Q:-180} NM=$4 node ../ktx.mjs $q $S/out/veh3d_$q.webp $S/out/veh3d_${q}_orm_n.webp | grep →; cp $S/out/$q.bin $S/out/$q.json $q/; ls -l $q/*.ktx2 $q/$q.bin | awk '{t+=$5} END {print "descarga", t}'
