#!/usr/bin/env python3
"""Pone el Corazón de Jade correcto (6 piezas) sobre el de la toma ap_1, siguiéndolo cuadro por cuadro.
uso: python3 corazon.py TOMA.mp4 CUADRO_CON_EL_CORAZON.jpg SALIDA.mp4   (necesita opencv y scipy)
Seedance conserva la cámara pero redibuja las piezas al acercarse; aquí el dibujo queda fijo e igual al de ap_2."""
import cv2,numpy as np,subprocess as sp,sys
from scipy.ndimage import gaussian_filter1d
def suave(a,g):
    """Suaviza en el tiempo sin frenar el movimiento en los extremos (reflejo impar)."""
    n=8*g;p=np.concatenate([2*a[:1]-a[n:0:-1],a,2*a[-1:]-a[-2:-n-2:-1]]);return gaussian_filter1d(p,g,axis=0)[n:-n]
src,ref,out=sys.argv[1:4];W,H=1080,1920;A=360
def cuadros():
    """Lee de uno en uno: el video entero en memoria son 750 MB."""
    p=sp.Popen(['ffmpeg','-v','error','-threads','2','-i',src,'-vf','scale=in_color_matrix=bt709,format=bgr24','-f','rawvideo','-'],stdout=sp.PIPE)
    while len(q:=p.stdout.read(W*H*3))==W*H*3: yield np.frombuffer(q,np.uint8).reshape(H,W,3)
    p.wait()
def masc(im,caja,dentro=.8):
    """GrabCut dentro de una caja (x0,y0,x1,y1) alrededor del corazón, a tamaño normalizado."""
    x0,y0,x1,y1=[int(v) for v in caja];w,h=x1-x0,y1-y0;mg=.12
    X0,Y0,X1,Y1=[int(v) for v in(max(0,x0-w*mg),max(0,y0-h*mg),min(im.shape[1],x1+w*mg),min(im.shape[0],y1+h*mg))]
    c=im[Y0:Y1,X0:X1];e=420/max(c.shape[:2]);cs=cv2.resize(c,None,fx=e,fy=e,interpolation=cv2.INTER_AREA if e<1 else cv2.INTER_CUBIC)
    H2,W2=cs.shape[:2];f=cs.astype(np.float32);verde=(f[...,1]>f[...,2]*1.03)&(f[...,1]>f[...,0]*1.02)
    m=np.full((H2,W2),cv2.GC_PR_BGD,np.uint8);m[verde]=cv2.GC_PR_FGD
    B=[((v-o)*e) for v,o in((x0,X0),(y0,Y0),(x1,X0),(y1,Y0))];bw,bh=B[2]-B[0],B[3]-B[1]
    yy,xx=np.mgrid[0:H2,0:W2];u=(xx-B[0])/bw*2-1;v=(yy-B[1])/bh
    # forma aproximada: seguro dentro / seguro fuera
    def cor(k):
        uu,vv=u/k,(v-.45)/k+.45;up=np.where(vv<.3,((np.abs(uu)-.5)/.5)**2+((vv-.3)/.3)**2<=1,False)|((vv>=.12)&(vv<.3)&(np.abs(uu)<.55))
        return up|((vv>=.3)&(vv<=1)&(np.abs(uu)<=np.sqrt(np.clip(1-((vv-.3)/.7),0,1))**.9*1.0))
    m[~(cor(1.13)|((v<.35)&(v>-.05)&(np.abs(u)<1.1)))]=cv2.GC_BGD;m[cor(dentro)]=cv2.GC_FGD
    cv2.grabCut(cs,m,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK)
    r=((m==1)|(m==3)).astype(np.uint8);el=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9));r=cv2.morphologyEx(cv2.morphologyEx(r,cv2.MORPH_OPEN,el),cv2.MORPH_CLOSE,el)
    ct,_=cv2.findContours(r,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);k=max(ct,key=cv2.contourArea)[:,0].astype(float)/e+[X0,Y0]
    return k
def perfil(k):
    x0,y0=k.min(0);x1,y1=k.max(0);cx,cy=(x0+x1)/2,y0+(y1-y0)*.45
    t=(np.arctan2(k[:,1]-cy,k[:,0]-cx)%(2*np.pi))*A/(2*np.pi);r=np.hypot(k[:,0]-cx,k[:,1]-cy);o=np.argsort(t)
    return cx,cy,np.interp(np.arange(A),t[o],r[o],period=A),(x0,y0,x1,y1)
R=cv2.imread(ref);Rh=cv2.resize(R,(W*2,H*2),interpolation=cv2.INTER_AREA);R1=cv2.resize(R,(W,H),interpolation=cv2.INTER_AREA)
kr=masc(R1,(256,966,824,1536),.9);rcx,rcy,rr,_=perfil(kr)
P=[];caja=(480,1040,602,1160)
for f in cuadros():
    for _ in range(2):
        k=masc(f,caja);p=perfil(k);caja=p[3]
    P.append(p)
C=np.array([[p[0],p[1]] for p in P]);Q=np.array([p[2] for p in P])
s=Q.mean(1);print('escala',np.round(s[::12]),'saltos',np.abs(np.diff(s,2)).max().round(2))
C=suave(C,2);sh=Q/s[:,None];s=suave(s,2);sh=gaussian_filter1d(suave(sh,6),1,axis=1,mode='wrap');Q=sh*s[:,None]
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
enc=sp.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','24','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-threads','2','-crf','10',out],stdin=sp.PIPE)
ref_l=None
for i,f in enumerate(cuadros()):
    cx,cy=C[i];dx,dy=xx-cx,yy-cy;th=(np.arctan2(dy,dx)%(2*np.pi))*A/(2*np.pi);d=np.hypot(dx,dy)
    ang=np.arange(A+1);re=np.interp(th,ang,np.append(Q[i],Q[i][0])).astype(np.float32);rf=np.interp(th,ang,np.append(rr,rr[0])).astype(np.float32)
    # crece 1,5 px para tapar el borde del corazón anterior; dentro usa la imagen correcta reducida sin dientes
    esc=s[i]/rr.mean();k=d/(re+1.5)*rf*.985/np.maximum(d,1e-3)
    sig=max(0,.5/esc*.9-.3) ;T=cv2.GaussianBlur(Rh,(0,0),sig*2) if sig>.2 else Rh
    im=cv2.remap(T,((rcx+dx*k)*2+.5).astype(np.float32),((rcy+dy*k)*2+.5).astype(np.float32),cv2.INTER_LINEAR).astype(np.float32)
    a=np.clip(re+1.5-d+.5,0,1.8)/1.8
    zona=(d<re*.9);lo=f[zona].astype(np.float32).mean(0);ln=im[zona].mean(0)
    if i==0: g0=lo.mean()/ln.mean()
    g=np.clip(lo.mean()/ln.mean(),.8,1.25);im=np.clip(im*g,0,255)
    enc.stdin.write((f*(1-a[...,None])+im*a[...,None]).round().astype(np.uint8).tobytes())
enc.stdin.close();enc.wait();print(len(P),'cuadros')
