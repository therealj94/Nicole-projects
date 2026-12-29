# velocidad pareja: adelanta donde el video frena, con cuadros intermedios por flujo óptico. f,d -> f2,d2
import numpy as np,cv2,os,json
from scipy.ndimage import median_filter,gaussian_filter1d as gf
R=np.load('mov.npy');P=np.load('plano.npy');F=1536/2/np.tan(np.radians(73.7/2));malo=(R[:,5]>3)|(R[:,4]<40);import os;malo=malo&~np.load('suelo_ok.npy') if os.path.exists('suelo_ok.npy') else malo;v=(np.hypot(R[:,2],R[:,3]) if json.load(open('cfg.json')).get('modo')=='vuelo' else R[:,2]).copy();i=np.arange(len(v));v[malo]=np.interp(i[malo],i[~malo],v[~malo]);v=gf(median_filter(v,9,mode='nearest'),2.5,mode='nearest')*24
N=len(v)+1;print('vel',v[::12].round(1),'malos',i[malo])
import json;CF=json.load(open('cfg.json'));LO,HI=CF.get('vel',[6.9,9.4]);TOPE=CF.get('tope',[[0,14,40,N-42,N-14,N-1],[7.1,7.1,HI,HI,7,7]]);TOPE[0]=[x if x>=0 else N-1+x for x in TOPE[0]]
PASO=CF.get('paso')  # paso directo: [[cuadros],[cuantos avanza]] (negativos desde el final)
if PASO:PASO[0]=[x if x>=0 else N-1+x for x in PASO[0]]
FIN=int(os.environ.get('FIN',N-1));vo=gf(np.minimum(np.clip(v,LO,HI),np.interp(i,TOPE[0],TOPE[1])),10,mode='nearest');pos=[0.];
while pos[-1]<FIN-1:
    a=int(pos[-1]);s=float(np.interp(pos[-1],*PASO)) if PASO else float(np.interp(pos[-1],i,vo)/max(np.interp(pos[-1],i,v),.7));pos.append(pos[-1]+min(s,5))
pos=np.array(pos[:-1]);
if os.path.exists('yhf.npy'):np.save('yhf.npy',np.interp(pos,np.arange(N),np.load('yhf.npy')))
if os.path.exists('hz.npy'):np.save('hz.npy',np.interp(pos,np.arange(N),np.load('hz.npy')))
if PASO:CF.pop('paso')
if CF.get('modos'):CF['modos']=[[round(float(np.interp(a*24,pos,np.arange(len(pos)))/24),2),b] for a,b in CF['modos']];json.dump(CF,open('cfg.json','w'),ensure_ascii=False)
print('cuadros',len(pos),len(pos)/24,'s; paso max',np.diff(pos).max());np.save('pos.npy',pos)
os.makedirs('f2',exist_ok=True);os.makedirs('d2',exist_ok=True);dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);gx,gy=np.meshgrid(np.arange(864,dtype='f4'),np.arange(1536,dtype='f4'));ca={}
def L(k):
    if k not in ca:
        if len(ca)>3:ca.pop(min(ca))
        d=np.load(f'd/{k+1:04d}.npy').astype('f4')/P[k,0];ca[k]=(cv2.imread(f'f/{k+1:04d}.jpg'),cv2.resize(d,(864,1536),interpolation=cv2.INTER_LINEAR))
    return ca[k]
for j,p in enumerate(pos):
    k=int(p);t=p-k
    if t<.1 or t>.9:
        im,d=L(int(round(p)))
    else:
        A,B=L(k),L(k+1);g=[cv2.cvtColor(cv2.resize(x[0],(432,768)),cv2.COLOR_BGR2GRAY) for x in(A,B)]
        f1=cv2.resize(dis.calc(g[0],g[1],None),(864,1536))*2;f2=cv2.resize(dis.calc(g[1],g[0],None),(864,1536))*2
        w=lambda x,f,s:cv2.remap(x,(gx+f[...,0]*s).astype('f4'),(gy+f[...,1]*s).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        im=cv2.addWeighted(w(A[0],f1,-t),1-t,w(B[0],f2,-(1-t)),t,0);d=w(A[1],f1,-t)*(1-t)+w(B[1],f2,-(1-t))*t
    cv2.imwrite(f'f2/{j+1:04d}.jpg',im,[1,95]);np.save(f'd2/{j+1:04d}.npy',cv2.resize(d,(322,574),interpolation=cv2.INTER_AREA).astype('f2'))
yh=np.interp(pos,np.arange(N),P[:,1]);np.save('plano2.npy',np.c_[np.ones(len(pos)),yh])
