"""python3 arma.py <carpeta con fNNN.webp y profundidad> <salida, p. ej. borrador/img/carrera/foto/mercado> [--lugar=mercado] : deja fNNN.webp + zNNN.png (1/distancia en 16 bits: rojo alto, verde bajo; azul = borde) + fotos.json.
Profundidad: zNNN.raw (RGBA 257x305 del visor), zNNN.npy o zNNN.png de 16 bits (metros o mm, ver --mm)."""
import sys,os,json,glob,shutil
import numpy as np
from PIL import Image
ent,sal=sys.argv[1:3];mm='--mm' in sys.argv;aqui=os.path.dirname(os.path.abspath(__file__));LU=next((x[8:] for x in sys.argv if x.startswith('--lugar=')),'');T=json.load(open(f'{aqui}/../circuitos/{LU}.json' if LU else aqui+'/tramo.json'));W,H=257,305
P=T['camaras'];propio=ent+'/fotos.json'
if os.path.exists(propio):
    for q in json.load(open(propio)):P[q['i']].update({k:q[k] for k in('pos','quat') if k in q})
os.makedirs(sal,exist_ok=True);n=0
for f in sorted(glob.glob(ent+'/f*.webp')):
    i=os.path.basename(f)[1:4];b=f'{ent}/z{i}'
    if os.path.exists(b+'.raw'):a=np.fromfile(b+'.raw',np.uint8).reshape(H,W,4)[::-1].astype(float);v=(a[...,0]*256+a[...,1])/65535
    else:
        if os.path.exists(b+'.npy'):z=np.load(b+'.npy')
        else:
            z=np.asarray(Image.open(b+'.png')).astype(float)
            if z.ndim==3:z=(z[...,0]*65536+z[...,1]*256+z[...,2])/16777215*167;z[z>166.5]=0  # formato de escena.mjs
        if mm:z=z/1000
        z=np.where((z<=0)|~np.isfinite(z),1e6,z);y=((np.arange(H)+.5)/H*z.shape[0]).astype(int);x=((np.arange(W)+.5)/W*z.shape[1]).astype(int);v=1/np.maximum(z[y][:,x],1)
    v=np.clip(v,0,.9999)
    # rendijas y huecos finos (entre tablones, entre guineos) se rellenan con la distancia de lo que los rodea
    def vec(a,f,r):
        e=np.pad(a,r,mode='edge');return f([np.roll(e,(y,x),(0,1))[r:-r,r:-r] for y in range(-r,r+1) for x in range(-r,r+1)],0)
    v=vec(vec(v,np.max,2),np.min,2)
    # lo cercano se ensancha una celda donde hay salto: así el contorno viaja entero con el objeto y no deja flecos
    m=np.max([np.roll(np.pad(v,1,mode='edge'),(y,x),(0,1))[1:-1,1:-1] for y in(-1,0,1) for x in(-1,0,1)],0);h=np.max([np.roll(np.pad(v,2,mode='edge'),(y,x),(0,1))[2:-2,2:-2] for y,x in((-2,0),(2,0),(0,-2),(0,2))],0)
    v=np.where((np.maximum(m,.0025)>1.18*np.maximum(v,.0025))&(h<1.25*m),m,v)
    e=np.zeros((H,W));u=np.maximum(v,.0025)
    for dy,dx in((0,1),(1,0),(1,1),(1,-1)):
        q=np.roll(u,(-dy,-dx),(0,1));r=np.maximum(u,q)/np.minimum(u,q)>1.12
        # el piso cambia rápido pero parejo: solo cuenta si no sigue la pendiente
        k=np.roll(u,(dy,dx),(0,1));par=np.abs(q+k-2*u)<.25*np.abs(q-k)+1e-4;r&=~par
        if dy:r[-1]=0
        if dx>0:r[:,-1]=0
        if dx<0:r[:,0]=0
        e=np.maximum(e,r);e=np.maximum(e,np.roll(r,(dy,dx),(0,1)))
    q=(v*65535).astype(int);Image.fromarray(np.dstack([q>>8,q&255,(e*255).astype(int)]).astype('uint8')).save(f'{sal}/z{i}.png',optimize=True)
    g=Image.open(f).convert('RGB').resize((1024,1216),3);g.save(f'{sal}/f{i}.webp',quality=60,method=6);g.resize((640,760),3).save(f'{sal}/c{i}.webp',quality=58,method=6)
    n+=1
json.dump({'v':1,'f':int(__import__('time').time())//60%1000000,'chicas':1,'hay':sorted(int(os.path.basename(f)[1:4]) for f in glob.glob(sal+'/f*.webp')),'largo':T['largo'],'cada':T['foto']['cada'],'w':T['foto']['w'],'h':T['foto']['h'],'fov_vertical':T['foto']['fov_vertical'],'prof':[W,H],'repite':T['repite'],'camara':T['camara'],'fotos':[{'pos':q['pos'],'quat':q['quat']} for q in P]},open(sal+'/fotos.json','w'))
print(n,'fotos')
