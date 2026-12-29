# luz.py carpeta ini fin fuerza : empareja en el tiempo la exposicion de cielo y agua (sin tocar los extremos)
import cv2,sys,numpy as np
d,a,b,k=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4]);S=[]
def med(im):
    s=cv2.resize(im,(54,96),interpolation=cv2.INTER_AREA).astype('f4').mean(2);return np.log([s[:34].mean()+4,s[50:].mean()+4])
F=lambda i:f'{d}/f/{i+1:04d}.jpg'
M=np.array([med(cv2.imread(F(i))) for i in range(a,b+1)]);n=len(M);t=np.linspace(0,1,n)[:,None]
obj=M[0]*(1-t)+M[-1]*t;L=.5*obj+.5*np.median(M,0);g=k*(L-M);g=np.clip(g,-.35,.38)
w=np.minimum(1,np.minimum(np.arange(n),n-1-np.arange(n))/14)[:,None];g=g*w;x=np.arange(-15,16);q=np.exp(-(x/6)**2);q/=q.sum()
g=np.stack([np.convolve(np.pad(g[:,j],15,'edge'),q,'valid') for j in(0,1)],1)
y=np.linspace(0,1,1536);m=np.clip((y-.36)/.18,0,1);m=(m*m*(3-2*m))[:,None,None]
for j in range(n):
    im=cv2.imread(F(a+j)).astype('f4')/255;e=np.exp(g[j,0]*(1-m)+g[j,1]*m)
    o=im*e;o=np.where(o>.8,.8+.2*np.tanh((o-.8)/.2),o) if e.max()>1 else o
    cv2.imwrite(F(a+j),(o*255+.5).clip(0,255).astype('u1'),[1,95])
print(np.round(np.exp(g[::12]),2).tolist())
