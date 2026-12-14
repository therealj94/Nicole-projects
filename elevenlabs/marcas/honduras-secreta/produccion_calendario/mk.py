import datetime as dt, html
D=lambda m,d: dt.date(2027,m,d)
DIAS=['Lun','Mar','Mié','Jue','Vie','Sáb','Dom']
MES={1:'Enero',2:'Febrero',3:'Marzo'}
# (fecha, video, serie, tipo, nota)
P=[
(D(1,1),'Saludo "Feliz 2027" de Colmillín (historia, sin video)','Especial','esp','Año Nuevo'),
(D(1,3),'Kevin y los mayas: Copán, Parte 1','Kevin y las estatuas','cla',''),
(D(1,4),'¿Qué tan catracho sos? Test #1','Cosas de hondureños','new','Arranque divertido del año'),
(D(1,6),'Las Cuevas de Talgua','Lugares fantásticos','new',''),
(D(1,8),'El secreto del Lago de Yojoa','Rutas secretas','new',''),
(D(1,10),'Tegucigalpa, Parte 1','¿De qué vive mi ciudad?','cla',''),
(D(1,11),'Canciones de mi infancia (Parinde, Indio Gualcinse)','Cosas de hondureños','new',''),
(D(1,13),'El fuerte de Omoa: secretos','Rutas secretas','new','Calienta la costa norte antes de Roatán'),
(D(1,15),'La barrera de coral en Roatán, Parte 1','Rutas secretas','roa','INICIO QUINCENA DE ROATÁN'),
(D(1,17),'El tiburón ballena, Parte 1','Animales secretos','roa','Islas de la Bahía'),
(D(1,18),'Roatán, Parte 2','Rutas secretas','roa',''),
(D(1,20),'Roatán, Parte 3','Rutas secretas','roa',''),
(D(1,22),'Etnias de Honduras','Hecho en Honduras','roa','Incluye a los afrodescendientes de habla inglesa de las Islas de la Bahía'),
(D(1,24),'El tiburón ballena, Parte 2','Animales secretos','roa',''),
(D(1,25),'Kevin y los garífunas, Parte 1','Kevin y las estatuas','roa','Día de la Mujer Hondureña: sumar historia especial'),
(D(1,27),'Kevin y los garífunas, Parte 2','Kevin y las estatuas','roa',''),
(D(1,29),'Roatán, Parte 4: comida isleña (si llega la info de Keila) o Roatán completo en un solo video','Rutas secretas','roa','Cierre de la quincena de Roatán'),
(D(1,31),'Sopa de caracol, Parte 1','Sabores de Honduras','roa','Sabor de la costa'),
(D(2,1),'Biosfera del Río Plátano, Parte 1','Lugares fantásticos','new','Semana de los humedales (2 de febrero)'),
(D(2,3),'El Guancasco, un pacto de paz','Cosas de hondureños','new','Día de la Virgen de Suyapa: semana de tradiciones'),
(D(2,5),'Biosfera del Río Plátano, Parte 2','Lugares fantásticos','new',''),
(D(2,7),'El manatí, Parte 1','Animales secretos','cla','Humedales'),
(D(2,8),'La ciudad escondida en la selva (Ciudad Blanca)','Lugares fantásticos','new',''),
(D(2,10),'Traje Guacamaya, Ep. 1 Parte 1','Hecho en Honduras','new',''),
(D(2,12),'Traje Guacamaya, Ep. 1 Parte 2','Hecho en Honduras','new',''),
(D(2,14),'La orquídea y el pino, Parte 1','Símbolos nacionales','cla','Día del Amor y la Amistad'),
(D(2,15),'La Cueva de Susmay','Lugares fantásticos','new',''),
(D(2,17),'Traje Marimba, Parte 1','Hecho en Honduras','new',''),
(D(2,19),'Traje Marimba, Parte 2','Hecho en Honduras','new',''),
(D(2,21),'Lempira y las artesanías, Parte 1','Kevin y las estatuas','cla','Día Internacional de la Lengua Materna'),
(D(2,22),'El tren de las bananeras','Cosas de hondureños','new',''),
(D(2,24),'Ópalo de Erandique, Parte 1','Hecho en Honduras','new',''),
(D(2,26),'Ópalo de Erandique, Parte 2','Hecho en Honduras','new',''),
(D(2,28),'Lempira y las artesanías, Parte 2','Kevin y las estatuas','cla',''),
(D(3,1),'La Moneda de Tegucigalpa','Cosas de hondureños','new',''),
(D(3,3),'El sueñito de La Esperanza','Rutas secretas','new','Día Mundial de la Vida Silvestre: sumar historia'),
(D(3,5),'Traje Pulhapanzak, Parte 1','Hecho en Honduras','new',''),
(D(3,7),'El quetzal, Parte 1','Animales secretos','cla','Semana de la vida silvestre'),
(D(3,8),'Traje Pulhapanzak, Parte 2','Hecho en Honduras','new','Día Internacional de la Mujer: sumar historia'),
(D(3,10),'El Cimarrón: Valle de Ángeles','Lugares fantásticos','new',''),
(D(3,12),'Traje Celaque, Parte 1','Hecho en Honduras','new',''),
(D(3,14),'El quetzal, Parte 2','Animales secretos','cla',''),
(D(3,15),'Traje Celaque, Parte 2','Hecho en Honduras','new',''),
(D(3,17),'Yoro: la lluvia de peces, Parte 1','Rutas secretas','new',''),
(D(3,19),'Yoro: la lluvia de peces, Parte 2','Rutas secretas','new','Día del Padre: sumar historia'),
(D(3,21),'La orquídea y el pino, Parte 2','Símbolos nacionales','cla','Día Internacional de los Bosques'),
(D(3,22),'Amapala: el volcán en el mar','Lugares fantásticos','new','Día Mundial del Agua'),
(D(3,24),'Comayagua: el reloj y las alfombras, Parte 1','Rutas secretas','cla','Semana Santa'),
(D(3,26),'Comayagua: el reloj y las alfombras, Parte 2','Rutas secretas','cla','Viernes Santo: alfombras de aserrín'),
(D(3,28),'Morazán y el sueño de Centroamérica, Parte 1','Kevin y las estatuas','cla','Domingo de Resurrección'),
(D(3,29),'Traje Fortaleza de Omoa, Parte 1','Hecho en Honduras','new',''),
(D(3,31),'Traje Fortaleza de Omoa, Parte 2','Hecho en Honduras','new','Cierre del trimestre'),
]
FECHAS=[('1 ene','Año Nuevo','Saludo de Colmillín'),('15–31 ene','Quincena de Roatán (pedido de Nicole)','Roatán P1–P3, tiburón ballena, garífunas, Etnias'),('25 ene','Día de la Mujer Hondureña','Historia especial'),('2 feb','Día Mundial de los Humedales','Río Plátano y manatí'),('3 feb','Día de la Virgen de Suyapa, patrona de Honduras','Semana de tradiciones: Guancasco'),('14 feb','Día del Amor y la Amistad','La orquídea y el pino'),('21 feb','Día Internacional de la Lengua Materna','Lempira; reforzar con Etnias'),('3 mar','Día Mundial de la Vida Silvestre','Quetzal'),('8 mar','Día Internacional de la Mujer','Historia especial'),('19 mar','Día del Padre en Honduras','Historia especial'),('21 mar','Día Internacional de los Bosques','La orquídea y el pino'),('22 mar','Día Mundial del Agua','Amapala'),('21–28 mar','Semana Santa (Viernes Santo 26, Domingo de Resurrección 28)','Comayagua y las alfombras')]
COL={'new':('#E8F4EA','#2E7D4F','Estreno'),'roa':('#E3F2FA','#1565A0','Roatán'),'cla':('#FFF4E0','#B26A00','Clásico'),'esp':('#F3E9F7','#7B3F99','Especial')}
def row(p):
    f,v,s,t,n=p; bg,fg,lab=COL[t]
    return f'<tr style="background:{bg}"><td class=f><b>{DIAS[f.weekday()]} {f.day}</b></td><td><span class=tag style="background:{fg}">{lab}</span> {html.escape(v)}</td><td class=s>{html.escape(s)}</td><td class=n>{html.escape(n)}</td></tr>'
months=''
for m in (1,2,3):
    rows=''.join(row(p) for p in P if p[0].month==m)
    months+=f'<section class=pg><h2>{MES[m]} 2027</h2><table><tr><th>Día</th><th>Publicación</th><th>Serie</th><th>Motivo / nota</th></tr>{rows}</table></section>'
cnt={k:sum(1 for p in P if p[3]==k) for k in COL}
fechas=''.join(f'<tr><td class=f><b>{a}</b></td><td>{b}</td><td>{c}</td></tr>' for a,b,c in FECHAS)
H=f'''<!doctype html><html><head><meta charset=utf-8><style>
@page{{size:Letter;margin:14mm}}body{{font-family:"DejaVu Sans",Arial,sans-serif;color:#1d2433;font-size:10.5px}}
h1{{font-size:28px;margin:0;color:#14213d}}h2{{font-size:19px;color:#14213d;border-bottom:3px solid #F2B705;padding-bottom:4px;margin:0 0 8px}}
.pg{{page-break-before:always}}table{{width:100%;border-collapse:collapse}}td,th{{padding:5px 6px;border-bottom:1px solid #ddd;vertical-align:top;text-align:left}}
th{{background:#14213d;color:#fff;font-size:10px}}.f{{white-space:nowrap;width:52px}}.s{{width:120px;color:#555}}.n{{width:170px;color:#444;font-size:9.5px}}
.tag{{color:#fff;border-radius:8px;padding:1px 6px;font-size:8.5px;margin-right:4px}}.box{{background:#f6f7fb;border-radius:8px;padding:10px 12px;margin:10px 0}}
.kpi{{display:inline-block;width:23%;text-align:center;border-radius:8px;padding:8px 0;margin-right:1%;color:#fff}}.kpi b{{font-size:20px;display:block}}
li{{margin:3px 0}}</style></head><body>
<h1>Honduras Secreta · Calendario de publicaciones</h1><p style="font-size:13px;margin:4px 0 12px">Propuesta enero – marzo 2027 · Contenido animado de Colmillín</p>
<div><span class=kpi style="background:#2E7D4F"><b>{cnt['new']}</b>Estrenos</span><span class=kpi style="background:#1565A0"><b>{cnt['roa']}</b>Quincena de Roatán</span><span class=kpi style="background:#B26A00"><b>{cnt['cla']}</b>Clásicos</span><span class=kpi style="background:#7B3F99"><b>{cnt['esp']}</b>Especiales</span></div>
<div class=box><b>Ritmo propuesto:</b> 4 publicaciones por semana.<ul>
<li><b>Lunes, miércoles y viernes:</b> estrenos de los videos más nuevos (diciembre 2026). Los episodios de 2 partes salen con 2 días de diferencia para que la gente espere la Parte 2.</li>
<li><b>Domingo:</b> "Clásico de Colmillín", videos de las series de noviembre (animales, sabores, símbolos, ciudades, Kevin y las estatuas).</li>
<li><b>Horario sugerido:</b> 6:00 a 8:00 p. m. (hora de Honduras), cuando las familias están en casa.</li>
<li><b>Cada estreno lleva:</b> historia de avance el día anterior, historia de estreno el mismo día, y la miniatura como portada.</li></ul></div>
<div class=box style="background:#E3F2FA"><b>Énfasis en Roatán (15 al 31 de enero):</b> 10 publicaciones seguidas sobre las Islas de la Bahía y la costa: las 3 partes de Roatán, el tiburón ballena, los garífunas, Etnias de Honduras y la sopa de caracol. Cierra el 29 de enero con la Parte 4 de comida isleña si Keila manda la información a tiempo. Si no, ese día va un video de Roatán completo (Partes 1 a 3 juntas) para YouTube y Facebook.</div>
<div class=box style="background:#FFF4E0"><b>Por confirmar:</b><ul>
<li>Los "Clásicos" son videos de noviembre. Si alguno ya se publicó en 2026, se cambia por otro de la misma carpeta (sabores, ciudades, símbolos) o por un recorte corto.</li>
<li>Los días especiales sin video (25 de enero, 8 de marzo, 19 de marzo) llevan historia o carrusel con Colmillín.</li>
<li>No se incluyen La Encomienda ni El año viejo, porque son de temporada (diciembre).</li></ul></div>
<h2 style="margin-top:14px">Fechas importantes consideradas</h2><table><tr><th>Fecha</th><th>Celebración</th><th>Cómo la usamos</th></tr>{fechas}</table>
{months}
<section class=pg><h2>Inventario usado (según la carpeta "Videos Colmillin 2026")</h2>
<div class=box><b>Estrenos (videos de diciembre):</b> Test catracho #1 · Canciones de mi infancia · Cuevas de Talgua · Lago de Yojoa · Fuerte de Omoa: secretos · Roatán P1–P3 · Etnias de Honduras · Río Plátano P1–P2 · Ciudad Blanca · Cueva de Susmay · Guancasco · Tren de las bananeras · Moneda de Tegucigalpa · Valle de Ángeles · Amapala · El sueñito de La Esperanza · Yoro P1–P2 · Hecho en Honduras: Guacamaya, Marimba, Ópalo, Pulhapanzak, Celaque y Omoa (P1–P2 cada uno).</div>
<div class=box><b>Clásicos (videos de noviembre):</b> Kevin y los mayas · Kevin y los garífunas · Lempira · Morazán · Tegucigalpa · Tiburón ballena · Manatí · Quetzal · Sopa de caracol · La orquídea y el pino · Comayagua.</div>
<div class=box><b>Quedan en reserva para abril en adelante:</b> El himno · El escudo · La bandera · El venado y la guacamaya · Tortuga golfina · Rosquillas · Café de Marcala · La baleada · San Pedro Sula · Choluteca · Olancho · Carnaval de La Ceiba (ideal para mayo) · Tegucigalpa P2 · Kevin y los mayas P2 · Morazán P2 · Sopa de caracol P2 · Manatí P2.</div>
</section></body></html>'''
open('cal.html','w').write(H)
print(len(P), cnt)
