# Compara el piso del video con el movimiento de camara del JSON: endereza el piso (vista desde arriba) y busca a que velocidad calza un cuadro con otro.
# uso: mide_suelo.py datos.json [corrige]   corrige = ajusta mov.npy; despues repetir geo2.py
import json,sys,cv2,numpy as np
from scipy.ndimage import median_filter,gaussian_filter1d as gf
D=json.load(open(sys.argv[1]));W,Hp,F,H,N=D['W'],D['Hp'],D['f'],D['H'],D['n'];r=.02;HH=np.array(D.get('Hz',[H]*N))
xs=np.arange(-1.7,1.7,r);zs=np.arange(5,12,r)[::-1];X,Z=np.meshgrid(xs,zs);V=np.arange(0,18.1,.4)
def arriba(i,k,adv): # piso del cuadro i visto en la referencia del cuadro k, adelantado adv metros
    a=D['pa'][i]-D['pa'][k];tx=0;z=Z-adv;x=X;c,s=np.cos(a),np.sin(a);x2=c*x-s*z;z2=np.maximum(s*x+c*z,.5);H=HH[i]
    g=cv2.remap(im(i),(W/2+F*x2/z2).astype('f4'),(D['yh'][i]*Hp+F*H/z2).astype('f4'),cv2.INTER_LINEAR);g=g.astype('f4');return g-cv2.GaussianBlur(g,(0,0),12)
ca={}
def im(i):
    if i not in ca:ca[i]=cv2.GaussianBlur(cv2.imread(f'f/{i+1:04d}.jpg',0),(0,0),1)
    return ca[i]
def ncc(a,b):return float((a*b).sum()/np.sqrt((a*a).sum()*(b*b).sum()+1e-6))
P=2;C=np.zeros((N-P,len(V)))
for i in range(N-P):
    a=arriba(i,i,0)
    for j,v in enumerate(V):C[i,j]=ncc(a,arriba(i+P,i,v*P/24))
    ca.pop(i-1,None)
C=gf(C,4,axis=0,mode='nearest');b=C.argmax(1);med=[]
for i,j in enumerate(b):
    if 0<j<len(V)-1:q=C[i,j-1]-2*C[i,j]+C[i,j+1];med.append(V[j]+.4*.5*(C[i,j-1]-C[i,j+1])/(q if q else -1))
    else:med.append(V[j])
med=np.r_[med,[med[-1]]*(P-1)];pico=np.r_[C.max(1),[0]*(P-1)];vj=np.hypot(np.diff(D['px']),np.diff(D['pz']))*24;vj=gf(vj,2,mode='nearest');ok=(pico>.12)&(HH[:-1]<3.2)
e=vj-med;print('t, video m/s, datos m/s, parecido');print(np.c_[np.arange(N-1)/24,med,vj,pico][::12].round(2));print('ok %d de %d; error mediano %.2f m/s, p90 %.2f m/s = %.0f %%'%(ok.sum(),N-1,np.median(abs(e[ok])),np.percentile(abs(e[ok]),90),100*np.percentile(abs(e[ok])/np.maximum(med[ok],2),90)))
if 'corrige' in sys.argv:
    R=np.load('mov.npy');i=np.arange(len(R));m=gf(median_filter(np.interp(i,i[ok],med[ok]),9,mode='nearest'),3,mode='nearest');k=HH[:-1]<3.2;R[k,2]=(m/24)[k];np.save('mov.npy',R);np.save('suelo_ok.npy',k&(np.convolve(ok,np.ones(9),'same')>2))
