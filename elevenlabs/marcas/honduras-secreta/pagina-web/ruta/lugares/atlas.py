# Atlas de Oak Ridge (2048) + mapa de relieve. Uso: atlas.py <carpeta con A,B,D .jpg y C,E .png>
import sys,os,numpy as np
from PIL import Image
from scipy import ndimage as nd
src=sys.argv[1];out=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../borrador/m3d/ruta')
A,B,D=[Image.open(f'{src}/{k}.jpg').convert('RGB') for k in 'ABD'];C,E=[Image.open(f'{src}/{k}.png').convert('RGBA') for k in 'CE']
N=512
def q(im,x,y,m=(8,8,8,8)): return im.crop((x*1024+m[0],y*1024+m[1],(x+1)*1024-m[2],(y+1)*1024-m[3]))
def loop(im,ax=(0,1),w=.12):
    a=np.asarray(im).astype(float)
    for x in ax:
        a=np.moveaxis(a,x,0);n=len(a);k=int(n*w);t=np.linspace(0,1,k)[:,None,None]
        a[:k]=a[:k]*t+a[n-k:]*(1-t);a=a[:n-k];a=np.moveaxis(a,0,x)
    return Image.fromarray(a.clip(0,255).astype('uint8'))
def tono(im,g=1.,s=1.):
    a=np.asarray(im).astype(float);l=a.mean(-1,keepdims=True);return Image.fromarray(((l+(a-l)*s)*g).clip(0,255).astype('uint8'))
at=Image.new('RGBA',(2048,2048),(128,128,128,255))
def put(im,c,r,w=1,h=1): at.paste(im.convert('RGBA').resize((int(N*w),int(N*h)),Image.LANCZOS),(int(c*N),int(r*N)))
put(loop(q(A,0,0,(8,0,8,8)),(1,)),0,0);put(loop(q(D,0,1,(6,2,6,4)),(1,)),1,0);put(loop(q(A,1,0,(6,20,10,20)),(0,)),2,0);put(loop(q(A,0,1),(0,)),3,0)
put(loop(q(D,0,0),(0,)),0,1);put(loop(q(D,1,0),(1,)),1,1);put(q(D,1,1,(10,6,10,30)),2,1);put(q(B,1,0,(30,30,30,60)),3,1)
def leaf(im,w,pad=10,flat=None,s=1.):
    b=np.asarray(im)[...,3]>40;ys,xs=np.where(b);im=im.crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1))
    pt=0 if flat=='arriba' else pad;pb=0 if flat=='abajo' else pad
    im=im.resize((N*w-2*pad,N-pt-pb),Image.LANCZOS);o=Image.new('RGBA',(N*w,N),(0,0,0,0));o.paste(im,(pad,pt))
    a=np.asarray(o).copy();m=a[...,3]>120;i=nd.distance_transform_edt(~m,return_distances=False,return_indices=True);a[...,:3]=a[...,:3][tuple(i)]
    r=a[...,:3].astype(float);l=r.mean(-1,keepdims=True);a[...,:3]=(l+(r-l)*s).clip(0,255);a[...,3]=nd.maximum_filter(a[...,3],3);return Image.fromarray(a)
put(leaf(q(C,0,0,(0,)*4),2,s=.85),0,2,2)
def borde(im,g=.5,d=22): # oscurece el filo claro de las hojas para que las copas no se vean recortadas
    a=np.asarray(im).copy();t=np.clip(nd.distance_transform_edt(a[...,3]>120)/d,0,1)[...,None];r=a[...,:3].astype(float);l=r.mean(-1,keepdims=True);r=np.minimum(r,l*0+118+t*137);a[...,:3]=(r*(g+(1-g)*t)).clip(0,255);return Image.fromarray(a)
put(borde(leaf(q(E,0,0,(0,)*4),1,s=.85),.6,14),2,2);put(borde(leaf(q(E,1,1,(0,)*4),1,s=.85)),3,2)
put(leaf(q(E,1,0,(0,)*4),1,4,'abajo'),0,3);put(leaf(q(E,0,1,(0,)*4),1,s=.85),1,3)
rng=np.random.default_rng(3)
n=nd.gaussian_filter(rng.normal(0,1,(N,N)),(1.2,14),mode='wrap');n/=n.std();n2=nd.gaussian_filter(rng.normal(0,1,(N,N)),30,mode='wrap');n2/=n2.std()
put(Image.fromarray(np.dstack([(230+n*4+n2*7).clip(0,255)]*3).astype('uint8')),2,3)
put(q(B,0,1,(60,40,60,36)),3,3,.5);put(loop(q(B,0,0,(8,8,520,8)),(0,)),3.5,3,.5)
at.save(out+'/l_atlas_or.webp',quality=86,method=6,exact=True)
at.resize((1024,1024),Image.LANCZOS).save(out+'/l_atlas_or_s.webp',quality=80,method=6,exact=True)
# relieve: altura = luminancia sin manchas grandes; hojas y liso casi planos
g=np.asarray(at.convert('L')).astype(float)/255;H=np.zeros_like(g)
F={(0,0):1.,(1,0):1.3,(2,0):1.3,(3,0):2.2,(0,1):2.2,(1,1):2.2,(2,1):1.2,(3,1):1.6,(2,3):.25,(3,3):1.3}
nx=np.zeros_like(g);ny=np.zeros_like(g)
for (c,r),f in F.items():
    s=(slice(r*N,(r+1)*N),slice(c*N,(c+1)*N));h=g[s]-nd.gaussian_filter(g[s],24,mode='wrap');h=nd.gaussian_filter(h,1.2)
    if (c,r)==(3,0): h=h*.6
    nx[s]=-nd.sobel(h,1)*f;ny[s]=nd.sobel(h,0)*f
z=1/np.sqrt(nx**2+ny**2+1);M=np.dstack([nx*z,ny*z,z])*.5+.5
Image.fromarray((M*255).astype('uint8')).resize((1024,1024),Image.LANCZOS).save(out+'/l_atlas_or_n.webp',quality=82,method=6)
o=Image.new('RGB',(2048,2048),(190,60,190));o.paste(at,(0,0),at);v=Image.new('RGB',(1600,800));v.paste(o.resize((800,800)),(0,0));v.paste(Image.open(out+'/l_atlas_or_n.webp').resize((800,800)),(800,0));v.save(src+'/v.jpg')
