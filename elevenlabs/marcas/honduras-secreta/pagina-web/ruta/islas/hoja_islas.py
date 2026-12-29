# Arma cuadros_islas.jpg a partir de cuadros/. Uso: python3 hoja_islas.py
import os
from PIL import Image,ImageDraw,ImageFont
D=os.path.dirname(os.path.abspath(__file__))+'/'
F='/usr/share/fonts/opentype/inter/Inter-%s.otf'
f=lambda n,s:ImageFont.truetype(F%n,s)
S=[('LA OLLA VACÍA · entrada común',[('a1','Don Guazalo quiere pedir perdón cocinando, pero la olla de su mamá está vacía.')]),
('1 · PUNTA GORDA · El tambor que guía (cayuco)',[
('pgc1','Entrada: el abuelo Fermín dejó de tocar y el gris viene entrando por el mar.'),
('pg1','Tramo 1: la orilla de Punta Gorda al caer la tarde, con los cayucos en la arena.'),
('pg2','Tramo 2: la laguna después del sol, donde la bruma confunde el camino.'),
('pgc2','Misión: cada golpe del tambor abre una onda de luz y los cayucos te siguen.'),
('pg3','Tramo 3: la fogata y las casas encendidas marcan la llegada.'),
('pgc3','Cierre: Yeyo toca, el abuelo cuenta y Don Guazalo recibe el coco.')]),
('2 · WEST END · Que nadie tire el ancla (tabla)',[
('wec1','Entrada: Samuel va a soltar el ancla y Colmillín lo frena, porque abajo hay coral vivo.'),
('we1','Tramo 1: la bahía de Half Moon Bay, clara y tranquila.'),
('we2','Tramo 2: el canal de arena entre los corales, que se miran pero no se tocan.'),
('we3','Tramo 3: el borde del arrecife, donde lo celeste se vuelve azul hondo.'),
('wec2','Misión cumplida: la goleta queda amarrada a la boya y el coral sigue entero.'),
('wec3','Cierre: Samuel mira el arrecife y Don Guazalo se amarró solito.')]),
('3 · UTILA · Las manchas de Old Tom (lancha y buceo)',[
('utc1','Entrada: la capitana Nora enseña su cuaderno, donde cada tiburón ballena tiene su dibujo.'),
('ut1','Tramo 1: el canal del manglar, con sol entre las ramas.'),
('ut2','Tramo 2: la salida del manglar al mar abierto.'),
('ut3','Tramo 3: el azul abierto, dos metros bajo la superficie.'),
('utc2','Misión: el Olvido le borró las manchas; juntá las luces sin acercarte ni atravesarte.'),
('utc3','Cierre: Nora lo reconoce por sus manchas, de lejos y sin tocarlo.')]),
('4 · GUANAJA · Las semillas guardadas (vuelo)',[
('guc1','Entrada: Mr. Wes guarda un frasco de semillas y una historia que le cuesta contar.'),
('gu1','Tramo 1: el pueblo de Bonacca, con sus casas sobre el agua.'),
('gu2','Tramo 2: las lomas de pino, con claros que esperan semilla.'),
('guc2','Misión: donde caen las semillas, el cerro recupera el color.'),
('gu3','Tramo 3: la quebrada, la cascada y el cayo encendido al fondo.'),
('guc3','Cierre: Mr. Wes siembra un pino y por fin cuenta que volvieron a sembrar.')]),
('LA OLLA LLENA · cierre común en Oak Ridge',[
('z1','Todos comen y cuentan en el muelle, y el gris no encuentra ningún silencio por donde entrar.'),
('z2','Don Guazalo llama a comer y en su propia voz reconoce la de su mamá.')])]
W,H,G,M=460,818,30,40
PW=M*2+W*3+G*2
bg,oro,cl,su=(14,24,26),(232,186,92),(240,238,230),(168,184,184)
def envuelve(d,t,fo,w):
    L=[];l=''
    for p in t.split():
        n=(l+' '+p).strip()
        if d.textlength(n,font=fo)<=w: l=n
        else: L.append(l);l=p
    return L+[l]
im=Image.new('RGB',(PW,14000),bg);d=ImageDraw.Draw(im);y=M
d.text((M,y),'ISLAS DE LA BAHÍA · cuadros aprobados',font=f('Bold',46),fill=cl);y+=64
d.text((M,y),'Logos corregidos y tiburón ballena del 19 bajo el agua. Los tramos van sin gente: son el fondo de la carrera.',font=f('Regular',25),fill=su);y+=66
n=0;fc=f('Regular',25)
for t,L in S:
    d.line((M,y,PW-M,y),fill=(48,66,68),width=2);y+=22
    d.text((M,y),t,font=f('Bold',34),fill=oro);y+=60
    for i in range(0,len(L),3):
        alto=0
        for j,(k,c) in enumerate(L[i:i+3]):
            n+=1;x=M+j*(W+G)
            im.paste(Image.open(D+'cuadros/'+k+'.jpg').resize((W,H),1),(x,y))
            d.rounded_rectangle((x+12,y+12,x+70,y+58),12,fill=bg);d.text((x+41,y+35),str(n),font=f('Bold',28),fill=oro,anchor='mm')
            ls=envuelve(d,c,fc,W)
            for q,l in enumerate(ls): d.text((x,y+H+12+q*32),l,font=fc,fill=cl)
            alto=max(alto,len(ls)*32)
        y+=H+alto+42
d.line((M,y,PW-M,y),fill=(48,66,68),width=2);y+=22
d.text((M,y),'PERSONAJES NUEVOS',font=f('Bold',34),fill=oro);y+=60
w=(PW-2*M-G)//2;h=w*9//16
for j,(k,c) in enumerate([('ficha_nora','A · Capitana Nora, lanchera de Utila.'),('ficha_wes','B · Mr. Wes, vecino mayor de Bonacca.')]):
    x=M+j*(w+G);im.paste(Image.open(D+'cuadros/'+k+'.jpg').resize((w,h),1),(x,y));d.text((x,y+h+12),c,font=fc,fill=cl)
y+=h+70
im.crop((0,0,PW,y)).save(D+'cuadros_islas.jpg',quality=86,optimize=True);print(PW,y,n)
# en dos partes, para verla en el teléfono
im=Image.open(D+'cuadros_islas.jpg');im.crop((0,0,PW,5184)).save(D+'cuadros_islas_1.jpg',quality=86);im.crop((0,5184,PW,y)).save(D+'cuadros_islas_2.jpg',quality=86)
