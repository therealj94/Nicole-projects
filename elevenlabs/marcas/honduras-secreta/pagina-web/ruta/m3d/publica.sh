#!/bin/bash
# Genera, comprime y registra modelos: ./publica.sh colmillin tabla …   (necesita node con las dependencias de optimiza.mjs en $NPM)
set -e; cd "$(dirname "$0")"; OUT=../../borrador/m3d/ruta; TMP=${TMP3D:-/tmp/ruta_m3d_out}; mkdir -p $OUT $TMP
for m in "$@"; do case $m in tabla_*|sombrero_*) s=accesorios;; *) [ -f $m.py ] && s=$m || s=fauna;; esac; python3 $s.py $TMP/$m.glb > $TMP/$m.txt; tail -1 $TMP/$m.txt; cp optimiza.mjs $NPM/; (cd $NPM && node optimiza.mjs $TMP/$m.glb $TMP/$m.min.glb); cp $TMP/$m.min.glb $OUT/$m.glb
python3 - $m $TMP/$m.txt $OUT <<'P'
import sys, json, ast, os
m, t, o = sys.argv[1:]; d = ast.literal_eval(open(t).read().strip().splitlines()[-1]); p = o+'/m3d.json'; j = json.load(open(p)) if os.path.exists(p) else {}
j[m] = {'file': m+'.glb', 'tris': d['tris'], 'kb': round(os.path.getsize(f'{o}/{m}.glb')/1024), 'anims': d['anims'], 'size': d['size'], 'foot': 0, **{k: d[k] for k in ('mojado', 'nota') if k in d}}
open(p, 'w').write('{\n'+',\n'.join(json.dumps(k)+':'+json.dumps(v, ensure_ascii=False, separators=(',', ':')) for k, v in j.items())+'\n}\n'); print(m, j[m]['kb'], 'KB')
P
done
