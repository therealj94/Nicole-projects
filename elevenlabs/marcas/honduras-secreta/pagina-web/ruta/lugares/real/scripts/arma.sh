#!/bin/bash
# arma.sh carpeta "t:k t:k" kbps_a kbps_b : color + datos + videos a/b + indice
P=/home/user/Nicole-projects/elevenlabs/marcas/honduras-secreta/pagina-web/borrador; S=$(dirname $(realpath $0)); cd $S/$1
ID=$(python3 -c "import json;print(json.load(open('cfg.json'))['id'])")
[ -f color.ok ] || python3 ../color.py $2
python3 ../geo2.py $P/data/ruta_real/$ID.json || exit 1
for i in 1 2 3; do python3 ../video.py $P/vid/ruta_real/${ID}_a.mp4 864 ${3:-4000} && break; done; for i in 1 2 3; do python3 ../video.py $P/vid/ruta_real/${ID}_b.mp4 540 ${4:-1350} && break; done
python3 - $ID <<'F'
import json,os,sys
B='/home/user/Nicole-projects/elevenlabs/marcas/honduras-secreta/pagina-web/borrador/';ID=sys.argv[1];IS=ID.startswith('isl_');i=B+('data/ruta_real/indice_islas.json' if IS else 'data/ruta_real/indice.json');d=json.load(open(i)) if os.path.exists(i) else dict(lugar='islas',tramos=[]);c=json.load(open('cfg.json'))
v={k:f'vid/ruta_real/{ID}_{k}.mp4' for k in'ab'};t={q['id']:q for q in d['tramos']}
for q in t.values():
    for k,u in q['video'].items():q['peso'][k]=os.path.getsize(B+u)
t[ID]=dict(id=ID,nombre=c['texto']['titulo'],json=f'data/ruta_real/{ID}.json',video=v,peso={k:os.path.getsize(B+u) for k,u in v.items()},sigue=t.get(ID,{}).get('sigue',[]))
O=['llegada','canales','boca','manglar','arrecife','vuelo','bahia'];O=[f'isl_{p}_{n}' for p in('we','gu','pg','ut') for n in(1,2,3)] if IS else O;h=[k for k in O if k in t]
for a,b in zip(O,O[1:]):
    if a in t and b in t and not(IS and a[:6]!=b[:6]):t[a]['sigue']=[dict(id=b)]
d['tramos']=[t[k] for k in h]+[q for k,q in t.items() if k not in O];json.dump(d,open(i,'w'),ensure_ascii=False,indent=1);print('indice',[(q['id'],[s['id'] for s in q['sigue']]) for q in d['tramos']])
F
ls -la $P/vid/ruta_real/${ID}_*
