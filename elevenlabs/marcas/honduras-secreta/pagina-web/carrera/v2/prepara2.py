"""Segunda ronda: cielo celeste, casas con volumen, mercadería gigante, cafetal, agua y polvo. python3 prepara2.py carpeta_hojas"""
import sys,json,re,numpy as np,cv2
src=open('prepara.py').read();exec(src[:src.index("s=L('suelos')")])
# cielo: más celeste arriba, montaña más clara y verde
p=L('pano')/255.;p=rs(p,4096,1752);h=np.linspace(1,0,1752)[:,None,None];mon=np.clip((.50-h)/.06,0,1)
c=p**(1-.30*mon);l=c.mean(2,keepdims=True);c=l+(c-l)*(1+.22*mon);cie=np.clip((h-.42)/.35,0,1);azul=np.array([.93,.73,.42]);ng=np.clip(1-l/.62,0,1)
c=c+(1-c)*.10*cie;l2=c.mean(2,keepdims=True);sat=np.clip((c[...,:1]-c[...,2:])*3,0,1);c=c*(1-cie*sat*.42)+cie*sat*.42*azul*(l2*.55+.62);g=c*255
w('pano',g,82);w('pano_chico',rs(g.astype(np.float32),512,220),80)
at=json.load(open(S+'recortes.json'))
def hoja(n,sal,az,nom,C,dur=1.):
    o=llave(L(n),az);o[...,3]=np.clip(o[...,3]*dur,0,255);H=o.shape[0]//3;W=o.shape[1]//4;A=np.zeros((3*C,4*C,4),np.float32)
    for k in range(12):
        r,q=divmod(k,4);e=o[r*H:(r+1)*H,q*W:(q+1)*W];m=(e[...,3]>120).astype(np.uint8);nl,lb,st,_=cv2.connectedComponentsWithStats(cv2.dilate(m,np.ones((9,9))));big=1+st[1:,4].argmax()
        for j in range(1,nl):
            if j!=big and st[j,4]<st[big,4]*.004:e[lb==j]=0
        ys,xs=np.where(e[...,3]>110);x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max();e=e[max(0,y0-6):y1+7,max(0,x0-6):x1+7];ec=min((C-8)/e.shape[0],(C-8)/e.shape[1]);tw,th=int(e.shape[1]*ec),int(e.shape[0]*ec);e=junta(e,(tw,th))
        X=q*C+(C-tw)//2;Y=r*C+C-4-th;A[Y:Y+th,X:X+tw]=e
        if sal=='cafetal' and k<3:A[Y:Y+th,X:X+tw,0]=np.minimum(A[Y:Y+th,X:X+tw,0],A[Y:Y+th,X:X+tw,1]*.72)
        m=e[...,3]>110;ys,xs=np.where(m);x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
        at[nom[k]]=[sal,*[round(float(u),5) for u in((X+x0)/(4*C),1-(Y+y1)/(3*C),(X+x1)/(4*C),1-(Y+y0)/(3*C),(x1-x0)/(y1-y0))]]
    w(sal,A,86)
hoja('merc','merca',False,'mangos bananos sandias pinas ollota ollas costal naranjas cajones cacao barril mantas'.split(),640,1.25)
hoja('cafe','cafetal',True,'ceiba arbol bambu casita galera mesa carreta sacos muro cerco cortadores canasta'.split(),768)
json.dump(at,open(S+'recortes.json','w'))
# casas: 3 casas x 4 ángulos, franja útil de la celda (.155 a .78)
o=llave(L('casas'));o[...,3]=np.clip(o[...,3]*1.3,0,255);H=o.shape[0]//3;W=o.shape[1]//4;A=np.zeros((3*640,4096,4),np.float32)
for k in range(12):
    r,q=divmod(k,4);e=o[r*H+int(.155*H):r*H+int(.78*H),q*W:(q+1)*W];A[r*640:(r+1)*640,q*1024:(q+1)*1024]=junta(e,(1024,640))
l=A[...,:3].mean(2,keepdims=True);A[...,:3]=l+(A[...,:3]-l)*1.18;A[...,:3]=255*np.clip(A[...,:3]/255,0,1)**.86;w('casas',A,86)
# agua, neblina y polvo: la luz de la foto pasa a transparencia
f=L('fx');H=f.shape[0]//3;W=f.shape[1]//4;C=256;A=np.zeros((3*C,4*C,4),np.float32);yy,xx=np.mgrid[0:C,0:C]/(C-1.);bor=np.clip(np.minimum(np.minimum(xx,1-xx),np.minimum(yy,1-yy))/.16,0,1)**.8
for k in range(12):
    r,q=divmod(k,4);e=rs(f[r*H:(r+1)*H,q*W:(q+1)*W],C,C).max(2);a=np.clip((e-10)/(235 if r==0 else 170),0,1)**(.72 if r==0 else .9)*(bor if r else np.clip(bor*3,0,1));z=A[r*C:(r+1)*C,q*C:(q+1)*C];z[...,:3]=255;z[...,3]=a*255
w('fx',A,88)
# cuadritos llenos de cada malla con relieve (1 = hay foto), para no leer la imagen en el teléfono
def llenos(n,N,y0=0.,y1=1.):
    A=cv2.imread(S+n+'.webp',-1)[...,3];H=A.shape[0]//3;W=A.shape[1]//4;s=[]
    for k in range(12):
        r,q=divmod(k,4);e=A[r*H:(r+1)*H,q*W:(q+1)*W]
        for j in range(N):
            for i in range(N):
                a,b=((j/N-y0)/(y1-y0)*H,((j+1)/N-y0)/(y1-y0)*H);a,b=max(0,int(a)),min(H,int(np.ceil(b)));s.append(int(b>a and (e[a:b,int(i/N*W):int(np.ceil((i+1)/N*W))]>90).any()))
    return np.packbits(np.array(s,np.uint8),bitorder='little').tobytes()
open(S+'llenos_puestos.bin','wb').write(llenos('puestos',40));open(S+'llenos_casas.bin','wb').write(llenos('casas',48,.155,.78))
