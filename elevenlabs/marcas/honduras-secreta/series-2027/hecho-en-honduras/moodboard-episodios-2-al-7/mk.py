EP=[
 (2,'Ópalo de Erandique','Ópalo de Fuego','Chispita de Ópalo',['#1b1a22','#7b3fe4','#2fbf8f','#ff7a1a','#e9e4ff'],['Basalto','Violeta','Verde ópalo','Fuego','Brillo'],
  'En <b>Erandique, Lempira</b>, el ópalo se encuentra dentro de roca volcánica y brilla con destellos de muchos colores.',
  'mosaico de <b>vidrio y CDs reciclados</b> que destellan como ópalo, organza reutilizada y corona de cuentas recuperadas.',
  'Bajo los reflectores, los trajes <b>cambian de color</b> con cada paso, igual que el ópalo.','EL ÓPALO','#fff3e8','#e8dcff'),
 (3,'La Marimba','Marimba Real','Baquetita',['#8a4b1f','#d79a4f','#e8384f','#ffd23f','#2f9bd6'],['Caoba','Miel','Rojo cinta','Amarillo','Azul'],
  'La marimba se toca y se quiere en toda Honduras: en ferias, fiestas y escuelas.',
  'teclas de <b>madera recuperada de muebles viejos</b>, cintas de <b>retazos de tela</b> y pompones de <b>lana sobrante</b>.',
  'Al caminar, las teclas suenan: <b>¡la pasarela se convierte en canción!</b>','LA MARIMBA','#fff4e0','#ffd6a8'),
 (4,'Bosque nublado de Celaque','Dama de la Neblina','Gotita de Rocío',['#dfe6e3','#8fb39a','#3f6b4a','#f2b8cf','#bfeee8'],['Neblina','Musgo','Bosque','Orquídea','Rocío'],
  'En el <b>Parque Nacional Montaña de Celaque</b> (creado en 1987) está el <b>Cerro Las Minas</b>, el punto más alto de Honduras, rodeado de bosque nublado.',
  'tul de <b>cortinas recicladas</b>, musgo y orquídeas de <b>retazos de tela</b> y gotas hechas de <b>botellas plásticas recicladas</b>.',
  'Al caminar, <b>sale neblina</b> de los trajes, como en el bosque.','BOSQUE NUBLADO','#f2f7f4','#cfe3d6'),
 (5,'Cascada de Pulhapanzak','Cascada Eterna','Arcoíris de Cascada',['#0e5fa8','#3fb6e0','#bfeaf5','#ffffff','#f7a8d8'],['Azul río','Turquesa','Espuma','Blanco','Arcoíris'],
  'La cascada de <b>Pulhapanzak</b>, en San Buenaventura, Cortés, cae unos <b>43 metros</b> desde el río Lindo, cerca del Lago de Yojoa.',
  'cola de <b>gasa reutilizada</b>, gotas brillantes de <b>botellas plásticas recicladas</b> y lentejuelas recuperadas.',
  'La cola larga se mueve <b>como agua cayendo</b> y con la luz aparece un <b>arcoíris</b>.','LA CASCADA','#effaff','#bfe6f5'),
 (6,'Junco de Santa Bárbara','Reina del Junco','Canastita',['#c99a4b','#e8c98a','#c8352e','#2f5fb8','#3f9a5a'],['Junco','Paja','Rojo','Azul','Verde'],
  'En <b>Santa Bárbara</b>, artesanas tejen el junco a mano para crear sombreros, canastas y mucho más.',
  '<b>sobrantes de junco</b> de talleres artesanales, flores de <b>tela reciclada</b> y tintes naturales.',
  'Un <b>homenaje a las artesanas</b> reales que tejen el junco.','EL JUNCO','#fff7e8','#f1d9a6'),
 (7,'Leyenda del Cadejo','Guardiana de la Noche','Cadejito Blanco',['#0d1640','#2a3a8c','#f5d66b','#ffffff','#9fd7ff'],['Noche','Índigo','Estrella','Cadejo','Brillo'],
  'Según la leyenda centroamericana, el <b>Cadejo blanco</b> cuida a quienes caminan de noche.',
  'terciopelo de <b>ropa reutilizada</b>, peluche de <b>juguetes reciclados</b> y estrellas de pintura que brilla en la oscuridad.',
  '<b>Se apagan las luces</b> y los trajes brillan en la oscuridad.','LA LEYENDA','#eef0ff','#c8cff5'),
]
H='''<!doctype html><html lang="es"><head><meta charset="utf-8"><style>
@font-face{font-family:M;src:url('Montserrat.ttf');font-weight:100 900}
@font-face{font-family:P;font-style:italic;src:url('PlayfairItalic.ttf');font-weight:400 900}
*{box-sizing:border-box;margin:0;padding:0}body{font-family:M;color:#2a1410;width:1920px}
.pg{width:1920px;height:1080px;position:relative;overflow:hidden}
.hd{position:absolute;left:70px;top:50px;width:860px}.hd .s{font:800 20px M;letter-spacing:7px;color:#c0392b}
.hd h1{font:italic 800 70px P;line-height:1.02;margin-top:8px}.hd .sub{font:500 23px M;margin-top:10px;color:#5b3a2a}
.ph{position:absolute;border-radius:22px;overflow:hidden;box-shadow:0 14px 40px rgba(90,30,10,.25);border:6px solid #fff}
.ph img{width:100%;height:100%;object-fit:cover;display:block}
.lab{position:absolute;background:#2a1410;color:#ffd640;font:800 15px M;letter-spacing:3px;padding:7px 14px;border-radius:30px}
.pal{position:absolute;display:flex;gap:14px}.pal div{width:80px;text-align:center;font:600 13px M}
.pal i{display:block;width:80px;height:80px;border-radius:50%;margin-bottom:6px;border:4px solid #fff;box-shadow:0 4px 10px rgba(0,0,0,.15)}
.note{position:absolute;font:500 19px M;line-height:1.45;color:#3a2218}.note b{color:#c0392b}.note u{text-decoration:none;font-weight:800;color:#2a1410}
.logo{position:absolute;right:55px;bottom:35px;width:200px}
.card{position:absolute;width:280px;height:440px;border-radius:18px;overflow:hidden;border:5px solid #fff;box-shadow:0 10px 30px rgba(0,0,0,.3)}
.card img{width:100%;height:100%;object-fit:cover;object-position:50% 25%}
.card span{position:absolute;left:0;right:0;bottom:0;padding:30px 12px 12px;background:linear-gradient(#0000,#000c);color:#fff;font:800 18px M;text-align:center}
.card span small{display:block;font:500 14px M;color:#ffd640}
</style></head><body>
<section class="pg" style="background:radial-gradient(circle at 50% 0,#2b1d5c,#120c2a)">
 <div class="hd" style="width:1780px;text-align:center"><div class="s" style="color:#ffd640">HECHO EN HONDURAS · TEMPORADA DE TRAJES · MOOD BOARD</div><h1 style="color:#fff">Episodios 2 al 7</h1><div class="sub" style="color:#d6d0ff">Camila (9) y Lucía (5) crean trajes de fantasía inspirados en tesoros de Honduras · ♻️ todos con materiales reciclados</div></div>
'''
for i,e in enumerate(EP):
    H+=f'<div class="card" style="left:{70+i*302}px;top:330px"><img src="all/img/e{e[0]}_c.jpg"><span><small>EPISODIO {e[0]}</small>{e[1]}</span></div>\n'
H+='''<div class="note" style="left:70px;top:820px;width:1780px;text-align:center;color:#e6e3ff;font-size:22px">Ep2 Ópalo · Ep3 Marimba · Ep4 Celaque · Ep5 Pulhapanzak · Ep6 Junco · Ep7 Cadejo<br>Look: animación 3D cálida, trajes de fantasía “wow”, vestidos largos y cerrados, proporciones de niñas.</div>
<img class="logo" src="img/logo.png" style="left:50%;right:auto;transform:translateX(-50%);bottom:40px;width:220px"></section>
'''
for n,t,c,l,pal,pn,dato,mat,truco,il,b1,b2 in EP:
    sw=''.join(f'<div><i style="background:{a}"></i>{b}</div>' for a,b in zip(pal,pn))
    H+=f'''<section class="pg" style="background:radial-gradient(circle at 80% 20%,{b1} 0,{b2} 100%)">
 <div class="hd"><div class="s">HECHO EN HONDURAS · EPISODIO {n} · MOOD BOARD</div><h1>{t}</h1><div class="sub">Traje de Camila: <b>{c}</b> · Traje de Lucía: <b>{l}</b></div></div>
 <div class="ph" style="left:70px;top:290px;width:430px;height:740px"><img src="all/img/e{n}_c.jpg"></div><div class="lab" style="left:90px;top:310px">CAMILA · {c.upper()}</div>
 <div class="ph" style="left:530px;top:290px;width:400px;height:740px"><img src="all/img/e{n}_l.jpg"></div><div class="lab" style="left:550px;top:310px">LUCÍA · {l.upper()}</div>
 <div class="ph" style="left:970px;top:50px;width:880px;height:440px"><img src="all/img/e{n}_i.jpg"></div><div class="lab" style="left:990px;top:70px">INSPIRACIÓN · {il}</div>
 <div class="pal" style="left:975px;top:525px">{sw}</div>
 <div class="note" style="left:975px;top:665px;width:620px"><u>🇭🇳 Dato real:</u> {dato}</div>
 <div class="note" style="left:975px;top:790px;width:620px"><u>♻️ Materiales reciclados:</u> {mat}</div>
 <div class="note" style="left:975px;top:915px;width:620px"><u>✨ El truco en la pasarela:</u> {truco}</div>
 <img class="logo" src="img/logo.png"></section>
'''
open('../mood_all.html','w').write(H+'</body></html>')
