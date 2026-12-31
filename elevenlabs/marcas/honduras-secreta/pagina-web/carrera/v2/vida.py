"""Lámina «vida»: guacamayas, garza, pulpa, tablas, granos, hojas, ola, frutas, papel picado y humo. python3 vida.py vida.jpg salida.webp recortes.json"""
import sys,json,numpy as np,cv2
I=cv2.imread(sys.argv[1]).astype(np.float32);H,W=I.shape[0]//3,I.shape[1]//4;C=512
def saca(e,suave=False):
    b=np.median(e[:12].reshape(-1,3),0);B,G,R=e[...,0],e[...,1],e[...,2]
    # el fondo es magenta: rojo y azul altos con verde bajo. m = cuánto fondo queda en cada punto
    m=np.clip((np.minimum(R/b[2],B/b[0])*255-G)/255,0,1)
    a=1-m if suave else np.clip((.93-m)/.50,0,1)
    o=e.copy();k=np.minimum(R,B)>G*1.04;t=np.clip((m-.02)/.2,0,1)*k
    for c in(0,2):o[...,c]=e[...,c]*(1-t)+np.minimum(e[...,c],G*1.05)*t
    return np.dstack([o,a*255])
def baja(e,w,h):
    p=e.copy();p[...,:3]*=p[...,3:]/255;p=cv2.resize(p,(w,h),interpolation=cv2.INTER_AREA);p[...,:3]/=np.maximum(p[...,3:]/255,1e-3);return np.clip(p,0,255)
A=np.zeros((3*C,4*C,4),np.float32);at={}
def pon(n,e,k,caja=(0,0,1,1),um=70):
    m=(e[...,3]>um).astype(np.uint8);ys,xs=np.where(m);e=e[ys.min():ys.max()+1,xs.min():xs.max()+1];w,h=caja[2]*C-10,caja[3]*C-10;f=min(w/e.shape[1],h/e.shape[0]);w,h=int(e.shape[1]*f),int(e.shape[0]*f);e=baja(e,w,h)
    X=int((k%4+caja[0])*C)+5;Y=int((k//4+caja[1])*C)+5;A[Y:Y+h,X:X+w]=e;at[n]=['vida',round(X/(4*C),5),round(1-(Y+h)/(3*C),5),round((X+w)/(4*C),5),round(1-Y/(3*C),5),round(w/h,5)]
cel=lambda k:I[k//4*H+8:(k//4+1)*H-8,k%4*W+8:(k%4+1)*W-8]
for k,n in((0,'guaca1'),(1,'guaca2'),(2,'guaca3'),(3,'garza')):pon(n,saca(cel(k)),k)
pon('pulpa',saca(cel(4)),4)
t=saca(cel(5));h,w=t.shape[:2];M=cv2.getRotationMatrix2D((w/2,h/2),-14,1);t=cv2.warpAffine(t,M,(w,h));ys,_=np.where(t[...,3]>120);y0,y1=ys.min(),ys.max()
for i in range(3):
    z=np.zeros_like(t);a,b=int(y0+(y1-y0)*i/3)+4,int(y0+(y1-y0)*(i+1)/3)-4;z[a:b]=t[a:b];pon(f'tabla{i+1}',z,5,(0,i/3,1,1/3))
g=saca(cel(6))
def partes(e,mn):
    m=(e[...,3]>110).astype(np.uint8);n,lb,st,ce=cv2.connectedComponentsWithStats(m);r=[]
    for j in range(1,n):
        if st[j,4]>mn:
            z=e.copy();z[cv2.dilate((lb==j).astype(np.uint8),np.ones((5,5)))==0]=0;r.append((ce[j],st[j],z))
    return r
pg=[p for p in partes(g,900) if p[1][4]<30000][:6]
print('granos sueltos',len(pg))
pon('granos',g,6)
hj=sorted(partes(saca(cel(7)),2500),key=lambda p:-p[1][4])[:5];print('hojas',len(hj))
for i,p in enumerate(hj):pon(f'hoja{i+1}',p[2],7,((i%3)/3,(i//3)/2,1/3,1/2))
o=saca(cel(8));h,w=o.shape[:2];ys,xs=np.where(o[...,3]>120);x0,x1,yb=xs.min(),xs.max(),ys.max();x=np.arange(w);o[...,3]*=np.clip(np.minimum(x-x0,x1-x)/((x1-x0)*.16),0,1)[None];y=np.arange(h);o[...,3]*=np.clip((yb-y)/((yb-ys.min())*.35),0,1)[:,None];pon('ola',o,8,um=8)
pon('frutas',saca(cel(9)),9);f=saca(cel(9));yy,xx=np.mgrid[:f.shape[0],:f.shape[1]];nj=f.copy();nj[...,3]*=np.clip(62-np.hypot(xx-144,yy-656),0,2)/2;pon('naranja',nj,8,(0,.62,.36,.36))
y,x=np.mgrid[:200,:200];rr=np.clip(1-np.hypot(x-99.5,y-99.5)/99,0,1);lz=np.full((200,200,4),255,np.float32);lz[...,3]=255*np.clip(rr**2.2*.55+np.clip((rr-.62)/.2,0,1),0,1);pon('luz',lz,8,(.4,.62,.36,.36),um=3)
pp=saca(cel(10));q=pp[...,:3];gr=(q.max(2)-q.min(2))<38;l=q.max(2);pp[gr,0]=np.clip(l[gr]*1.15+40,0,235);pp[gr,1]=np.clip(l[gr]*.45+20,0,140);pp[gr,2]=np.clip(l[gr]*1.2+90,0,250) # los papelitos rosados se los come el fondo: se repintan
# cuatro puñados ralos, sin forma de bola: los papelitos se reparten al azar
pz=partes(pp,500);rs_=np.random.RandomState(8);zz=[]
for i in range(4):
    c=np.zeros((620,620,4),np.float32);pu=[]
    for _ in range(400):
        if len(pu)>=13:break
        x,y=rs_.randint(40,580,2)
        if all((x-a)**2+(y-b)**2>92**2 for a,b in pu):pu.append((x,y))
    for x,y in pu:
        ce,st,z=pz[rs_.randint(len(pz))];w_,h_=min(st[2],70),min(st[3],70);q_=z[st[1]:st[1]+h_,st[0]:st[0]+w_];x0,y0=x-w_//2,y-h_//2;x0,y0=max(0,min(620-w_,x0)),max(0,min(620-h_,y0));c[y0:y0+h_,x0:x0+w_]=np.where(q_[...,3:]>60,q_,c[y0:y0+h_,x0:x0+w_])
    pon(f'papel{i+1}',c,10,((i%2)/2,(i//2)/2,.5,.5))
u=saca(cel(11),True);l=u[...,:3].max(2);u[...,:3]=np.clip(l[...,None]*.9+30,0,255);u[...,3]=np.clip((u[...,3]-26)*1.12,0,255);pon('humo',u,11,um=14)
# el color sigue por debajo de lo transparente, para que no salga orilla negra al achicar
m=(A[...,3]<8).astype(np.uint8);b=cv2.blur(A[...,:3]*(1-m[...,None]),(25,25));c=cv2.blur((1-m).astype(np.float32),(25,25));A[...,:3]=np.where(m[...,None],b/np.maximum(c[...,None],1e-3),A[...,:3])
cv2.imwrite(sys.argv[2],np.clip(A,0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,90])
R=json.load(open(sys.argv[3]));R={k:v for k,v in R.items() if v[0]!='vida'};R.update(at);json.dump(R,open(sys.argv[3],'w'));print(sorted(at))
