import pickle,html,datetime as dt,json
from mk2 import DIAS,MES
P=pickle.load(open('P.pkl','rb')); free=[dt.date.fromisoformat(x) for x in json.load(open('free.json'))]
COL={'nav':('#FDECEA','#C0392B','Navidad'),'roa':('#E3F2FA','#1565A0','Roatán / islas'),'new':('#E8F4EA','#2E7D4F','Estreno'),'cla':('#FFF4E0','#B26A00','Clásico'),'peli':('#F3E9F7','#7B3F99','Película'),'pat':('#E8EAF6','#283593','Mes de la patria'),'let':('#FFF0F6','#AD1457','Letras Secretas')}
def row(p):
    f,v,s,t,n=p; bg,fg,lab=COL[t]
    return f'<tr style="background:{bg}"><td class=f><b>{DIAS[f.weekday()]} {f.day}</b></td><td><span class=tag style="background:{fg}">{lab}</span> {html.escape(v)}</td><td class=s>{html.escape(s)}</td><td class=n>{html.escape(n)}</td></tr>'
months=''
ms=sorted({(p[0].year,p[0].month) for p in P})
for y,m in ms:
    rows=''.join(row(p) for p in P if (p[0].year,p[0].month)==(y,m))
    fr=[f for f in free if (f.year,f.month)==(y,m)]
    extra=f'<p class=libre>Días libres este mes (lun, mié, vie): {", ".join(str(f.day) for f in fr)}. Sirven para episodios nuevos o para volver a publicar los más vistos.</p>' if fr else ''
    months+=f'<section class=pg><h2>{MES[m]} {y}</h2><table><tr><th>Día</th><th>Publicación</th><th>Serie</th><th>Motivo / nota</th></tr>{rows}</table>{extra}</section>'
cnt={k:sum(1 for p in P if p[3]==k) for k in COL}
FECHAS=[('22–25 dic','Nochebuena y Navidad','Navidad catracha (22), La Encomienda, Wanaragua'),('31 dic / 1 ene','Fin de año y Año Nuevo','El Año Viejo; Test catracho para arrancar el año'),('15 ene – 1 feb','Quincena de Roatán (tu pedido)','Roatán P1–P3, Los isleños, Kevin y los garífunas, tiburón ballena, y el Cap. 4 de la película (24 ene)'),('25 ene','Día de la Mujer Hondureña','Historia especial'),('2–3 feb','Día de los Humedales y Virgen de Suyapa','Ciudad Blanca, Río Plátano, manatí'),('14 feb','Día del Amor y la Amistad','La orquídea y el pino'),('19 mar','Día del Padre en Honduras','Historia especial'),('21–28 mar','Semana Santa','Comayagua y las alfombras; rosquillas'),('12 abr','Llegada garífuna (1797)','Etnias de Honduras'),('23 abr','Día del Idioma Español y del Libro','Letras Secretas Ep. 2'),('mayo','Carnaval de La Ceiba','La Ceiba y Cayos Cochinos'),('junio','Feria Juniana','San Pedro Sula'),('20 jul','Día de Lempira','Lempira y Los lencas'),('1 ago','Día de los afrodescendientes de habla inglesa','Los isleños (volver a publicar)'),('1 sep','Día de la Bandera','La bandera'),('1–25 sep','Veda de la tortuga golfina','La tortuga golfina'),('10 sep','Día del Niño','Test catracho'),('15 sep','Independencia','Desfiles patrios e Independencia; himno, escudo, venado y guacamaya'),('3 oct','Natalicio de Morazán','Morazán')]
fechas=''.join(f'<tr><td class=f2><b>{a}</b></td><td>{b}</td><td>{c}</td></tr>' for a,b,c in FECHAS)
kpi=''.join(f'<span class=kpi style="background:{COL[k][1]}"><b>{cnt[k]}</b>{COL[k][2]}</span>' for k in COL)
H=f'''<!doctype html><html><head><meta charset=utf-8><style>
@page{{size:Letter;margin:14mm}}body{{font-family:"DejaVu Sans",Arial,sans-serif;color:#1d2433;font-size:10.5px}}
h1{{font-size:26px;margin:0;color:#14213d}}h2{{font-size:19px;color:#14213d;border-bottom:3px solid #F2B705;padding-bottom:4px;margin:0 0 8px}}
.pg{{page-break-before:always}}table{{width:100%;border-collapse:collapse}}td,th{{padding:5px 6px;border-bottom:1px solid #ddd;vertical-align:top;text-align:left}}
th{{background:#14213d;color:#fff;font-size:10px}}.f{{white-space:nowrap;width:52px}}.f2{{white-space:nowrap;width:95px}}.s{{width:120px;color:#555}}.n{{width:170px;color:#444;font-size:9.5px}}
.tag{{color:#fff;border-radius:8px;padding:1px 6px;font-size:8.5px;margin-right:4px}}.box{{background:#f6f7fb;border-radius:8px;padding:10px 12px;margin:10px 0}}
.kpi{{display:inline-block;width:13.2%;text-align:center;border-radius:8px;padding:7px 0;margin-right:1%;color:#fff;font-size:9px}}.kpi b{{font-size:18px;display:block}}
.libre{{color:#666;font-style:italic;margin-top:6px}}li{{margin:3px 0}}</style></head><body>
<h1>Honduras Secreta · Calendario de publicaciones</h1><p style="font-size:13px;margin:4px 0 12px">Videos animados de Colmillín · 22 de diciembre de 2026 al 4 de octubre de 2027 · Versión del 22 de diciembre de 2026</p>
<div>{kpi}</div>
<div class=box><b>Ritmo:</b><ul>
<li><b>Lunes, miércoles y viernes, 6:00 p. m.:</b> un video. Los episodios de 2 partes salen seguidos (por ejemplo, viernes y lunes) para que la gente espere la Parte 2.</li>
<li><b>Último domingo de cada mes, desde abril:</b> Letras Secretas, libros de autores hondureños. El primer episodio, «Prisión verde», ya está hecho y sale después de «El tren de las bananeras». Los demás están por producir.</li>
<li><b>Domingos del 3 de enero al 14 de marzo:</b> un capítulo de la película «El mapa de las guacamayas» en YouTube y Facebook (formato horizontal). El 14 de marzo sale la película completa.</li>
<li><b>Cada video lleva:</b> historia de avance el día anterior (9:30 a. m.), historia de estreno el mismo día y la miniatura como portada.</li>
<li><b>Del 23 de diciembre al 6 de enero:</b> las 30 imágenes de «Colmillín: Navidad catracha», 2 por día en historias o publicaciones.</li></ul></div>
<div class=box style="background:#E3F2FA"><b>Énfasis en Roatán (15 de enero al 1 de febrero):</b> Roatán Partes 1 a 3, Los isleños, Kevin y los garífunas, el tiburón ballena de Utila, y el domingo 24 el capítulo de la película que pasa en el arrecife. Antes, el 13 de enero, El fuerte de Omoa calienta la costa norte.</div>
<div class=box style="background:#FFF4E0"><b>Para revisar:</b><ul>
<li><b>Ya publicado:</b> Kevin y los mayas: Copán, Partes 1 y 2 (se quitó de la lista) y Navidad catracha 3 maneras (22 dic). <b>Ya programado:</b> El Año Viejo (31 dic).</li>
<li>En la carpeta «Videos Colmillin 2026» del Drive no encontré la Wanaragua ni los capítulos de la película. Están en el repositorio; súbelos antes de su fecha.</li>
<li>Desde finales de mayo quedan lunes, miércoles y viernes libres  para episodios nuevos, como Roatán Parte 4 con la comida isleña de Keila.</li>
<li>No incluí Trooko (Latin Grammy 2026) porque ya pasó la fecha, ni los videos que no son de Colmillín.</li></ul></div>
<h2 style="margin-top:14px">Fechas importantes consideradas</h2><table><tr><th>Fecha</th><th>Celebración</th><th>Cómo la usamos</th></tr>{fechas}</table>
{months}
<section class=pg><h2>Inventario revisado</h2>
<div class=box><b>Estrenos (diciembre 2026):</b> Navidad catracha 3 maneras · Wanaragua · Los isleños · Los lencas · Etnias de Honduras · Independencia · Desfiles patrios · Amapala · Valle de Ángeles · Moneda de Tegucigalpa · Tren de las bananeras · Guancasco · Test catracho #1 · Cueva de Susmay · Ciudad Blanca · Río Plátano P1–P2 · Canciones de mi infancia · Lago de Yojoa · Cuevas de Talgua · El sueñito de La Esperanza · Fuerte de Omoa: secretos · Roatán P1–P3 · Yoro P1–P2 · Hecho en Honduras Ep. 1 a 5 y Final Omoa (P1–P2 cada uno) · Película de 10 capítulos · 30 imágenes Navidad catracha.</div>
<div class=box><b>Clásicos (noviembre 2026):</b> Kevin y las estatuas (Garífunas, Lempira, Morazán) · ¿De qué vive mi ciudad? (Tegucigalpa, San Pedro Sula, Olancho, Choluteca) · Comayagua · La Ceiba · Sabores (Café de Marcala, Rosquillas, Baleada, Sopa de caracol) · Animales (Tiburón ballena, Manatí, Quetzal, Tortuga golfina) · Símbolos (Orquídea y pino, Himno, Bandera, Escudo, Venado y guacamaya) · La Encomienda · El Año Viejo.</div>
<div class=box><b>Letras Secretas:</b> Ep. 1 «Prisión verde» (carpeta «Letras Secretas» del Drive, con su miniatura).</div>
<div class=box><b>Total:</b> {len(P)} publicaciones con fecha y los días libres señalados en cada mes.</div>
</section></body></html>'''
open('cal2.html','w').write(H)
