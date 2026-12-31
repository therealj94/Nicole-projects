"""Lleva los vehículos 3D de Modelos (veh/) a borrador/ y les conecta el giro real del juego (e.lat, e.rue). python3 conecta.py"""
import shutil,os
A=os.path.dirname(os.path.abspath(__file__))+'/veh/';J=A+'../../../borrador/js/';D=A+'../../../borrador/img/carrera/v2/';V='?v=12'
def lleva(de,a,L):
    s=open(A+de).read()
    for x,y,n in L:
        assert s.count(x)>=1 and (n is None or s.count(x)==n),(de,x,s.count(x));s=s.replace(x,y)
    open(J+a,'w').write((IB if "bin(" in s and a!='carrera-gp-podio.js' and '.bin' in s else '')+s)
BI=lambda r:("fetch("+r+"+'.bin').then(r=>r.arrayBuffer())","bin("+r+"+'.bin')",1)
IB="import {bin} from './carrera-gp-bin.js"+V+"';\n"
IM=("'../comun/corredor.js'","'./carrera-gp-corredor.js"+V+"'",1)
RUE=lambda k,m:(f"cl(dir*(1-{k}*vn)*{m}",f"cl((e.rue??dir)*(1-{k}*vn)*{m}",1)
LAT=("lat=dir*vn,","lat=e.lat??dir*vn,",1)
lleva('comun/corredor.js','carrera-gp-corredor.js',[BI('ruta'),("fetch(ruta+'.json')","fetch(ruta+'.json"+V+"')",1),("new Uint16Array(B,n*16,J.t*3),1));","new Uint16Array(B,n*16,(J.ti||J.t)*3),1));g.userData.l=J.l;",1),LAT,RUE('.45','.62'),("(b[1]+b[3]-b[0]-b[2])*.35,95,8,dt)","(b[1]+b[3]-b[0]-b[2])*.35,95,14,dt)",1),("-.6,.6),14,dt)+res('vo',0,150,7,dt)*.3","-.6,.6),22,dt)+res('vo',0,150,7,dt)*.3",1)])
lleva('kevin/kevin.js','carrera-gp-kevin.js',[IM,LAT,RUE('.55','.50'),("-.55,.55),14,dt)","-.55,.55),22,dt)",1),("*vn,85,12,dt)","*vn,85,16,dt)",1)])
lleva('mina/mina.js','carrera-gp-minafig.js',[IM])
lleva('podio/podio.js','carrera-gp-podio.js',[])
lleva('mototaxi.js','carrera-gp-moto.js',[BI('op.malla'),("fetch(op.malla+'.json')","fetch(op.malla+'.json"+V+"')",1),("3,false,J.t);","3,false,J.ti||J.t);g.userData.l=J.l;",1),LAT,("lat*.095+der*Math.sign(dir)*.06+(bd-bi)*1.1,120,10,dt)","lat*.125+der*Math.sign(dir)*.05+(bd-bi)*1.1,120,18,dt)",1),("cl(dir*(1-.35*vn)*.55-der*Math.sign(dir)*.62,-.6,.6),14,dt)","cl((e.rue??dir)*(1-.25*vn)*.62-der*Math.sign(dir)*.70,-.62,.62),24,dt)",1),("res('li',dir*.20*vn+der*Math.sign(dir)*.10,60,9,dt)","res('li',lat*.20+der*Math.sign(dir)*.10,60,12,dt)",1)])
T=0
for i in 'kevin lucia camila beto apawsa dulce guazalo mina'.split():
    for f in(i+'.bin',i+'.json',f'veh3d_{i}.ktx2',f'veh3d_{i}_orm_n.ktx2'):
        shutil.copyfile(A+i+'/'+f,D+f);T+=os.path.getsize(D+f)
# nombre nuevo: la prueba de manejo publicada usa el archivo anterior y un teléfono puede tenerlo guardado
for x in('bin','json'):shutil.copyfile(A+'mototaxi.'+x,D+'mototaxi2.'+x);T+=os.path.getsize(D+'mototaxi2.'+x)
# versiones livianas al final de cada malla (NM = carpeta node_modules con meshoptimizer)
import subprocess
subprocess.run(['node',A+'../versiones.mjs'],check=True)
import gzip
for i in 'mototaxi2 kevin lucia camila beto apawsa dulce guazalo mina relieve relieve_casas llenos_puestos llenos_casas'.split():
    b=gzip.compress(open(D+i+'.bin','rb').read(),9,mtime=0);open(D+i+'.binz','wb').write(b);print(i,len(b))
print('copiado',round(T/1e6,2),'MB')
