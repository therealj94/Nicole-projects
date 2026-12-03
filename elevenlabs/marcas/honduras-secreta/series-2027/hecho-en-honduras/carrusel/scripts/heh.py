# Carrusel Hecho en Honduras -> heh.html (1080x1350 por slide)
from PIL import Image
import json, os
H='..'
def put(src,name,w=1080):
    im=Image.open(src).convert('RGB')
    if im.width>w: im=im.resize((w,int(im.height*w/im.width)),Image.LANCZOS)
    im.save(f'img/{name}.jpg',quality=88); return f'img/{name}.jpg'
A={ # animadas
 'a1':f'{H}/ep/sf/c7.png','a2':f'{H}/e2/sf/c5.png','a3':f'{H}/e3/sf/c6.png','a4':f'{H}/e4/sf/c5.png','a5':f'{H}/e5/sf/c5.png','a6':f'{H}/e6/sf/c5.png',
 'f1':f'{H}/ep/sf/d9.png','f2':f'{H}/e2/sf/d9.png','f3':f'{H}/e3/sf/d11.png','f4':f'{H}/e4/sf/d10.png','f5':f'{H}/e5/sf/d10.png','f6':f'{H}/e6/sf/d10.png',
 'b_sk':f'{H}/e5/sf/c9.png','b_ta':f'{H}/e5/sf/d1.png','b_pa':f'{H}/e5/sf/d11.png','mat':f'{H}/e6/sf/d1.png',
 'studio':'ref/studio.png','team':'ref/team.png','tnic':'ref/taller_nicole.png',
 'c1':f'{H}/ep/ref/cos_v.png','l1':f'{H}/ep/ref/cos_n.png'}
for i in range(2,7): A[f'c{i}']=f'{H}/e{i}/ref/cos_c.png'; A[f'l{i}']=f'{H}/e{i}/ref/cos_l.png'
P={k:put(v,k) for k,v in A.items()}
meta=json.load(open('real/meta.json'))
def real(n):
    m=meta[n]; return f'real/{n}.jpg', m.get('credit') or f'Foto: {m["artist"]} · {m["lic"]} · Wikimedia Commons'
css=open('car.css').read()
S=[]
def sec(body,cls=''): S.append(f'<section class="s {cls}">{body}<img class="logo" src="img/logo.png"></section>')
# 1 portada
grid=''.join(f'<img src="{P[f"f{i}"]}">' for i in (1,2,6))
sec(f'''<div class="cover-grid">{grid}</div><div class="cover-band"><div class="kick">DETRÁS DE LA SERIE</div>
<div class="big">Hecho en Honduras</div><div class="sub">6 lugares · 12 trajes de fantasía · 100% material reciclado</div><div class="swipe">Desliza 👉</div></div>''','cover')
# 2 la idea
sec(f'''<img class="hero" src="{P['tnic']}" style="height:900px"><div class="panel" style="top:900px">
<div class="kick dark">LA IDEA</div><div class="h">¿Y si los lugares de Honduras se convirtieran en trajes?</div>
<div class="txt">Camila y Lucía visitan un lugar de nuestro país, lo investigan y lo transforman en <b>trajes de fantasía</b> hechos con <b>material reciclado</b>.</div></div>''')
# 3-4 inspiración
EP=[('Ep. 1','Copán Ruinas','copan','a1','Alas de Copán · Guara de Fuego'),('Ep. 2','Erandique, Lempira','opalo','a2','Ópalo de Fuego · Chispita de Ópalo'),
    ('Ep. 3','La marimba','marimba','a3','Marimba Real · Baquetita'),('Ep. 4','Celaque, Lempira','celaque','a4','Dama de la Neblina · Gotita de Rocío'),
    ('Ep. 5','Pulhapanzak, Cortés','pulha','a5','Reina de la Cascada · Arcoíris de Bruma'),('Ep. 6','Fortaleza de Omoa, Cortés','omoa','a6','Guardiana de la Muralla · Piratita del Tesoro')]
for part,rows in ((1,EP[:3]),(2,EP[3:])):
    r=''
    for ep,lug,rk,ak,tr in rows:
        src,cred=real(rk) if rk in meta else ('','')
        r+=f'''<div class="row"><div class="lab"><span>{ep}</span> {lug}</div><div class="pair">
<figure><img src="{src}"><figcaption class="tag">REAL</figcaption><div class="cred">{cred}</div></figure>
<figure><img src="{P[ak]}"><figcaption class="tag anim">ANIMADO</figcaption></figure></div></div>'''
    sec(f'<div class="top"><div class="kick dark">LA INSPIRACIÓN · {part}/2</div><div class="h">Lugar real vs. versión animada</div></div><div class="rows">{r}</div>','light')
# 5 elementos
M=[('💿','CDs viejos','Ópalo de Fuego, Chispita de Ópalo, Arcoíris de Bruma'),('🪟','Cortinas viejas','Dama de la Neblina, Guardiana, Piratita'),
   ('📦','Cartón de cajas','Reina de la Cascada, Guardiana, Piratita'),('🧴','Botellas plásticas','Gotita de Rocío'),('🛍️','Bolsas plásticas','Reina de la Cascada'),
   ('🪙','Tapitas','Piratita del Tesoro de Plata'),('🪵','Madera de muebles viejos','Marimba Real'),('🧶','Lana que sobró','Baquetita'),('🧵','Retazos de tela','Alas de Copán, Guara de Fuego, Dama de la Neblina')]
li=''.join(f'<div class="mi"><i>{e}</i><div><b>{n}</b><br><span>{t}</span></div></div>' for e,n,t in M)
sec(f'''<img class="hero" src="{P['mat']}" style="height:600px;object-position:center 58%"><div class="panel" style="top:520px">
<div class="kick dark">LOS ELEMENTOS</div><div class="h" style="font-size:50px">♻️ Nada se compró: todo se reutilizó</div><div class="mats">{li}</div></div>''')
# 6 proceso
st=['Idea','Investigación con fuentes comprobables','Guion','Diseño de trajes','Voces','Animación','Montaje y música']
chips=''.join(f'<div class="chip"><i>{i+1}</i>{t}</div>' for i,t in enumerate(st))
sec(f'''<img class="hero" src="{P['studio']}" style="height:740px;object-position:center 20%"><div class="panel" style="top:700px">
<div class="kick dark">EL PROCESO CREATIVO</div><div class="h" style="font-size:46px">Nicole sueña la idea. Claudio la produce.<br>La guara se roba el show.</div><div class="chips">{chips}</div></div>''')
# 7 del boceto a la pasarela
tri=''.join(f'<figure class="tri"><img src="{P[k]}"><figcaption>{t}</figcaption></figure>' for k,t in (('b_sk','1 · Boceto'),('b_ta','2 · Taller'),('b_pa','3 · Pasarela')))
sec(f'''<div class="top"><div class="kick dark">DENTRO DE CADA EPISODIO</div><div class="h">Del boceto a la pasarela</div></div><div class="tris">{tri}</div>
<div class="foot">En cada episodio, Camila y Lucía <b>dibujan</b> su idea, la <b>construyen</b> en el taller con material reciclado y la <b>presentan</b> en una pasarela inspirada en el lugar.</div>''','light')
# 8-13 deconstrucción
D=[('Ep. 1 · Copán','Alas de Copán','Guara de Fuego',['Tocado de sol con plumas rojas, amarillas y azules','Capa que se abre como alas, con cinturón de guaras talladas'],['Tiara: una guara dorada en pleno vuelo','Falda de llamas: cientos de plumas en espiral'],'Todas las plumas son de <b>tela reciclada</b>'),
   ('Ep. 2 · Ópalo de Erandique','Ópalo de Fuego','Chispita de Ópalo',['Corpiño mosaico de <b>CDs viejos</b>','Corona de montañas con <b>cuentas recuperadas</b>'],['Estrellitas recortadas de <b>CDs</b>','Capa tornasol que cierra con una estrella'],'Todos los brillos son de <b>CDs reciclados</b>'),
   ('Ep. 3 · La marimba','Marimba Real','Baquetita',['Falda de teclas de <b>madera de muebles viejos</b>, que suena al caminar','Corona de baquetas como rayos de sol'],['Bolitas de colores: <b>pompones de lana</b> que sobró'],'Madera y lana <b>reutilizadas</b>'),
   ('Ep. 4 · Celaque','Dama de la Neblina','Gotita de Rocío',['Tul de <b>cortinas viejas</b>','Musgo y orquídeas de <b>retazos de tela</b>'],['Gotitas recortadas de <b>botellas plásticas</b>'],'Cortinas, telas y botellas <b>recicladas</b>'),
   ('Ep. 5 · Pulhapanzak','Reina de la Cascada','Arcoíris de Bruma',['Capa de <b>bolsas plásticas</b> cortadas en tiras','Roca del corpiño de <b>cartón</b>'],['Falda mosaico de <b>CDs viejos</b>: ¡con el sol hace arcoíris!'],'Bolsas, cartón y CDs <b>reciclados</b>'),
   ('Ep. 6 · Omoa','Guardiana de la Muralla','Piratita del Tesoro de Plata',['Corpiño de <b>cartón de cajas</b> pintado como coral y ladrillo','Falda de olas de <b>cortinas viejas</b>'],['Monedas de <b>tapitas</b>, sombrero de <b>cartón</b>','Capa de una <b>cortina vieja</b>'],'Cartón, cortinas y tapitas <b>recicladas</b>')]
for i,(ep,ct,lt,cp,lp,foot) in enumerate(D,1):
    def col(img,who,name,parts,n0):
        ps=''.join(f'<div class="pt"><i>{n0+j}</i><span>{p}</span></div>' for j,p in enumerate(parts))
        return f'<div class="col"><img src="{P[img]}"><div class="who">{who}</div><div class="nm">{name}</div>{ps}</div>'
    sec(f'''<div class="top"><div class="kick dark">DECONSTRUCCIÓN · {ep.upper()}</div></div><div class="cols">{col(f"c{i}","CAMILA",ct,cp,1)}{col(f"l{i}","LUCÍA",lt,lp,len(cp)+1)}</div>
<div class="foot2">♻️ {foot}</div>''','light')
# 14 cierre
sec(f'''<img class="hero" src="{P['team']}" style="height:930px;object-position:center 20%"><div class="panel" style="top:900px;text-align:center">
<div class="h" style="font-size:58px">¿Cuál traje fue tu favorito?</div><div class="txt" style="text-align:center">Cuéntanos en los comentarios 👇<br>Mira la serie completa en <b>Honduras Secreta</b></div></div>''')
open('heh.html','w').write(f'<!doctype html><html lang="es"><head><meta charset="utf-8"><style>{css}</style></head><body>{"".join(S)}</body></html>')
print(len(S),'slides')
