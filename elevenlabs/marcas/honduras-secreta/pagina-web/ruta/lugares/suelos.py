# Texturas repetibles de suelo, fondo del mar, tablas, cielo y colinas de M1. Uso: suelos.py <carpeta fuente>
import sys,os,numpy as np
from PIL import Image
s=sys.argv[1];o=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../borrador/m3d/ruta')
def loop(im,ax=(0,1),w=.14):
    a=np.asarray(im).astype(float)
    for x in ax:
        a=np.moveaxis(a,x,0);n=len(a);k=int(n*w);t=np.linspace(0,1,k)[:,None,None];t=t*t*(3-2*t)
        a[:k]=a[:k]*t+a[n-k:]*(1-t);a=a[:n-k];a=np.moveaxis(a,0,x)
    return Image.fromarray(a.clip(0,255).astype('uint8'))
def plano(im):  # quita manchas grandes de luz para que no se note la repetición
    from scipy.ndimage import gaussian_filter as g
    a=np.asarray(im).astype(float);b=np.dstack([g(a[...,i],90,mode='wrap') for i in range(3)]);return Image.fromarray((a-(b-b.mean((0,1)))*.8).clip(0,255).astype('uint8'))
plano(loop(Image.open(s+'/sand.jpg').convert('RGB'))).resize((768,768),3).save(o+'/l_arena.webp',quality=78,method=6)
plano(loop(Image.open(s+'/reef.jpg').convert('RGB'))).resize((768,768),3).save(o+'/l_fondo.webp',quality=76,method=6)
A=Image.open(s+'/A.jpg').convert('RGB').crop((1030,10,2038,1014));loop(A,(0,1),.06).rotate(90,expand=True).resize((768,768),3).save(o+'/l_tablas.webp',quality=78,method=6)
k=Image.open(s+'/sky2.jpg').convert('RGB');k=k.resize((2048,int(2048*k.height/k.width)),3);a=np.asarray(k).astype(float);t=np.linspace(0,1,len(a))[:,None,None];m=a.mean((0,1));a=(a-m)*1.35+m;a=a*(np.array([.86,.98,1.14])*(1-t)+np.array([1.16,1.04,.88])*t)*1.12;k=Image.fromarray(a.clip(0,255).astype('uint8'));k.save(o+'/l_cielo_or.webp',quality=84,method=6)
plano(loop(Image.open(s+'/canopy.jpg').convert('RGB'))).resize((1024,1024),3).save(o+'/l_dosel.webp',quality=74,method=6)
h=Image.open(s+'/hill.png');b=h.getbbox();a=np.asarray(h);ys=np.where((a[...,3]>200).mean(1)>.9)[0];y1=ys.max() if len(ys) else h.height
h=h.crop((0,max(0,b[1]-6),h.width,y1)).resize((2048,int(2048*(y1-max(0,b[1]-6))/h.width)),3);a=np.asarray(h).astype(float);t=np.linspace(.62,.86,len(a))[:,None,None]
a[...,:3]=a[...,:3]*(1-t)+np.array([176,184,184])*t;Image.fromarray(a.astype('uint8')).save(o+'/l_colinas_or.webp',quality=82,method=6) # lejanas, ya con bruma
for f in ['l_arena','l_fondo','l_tablas','l_cielo_or','l_dosel','l_colinas_or']: print(f,Image.open(f'{o}/{f}.webp').size,os.path.getsize(f'{o}/{f}.webp')//1024)
