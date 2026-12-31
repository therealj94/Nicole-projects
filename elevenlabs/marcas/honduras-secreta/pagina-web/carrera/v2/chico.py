"""Versiones sencillas (un cuarto de tamaño) que se ven mientras baja la hoja completa. python3 chico.py carpeta_hojas_de_carrera"""
import sys,os
from PIL import Image
S=sys.argv[1]+'/';O='../../borrador/img/carrera/v2/chico/';F='../../borrador/img/carrera/foto/';os.makedirs(O,exist_ok=True);T=0
def uno(src,n,k,q):
    global T;i=Image.open(src);i=i.resize((max(4,round(i.width/k/4)*4),max(4,round(i.height/k/4)*4)),Image.LANCZOS)
    i.save(O+n+'.webp',quality=q,alpha_quality=70,method=6);z=os.path.getsize(O+n+'.webp');T+=z;print(n,i.size,z)
for n in('selva','playa','calle'):uno(S+n+'.webp',n,4,62)
for n in('cafetal','merca','pano'):uno('cosas/'+n+'.webp',n,4,62)
for n in('lodo','arena','roca','tabla'):uno(S+f's_{n}.webp','s_'+n,4,60);uno(S+f's_{n}_n.webp','s_'+n+'_n',4,60)
for n in('tierra','grama'):uno(f'cosas/s_{n}.webp','s_'+n,4,60);uno(f'cosas/s_{n}_n.webp','s_'+n+'_n',4,60)
for n in('caja','llanta','platano'):uno(F+f'obj_{n}.webp','obj_'+n,4,60)
for n in('adoquin','losa'):uno(f'cosas/s_{n}_n.webp','s_'+n+'_n',4,60)
for n in('guazalo','camila','lucia','apawsa','dulce','beto','kevin'):uno(F+f'veh_{n}.webp','veh_'+n,2,58)
print('total',T)
