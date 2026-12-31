"""Convierte las hojas generadas en texturas y recortes de la prueba. python3 prepara.py carpeta_hojas"""
import sys,json,numpy as np,cv2
G=sys.argv[1]+'/';S='cosas/';L=lambda n:cv2.imread(G+n+'.jpg').astype(np.float32)
def w(n,i,q=82):cv2.imwrite(S+n+'.webp',np.clip(i,0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,q])
def rs(i,W,H):return cv2.resize(i,(W,H),interpolation=cv2.INTER_AREA)
def llave(i,azul=False):
    B,Gr,R=i[...,0],i[...,1],i[...,2];m=(B-np.maximum(R,Gr)) if azul else (np.minimum(R,B)-Gr);k=np.median(i[:20].reshape(-1,3),0)
    a=1-np.clip((m-(45 if azul else 40))/(np.percentile(m,99)*.86-45),0,1);c=(i-(1-a[...,None])*k)/np.maximum(a,.12)[...,None]
    # sin tinte del fondo en los bordes
    d=cv2.erode((a>.98).astype(np.uint8),np.ones((5,5)))==0;c=np.clip(c,0,255)
    if azul:c[...,0]=np.where(d,np.minimum(c[...,0],np.maximum(c[...,1],c[...,2])*.92),c[...,0])
    else:
        t=np.maximum(np.minimum(c[...,0],c[...,2])-c[...,1]*1.05,0);
        for q in(0,2):c[...,q]=np.where(d,c[...,q]-t,c[...,q])
    return np.dstack([c,a*255])
def junta(o,a): # baja de tamaño con alfa y rellena el color bajo lo transparente
    p=o.copy();p[...,:3]*=o[...,3:]/255;p=rs(p,*a);al=p[...,3:]/255;c=p[...,:3]/np.maximum(al,1e-3);v=(al[...,0]>.3)
    acc=np.where(v[...,None],c,0).astype(np.float32);we=v.astype(np.float32);out=acc.copy();ok=v.copy()
    for s in(3,7,15,41,101):
        b=cv2.blur(acc,(s,s));q=cv2.blur(we,(s,s));f=(~ok)&(q>1e-3);out[f]=(b/np.maximum(q,1e-6)[...,None])[f];ok|=f
    return np.dstack([out,p[...,3]])
def sin_costura(i,n):
    i=rs(i,n+n//8,n+n//8);b=n//8;o=i[:n,:n].copy();r=np.linspace(0,1,b)[None,:,None];o[:,:b]=i[:n,:b]*r+i[:n,n:n+b]*(1-r);z=i[n:n+b,:n].copy();z[:,:b]=i[n:n+b,:b]*r+i[n:n+b,n:n+b]*(1-r);o[:b]=o[:b]*r.transpose(1,0,2)+z*(1-r.transpose(1,0,2))
    m=cv2.resize(cv2.GaussianBlur(np.tile(rs(o,64,64),(3,3,1)),(0,0),12),(3*n,3*n),interpolation=cv2.INTER_CUBIC)[n:2*n,n:2*n];return o*(m.mean((0,1))/m)**.85
def normal(o,f,n):
    g=cv2.GaussianBlur(np.tile(o.mean(2),(3,3)),(0,0),1.6);l=cv2.blur(cv2.blur(g,(61,61)),(61,61));h=np.clip((g-l)/70+.55,0,1);N=o.shape[0];x=cv2.Sobel(h,5,1,0,ksize=3)*f;y=cv2.Sobel(h,5,0,1,ksize=3)*f;q=np.sqrt(x*x+y*y+1)
    return rs(np.dstack([h*255,(y/q*.5+.5)*255,(-x/q*.5+.5)*255])[N:2*N,N:2*N],n,n)
s=L('suelos');h=s.shape[0]//2
for n,(a,b),f in(('adoquin',(0,0),2.2),('losa',(0,1),1.4),('tierra',(1,0),2.),('grama',(1,1),2.)):
    o=sin_costura(s[a*h+12:a*h+h-12,b*h+12:b*h+h-12],1024);w('s_'+n,o,80);w('s_'+n+'_n',normal(o,f,512),80)
v=L('varios');h=v.shape[0]//2
t=v[4:h-4,6:h-4];w('teja',sin_costura(t,512));w('madera',sin_costura(v[h+4:-4,4:h-4],512));b=v[h+4:-4,h+4:-4];w('bordillo',rs(b,512,128))
c=L('casas');H=c.shape[0]//4;w('casas',np.vstack([rs(c[k*H+(26 if k==1 else 6):(k+1)*H-6],2048,384 if k<3 else 384) for k in range(4)]),84)
p=L('pano');w('pano',rs(p,4096,1755),80);w('pano_chico',rs(p,512,220),80)
at={}
for n,az in(('matas',True),('gente',False)):
    o=llave(L(n),az);H=o.shape[0]//3;W=o.shape[1]//4;C=512;A=np.zeros((3*C,4*C,4),np.float32);NO={'matas':'palma guanacaste pino guineo cafe_rojo cafe cafe_fila buganvilia zacate heliconia maceta seto'.split(),'gente':'gente1 gente2 gente3 gente4 gente5 gente6 flecha1 flecha3 saco cajas tinajas canasto'.split()}[n]
    for k in range(12):
        r,q=divmod(k,4);e=junta(o[r*H:(r+1)*H,q*W:(q+1)*W],(C,C));e[:2]=0;e[-2:]=0;e[:,:2]=0;e[:,-2:]=0;A[r*C:(r+1)*C,q*C:(q+1)*C]=e
        ys,xs=np.where(e[...,3]>110);x0,x1,y0,y1=xs.min()-2,xs.max()+3,ys.min()-2,ys.max()+1;at[NO[k]]=[n,*[round(float(u),5) for u in((q*C+x0)/(4*C),1-(r*C+y1)/(3*C),(q*C+x1)/(4*C),1-(r*C+y0)/(3*C),(x1-x0)/(y1-y0))]]
    w(n,A,84)
o=llave(L('arco'));o=o[60:3260];a=junta(o,(2048,1403));w('arco',a,88)
o=llave(L('puestos'));H=o.shape[0]//3;W=o.shape[1]//4;C=512;A=np.zeros((3*C,4*C,4),np.float32)
for k in range(12):
    r,q=divmod(k,4);e=o[r*H:(r+1)*H,q*W:(q+1)*W];A[r*C:(r+1)*C,q*C:(q+1)*C]=junta(e,(C,C))
w('puestos',A,86);json.dump(at,open(S+'recortes.json','w'))
# banderitas: recortes limpios de la lámina del arco, en fila de 10 celdas
a=cv2.imread(S+'arco.webp',cv2.IMREAD_UNCHANGED).astype(np.float32);F=np.zeros((128,1280,4),np.float32)
Q=[[71,153,113,201],[121,160,165,200],[167,146,208,195],[648,147,692,199],[698,160,742,200],[747,152,788,200],[94,254,119,301],[133,264,158,314],[171,276,197,321],[213,270,238,317]]
for i,(x0,y0,x1,y1) in enumerate(Q):
    k=2048/859;e=a[int((y0-3)*k):int((y1+3)*k),int((x0-4)*k):int((x1+4)*k)].copy();mx=e[...,:3].max(2);mn=e[...,:3].min(2);m=((mx>105)&(((mx-mn)>70)|(mx>150))&(e[...,3]>120)).astype(np.uint8)
    n,l,st,_=cv2.connectedComponentsWithStats(cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((3,3))));l=(l==1+st[1:,4].argmax());l[:,:14]=l[:,:14]&(i!=3)
    if i>5:
        h=np.zeros(l.shape,np.uint8);cv2.fillConvexPoly(h,cv2.convexHull(np.argwhere(l)[:,::-1].astype(np.int32)),1);l=cv2.erode(h,np.ones((3,3)))>0
    ys,xs=np.where(l);e[...,3]=cv2.GaussianBlur(l.astype(np.float32),(3,3),0)*255;e=e[ys.min():ys.max()+1,xs.min():xs.max()+1]
    F[4:124,i*128+4:i*128+124]=junta(e,(120,120))
w('banderas',F,88)
