# tono.py carpeta sigma fuerza [wrap] : empareja en el tiempo color y luz del cielo y del agua por separado (mismo tono de principio a fin)
import sys,cv2,numpy as np,glob
from scipy.ndimage import gaussian_filter1d as gf
X,sg,fz=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]);md='wrap' if len(sys.argv)>4 else 'nearest'
F=sorted(glob.glob(X+'/f/*.jpg'));H=np.load(X+'/plano.npy')[:,1];y=np.arange(1536,dtype='f4')[:,None]
def z(im,h): 
    L=cv2.cvtColor(im,cv2.COLOR_BGR2LAB).astype('f4');L[...,1:]-=128;return L
V=lambda L:np.clip((L[...,2]-L[...,1]*.4-6)/8,0,1)*np.clip((170-L[...,0])/30+.6,0,1) # verde/arena/techos: no es cielo
S=[]
for i,f in enumerate(F):
    L=z(cv2.resize(cv2.imread(f),(108,192),interpolation=cv2.INTER_AREA),0);h=int(H[i]/8);r=[]
    c0=L[:max(6,int(h*.8))];v=V(c0)<.3;c0=c0[v] if v.sum()>150 else np.full((9,3),np.nan,'f4')
    for p in(c0,L[h+8:]):q=p.reshape(-1,3);r+=[q[:,0].mean(),q[:,1].mean(),q[:,2].mean(),np.hypot(q[:,1],q[:,2]).mean()]
    S.append(r)
S=np.array(S);
for k in range(4):a=S[:,k];b=np.isnan(a);a[b]=np.interp(np.flatnonzero(b),np.flatnonzero(~b),a[~b])
fv=[]
for f in F[::6]:
    L=z(cv2.resize(cv2.imread(f),(108,192)),0)[:int(H[0]/8)+30];m=(V(L)>.6)&(L[...,1]<-6);fv.append(np.hypot(L[m][:,1],L[m][:,2]).mean() if m.sum()>200 else np.nan)
fv=np.array(fv);b=np.isnan(fv);md0=np.nanmedian(fv);fv[b]=md0;fv=np.interp(range(len(F)),np.arange(0,len(F),6),gf(fv,1.5));print('verde',md0,fv[::40].round())
T=gf(S,sg,axis=0,mode=md);print(S[::40].round(0).tolist())
for i,f in enumerate(F):
    L=z(cv2.imread(f),0);w=1/(1+np.exp(-(y-H[i])/14));o=0
    for k,m in((0,1-w),(4,w)):
        s,t=S[i,k:k+4],T[i,k:k+4];c=np.clip(t[3]/max(s[3],3),.6,1.7);c=1+(c-1)*fz;q=L.copy();g=np.clip(t[0]/s[0],.75,1.3);q[...,0]=255*(L[...,0]/255)**(1/(1+(g-1)*fz*1.6)) if g>1 else L[...,0]*(1+(g-1)*fz)
        for j in(1,2):q[...,j]=(L[...,j]-s[j])*min(c,1.35)+s[j]+(t[j]-s[j])*fz*(1-.6*np.clip((L[...,0]-215)/35,0,1))
        if k==0:v=V(L)[...,None];u=L.copy();u[...,1:]*=np.clip(md0/fv[i],.6,1.35);q=q*(1-v)+u*v
        o=o+q*m[...,None]
    o[...,1:]+=128;cv2.imwrite(f,cv2.cvtColor(np.clip(o,0,255).astype('u1'),cv2.COLOR_LAB2BGR),[1,95])
