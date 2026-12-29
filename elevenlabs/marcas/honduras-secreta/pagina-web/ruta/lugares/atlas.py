# Atlas de Roatán (2048, 4x4 celdas de 512) + mapa de luz. Uso: atlas.py <carpeta con A.jpg B.jpg C.png>
import sys,os,numpy as np
from PIL import Image,ImageFilter,ImageDraw
from scipy import ndimage as nd
src=sys.argv[1];out=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../borrador/m3d/ruta')
A=Image.open(src+'/A.jpg').convert('RGB');B=Image.open(src+'/B.jpg').convert('RGB');C=Image.open(src+'/C.png').convert('RGBA')
N=512
def q(im,x,y,m=(8,8,8,8)): return im.crop((x*1024+m[0],y*1024+m[1],(x+1)*1024-m[2],(y+1)*1024-m[3]))
def loop(im,ax=(0,1),w=.12):
    a=np.asarray(im).astype(float)
    for x in ax:
        a=np.moveaxis(a,x,0);n=len(a);k=int(n*w);t=np.linspace(0,1,k)[:,None,None]
        a[:k]=a[:k]*t+a[n-k:]*(1-t);a=a[:n-k];a=np.moveaxis(a,0,x)
    return Image.fromarray(a.clip(0,255).astype('uint8'))
at=Image.new('RGBA',(2048,2048),(128,128,128,255))
def put(im,c,r,w=1): at.paste(im.convert('RGBA').resize((N*w,N),Image.LANCZOS),(c*N,r*N))
put(loop(q(A,0,0,(8,0,8,8)),(1,)),0,0);put(loop(q(A,1,0,(6,20,10,20)),(0,)),1,0);put(loop(q(A,0,1),(0,)),2,0);put(loop(q(A,1,1)),3,0)
put(loop(q(B,0,0)),0,1);put(q(B,1,0,(30,30,30,60)),1,1);put(q(B,0,1,(24,24,24,36)),2,1);put(loop(q(B,1,1)),3,1)
def leaf(im,w,box=None,pad=10):
    b=np.asarray(im)[...,3]>40;ys,xs=np.where(b);im=im.crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1))
    im=im.resize((N*w-2*pad,N-2*pad),Image.LANCZOS);o=Image.new('RGBA',(N*w,N),(0,0,0,0));o.paste(im,(pad,pad))
    a=np.asarray(o).copy();m=a[...,3]>120
    i=nd.distance_transform_edt(~m,return_distances=False,return_indices=True)
    a[...,:3]=a[...,:3][tuple(i)]
    al=nd.maximum_filter(a[...,3],3);a[...,3]=al;return Image.fromarray(a)
put(leaf(q(C,0,0,(0,)*4),2),0,2,2);put(leaf(q(C,1,0,(0,)*4),1),2,2);put(leaf(q(C,0,1,(0,)*4),1),3,2);put(leaf(q(C,1,1,(0,)*4),1),0,3)
rng=np.random.default_rng(3)
n=nd.gaussian_filter(rng.normal(0,1,(N,N)),(1.2,14),mode='wrap');n/=n.std();n2=nd.gaussian_filter(rng.normal(0,1,(N,N)),30,mode='wrap');n2/=n2.std()
g=(232+n*4+n2*6).clip(0,255);put(Image.fromarray(np.dstack([g]*3).astype('uint8')),1,3)       # liso (color por vértice)
y,x=np.mgrid[0:N,0:N];t=222+12*np.sign(np.sin(x*.8))*np.sign(np.sin(y*.8))+8*np.sin(x/N*6.28*3)+n2*5  # tela con pliegues
put(Image.fromarray(np.dstack([t.clip(0,255)]*3).astype('uint8')),2,3)
r=np.hypot(x-N/2,y-N/2)/(N/2);k=np.clip(1.15-r*.55,0,1)[...,None]*np.array([255,196,104]);put(Image.fromarray(k.astype('uint8')),3,3) # luz
at.save(out+'/l_atlas_m1.webp',quality=88,method=6,exact=True)
# versión ligera para teléfonos sencillos
at.resize((1024,1024),Image.LANCZOS).save(out+'/l_atlas_m1_s.webp',quality=82,method=6,exact=True)
em=Image.new('RGB',(256,256));em.paste(at.convert('RGB').crop((1536,1536,2048,2048)).resize((64,64)),(192,192));em.save(out+'/l_luz_m1.webp',quality=80)
o=Image.new('RGB',(2048,2048),(190,60,190));o.paste(at,(0,0),at);o.resize((1000,1000)).save(src+'/v.jpg')
