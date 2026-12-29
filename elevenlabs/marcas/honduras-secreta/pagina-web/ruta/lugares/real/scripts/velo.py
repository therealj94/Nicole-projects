# velo.py carpeta a b c d R,G,B : neblina natural que cierra (a->b), tapa todo (b..c) y se abre (c->d). a=b: ya empieza cerrada; c=d: termina cerrada. cuadros 0..
import sys,cv2,numpy as np
X=sys.argv[1];a,b,c,d=map(int,sys.argv[2:6]);C=np.array([int(v) for v in sys.argv[6].split(',')][::-1],'f4');rng=np.random.default_rng(7)
n=sum(cv2.resize(cv2.GaussianBlur(rng.random((s*2,s*2)).astype('f4'),(0,0),1.2),(1800,1800),interpolation=cv2.INTER_CUBIC)*w for s,w in((5,1),(11,.55),(26,.28)));n=(n-n.min())/(n.max()-n.min())
gx,gy=np.meshgrid(np.arange(864,dtype='f4'),np.arange(1536,dtype='f4'))
for i in range(a,d+1):
    k=1. if b<=i<=c else ((i-a)/(b-a) if i<b else (d-i)/(d-c));k=k*k*(3-2*k);z=1/(1+.012*(i-a));m=cv2.remap(n,(gx-432)*z*.8+900,(gy-640)*z*.8+900,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    lado=np.abs(gx-432)/432;al=np.clip((k*2.1-(1-m)*.75-(1-lado)*.35)/.9,0,1);al=al*al*(3-2*al);f=f'{X}/f/{i+1:04d}.jpg';im=cv2.imread(f).astype('f4')
    col=C*(1-.16*(gy/1536))[...,None]*(.93+.14*m)[...,None];cv2.imwrite(f,np.clip(im*(1-al[...,None])+col*al[...,None],0,255).astype('u1'),[1,95])
