import cv2,numpy as np
NT=265
rd=lambda i:cv2.imread(f'plaza_f0/{i:04d}.jpg') if i>0 else cv2.imread(f'tunel_f0/{NT+i-1:04d}.jpg')
K=134;P=np.array([(324,793),(330,784),(340,779),(352,780),(359,788),(360,805),(359,818),(363,840),(361,860),(362,897),(370,906),(378,903),(384,908),(384,915),(389,920),(388,935),(391,940),(390,947),(378,949),(370,948),(340,953),(299,950),(299,913),(318,910),(324,907),(323,860)],'f4')
S=rd(K);m=np.zeros(S.shape[:2],'f4');cv2.fillPoly(m,[(P*16).astype(int)],1.,cv2.LINE_AA,4);m=cv2.GaussianBlur(m,(0,0),.9)
M=np.eye(3);g1=cv2.cvtColor(S,6);cen=np.array([345,905,1.])
for i in range(K-1,-46,-1):
    im=rd(i);g0=cv2.cvtColor(im,6);c=M@cen;s=np.sqrt(abs(np.linalg.det(M[:2,:2])))
    r=np.zeros_like(g1);x,y=c[:2];w=130*s;cv2.rectangle(r,(int(x-w),int(y-1.0*w)),(int(x+w*.7),int(y+w*.35)),255,-1)
    p=cv2.goodFeaturesToTrack(g1,300,.01,4,mask=r);q,st,_=cv2.calcOpticalFlowPyrLK(g1,g0,p,None,winSize=(21,21),maxLevel=3);b,sb,_=cv2.calcOpticalFlowPyrLK(g0,g1,q,None,winSize=(21,21),maxLevel=3)
    ok=(st[:,0]>0)&(np.abs(b-p).max(2)[:,0]<.5);A,inl=cv2.estimateAffinePartial2D(p[ok],q[ok],ransacReprojThreshold=1.2);M=np.r_[A,[[0,0,1]]]@M
    if i%22==0 or i<8 and i%5==0:print(i,ok.sum(),inl.sum(),(M@cen)[:2].round(1),round(s,3))
    sc=np.sqrt(abs(np.linalg.det(M[:2,:2])));Sb=cv2.GaussianBlur(S,(0,0),max(.01,.45*(1/sc-1)+.01)) if sc<.95 else S
    c=M@cen;Q=np.array([[sc,0,c[0]-sc*cen[0]],[0,sc,c[1]-sc*cen[1]]]);pa=cv2.warpAffine(Sb,Q,(864,1536),flags=cv2.INTER_LINEAR);a=cv2.warpAffine(m,Q,(864,1536),flags=cv2.INTER_LINEAR)[...,None]
    if i<1:a=a*np.clip((i+40)/14,0,1)
    cv2.imwrite(f'plaza/f/{i:04d}.jpg' if i>0 else f'tunel/f/{NT+i-1:04d}.jpg',(im*(1-a)+pa*a).clip(0,255).astype('u1'),[1,95]);g1=g0
