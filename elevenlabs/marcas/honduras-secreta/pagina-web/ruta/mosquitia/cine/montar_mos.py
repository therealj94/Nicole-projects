#!/usr/bin/env python3
"""Montaje de las cinemáticas del capítulo 3 con el motor común (ruta/cine/montar.py), sin modificarlo.
Toma g1h (Don Guazalo, mos_encuentro) = g1 ya pasada por logo.py: 1,70 a 2,75 s normal y desde 2,75 s a 0,605 de velocidad con minterpolate, para que hable lo que dura la voz.
uso: python3 montar_mos.py CARPETA_TOMAS CARPETA_TRABAJO [id ...]      SOLO_AUDIO=1 rehace solo el sonido
Cambios: voces de ruta/mosquitia/audio/voces.json; un silbido puede ir como 'frase'; cines.json se relee al final y solo recibe claves mos_*.
Cuando llegue la frase en miskito: cambiar en edl.json las entradas de musica con "frase": 1 y el subtítulo del silbido, y correr con SOLO_AUDIO=1."""
import json, os, sys
A = os.path.dirname(os.path.abspath(__file__)); C = os.path.abspath(A + '/../../cine'); sys.path.insert(0, C); sys.dont_write_bytecode = True
os.environ['EDL'] = A + '/edl.json'
s = open(C + '/montar.py').read()
def cambia(a, b):
    global s
    assert s.count(a) == 1, 'el motor cambió: ' + a[:50]; s = s.replace(a, b)
assert s.rstrip().endswith('\nmain()'); s = s.rstrip()[:-6]
cambia("f'{COP}mus/{n}.mp3')", "f'{COP}mus/{n}.mp3', f'{SND}fx/{n}.mp3')")
cambia("    json.dump(cines, open(OUT + 'cines.json', 'w'), ensure_ascii=False, indent=1)", "    guarda(cines)")
g = {'__file__': C + '/montar.py', '__name__': 'motor'}
def guarda(c):
    f = g['OUT'] + 'cines.json'; x = json.load(open(f)); x.update({k: v for k, v in c.items() if k.startswith('mos_')})
    json.dump(x, open(f + '.mos', 'w'), ensure_ascii=False, indent=1); os.replace(f + '.mos', f)
g['guarda'] = guarda; exec(compile(s, C + '/montar.py', 'exec'), g)
g['VOC'].update(json.load(open(A + '/../audio/voces.json'))); assert all(k.startswith('mos_') for k in g['EDL'])
if os.environ.get('SOLO_AUDIO'):                       # sin intermedios: la imagen se toma del video ya publicado
    for k in sys.argv[3:] or g['EDL']:
        v = f"{g['W']}/{k}_v.mp4"
        if not os.path.exists(v): g['ff']('-i', f"{g['OUT']}{k}_es.mp4", '-map', '0:v', '-c', 'copy', v)
g['main']()
