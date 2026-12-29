# une dos tomas detras de un velo de vapor. uso: velo.py dirA iniA finA dirB cuadroBlanco dirSalida  (cuadros 1..; el velo crece de iniA a finA y sigue en cuadroBlanco)
import cv2,numpy as np,sys
A,a,b,B,w,O=sys.argv[1:7];a,b,w=int(a),int(b),int(w);W=cv2.imread(f'{B}/{w:04d}.jpg').astype('f4');r=np.random.default_rng(7);H,L=W.shape[:2]
n=sum(cv2.resize(r.random((k*2,k*3)).astype('f4'),(L*2,H),interpolation=cv2.INTER_CUBIC)*g for k,g in((3,.55),(6,.3),(12,.15)));n=cv2.GaussianBlur(n,(0,0),14);n=(n-n.min())/(n.max()-n.min())
for i in range(a,b+1):
    t=(i-a+1)/(b-a+1);s=int(t*L*.45);z=n[:,s:s+L];g=np.linspace(0,1,L)[None]*.35;m=np.clip((t*2.35-g-z)/1.0,0,1);m=(m*m*(3-2*m))[...,None]
    im=cv2.imread(f'{A}/{i:04d}.jpg').astype('f4');cv2.imwrite(f'{O}/{i:04d}.jpg',np.clip(im*(1-m)+W*m+.5,0,255).astype('u1'),[1,96])
