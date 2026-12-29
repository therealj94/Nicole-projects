# uso: ritmo.py carpeta_salida
# velocidad pareja: adelanta donde el video frena, con cuadros intermedios por flujo óptico. f,d -> f2,d2
import numpy as np,cv2,os,sys;O=sys.argv[1]
from scipy.ndimage import median_filter,gaussian_filter1d as gf
R=np.load('mov.npy');P=np.load('plano.npy');F=1536/2/np.tan(np.radians(73.7/2));malo=(R[:,5]>3)|(R[:,4]<40);v=R[:,2].copy();i=np.arange(len(v));v[malo]=np.interp(i[malo],i[~malo],v[~malo]);v=gf(median_filter(v,9,mode='nearest'),2.5,mode='nearest')*24
N=len(v)+1;print('vel',v[::12].round(1),'malos',i[malo])
import json;CF=json.load(open('cfg.json'));LO,HI=CF.get('vel',[6.9,9.4]);TOPE=CF.get('tope',[[0,14,40,N-42,N-14,N-1],[7.1,7.1,HI,HI,7,7]])
FIN=int(os.environ.get('FIN',N-1));kh=(np.load('Hz.npy')[:-1]/2.4)**.6 if os.path.exists('Hz.npy') else np.ones(len(v)) # mas alto = mas rapido en metros, igual a la vista
vo=gf(np.minimum(np.clip(v,LO*kh,HI*kh),np.interp(i,TOPE[0],TOPE[1])*kh),10,mode='nearest');pos=[0.];
while pos[-1]<FIN:
    a=int(pos[-1]);s=float(np.interp(pos[-1],i,vo)/max(np.interp(pos[-1],i,v),.35));pos.append(pos[-1]+min(s,CF.get('salto',12) if not isinstance(CF.get('salto'),list) else float(np.interp(pos[-1],*zip(*CF['salto'])))))
pos=np.array(pos);pos*=FIN/pos[-1]
if 'meta' in CF:  # [[cuadro de origen, cuadro de salida],...]: las uniones caen donde caian en la version publicada
    from scipy.interpolate import PchipInterpolator as PI
    ms,mo=zip(*CF['meta']);q=PI(mo,np.interp(ms,pos,np.arange(len(pos))))(np.arange(mo[-1]+1));pos=np.interp(q,np.arange(len(pos)),pos)
print('cuadros',len(pos),len(pos)/24,'s; paso max',np.diff(pos).max());np.save('pos.npy',pos)
os.makedirs(O+'/f',exist_ok=True);os.makedirs(O+'/d',exist_ok=True);dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);gx,gy=np.meshgrid(np.arange(864,dtype='f4'),np.arange(1536,dtype='f4'));ca={}
def L(k):
    if k not in ca:
        if len(ca)>3:ca.pop(min(ca))
        d=np.load(f'd/{k+1:04d}.npy').astype('f4')/P[k,0]+(P[k,2] if P.shape[1]>2 else 0);ca[k]=(cv2.imread(f'f/{k+1:04d}.jpg'),cv2.resize(d,(864,1536),interpolation=cv2.INTER_LINEAR))
    return ca[k]
for j,p in enumerate(pos):
    k=min(int(p),N-1);t=p-k
    if t<.1 or t>.9:
        im,d=L(int(round(p)))
    else:
        A,B=L(k),L(k+1);g=[cv2.cvtColor(cv2.resize(x[0],(432,768)),cv2.COLOR_BGR2GRAY) for x in(A,B)]
        f1=cv2.resize(dis.calc(g[0],g[1],None),(864,1536))*2;f2=cv2.resize(dis.calc(g[1],g[0],None),(864,1536))*2
        w=lambda x,f,s:cv2.remap(x,(gx+f[...,0]*s).astype('f4'),(gy+f[...,1]*s).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        im=cv2.addWeighted(w(A[0],f1,-t),1-t,w(B[0],f2,-(1-t)),t,0);d=w(A[1],f1,-t)*(1-t)+w(B[1],f2,-(1-t))*t
    cv2.imwrite(f'{O}/f/{j+1:04d}.jpg',im,[1,95]);np.save(f'{O}/d/{j+1:04d}.npy',cv2.resize(d,(322,574),interpolation=cv2.INTER_AREA).astype('f2'))
yh=np.interp(pos,np.arange(N),P[:,1]);np.save(O+'/Hz.npy',np.interp(pos,np.arange(N),np.load('Hz.npy')));np.save(O+'/plano.npy',np.c_[np.ones(len(pos)),yh])

# movimiento ya suavizado, repartido en los cuadros nuevos (no hace falta otro geo1)
def lis(c,a,b):
    x=R[:,c].copy();x[malo]=np.interp(i[malo],i[~malo],x[~malo]);return gf(median_filter(x,a,mode='nearest'),b,mode='nearest')
C=[np.interp(pos,np.arange(N),np.r_[0,np.cumsum(lis(c,a,b))]) for c,a,b in((0,7,2),(1,7,2),(2,9,2.5),(3,9,3))]
np.save(O+'/mov.npy',np.c_[np.stack([np.diff(c) for c in C],1),np.full(len(pos)-1,900),np.zeros(len(pos)-1)]);print('metros',C[2][-1],'vel nueva',(np.diff(C[2])*24)[::12].round(1))
