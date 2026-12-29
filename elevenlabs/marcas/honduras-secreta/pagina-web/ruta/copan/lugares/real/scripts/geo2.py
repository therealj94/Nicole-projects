# datos del juego: camino de cámara, rejillas de agua libre y estorbos, guía, luz
import numpy as np,cv2,json,base64,sys
from scipy.ndimage import median_filter,gaussian_filter1d as gf,binary_erosion,distance_transform_edt
W,H=864,1536;F=1536/2/np.tan(np.radians(73.7/2));HC=2.4;FPS=24;SAL=sys.argv[1];cfg=json.load(open('cfg.json'));ID=cfg['id'];PISO=cfg.get('alto_libre',.3)
Pn=np.load('plano.npy');R=np.load('mov.npy');N=len(R)+1;import os;HZ=np.load('hz.npy') if os.path.exists('hz.npy') else np.full(N,HC)
def modo(i):
    m=cfg.get('modo','tierra')
    for a,b in cfg.get('modos',[]):
        if i/FPS>=a:m=b
    return m
malo=(R[:,5]>3)|(R[:,4]<40)
mv=malo&~np.load('suelo_ok.npy') if os.path.exists('suelo_ok.npy') else malo  # donde se midio en el piso, la velocidad vale aunque el flujo sea malo
def lis(v,a,b,malo=malo):
    v=v.copy();i=np.arange(len(v));v[malo]=np.interp(i[malo],i[~malo],v[~malo]);return gf(median_filter(v,a,mode='nearest'),b,mode='nearest')
Tz=lis(R[:,2],9,2.5,mv);w=lis(R[:,0],7,2);tx=lis(R[:,3],9,3);print('malos',malo.sum(),'recorrido m',Tz.sum(),'vel',(Tz[::24]*24).round(1))
pa=np.r_[0,np.cumsum(-w)];px=[0];pz=[0]
for i in range(N-1):
    a=(pa[i]+pa[i+1])/2;px.append(px[-1]+Tz[i]*np.sin(a)+tx[i]*np.cos(a));pz.append(pz[-1]+Tz[i]*np.cos(a)-tx[i]*np.sin(a))
px,pz=np.array(px),np.array(pz)
hz=8;NT=(N-1)//3+1;x0,dx,nx=-5,.2,50;z0,dz,nz=3.4,.4,25
cache={}
def nube(i):
    if i in cache:return cache[i]
    d=np.load(f'd/{i+1:04d}.npy').astype('f4');h,wd=d.shape;s=H/h;HC=HZ[i];q=np.clip(d/Pn[i,0]/(F*HC),1e-4,2);ys,xs=np.mgrid[0:h:2,0:wd:2];z=1/q[::2,::2];y=(ys+.5)*s-Pn[i,1];x=((xs+.5)*s-W/2)/F*z;al=HC-y/F*z
    k=(z<16)&(np.abs(x)<9)&(al<HC+1);cl=np.where((al>max(.4,HC-2.9))&(al<HC-.2),1,np.where(np.abs(al)<.35,0,3)) if modo(i)=='vuelo' else np.where(al<PISO,0,np.where(al<1.25,1,2));r=(x[k],z[k],cl[k]);cache[i]=r
    for j in [j for j in cache if j<i-30]:del cache[j]
    return r
xs_=x0+(np.arange(nx)+.5)*dx;AG=np.zeros((NT,nz,nx),bool);AI=AG.copy()
for k in range(NT):
    i=k*3;V=np.zeros((4,nz,nx));vu=modo(i)=='vuelo'
    for j in range(max(0,i-12),min(N,i+7),3):
        if j<0:continue
        x,z,c=nube(j)
        if (modo(j)=='vuelo')!=vu:continue
        cx,sx=np.cos(pa[j]),np.sin(pa[j]);X=px[j]+cx*x+sx*z;Z=pz[j]-sx*x+cx*z
        a=X-px[i];b=Z-pz[i];ca,sa=np.cos(pa[i]),np.sin(pa[i]);x2=ca*a-sa*b;z2=sa*a+ca*b
        u=((x2-x0)/dx).astype(int);v=((z2-z0)/dz).astype(int);o=(u>=0)&(u<nx)&(v>=0)&(v<nz);wt=(z[o]/6)**2
        np.add.at(V,(c[o],v[o],u[o]),wt)
    lib=(V[0]>4)&(V[1]<np.maximum(6,V[0]*.35));AG[k]=~lib;AI[k]=V[2]>45
    if vu:AG[k]=AI[k]=(~lib if cfg.get('cerrado') and HZ[i]<2.6 else V[1]>30)  # cerrado: tunel, solo es libre donde se ve piso
for a,b,ancho in cfg.get('piso',[]): # muelle: ahi el piso es la madera, transitable en su ancho
    for k in range(int(a*hz),min(NT,int(b*hz)+1)):
        xs_=x0+(np.arange(nx)+.5)*dx;AG[k][:,np.abs(xs_)<ancho]=0;AI[k][:,np.abs(xs_)<ancho]=0
# limpia: huecos de un cuadro
AG=median_filter(AG.astype('u1'),(3,3,3))>0;AI=median_filter(AI.astype('u1'),(3,1,3))>0
# volando: por donde paso la camara cabe el que vuela (puertas, tunel); se abre un corredor alrededor de su camino
for k in range(NT):
    i=k*3
    if modo(i)!='vuelo':continue
    j=np.arange(i,min(N,i+140));ca,sa=np.cos(pa[i]),np.sin(pa[i]);a_,b_=px[j]-px[i],pz[j]-pz[i];xl=ca*a_-sa*b_;zl=sa*a_+ca*b_
    if zl.max()<1:continue
    o=np.maximum.accumulate(zl);zc=z0+(np.arange(nz)+.5)*dz;xc=np.interp(zc,o,xl);AG[k]&=np.abs(xs_[None]-xc[:,None])>.95;AI[k]&=np.abs(xs_[None]-xc[:,None])>.95
# guía por programación dinámica en z=6.4
kz=int((6.4-z0)/dz);xs=x0+(np.arange(nx)+.5)*dx;co=np.zeros((NT,nx))
for k in range(NT):
    fr=~AG[k,max(0,kz-2):kz+4].any(0);dd=distance_transform_edt(np.r_[False,fr,False])[1:-1]*dx;co[k]=np.where(fr,3*np.exp(-dd*1.6),60)+(np.abs(xs)>cfg.get('ancho',2.1))*40+.12*xs**2
D=np.zeros_like(co);B=np.zeros((NT,nx),int);D[0]=co[0];mv=np.abs(np.arange(nx)[:,None]-np.arange(nx))*dx;pen=np.where(mv>.45,1e3,mv**2*14)
for k in range(1,NT):
    c=D[k-1][None]+pen;B[k]=c.argmin(1);D[k]=c.min(1)+co[k]
g=[D[-1].argmin()]
for k in range(NT-1,0,-1):g.append(B[k][g[-1]])
gx=gf(xs[np.array(g[::-1])],2.2,mode='nearest');gz=6.4+.5*np.sin(np.arange(NT)/hz*.9)
for _ in range(6): # la guia va por el centro del hueco cuando un lado queda a menos de 1.4 m
    g2=gx.copy()
    for k in range(NT):
        f=~AG[max(0,k-1):k+2,kz].any(0);i=int(round((gx[k]-x0)/dx))
        if not f[i]:continue
        a=b=i
        while a>0 and f[a-1]:a-=1
        while b<nx-1 and f[b+1]:b+=1
        l,r_=(i-a)*dx,(b-i)*dx
        if min(l,r_)<1.4:g2[k]+=np.clip((r_-l)/2,-1.4+l if l<1.4 else 0,0) if r_<l else np.clip((r_-l)/2,0,1.4-l)
    gx=gf(g2,1.2,mode='nearest')
bloq=[k for k in range(NT) if AG[k,kz,int((gx[k]-x0)/dx)]];print('guía bloqueada en',[round(k/hz,2) for k in bloq])
print('ancho libre',[round(float((~AG[k,kz]).sum()*dx),1) for k in range(0,NT,4)])
cam=lambda i:(px[i],pz[i],np.cos(pa[i]),np.sin(pa[i]))
def mundo(i,x,z):a,b,c,s=cam(i);return a+c*x+s*z,b-s*x+c*z
def acam(i,X,Z):a,b,c,s=cam(i);A,Bb=X-a,Z-b;return c*A-s*Bb,s*A+c*Bb
GW=np.array([mundo(min(k*3,N-1),gx[k],6.4) for k in range(NT)])
gu=[]
for k in range(NT):
    i=min(k*3,N-1);q=np.array([acam(i,*p) for p in GW]);zc=15.5+1.2*np.sin(k/hz*.7);a=q[k:];
    if a[:,1].max()>zc: x=np.interp(zc,a[:,1],a[:,0])
    else: x=a[-1,0]*(zc/max(a[-1,1],1))
    gu.append([round(float(x),3),round(float(zc),2)])
# espacio libre a cada lado de la guia y sitios (anclas) donde cabe una pieza dejando paso
lib=[]
for k in range(NT):
    f=~AG[max(0,k-1):k+2,kz].any(0);i=int(round((gx[k]-x0)/dx));a=b=i
    while a>0 and f[a-1]:a-=1
    while b<nx-1 and f[b+1]:b+=1
    lib.append([round(max(0,(i-a)*dx),1),round(max(0,(b-i)*dx),1)])
anc=[]
for tipo,r in cfg['anclas']:
    mejor=None
    for k in range(int(2.5*hz),NT-int(2*hz)):
        if any(abs(k/hz-q['t'])<1.4 for q in anc):continue
        l=lib[k];lado=1 if l[1]>=l[0] else -1;esp=max(l)
        paso_=esp+min(l)-2*r
        if esp<2*r-.6 or paso_<2.4:continue
        x=gx[k]+lado*(esp-r);v=esp+(.6 if tipo in('cofre','refugio') and k/hz>12 else 0)
        if mejor is None or v>mejor[0]:mejor=(v,k,x)
    if mejor is None:print('sin sitio para',tipo);continue
    _,k,x=mejor;X,Z=mundo(min(k*3,N-1),x,6.4);anc.append(dict(tipo=tipo,t=round(k/hz,2),x=round(float(X),2),z=round(float(Z),2),r=r,lado=round(float(x-gx[k]),2)))
anc.sort(key=lambda q:q['t']);print('anclas',[(q['tipo'],q['t'],q['lado']) for q in anc]);print('estrecho',[round(k/hz,1) for k in range(NT) if min(lib[k])<1.2])
ch=[]
for t0,n,y,am in cfg['chispas']:
    for j in range(n):
        t=t0+j*.2;k=t*hz;x=np.interp(k,range(NT),gx)+am*np.sin(j/(n-1)*np.pi);i=int(min(t*FPS,N-1));kk=min(int(k),NT-1)
        if y<1 and AG[kk,kz,int((x-x0)/dx)]:x=np.interp(k,range(NT),gx)
        X,Z=mundo(i,x,6.4);h=.75 if y<1 else y+.55*np.sin(j/(n-1)*np.pi);ch.append([round(float(X),3),round(float(Z),3),round(h,2),i])
ol=[]
for t0,off in cfg['ollas']:
    k=int(t0*hz);x=float(gx[k])+off;X,Z=mundo(min(int(t0*FPS),N-1),x,6.4);ol.append([round(float(X),3),round(float(Z),3),int(t0*FPS)])
lz={k:[] for k in('cielo','suelo','fondo','lados')};paso=6
for i in range(0,N,paso):
    m=(cv2.resize(cv2.imread(f'f/{i+1:04d}.jpg'),(54,96),interpolation=cv2.INTER_AREA)[...,::-1]/255.)**2.2
    for k,r in(('cielo',m[:26]),('suelo',m[62:]),('fondo',m[36:50,17:37]),('lados',np.concatenate([m[25:60,:12],m[25:60,-12:]],1))):lz[k].append([round(float(v),4) for v in np.sort(r.reshape(-1,3),0)[len(r.reshape(-1,3))//3:].mean(0)])
for k in lz:lz[k]=np.round(gf(np.array(lz[k]),1,axis=0,mode='nearest'),4).tolist()
lz.update(hz=FPS/paso,n=len(lz['cielo']))
b64=lambda A:base64.b64encode(np.packbits(A.reshape(-1),bitorder='little').tobytes()).decode()
r3=lambda a:[round(float(v),4) for v in a]
ct=[[t,round(float(np.interp(t*hz,range(NT),gx)),2),6.2] for t in cfg['control']]
json.dump(dict(n=N,fps=FPS,W=W,Hp=H,f=F,H=HC,vc=1536/1968,pu=768/864,pv=1.,video={'a':f'vid/ruta_real/{ID}_a.mp4','b':f'vid/ruta_real/{ID}_b.mp4'},yh=r3(Pn[:,1]/H),px=r3(px),pz=r3(pz),pa=r3(pa),
 g=dict(x0=x0,dx=dx,nx=nx,z0=z0,dz=dz,nz=nz,hz=hz,nt=NT),agua=b64(AG),vuelo=b64(AI),guia=[[round(float(a),3),round(float(b),2)] for a,b in zip(gx,gz)],guazalo=gu,chispas=ch,ollas=ol,id=ID,modo=cfg.get('modo','tierra'),modos=cfg.get('modos',[]),**({'texto':cfg['texto']} if 'texto' in cfg else {}),t0=0,libre=lib,estrecho=[int(min(q)<1.2) for q in lib],anclas=anc,control=ct,saltos=cfg['saltos'],avisos=cfg['avisos'],fin=(N-1)/FPS-.35,luz=lz,**({'Hz':r3(HZ)} if os.path.exists('hz.npy') else {})),open(SAL,'w'),ensure_ascii=False,separators=(',',':'))
np.save('AG.npy',AG);np.save('AI.npy',AI);np.save('gx.npy',gx);import os;print('datos KB',os.path.getsize(SAL)//1024,'chispas',len(ch))
