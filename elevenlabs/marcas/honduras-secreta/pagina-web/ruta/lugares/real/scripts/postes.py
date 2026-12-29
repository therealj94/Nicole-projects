import cv2,numpy as np
rng=np.random.default_rng(3);n=cv2.GaussianBlur(rng.random((1536,1700)).astype('f4'),(0,0),60,sigmaY=20);n=(n-n.min())/(n.max()-n.min());y=np.arange(1536,dtype='f4')[:,None]
HZ=768.
for i in range(0,48):
    im=cv2.imread(f'lg0/{i+1:04d}.jpg');g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)
    if 2<=i<=36:
        q=cv2.copyMakeBorder(g,0,0,140,140,cv2.BORDER_REFLECT);c=cv2.morphologyEx(cv2.GaussianBlur(q,(5,5),0),cv2.MORPH_CLOSE,np.ones((1,121 if i>24 else 81),'u1'))[:,140:-140]
        m=((c.astype(int)-cv2.GaussianBlur(g,(5,5),0))>5).astype('u1');m[:772]=0
        if i<14:m[:, :0]=0
        m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((36,1),'u1'));m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((90,5),'u1'))
        k,l,s,_=cv2.connectedComponentsWithStats(m);M=np.zeros_like(m)
        for a in range(1,k):
            x,yy,w,h,_a=s[a]
            if h>60 and h>w*1.2 and w<170:M[l==a]=1
        # no toca juncos de las orillas en los primeros cuadros
        if i<5:M[980:, :150]=0;M[1150:,700:]=0
        elif i<8:M[980:, :60]=0;M[1200:,800:]=0
        M=cv2.dilate(M,np.ones((61,37),'u1'));o=im.astype('f4');X=np.arange(864)
        S=cv2.GaussianBlur(im,(0,0),3).astype('f4');D=np.clip(np.roll(im.astype('f4')-S,97 if i%2 else -97,1),-5,5)
        for r in np.flatnonzero(M.any(1)):
            b=M[r]>0
            if (~b).sum()<50:continue
            for ch in range(3):o[r,b,ch]=np.interp(X[b],X[~b],S[r,~b,ch])+D[r,b,ch]
        a=cv2.GaussianBlur(M.astype('f4'),(0,0),4)[...,None];im2=im*(1-np.clip(a*1.6,0,1))+o*np.clip(a*1.6,0,1)
        # suaviza en vertical solo lo rellenado
        bl=cv2.GaussianBlur(im2,(0,0),1,sigmaY=4);im=im2*(1-a*.5)+bl*a*.5
    im=np.asarray(im,'f4')
    k=np.interp(i,[0,4,24,47],[0,.95,.9,0]);k=k*k*(3-2*k);r=y-HZ;s=np.where(r<0,np.exp(-(r/62)**2),np.exp(-(r/34)**2));m=np.clip(s*(.85+.35*n[:,i*3:i*3+864]),0,1)*k
    col=im[600:690].reshape(-1,3).mean(0)*.97;im=im*(1-m[...,None])+col*m[...,None]
    cv2.imwrite(f'm_laguna/f/{i+1:04d}.jpg',np.clip(im,0,255).astype('u1'),[1,96])
