# Historias Ep4 Celaque: arma e5st/ y story4.html
from PIL import Image
import os
os.makedirs('e5st', exist_ok=True)
m={'cover':'e5/sf/d10.png','h_altura':'e5/sf/c5.png','h_nombre':'e5/ref/pulha.png','h_detras':'e5/sf/c7.png','h_canopy':'e5/ref/canopy.png','c_hero':'e5/sf/d8.png','c_body':'e5/det_c_body.png','c_head':'e5/det_c_head.png','l_hero':'e5/sf/d9.png','l_detail':'e5/det_l.png'}
for k,v in m.items():
    im=Image.open(v).convert('RGB'); im=im.resize((1080,int(im.height*1080/im.width)),Image.LANCZOS); im.save(f'e5st/{k}.jpg',quality=90)
s=open('story2.html').read(); head=s[:s.index('<section')]
B='<div class="sh top"></div><div class="sh bot"></div>'
def full(img,k,t,p,pb=300,bh=900):
    return f'<section class="st"><img class="bg" src="e5st/{img}.jpg"><div class="sh top"></div><div class="sh bot" style="height:{bh}px"></div>\n <div class="k" style="top:90px">{k}</div><div class="t" style="top:150px">{t}</div>\n <div class="p" style="bottom:{pb}px">{p}</div>\n <img class="logo" src="img/logo.png"></section>\n'
def sq(img,k,t,p,pb=300,extra=''):
    return f'<section class="st"><img class="bg" src="e5st/{img}.jpg" style="height:1300px;top:160px">{B}\n <div class="k" style="top:90px">{k}</div><div class="t" style="top:150px">{t}</div>\n <div class="p" style="bottom:{pb}px">{p}</div>{extra}\n <img class="logo" src="img/logo.png"></section>\n'
S=['''<section class="st"><img class="bg" src="e5st/cover.jpg"><div class="sh top"></div><div class="sh bot" style="height:600px"></div>
 <div class="k" style="top:90px">HECHO EN HONDURAS · EP. 5</div>
 <div class="t" style="top:150px;font-size:86px">Dos trajes<br>de cascada</div>
 <div class="p" style="top:360px;font-size:34px">La historia de Pulhapanzak y los secretos de los trajes 👇</div>
 <div class="p" style="bottom:170px;font-size:34px">Desliza para descubrir cada detalle</div>
 <img class="logo" src="img/logo.png" style="width:220px;bottom:50px"></section>
''',
full('h_altura','PULHAPANZAK · 1','¡Altísima!','La cascada de <b>Pulhapanzak</b> mide unos <b>43 metros</b>: ¡casi como un <b>edificio de 14 pisos</b>! El agua cae como una <b>cortina blanca</b>.'),
full('h_nombre','PULHAPANZAK · 2','Agua blanca','Está en <b>Cortés</b>, cerca del <b>Lago de Yojoa</b>. Dicen que su nombre significa <b>“agua blanca”</b>, y su agua cae sobre el <b>Río Lindo</b>.'),
full('h_detras','PULHAPANZAK · 3','Detrás de la cascada','Con un <b>guía</b>, se puede <b>caminar por detrás</b> de la cortina de agua. Cuando el agua choca abajo hace <b>brisa</b>, ¡y con el sol aparece el <b>arcoíris</b>!'),
full('h_canopy','PULHAPANZAK · 4','¡Volar sobre el agua!','También hay <b>canopy</b> para cruzar sobre la cascada. Pero recuerda: <b>primero casco y arnés</b>. ¡La seguridad va primero!'),
full('c_hero','TRAJE DE CAMILA','Reina de la Cascada','Una capa que cae como agua desde el canopy',pb=180,bh=600),
sq('c_body','REINA DE LA CASCADA · 1','Capa de agua y roca','<span class="n">1</span><br>La capa es de <b>bolsas plásticas recicladas</b> cortadas en tiras, y la roca del corpiño, de <b>cartón</b>.'),
sq('c_head','REINA DE LA CASCADA · 2','La corona de la cascada','<span class="n">2</span><br>Una corona como el <b>borde del acantilado</b>, con tiritas que caen <b>como el agua</b>.'),
full('l_hero','TRAJE DE LUCÍA','Arcoíris de Bruma','¡Un vestido que hace arcoíris de verdad con el sol!',pb=180,bh=600),
sq('l_detail','ARCOÍRIS DE BRUMA · 1','Discos que brillan','<span class="n">1</span><br>Su falda es un mosaico de <b>CDs viejos reciclados</b>: con el sol, ¡hacen <b>arcoíris</b> de verdad!',pb=520,
   extra='\n <div class="p" style="bottom:300px;font-size:31px;color:#ffe9b0">♻️ Trajes hechos con <b>bolsas, cartón y CDs reciclados</b></div>')]
open('story5.html','w').write(head+''.join(S)+'</body></html>')
