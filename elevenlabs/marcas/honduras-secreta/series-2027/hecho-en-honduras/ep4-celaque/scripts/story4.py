# Historias Ep4 Celaque: arma e4st/ y story4.html
from PIL import Image
import os
os.makedirs('e4st', exist_ok=True)
m={'cover':'e4/sf/d10.png','h_agua':'e4/sf/c5.png','h_cerro':'e4/sf/c4.png','h_neblina':'e4/sf/c6.png','h_quetzal':'e4/sf/c7.png','c_hero':'e4/sf/d8.png','c_body':'e4/det_c_body.png','c_head':'e4/det_c_head.png','l_hero':'e4/sf/d9.png','l_detail':'e4/det_l.png'}
for k,v in m.items():
    im=Image.open(v).convert('RGB'); im=im.resize((1080,int(im.height*1080/im.width)),Image.LANCZOS); im.save(f'e4st/{k}.jpg',quality=90)
s=open('story2.html').read(); head=s[:s.index('<section')]
B='<div class="sh top"></div><div class="sh bot"></div>'
def full(img,k,t,p,pb=300,bh=900):
    return f'<section class="st"><img class="bg" src="e4st/{img}.jpg"><div class="sh top"></div><div class="sh bot" style="height:{bh}px"></div>\n <div class="k" style="top:90px">{k}</div><div class="t" style="top:150px">{t}</div>\n <div class="p" style="bottom:{pb}px">{p}</div>\n <img class="logo" src="img/logo.png"></section>\n'
def sq(img,k,t,p,pb=300,extra=''):
    return f'<section class="st"><img class="bg" src="e4st/{img}.jpg" style="height:1300px;top:160px">{B}\n <div class="k" style="top:90px">{k}</div><div class="t" style="top:150px">{t}</div>\n <div class="p" style="bottom:{pb}px">{p}</div>{extra}\n <img class="logo" src="img/logo.png"></section>\n'
S=['''<section class="st"><img class="bg" src="e4st/cover.jpg"><div class="sh top"></div><div class="sh bot" style="height:600px"></div>
 <div class="k" style="top:90px">HECHO EN HONDURAS · EP. 4</div>
 <div class="t" style="top:150px;font-size:86px">Dos trajes<br>de bosque nublado</div>
 <div class="p" style="top:360px;font-size:34px">La historia de Celaque y los secretos de los trajes 👇</div>
 <div class="p" style="bottom:170px;font-size:34px">Desliza para descubrir cada detalle</div>
 <img class="logo" src="img/logo.png" style="width:220px;bottom:50px"></section>
''',
full('h_agua','CELAQUE · 1','Caja de agua','Dicen que <b>Celaque</b> significa <b>“caja de agua”</b> en lengua lenca. De sus montañas nacen <b>ríos</b> que dan agua a muchos pueblos, como <b>Gracias</b>, en Lempira.'),
full('h_cerro','CELAQUE · 2','El techo de Honduras','Ahí está el <b>Cerro Las Minas</b>, el <b>punto más alto de Honduras</b>, a más de <b>2,800 metros</b>. Es <b>parque nacional desde 1987</b>, entre Lempira, Ocotepeque y Copán.'),
full('h_neblina','CELAQUE · 3','¿Por qué hay neblina?','Es un <b>bosque nublado</b>: las nubes chocan con la montaña y los árboles, el <b>musgo</b> y las plantas <b>atrapan sus gotitas</b>. ¡Así el bosque guarda agua!'),
full('h_quetzal','CELAQUE · 4','¿Quién vive ahí?','Ahí vive el <b>quetzal</b>. En el parque se han registrado unas <b>280 especies de aves</b>, y crecen <b>6 de las 7 especies de pino</b> de Honduras.'),
full('c_hero','TRAJE DE CAMILA','Dama de la Neblina','Un vestido de nubes que suelta neblina al caminar',pb=180,bh=600),
sq('c_body','DAMA DE LA NEBLINA · 1','Tul, musgo y orquídeas','<span class="n">1</span><br>El tul es de <b>cortinas viejas recicladas</b>, y el musgo y las orquídeas, de <b>retazos de tela</b>.'),
sq('c_head','DAMA DE LA NEBLINA · 2','La tiara del bosque','<span class="n">2</span><br>Ramitas, <b>orquídeas de tela</b> y un velo ligero, <b>como la neblina</b> entre los árboles.'),
full('l_hero','TRAJE DE LUCÍA','Gotita de Rocío','¡Un vestido lleno de gotitas que brillan como el rocío!',pb=180,bh=600),
sq('l_detail','GOTITA DE ROCÍO · 1','Las gotitas','<span class="n">1</span><br>Cada gotita está <b>recortada de botellas plásticas recicladas</b>, y brilla como el rocío del bosque.',pb=520,
   extra='\n <div class="p" style="bottom:300px;font-size:31px;color:#ffe9b0">♻️ Trajes hechos con <b>cortinas, telas y botellas recicladas</b></div>')]
open('story4.html','w').write(head+''.join(S)+'</body></html>')
