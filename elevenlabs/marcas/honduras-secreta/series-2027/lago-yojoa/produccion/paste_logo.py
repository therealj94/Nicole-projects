import cv2,numpy as np,json
L=cv2.imread('/home/user/Nicole-projects/elevenlabs/marcas/honduras-secreta/logo_honduras_secreta_oficial.png',cv2.IMREAD_UNCHANGED)
Q={'01':[[629,1023],[670,1020],[673,1048],[630,1051]],
'02':[[1210,1069],[1271,1067],[1273,1095],[1211,1098]],
'03':[[1253,1650],[1315,1659],[1317,1687],[1252,1677]],
'06':[[250,1042],[307,1047],[309,1078],[252,1072]],
'07':[[1180,880],[1254,882],[1244,920],[1166,916]],
'08':[[740,404],[759,406],[758,417],[740,415]],
'10':[[1042,433],[1168,420],[1170,472],[1043,497]],
'11':[[1082,855],[1162,863],[1162,895],[1081,889]]}
G=1.18
if L.shape[2]==3: L=np.dstack([L,np.full(L.shape[:2],255,np.uint8)])
for k,q in Q.items():
    im=cv2.imread(f'sf/y{k}.png').astype(np.float32)
    q=np.float32(q);c=q.mean(0);q=c+(q-c)*G
    w=int(np.linalg.norm(q[1]-q[0]));h=int(np.linalg.norm(q[3]-q[0]))
    S=4;W,H=max(w*S,80),max(h*S,40)
    # patch color from original center
    m=np.zeros(im.shape[:2],np.uint8);cv2.fillPoly(m,[np.int32(c+(q-c)*0.6)],1)
    bg=np.array(cv2.mean(im,mask=m)[:3],np.float32)
    tex=np.zeros((H,W,3),np.float32)+np.float32([235,240,245])  # light cream
    lh,lw=L.shape[:2];sc=min(W*0.86/lw,H*0.80/lh);nw,nh=int(lw*sc),int(lh*sc)
    lr=cv2.resize(L,(nw,nh),interpolation=cv2.INTER_AREA).astype(np.float32);a=lr[:,:,3:]/255
    x0,y0=(W-nw)//2,(H-nh)//2
    tex[y0:y0+nh,x0:x0+nw]=tex[y0:y0+nh,x0:x0+nw]*(1-a)+lr[:,:,:3]*a
    # shading: scale by luminance ratio of patch vs cream
    lum=bg.mean()/240.0;tex*=np.clip(lum,0.6,1.1)
    al=np.zeros((H,W),np.float32);r=max(3,S*2);cv2.rectangle(al,(r,r),(W-r,H-r),1,-1);al=cv2.GaussianBlur(al,(0,0),r*0.6)
    M=cv2.getPerspectiveTransform(np.float32([[0,0],[W,0],[W,H],[0,H]]),q)
    wt=cv2.warpPerspective(tex,M,(im.shape[1],im.shape[0]),flags=cv2.INTER_AREA)
    wa=cv2.warpPerspective(al,M,(im.shape[1],im.shape[0]))[:,:,None]*0.97
    out=im*(1-wa)+wt*wa
    cv2.imwrite(f'sf_logo/y{k}.png',out.astype(np.uint8))
    cx,cy=c.astype(int);rr=int(max(w,h)*1.6)
    cr=out[max(cy-rr,0):cy+rr,max(cx-rr,0):cx+rr];cv2.imwrite(f'chk/lg{k}.jpg',cv2.resize(cr,(300,300)))
import glob
cv2.imwrite('chk/logos.jpg',np.hstack([cv2.imread(f'chk/lg{k}.jpg') for k in Q]))
