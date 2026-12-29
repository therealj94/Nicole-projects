# 1) plano del agua por cuadro; 2) movimiento de cámara por flujo óptico. Unidades: px de 864x1536
import numpy as np,cv2,glob,sys
W,H=864,1536;F=1536/2/np.tan(np.radians(73.7/2));HC=2.4
N=len(glob.glob('f/*.jpg'))
def plano(d):
    h,w=d.shape;s=H/h;c=np.median(d[:,int(w*.35):int(w*.65)],1);y=(np.arange(h)+.5)*s;best=None
    a=y>930;ya,ca=y[a],c[a]
    for _ in range(3):
        m,b=np.polyfit(ya,ca,1);r=np.abs(ca-m*ya-b);k=r<max(np.percentile(r,75),.05);ya,ca=ya[k],ca[k]
    return m,-b/m
P=np.array([plano(np.load(f'd/{i+1:04d}.npy').astype('f4')) for i in range(N)]);np.save('plano_crudo.npy',P)
# velo: donde el vapor o la niebla tapan todo (cfg "velo": contraste minimo) la profundidad no sirve; se pone piso liso siguiendo el plano de los cuadros vecinos
import json,os
VEL=np.zeros(N,bool);CV=json.load(open('cfg.json')).get('velo') if os.path.exists('cfg.json') else None
if CV:
    q=[]
    for i in range(N):g=cv2.resize(cv2.imread(f'f/{i+1:04d}.jpg',0),(216,384)).astype('f4');q.append((g-cv2.GaussianBlur(g,(0,0),6))[200:].std())
    VEL=np.convolve(np.array(q)<CV,np.ones(5),'same')>0;j=np.arange(N);P=np.c_[[np.interp(j,j[~VEL],P[~VEL,c]) for c in(0,1)]].T
    for i in j[VEL]:
        s_=np.load(f'd/{i+1:04d}.npy').shape;y=(np.arange(s_[0])+.5)*H/s_[0];np.save(f'd/{i+1:04d}.npy',np.repeat((P[i,0]*np.maximum(y-P[i,1],1))[:,None],s_[1],1).astype('f2'))
    print('velo',j[VEL])
from scipy.ndimage import median_filter,gaussian_filter1d
m=gaussian_filter1d(median_filter(P[:,0],5,mode='nearest'),1.5,mode='nearest');yh=gaussian_filter1d(median_filter(P[:,1],15,mode='nearest'),6,mode='nearest')

# horizonte puesto a mano donde la profundidad se confunde (hojas pegadas a la camara, muros): cfg "yh":[[segundos],[px]]
import json,os
cfg=json.load(open('cfg.json')) if os.path.exists('cfg.json') else {}
if 'yh' in cfg:
    if not os.path.exists('yhf.npy'):np.save('yhf.npy',np.interp(np.arange(N)/24,*cfg['yh']))
    yh=np.load('yhf.npy');m=[]
    for i in range(N):
        d=np.load(f'd/{i+1:04d}.npy').astype('f4');h,w=d.shape;y=(np.arange(h)+.5)*H/h;k=y>1080;m.append(np.median(np.median(d[:,int(w*.35):int(w*.65)],1)[k]/(y[k]-yh[i])))
    m=gaussian_filter1d(median_filter(np.array(m),35 if N>60 else 5,mode='nearest'),3,mode='nearest')
np.save('plano.npy',np.c_[m,yh]);print('horizonte',yh[::24].round(),'crudo',P[::24,1].round())
def iz(i):
    d=cv2.resize(np.load(f'd/{i+1:04d}.npy').astype('f4'),(W//2,H//2));return np.clip(d/m[i]/(F*HC),1e-4,2)  # 1/z en 1/m
def _agua(i):
    m=cfg.get('modo','tierra')
    for a,b in cfg.get('modos',[]):
        if i/24>=a:m=b
    return m=='agua' and not cfg.get('con_agua')
R=[];g0=cv2.imread('f/0001.jpg',0);g0=cv2.resize(g0,(W//2,H//2));Z0=iz(0)
for i in range(1,N):
    g=cv2.resize(cv2.imread(f'f/{i+1:04d}.jpg',0),(W//2,H//2))
    p=cv2.goodFeaturesToTrack(g0,900,.004,7);q,st,e=cv2.calcOpticalFlowPyrLK(g0,g,p,None,winSize=(21,21),maxLevel=4)
    b,sb,_=cv2.calcOpticalFlowPyrLK(g,g0,q,None,winSize=(21,21),maxLevel=4)
    ok=(st[:,0]>0)&(np.abs(b-p).max(2)[:,0]<.6);p=p[ok,0]*2;q=q[ok,0]*2
    xi=np.clip((p/2).astype(int),0,[W//2-1,H//2-1]);z=Z0[xi[:,1],xi[:,0]]
    x=p[:,0]-W/2;y=p[:,1]-yh[i-1];hg=HC-y/F/z  # en tierra el piso tambien sirve para medir el movimiento
    k=z>1/40
    if _agua(i):k&=hg>.25  # en agua no sirven los reflejos: solo orillas y piedras
    x,y,z,D=x[k],y[k],z[k],(q-p)[k]
    # dx=F*w + (x*T-F*tx)*iz ; dy=F*pt + y*T*iz + roll
    A=np.r_[np.c_[np.full_like(x,F)+x*x/F,np.zeros_like(x),x*z,-F*z],np.c_[x*y/F,np.full_like(x,F),y*z,0*x]];Bv=np.r_[D[:,0],D[:,1]];wt=np.ones(len(Bv));s=np.zeros(4)
    if len(x)>12:
        for _ in range(12):
            s=np.linalg.lstsq(A*wt[:,None],Bv*wt,rcond=None)[0];r=np.abs(A@s-Bv);wt=1/np.sqrt(1+(r/1.0)**2)/np.sqrt(1+(r/1.0)**2)
    R.append([*s,len(x),np.median(r) if len(x)>12 else 99]);g0=g;Z0=iz(i)
R=np.array(R);R[VEL[1:]|VEL[:-1],5]=99;np.save('mov.npy',R)
for k in range(0,N-1,12):print(k,'vel m/s %.1f giro %.2f lat %.2f n %d err %.2f'%tuple(np.median(R[k:k+12]*[24*0+0,0,0,0,0,0]+0,0)[:0]) if 0 else (k,(np.median(R[k:k+12,2])*24).round(2),(np.median(R[k:k+12,0])*24*57).round(1),(np.median(R[k:k+12,3])*24).round(2),int(np.median(R[k:k+12,4])),np.median(R[k:k+12,5]).round(2)))
