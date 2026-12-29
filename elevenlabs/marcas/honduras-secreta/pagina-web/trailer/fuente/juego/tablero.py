#!/usr/bin/env python3
"""Corrige el logo del cuadro 2 y arma el tablero para aprobar. uso: tablero.py CARPETA (con t1..t5.jpg)"""
import sys,os,cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
A=os.path.dirname(os.path.abspath(__file__));T=sys.argv[1]
L=cv2.imread(A+'/../../../borrador/img/logo.png',-1).astype(np.float32)/255; im=cv2.imread(T+'/t2.jpg').astype(np.float32)/255
q=lambda p:np.float32([[970+x/8,1065+y/8] for x,y in p])
Q=q([(200,292),(678,195),(672,428),(178,502)]); h,w=im.shape[:2]
m=np.zeros((h,w),np.float32);cv2.fillConvexPoly(m,(Q*16).astype(int),1,cv2.LINE_AA,4);m=cv2.GaussianBlur(m,(0,0),.7)[...,None]
im=im*(1-m)+np.float32([.80,.845,.86])*m
H,W=L.shape[:2];s=np.float32([[-.05*W,-.12*H],[1.05*W,-.12*H],[1.05*W,1.12*H],[-.05*W,1.12*H]]);M=cv2.getPerspectiveTransform(s,Q)
B=cv2.GaussianBlur(np.dstack([L[...,:3]*L[...,3:],L[...,3]]),(0,0),3);O=cv2.warpPerspective(B,M,(w,h),flags=cv2.INTER_AREA)
im=im*(1-O[...,3:])+O[...,:3]*.93; cv2.imwrite(A+'/cuadros/2_persecucion.jpg',(im.clip(0,1)*255).astype(np.uint8),[1,93])
N={1:'1_tiburon',3:'3_mototaxi',4:'4_ola',5:'5_roatan'}
for k,n in N.items(): Image.open(f'{T}/t{k}.jpg').convert('RGB').save(f'{A}/cuadros/{n}.jpg',quality=93)
N[2]='2_persecucion'
F=lambda s,b='Bold':ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{b}.otf',s)
C=[('El salto','El tiburón le pasa por encima en cámara lenta.'),('La persecución','Colmillín va detrás de Don Guazalo y su olla.'),('Copán en el aire','El gris viene pisándole las llantas.'),('La ola del Olvido','Le va quitando el color al mar.'),('Roatán','Todo vuelve a tener color. Aquí va el sorteo.')]
G=['0–6 s  Casi silencio. La abuela y Junior con el celular. Colmillín: «Cuando dejamos de contar nuestras historias, los lugares pierden el color.»',
'6–11 s  Oak Ridge, Copán y La Mosquitia se ponen grises, uno tras otro.',
'11–14 s  GOLPE. El Corazón de Jade se quiebra en seis. Título: «SEIS PEDAZOS».',
'14–22 s  Oak Ridge: la persecución (2) y juego real en tabla. Don Guazalo: «¡La olla de mi mamá no!»',
'22–30 s  Copán: el mototaxi vuela sobre los girasoles (3) y juego real. «…Papi me va a matar.»',
'30–38 s  La Mosquitia: rápidos en pipante y juego real. Sube todo: tiburón en cámara lenta (1), la ola (4). CORTE.',
'38–45 s  Silencio. Nely abraza a Apawsa: «No era que no quería oírla. Era que sí.»',
'45–53 s  Colmillín sobre Roatán (5): «Y jugando podés encontrar boletos para el sorteo de un viaje a Roatán.»',
'53–56 s  Logo oficial. «Colmillín: Ruta Catracha». hondurassecreta.online. Próximamente.',
'           Chico: Sorteo 30 de enero de 2027. Gratis, sin compra. Aplican bases.',
'56–58 s  Remate. Don Guazalo, abrazado a la olla, bien serio: «…¿Y mi olla también puede ir?»']
w,h,g=520,924,24;X=5*w+6*g;fg=(244,240,232);o=Image.new('RGB',(X,2000),(14,18,24));d=ImageDraw.Draw(o)
d.text((g,26),'COLMILLÍN: RUTA CATRACHA — tráiler, 5 cuadros nuevos',font=F(52,'ExtraBold'),fill=fg);d.text((g,96),'Son cuadros fijos para aprobar. Todo lo demás sale de escenas ya aprobadas y de capturas reales del juego.',font=F(30,'Medium'),fill=(170,182,192))
for i in range(5):
    x=g+i*(w+g);o.paste(Image.open(f'{A}/cuadros/{N[i+1]}.jpg').resize((w,h),Image.LANCZOS),(x,160));d.ellipse((x+16,176,x+92,252),fill=(245,178,40));d.text((x+54,214),str(i+1),font=F(46,'ExtraBold'),fill=(14,18,24),anchor='mm')
    d.text((x,1100),C[i][0],font=F(34),fill=fg)
    t=C[i][1].split();l='';y=1146
    for p in t+[None]:
        if p is None or d.textlength(l+' '+p,font=F(26,'Medium'))>w: d.text((x,y),l,font=F(26,'Medium'),fill=(190,200,208));y+=34;l=p or ''
        else: l=(l+' '+p).strip()
y=1260;d.text((g,y),'GUION · 58 segundos',font=F(38,'ExtraBold'),fill=(245,178,40));y+=62
for s in G:
    if s[0]!=' ': a,b=s.split('  ',1);d.text((g,y),a,font=F(30),fill=(120,214,190))
    else: b=s.strip()
    d.text((g+190,y),b,font=F(30,'Medium'),fill=fg);assert g+190+d.textlength(b,font=F(30,'Medium'))<X,b;y+=54
o.crop((0,0,X,y+20)).save(A+'/../../Trailer_juego_tablero.jpg',quality=88);print(o.size,y)
