# bruma.py a b c d fuerza : niebla sobre el horizonte que sube de a a b y se va de c a d (cuadros 0..). Tapa lo que aparece de la nada a lo lejos.
import sys,cv2,numpy as np,glob
a,b,c,d=map(int,sys.argv[1:5]);fz=float(sys.argv[5]);P=np.load('plano.npy')[:,1];rng=np.random.default_rng(4)
n=cv2.GaussianBlur(rng.random((1536,1600)).astype('f4'),(0,0),70,sigmaY=26);n=(n-n.min())/(n.max()-n.min());y=np.arange(1536,dtype='f4')[:,None]
for i in range(a,d):
    k=float(np.interp(i,[a,b,c,d],[0,1,1,0]));k=k*k*(3-2*k)*fz;f=f'f/{i+1:04d}.jpg';im=cv2.imread(f).astype('f4')
    r=y-P[i];s=np.where(r<0,np.exp(-(r/150)**2),np.exp(-(r/85)**2));m=np.clip(s*(.75+.5*n[:,i*2:i*2+864]),0,1)*k
    col=np.percentile(im[max(0,int(P[i])-330):int(P[i])-120].reshape(-1,3),60,0)*.55+np.array([232,228,224])*.45
    cv2.imwrite(f,np.clip(im*(1-m[...,None])+col*m[...,None],0,255).astype('u1'),[1,96])
