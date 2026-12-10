# Logo oficial "impreso" sobre el parche: limpia lo que haya dibujado la IA, conserva luz, tela y costura.
import cv2,numpy as np,json,sys
L=cv2.imread('/home/user/Nicole-projects/elevenlabs/marcas/honduras-secreta/logo_honduras_secreta_oficial.png',cv2.IMREAD_UNCHANGED).astype(np.float32)
Q=json.load(open('quads.json'))
only=sys.argv[1:] or list(Q)
TW=900
def prep_logo(W,H,MX,MY):
    lh,lw=L.shape[:2];sc=min(W*(1-2*MX)/lw,H*(1-2*MY)/lh);nw,nh=int(lw*sc),int(lh*sc)
    lr=cv2.resize(L,(nw,nh),interpolation=cv2.INTER_AREA)
    can=np.zeros((H,W,4),np.float32);x0,y0=(W-nw)//2,(H-nh)//2;can[y0:y0+nh,x0:x0+nw]=lr;return can
tiles=[]
for k in only:
    d=Q[k];q=np.float32(d['q']);im=cv2.imread(f'sf/c{k}.png').astype(np.float32);Hh,Ww=im.shape[:2]
    w=np.linalg.norm(q[1]-q[0]);h=np.linalg.norm(q[3]-q[0]);TH=int(TW*h/w)
    R=np.float32([[0,0],[TW,0],[TW,TH],[0,TH]])
    Mi=cv2.getPerspectiveTransform(q,R);M=cv2.getPerspectiveTransform(R,q)
    t=cv2.warpPerspective(im,Mi,(TW,TH),flags=cv2.INTER_CUBIC)
    ins=d.get('clean',0.025);ix,iy=max(3,int(TW*ins)),max(3,int(TH*ins*1.5))
    hsv=cv2.cvtColor(np.clip(t,0,255).astype(np.uint8),cv2.COLOR_BGR2HSV)
    ring=np.zeros((TH,TW),bool);bx,by=int(TW*0.07),int(TH*0.11)
    ring[:by,:]=True;ring[-by:,:]=True;ring[:,:bx]=True;ring[:,-bx:]=True
    v=t.mean(2);med=np.median(v[ring])
    r2=ring&(hsv[:,:,1]<70)&(np.abs(v-med)<35)
    ring=r2 if r2.sum()>TW*TH*0.05 else ring
    yy,xx=np.nonzero(ring);A=np.c_[xx/TW,yy/TH,np.ones_like(xx)]
    plane=np.zeros((TH,TW,3),np.float32);X,Y=np.meshgrid(np.arange(TW)/TW,np.arange(TH)/TH)
    for c in range(3):
        co,*_=np.linalg.lstsq(A,t[yy,xx,c],rcond=None);plane[:,:,c]=co[0]*X+co[1]*Y+co[2]
    plane=np.clip(plane,0,255)
    rng=np.random.default_rng(1);noise=cv2.GaussianBlur(rng.normal(0,1,(TH,TW)).astype(np.float32),(0,0),1.0)[:,:,None]*4
    cm=np.zeros((TH,TW),np.float32);cm[iy:TH-iy,ix:TW-ix]=1;cm=cv2.GaussianBlur(cm,(0,0),1.5)[:,:,None]
    base=t*(1-cm)+(plane+noise)*cm
    # costura punteada
    st=np.zeros((TH,TW),np.uint8);sx,sy=int(TW*0.045),int(TH*0.075);dl=max(6,TW//60)
    pts=[(sx,sy),(TW-sx,sy),(TW-sx,TH-sy),(sx,TH-sy),(sx,sy)]
    for (x1,y1),(x2,y2) in zip(pts,pts[1:]):
        n=int(np.hypot(x2-x1,y2-y1)//(2*dl))
        for i in range(n):
            a0=i*2*dl/np.hypot(x2-x1,y2-y1);a1=(i*2*dl+dl)/np.hypot(x2-x1,y2-y1)
            cv2.line(st,(int(x1+(x2-x1)*a0),int(y1+(y2-y1)*a0)),(int(x1+(x2-x1)*a1),int(y1+(y2-y1)*a1)),255,max(2,TW//300))
    stf=cv2.GaussianBlur(st.astype(np.float32)/255,(0,0),1.2)[:,:,None]*cm
    base=base*(1-stf*0.22)
    # logo
    can=prep_logo(TW,TH,d.get('mx',0.09),d.get('my',0.14))
    a=np.clip(can[:,:,3:]/255*1.3,0,1)**0.85;col=can[:,:,:3]
    lum=plane.mean(2,keepdims=True)/max(plane.mean(),1)
    ink=np.clip(col*np.minimum(lum,1.05),0,255);g=ink.mean(2,keepdims=True);ink=np.clip(g+(ink-g)*1.2,0,255)
    tex=base*(1-a)+(ink+noise*0.6)*a
    blur=max(0.0,TW/w*0.35);tex=cv2.GaussianBlur(tex,(0,0),blur) if blur>0.5 else tex
    wt=cv2.warpPerspective(tex,M,(Ww,Hh),flags=cv2.INTER_AREA)
    m=np.zeros((TH,TW),np.float32);m[2:-2,2:-2]=1;wm=cv2.warpPerspective(m,M,(Ww,Hh),flags=cv2.INTER_LINEAR)[:,:,None]
    wm=cv2.GaussianBlur(wm,(0,0),0.8)[:,:,None] if wm.ndim==3 else wm
    out=im*(1-wm)+wt*wm
    cv2.imwrite(f'sf_logo/c{k}.png',np.clip(out,0,255).astype(np.uint8))
    c=q.mean(0).astype(int);r=int(max(w,h)*0.75)+8
    crop=np.clip(out,0,255).astype(np.uint8)[max(0,c[1]-r):c[1]+r,max(0,c[0]-r):c[0]+r]
    tiles.append(cv2.resize(crop,(360,360),interpolation=cv2.INTER_CUBIC))
cv2.imwrite('chk/logos.jpg',np.hstack(tiles))
