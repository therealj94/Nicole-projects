# Segunda versión del atlas: parte de fuente/ y agrega ventanas con cortinas, red, helecho, coral y enredadera. Uso: atlas2.py
import os,numpy as np
from PIL import Image
from scipy import ndimage as nd
D=os.path.dirname(os.path.abspath(__file__));O=D+'/../../borrador/m3d/ruta/';F=D+'/fuente/';N=512
at=Image.open(F+'atlas_v1.webp').convert('RGBA');vi=Image.open(F+'ventanas.webp').convert('RGB');ho=Image.open(F+'hojas2.webp').convert('RGBA')
def put(im,x,y,w,h): at.paste(im.convert('RGBA').resize((int(w*N),int(h*N)),Image.LANCZOS),(int(x*N),int(y*N)))
po=at.crop((3*N,N,4*N,2*N))
for i in range(4): x,y=i%2*512,i//2*512;put(vi.crop((x+94,y+74,x+419,y+452)),2+i%2*.5,1+i//2*.5,.5,.5)
put(po.crop((22,22,252,490)),3,1,.5,1)
def hoja(q,pad=6,s=1.12):
    x,y=q%2*512,q//2*512;im=ho.crop((x,y,x+512,y+512));m=np.asarray(im)[...,3]>40;ys,xs=np.where(m);im=im.crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1)).resize((256-2*pad,256-2*pad),Image.LANCZOS);o=Image.new('RGBA',(256,256));o.paste(im,(pad,pad))
    a=np.asarray(o).copy();m=a[...,3]>130;i=nd.distance_transform_edt(~m,return_distances=False,return_indices=True);r=a[...,:3][tuple(i)].astype(float);l=r.mean(-1,keepdims=True);a[...,:3]=(l+(r-l)*s).clip(0,255);return Image.fromarray(a)
L=at.crop((2*N,3*N,int(2.5*N),int(3.5*N)));put(L,2,3,.5,.5)
red=np.asarray(hoja(0,4)).copy();a0=red[...,3]>60;den=nd.uniform_filter(a0.astype(float),7)>.8;reg=nd.binary_closing(np.pad(a0,20),iterations=9)[20:-20,20:-20];yy,xx=np.mgrid[:256,:256];mal=(np.minimum((xx+yy)%13,(xx-yy)%13)<3);red[...,3]=np.where(den|(reg&mal)|(a0&(yy<70)&(np.abs(red[...,0].astype(int)-red[...,1])>25)),255,0) # malla abierta que aguanta la distancia
put(Image.fromarray(red),2.5,3,.5,.5);put(hoja(1),2,3.5,.5,.5);put(hoja(2),2.5,3.5,.5,.5);put(hoja(3),3.5,1,.5,.5);put(L,3.5,1.5,.5,.5)
a=np.asarray(at).astype(float).copy()
f=a[2*N:3*N,:2*N];ex=np.clip(f[...,0]-f[...,1]*.86,0,255);f[...,0]-=ex;f[...,1]*=1.03 # palma sin filo amarillo
for sl in((slice(2*N,3*N),slice(0,4*N)),(slice(3*N,4*N),slice(N,2*N))): q=a[sl];l=q[...,:3].mean(-1,keepdims=True);q[...,:3]=(l+(q[...,:3]-l)*1.12)*1.06
z=a[0:N,3*N:4*N];l=z[...,:3].mean(-1,keepdims=True);z[...,:3]=(l+(z[...,:3]-l)*.8)*1.08 # lámina más clara
at=Image.fromarray(a.clip(0,255).astype('uint8'));at.save(O+'l_atlas_or.webp',quality=88,method=6,exact=True);at.resize((1024,1024),Image.LANCZOS).save(O+'l_atlas_or_s.webp',quality=82,method=6,exact=True)
n=np.asarray(Image.open(F+'atlas_n_v1.webp').convert('RGB')).copy();g=np.asarray(at.convert('L').resize((1024,1024),Image.LANCZOS)).astype(float)/255
def cel(x,y,w,h,f): 
    s=(slice(int(y*256),int((y+h)*256)),slice(int(x*256),int((x+w)*256)));k=nd.gaussian_filter(g[s],.7);nx=-nd.sobel(k,1)*f;ny=nd.sobel(k,0)*f;z=1/np.sqrt(nx**2+ny**2+1);n[s]=(np.dstack([nx*z,ny*z,z])*127.5+127.5).astype('uint8')
for c in((2,1),(2.5,1),(2,1.5),(2.5,1.5)): cel(*c,.5,.5,.5)
cel(3,1,.5,1,1.2);cel(3.5,1,.5,1,0);cel(2,3,1,1,0);cel(0,1,1,1,1.);Image.fromarray(n).save(O+'l_atlas_or_n.webp',quality=84,method=6)
def viva(p,o,c,s,g,q): a=np.asarray(Image.open(F+p).convert('RGB')).astype(float);m=a.mean((0,1));a=(a-m)*c+m;l=a.mean(-1,keepdims=True);Image.fromarray(((l+(a-l)*s)*g).clip(0,255).astype('uint8')).save(O+o,quality=q,method=6)
viva('fondo_v1.webp','l_fondo.webp',1.15,1.35,1.06,80);viva('dosel_v1.webp','l_dosel.webp',1.35,1.25,1.25,78)
for f in('l_atlas_or','l_atlas_or_s','l_atlas_or_n','l_fondo','l_dosel'): print(f,os.path.getsize(O+f+'.webp')//1024)
