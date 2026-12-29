# 1) plano del agua por cuadro; 2) movimiento de cámara por flujo óptico. Unidades: px de 864x1536
import numpy as np,cv2,glob,sys;np.set_printoptions(linewidth=200,suppress=True)
W,H=864,1536;F=1536/2/np.tan(np.radians(73.7/2));HC=2.4
N=len(glob.glob('f/*.jpg'))
import json;_h=json.load(open('cfg.json')).get('H',[[0,HC]]);from scipy.ndimage import gaussian_filter1d as _g;HZ=_g(np.interp(np.arange(N),*zip(*_h)),4,mode='nearest');np.save('Hz.npy',HZ) # altura de la camara por cuadro, en metros
def plano(d):
    h,w=d.shape;s=H/h;c=np.median(d[:,int(w*.35):int(w*.65)],1);y=(np.arange(h)+.5)*s;best=None
    a=y>930;ya,ca=y[a],c[a]
    for _ in range(3):
        m,b=np.polyfit(ya,ca,1);r=np.abs(ca-m*ya-b);k=r<max(np.percentile(r,75),.05);ya,ca=ya[k],ca[k]
    return m,-b/m
P=np.array([plano(np.load(f'd/{i+1:04d}.npy').astype('f4')) for i in range(N)]);np.save('plano_crudo.npy',P)
from scipy.ndimage import median_filter,gaussian_filter1d
import json;FJ=json.load(open('cfg.json')).get('fijar',[])
for a,b in FJ:
    if a<5 and b>=N-4:continue
    for c in(0,1):
        u,v=(np.median(P[max(0,a-5):a,c]) if a>4 else None),(np.median(P[b:b+5,c]) if b<N-4 else None);u=v if u is None else u;v=u if v is None else v;P[a:b,c]=np.interp(np.arange(a,b),[a-1,b],[u,v])
m=gaussian_filter1d(median_filter(P[:,0],5,mode='nearest'),1.5,mode='nearest');yh=gaussian_filter1d(median_filter(P[:,1],15,mode='nearest'),6,mode='nearest')
yr=yh.copy();_hz=json.load(open('cfg.json')).get('horiz',[])  # [[a,b,y]]: horizonte medido a ojo donde el mar o la ola confunden
for a_,b_,y_ in _hz:
    yh[a_:b_]=y_
_hk=json.load(open('cfg.json')).get('horizk')  # [[cuadro,y]]: horizonte por puntos, manda en todo el tramo
if _hk:yh=np.interp(np.arange(N),*zip(*_hk));_hz=1
if _hz:yh=gaussian_filter1d(yh,6,mode='nearest')
np.save('plano.npy',np.c_[m,yh,yr-yh]);print('horizonte',yh[::24].round(),'crudo',P[::24,1].round())
def iz(i):
    d=cv2.resize(np.load(f'd/{i+1:04d}.npy').astype('f4'),(W//2,H//2));return np.clip((d/m[i]+yr[i]-yh[i])/(F*HZ[i]),1e-4,2)  # 1/z en 1/m
_c=json.load(open('cfg.json'));FA=_c.get('fondo',[]);AY=_c.get('fondo_y',0)
R=[];g0=cv2.imread('f/0001.jpg',0);g0=cv2.resize(g0,(W//2,H//2));Z0=iz(0)
for i in range(1,N):
    g=cv2.resize(cv2.imread(f'f/{i+1:04d}.jpg',0),(W//2,H//2))
    p=cv2.goodFeaturesToTrack(g0,900,.004,7);q,st,e=cv2.calcOpticalFlowPyrLK(g0,g,p,None,winSize=(21,21),maxLevel=4)
    b,sb,_=cv2.calcOpticalFlowPyrLK(g,g0,q,None,winSize=(21,21),maxLevel=4)
    ok=(st[:,0]>0)&(np.abs(b-p).max(2)[:,0]<.6);p=p[ok,0]*2;q=q[ok,0]*2
    xi=np.clip((p/2).astype(int),0,[W//2-1,H//2-1]);z=Z0[xi[:,1],xi[:,0]]
    x=p[:,0]-W/2;y=p[:,1]-yh[i-1];hg=HZ[i-1]-y/F/z  # altura sobre el agua: se ignora el agua (reflejos)
    k=(hg>.25)&(z>1/40);AG=FA and any(u<=i<v for u,v in FA)
    if AG:k=(p[:,1]>yh[i-1]+110)&(p[:,1]>AY)&(p[:,1]<1530);z=np.clip((p[:,1]-yh[i-1])/F/HZ[i-1],1e-4,2)  # mar abierto: se usa el fondo que se ve a traves del agua
    x,y,z,D=x[k],y[k],z[k],(q-p)[k]
    # dx=F*w + (x*T-F*tx)*iz ; dy=F*pt + y*T*iz + roll
    A=np.r_[np.c_[np.full_like(x,F)+x*x/F,np.zeros_like(x),x*z,-F*z],np.c_[x*y/F,np.full_like(x,F),y*z,0*x]];Bv=np.r_[D[:,0],D[:,1]];wt=np.ones(len(Bv));s=np.zeros(4)
    if len(x)>12:
        for _ in range(12):
            s=np.linalg.lstsq(A*wt[:,None],Bv*wt,rcond=None)[0];r=np.abs(A@s-Bv);wt=1/np.sqrt(1+(r/1.0)**2)/np.sqrt(1+(r/1.0)**2)
    R.append([*s,len(x),np.median(r) if len(x)>12 else 99]);g0=g;Z0=iz(i)
R=np.array(R)
for a,b in FJ:R[a-1:b,5]=99
for a,b,v in _c.get('vfija',[]):R[a:b]=[0,0,v/24,0,900,0]  # velocidad puesta a mano (espuma, copas)
if 'giro' in _c:b_=(R[:,5]>3)|(R[:,4]<40);j=np.arange(len(R));R[b_,0]=np.interp(j[b_],j[~b_],R[~b_,0]);R[:,0]*=np.radians(_c['giro'])/R[:,0].sum()  # vuelta completa exacta
np.save('mov.npy',R)
print('cuadro vz m/s, giro px, lat, n, err')
for k in range(0,N-1,12):print(k,*[round(float(q),1) for q in (np.median(R[k:k+12,2])*24,np.median(R[k:k+12,0])*24*57,np.median(R[k:k+12,3])*24,np.median(R[k:k+12,4]),np.median(R[k:k+12,5]))],end=' | ')
