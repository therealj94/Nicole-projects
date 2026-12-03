# Historias Final Omoa: arma e6st/ y story6.html
from PIL import Image
import os
os.makedirs('e6st', exist_ok=True)
m={'cover':'e6/sf/d10.png','h_fuerte':'e6/ref/fort.png','h_coral':'e6/sf/c6.png','h_manos':'e6/sf/c7.png','h_1779':'e6/ref/muralla.png','c_hero':'e6/sf/d8.png','c_body':'e6/det_c_body.png','c_head':'e6/det_c_head.png','l_hero':'e6/sf/d9.png','l_detail':'e6/det_l.png'}
for k,v in m.items():
    im=Image.open(v).convert('RGB'); im=im.resize((1080,int(im.height*1080/im.width)),Image.LANCZOS); im.save(f'e6st/{k}.jpg',quality=90)
s=open('story2.html').read(); head=s[:s.index('<section')]
B='<div class="sh top"></div><div class="sh bot"></div>'
def full(img,k,t,p,pb=300,bh=900):
    return f'<section class="st"><img class="bg" src="e6st/{img}.jpg"><div class="sh top"></div><div class="sh bot" style="height:{bh}px"></div>\n <div class="k" style="top:90px">{k}</div><div class="t" style="top:150px">{t}</div>\n <div class="p" style="bottom:{pb}px">{p}</div>\n <img class="logo" src="img/logo.png"></section>\n'
def sq(img,k,t,p,pb=300,extra=''):
    return f'<section class="st"><img class="bg" src="e6st/{img}.jpg" style="height:1300px;top:160px">{B}\n <div class="k" style="top:90px">{k}</div><div class="t" style="top:150px">{t}</div>\n <div class="p" style="bottom:{pb}px">{p}</div>{extra}\n <img class="logo" src="img/logo.png"></section>\n'
S=['''<section class="st"><img class="bg" src="e6st/cover.jpg"><div class="sh top"></div><div class="sh bot" style="height:600px"></div>
 <div class="k" style="top:90px">HECHO EN HONDURAS · EPISODIO FINAL</div>
 <div class="t" style="top:150px;font-size:80px">Guardiana<br>y Piratita</div>
 <div class="p" style="top:360px;font-size:34px">La historia del Fuerte de Omoa y los secretos de los trajes 👇</div>
 <div class="p" style="bottom:170px;font-size:34px">Desliza para descubrir cada detalle</div>
 <img class="logo" src="img/logo.png" style="width:220px;bottom:50px"></section>
''',
full('h_fuerte','OMOA · 1','Un fuerte frente al mar','La <b>Fortaleza de San Fernando de Omoa</b> está en <b>Cortés</b>, junto al <b>mar Caribe</b>. España la construyó para defenderse de <b>piratas</b> y ataques ingleses, y para proteger los envíos de <b>plata</b>.'),
full('h_coral','OMOA · 2','Muros de coral','Se terminó en <b>1775</b>. Sus muros son de <b>ladrillo y piedra de coral</b>. ¡Y dicen que es la <b>fortaleza más grande de Centroamérica</b>!'),
full('h_manos','OMOA · 3','Muchas manos','La levantaron <b>trabajadores indígenas</b> y <b>personas africanas esclavizadas</b>. Hoy las <b>recordamos con respeto</b>: también son parte de nuestra historia.'),
full('h_1779','OMOA · 4','Un tesoro que cuidar','En <b>1779</b> los ingleses la tomaron, ¡pero ese mismo año volvió a manos de <b>España</b>! Hoy es <b>Monumento Nacional</b>. ¡Hay que cuidarla!'),
full('c_hero','TRAJE DE CAMILA','Guardiana de la Muralla','Una muralla de coral con un mar de olas',pb=180,bh=600),
sq('c_body','GUARDIANA DE LA MURALLA · 1','Muralla y olas','<span class="n">1</span><br>El corpiño es de <b>cartón de cajas recicladas</b> pintado como <b>coral y ladrillo</b>, y la falda de olas, de <b>cortinas viejas</b>.'),
sq('c_head','GUARDIANA DE LA MURALLA · 2','La corona del fuerte','<span class="n">2</span><br>Una corona como las <b>torres del fuerte</b>, con una <b>torrecita</b> y su farolito encendido.'),
full('l_hero','TRAJE DE LUCÍA','Piratita del Tesoro de Plata','¡Una pirata buena que encontró el tesoro!',pb=180,bh=600),
sq('l_detail','PIRATITA DEL TESORO DE PLATA · 1','Monedas de tapitas','<span class="n">1</span><br>Sus monedas de plata son <b>tapitas recicladas</b>, su sombrero es de <b>cartón</b> y su capa, una <b>cortina vieja</b> azul como el Caribe.',pb=520,
   extra='\n <div class="p" style="bottom:300px;font-size:31px;color:#ffe9b0">♻️ Trajes hechos con <b>cartón, cortinas viejas y tapitas recicladas</b></div>')]
open('story6.html','w').write(head+''.join(S)+'</body></html>')
