#!/usr/bin/env python3
"""Escribe edl.json: el guion de montaje de Islas de la Bahía. Tomas: (archivo, desde, dura, velocidad, zoom, foco)."""
import json, os
A = os.path.dirname(os.path.abspath(__file__)); E = {}
def T(f, ini, dur, vel=1., zoom=0, foco=None):
    d = dict(f=f, ini=ini, dur=dur, vel=vel)
    if zoom: d.update(zoom=zoom, foco=foco or [.5, .5])
    return d
def V(i, t, t_en=None, **k): return dict(id='isl_' + i, t=t, **({'t_en': t_en} if t_en is not None else {}), **k)
def S(f, t, v, hasta=0, **k): return dict(f=f, t=t, v=v, **({'hasta': hasta, 'sube': k.pop('sube', .4), 'cola': k.pop('cola', .5)} if hasta else {}), **k)
def M(f, t, hasta, v, **k): return dict(f=f, t=t, hasta=hasta, v=v, **{'sube': .8, 'cola': 1.2, **k})
def C(n, tomas, voces, fx, musica, poster, mb=0, **k):
    d = round(sum(x['dur'] for x in tomas), 2); E['isl_' + n] = dict(dur=d, mb=mb or round(d * .2, 2), poster=poster, entra=.25, cola=.4, fps=24, tomas=tomas, voces=voces, fx=fx, musica=musica, **k)

C('olla', [T('olla', 0, 6.2, .84), T('olla', 5.2, 2.1), T('olla', 7.3, 2.95), T('olla', 5.4, 2.2, .8, 1.55, [.33, .36]), T('olla', 5.6, 1.4, .9, 1.5, [.6, .74]), T('olla', 10.1, 2.85, .66)],
  [V('olla_1', .45), V('olla_2', 6.35), V('olla_3', 9.2), V('olla_4', 11.25)],
  [S('muelle_loop', 0, .35, 18.7), S('olas_loop', 0, .2, 18.7), S('gaviotas', .1, .15), S('tuerca_olla', 8.35, .8)], [M('tonada_guitarra', 11.4, 18.7, .3)], 7.4)
C('we_entra', [T('we_entra', 0, 2.7), T('we_entra', 2.7, 2.3, 1, 1.35, [.3, .42]), T('we_entra', 5., 4.15, .62, 1.3, [.5, .42]), T('we_entra', 7.7, 1.15), T('we_entra', 8.7, 1.25, 1, 1.7, [.86, .92]), T('we_entra', 9., 1.4, .85), T('we_entra', 9., 3.25, .6, 1.35, [.5, .42])],
  [V('we_entra_1', .3, .1), V('we_entra_2', 2.8), V('we_entra_3', 5.1), V('we_entra_4', 9.25), V('we_entra_5', 12.9)],
  [S('olas_loop', 0, .4, 16.2), S('casco_cruje', .4, .25), S('alas_bate', 0, .5), S('cuerda_cruje', 2.7, .5), S('color_vuelve', 10.3, .22), S('pueblo_apaga', 14.2, .22)], [M('arrecife', 10.1, 13., .22)], 6.8)
C('we_mision', [T('we_mision', 0, 5.)], [V('we_mision_1', .25)],
  [S('olas_loop', 0, .35, 5), S('bajo_agua', 0, .12, 5), S('isl_boya_enciende', 2.55, .7), S('isl_boya_enciende', 3.0, .5, tono=1.12), S('isl_boya_enciende', 3.75, .4, tono=1.26)], [M('arrecife', 0, 5, .25, sube=.2, cola=.5)], 4.2)
C('we_cierra', [T('we_cierra_a', 0, 3.6), T('we_cierra_b', .3, 4.95, .85), T('we_cierra_b', 4.5, 3.8, .9, 1.6, [.3, .36])],
  [V('we_cierra_1', 4.2), V('we_cierra_2', 7.35), V('we_cierra_3', 8.95)],
  [S('olas_loop', 0, .35, 12.35), S('bajo_agua', 0, .15, 3.6, cola=.3), S('casco_cruje', .6, .3), S('cuerda_cruje', 8.6, .6), S('cuerda_cruje', 10.6, .45, tono=1.15), S('gaviotas', 3.8, .12)], [M('tonada_guitarra', .2, 9., .32)], 5.)
C('gu_entra', [T('gu_entra', 0, 4.7), T('gu_entra', 4.7, 4.2, .67, 1.35, [.36, .5]), T('gu_entra', 1.1, 2.6, .8, 2.3, [.53, .8]), T('gu_entra', 7.5, 3.5, .72), T('gu_entra', 10.05, 1.95)],
  [V('gu_entra_1', .9), V('gu_entra_2', 3.1), V('gu_entra_3', 4.95), V('gu_entra_4', 11.65), V('gu_entra_5', 13.2)],
  [S('olas_loop', 0, .18, 16.95), S('viento_loop', 5., .18, 16.95, sube=3), S('madera_cruje', 6.2, .15), S('rafaga', 15., .7), S('isl_semillas', 15.2, .9)], [M('oakridge_gris', 5., 15., .45, sube=2)], 6.)
C('gu_mision', [T('gu_mision', 0, 5.8, .85)], [V('gu_mision_1', .25)],
  [S('viento_loop', 0, .35, 5.8), S('alas_bate', .3, .35), S('isl_semillas', .5, .6), S('isl_semillas', 2.6, .5), S('color_vuelve', 1.9, .25)], [M('mapa', 0, 5.8, .22, sube=.2, cola=.5)], 4.2)
C('gu_cierra', [T('gu_cierra', 0, 1.8, .8, 1.6, [.42, .8]), T('gu_cierra', 1.5, 3.7, .84), T('gu_cierra', 3.2, 2.3, .8, 2., [.75, .71]), T('gu_cierra', 5., 4.2, .78), T('gu_cierra', 8.45, 2.6, .95, 1.2, [.58, .55])],
  [V('gu_cierra_1', .3), V('gu_cierra_2', 7.95), V('gu_cierra_3', 12.3)],
  [S('selva_loop', 0, .3, 14.6), S('viento_loop', 0, .1, 14.6), S('tierra_manos', 0, .7)], [M('tonada_guitarra', .5, 12., .3)], 9.)
C('pg_entra', [T('pg_entra', 0, 5.25, .62), T('pg_entra', 3.3, 3., .75), T('pg_entra', 1.2, 2.05, .75, 1.55, [.42, .62]), T('pg_entra', 5.7, 3.1, .68), T('pg_entra', 7.8, 4.4, .95)],
  [V('pg_entra_1', .15), V('pg_entra_2', 5.3), V('pg_entra_3', 10.35), V('pg_entra_4', 13.65)],
  [S('olas_loop', 0, .4, 17.8), S('viento_loop', 5, .12, 17.8, sube=2), S('isl_tambor_golpe', 16.2, .35), S('isl_tambor_golpe', 16.95, .45)], [M('oakridge_gris', 5.2, 15.2, .35, sube=2)], 8.6)
C('pg_mision', [T('pg_mision', 0, 6.6, .75)], [V('pg_mision_1', .3)],
  [S('mos_mar_loop', 0, .4, 6.6), S('remo', 1.3, .3), S('remo', 4.1, .25)] + [S('isl_tambor_golpe', t, v) for t, v in ((.05, .4), (.7, .2), (1., .3), (1.65, .4), (2.3, .2), (2.6, .3), (3.25, .4), (3.9, .2), (4.2, .3), (4.85, .35), (6.1, .5))], [], 3.)
C('pg_cierra', [T('pg_cierra', 0, 7.5), T('pg_cierra', 7.5, 3.05, .55, 1.35, [.25, .72]), T('pg_cierra', 9., 2.2, .45, 1.6, [.86, .72]), T('pg_cierra', 4.4, 1.6)],
  [V('pg_cierra_1', .4), V('pg_cierra_2', 5.95), V('pg_cierra_3', 8.), V('pg_cierra_4', 10.6)],
  [S('fogata_loop', 0, .5, 14.35), S('olas_loop', 0, .2, 14.35), S('mos_noche_loop', 0, .3, 14.35)] + [S('isl_tambor_golpe', t, v) for t, v in ((13.45, .35), (13.75, .45))], [M('tonada_guitarra', .3, 10., .22)], 2.)
C('ut_entra', [T('ut_entra', 0, 4.25, .82), T('ut_entra', 3.5, 1.7), T('ut_entra', 5.3, 2.2, .78), T('ut_entra', 7., 4.7, .63)],
  [V('ut_entra_1', .3), V('ut_entra_2', 4.45), V('ut_entra_3', 6.1), V('ut_entra_4', 8.3), V('ut_entra_5', 10.75)],
  [S('manglar_loop', 0, .45, 12.85), S('hoja_pagina', 1.2, .35)], [M('oakridge_gris', 7.8, 12.8, .3, sube=1)], 4.)
C('ut_mision', [T('ut_mision', 0, 6.2, .8)], [V('ut_mision_1', .2)],
  [S('bajo_agua', 0, .35, 6.2), S('isl_burbuja_loop', 0, .4, 6.2), S('combo_1', 2.9, .15), S('combo_2', 3.6, .15), S('combo_3', 4.4, .15), S('combo_4', 5.2, .15)], [M('arrecife', 0, 6.2, .2, sube=.3, cola=.6)], 5.4)
C('ut_cierra', [T('ut_cierra', 0, 9.)], [V('ut_cierra_1', .9), V('ut_cierra_2', 4.5), V('ut_cierra_3', 5.75)],
  [S('olas_loop', 0, .35, 9), S('hoja_pagina', 7.1, .8)], [M('tonada_guitarra', .3, 9, .32)], 6.2)
# primero llama a la mesa y después comen: así Miss Ivy no salta de la mesa a la olla
C('mesa', [T('mesa_b', 0, 11.95), T('mesa_a', 0, 6., .99)],
  [V('mesa_1', .5), V('mesa_2', 7.9), V('mesa_3', 10.5)],
  [S('olas_loop', 0, .2, 17.95), S('mos_noche_loop', 0, .25, 17.95), S('cocina_loop', 0, .2, 12), S('mos_risas', 11.85, .5), S('mesa_voces', 11.8, .6, 17.95, sube=.3, cola=.8), S('viento_loop', 13., .18, 16., sube=1, cola=1.2), S('color_vuelve', 15.2, .22)],
  [M('tonada_completa', 12.1, 17.95, .32, sube=.5)], 2.5, mb=4)
json.dump(E, open(A + '/edl.json', 'w'), ensure_ascii=False, indent=1)
for k, c in E.items(): print(k, c['dur'], c['mb'])
print('total', round(sum(c['dur'] for c in E.values()), 1))
