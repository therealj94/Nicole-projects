# Logo "impreso" sobre el parche: conserva la textura, la luz y la costura del parche original.
import cv2,numpy as np
L=cv2.imread('/home/user/Nicole-projects/elevenlabs/marcas/honduras-secreta/logo_honduras_secreta_oficial.png',cv2.IMREAD_UNCHANGED).astype(np.float32)
Q={'01':[[625,1028],[668,1025],[669,1046],[632,1051]],
'02':[[1223,1064],[1276,1079],[1264,1105],[1205,1092]],
'03':[[1247,1651],[1318,1666],[1299,1700],[1231,1684]],
'06':[[246,1036],[345,1029],[348,1071],[266,1083]],
'07':[[1180,886],[1254,883],[1243,920],[1169,921]],
'08':[[733,405],[755,405],[755,418],[733,418]],
'10':[[1049,443],[1169,421],[1168,475],[1049,488]],
'11':[[1089,860],[1150,863],[1149,903],[1081,892]]}
MX,MY=0.07,0.12   # margen interior (para no tapar la costura)
tiles=[]
for k,q in Q.items():
    im=cv2.imread(f'sf/y{k}.png').astype(np.float32);Hh,Ww=im.shape[:2]
    q=np.float32(q)
    w=np.linalg.norm(q[1]-q[0]);h=np.linalg.norm(q[3]-q[0])
    # logo a 3x del tamaño destino para un remuestreo limpio
    W=int(w*3);H=int(h*3)
    lh,lw=L.shape[:2];sc=min(W*(1-2*MX)/lw,H*(1-2*MY)/lh);nw,nh=max(1,int(lw*sc)),max(1,int(lh*sc))
    # trazos más gruesos para que el logo se lea en tamaño pequeño
    k_=max(1,int(round(lw/nw*0.6)))|1
    Lb=L.copy();Lb[:,:,3]=cv2.dilate(L[:,:,3],np.ones((k_,k_),np.uint8))
    rgb=L[:,:,:3]*(L[:,:,3:]/255.0);aa=cv2.dilate(L[:,:,3],np.ones((k_,k_),np.uint8))
    # rellena el color en el borde engrosado
    for _ in range(3):
        bl=cv2.dilate(rgb,np.ones((k_,k_),np.uint8));msk=(L[:,:,3]<128)[:,:,None];rgb=np.where(msk,bl,rgb)
    Lb[:,:,:3]=rgb;Lb[:,:,3]=aa
    lr=cv2.resize(Lb,(nw,nh),interpolation=cv2.INTER_AREA)
    can=np.zeros((H,W,4),np.float32);x0,y0=(W-nw)//2,(H-nh)//2;can[y0:y0+nh,x0:x0+nw]=lr
    M=cv2.getPerspectiveTransform(np.float32([[0,0],[W,0],[W,H],[0,H]]),q)
    wc=cv2.warpPerspective(can,M,(Ww,Hh),flags=cv2.INTER_AREA)
    a=np.clip(wc[:,:,3:]/255.0*1.35,0,1)**0.8;col=wc[:,:,:3]
    # luz del parche: el parche original suavizado, normalizado a su brillo medio
    m=np.zeros((Hh,Ww),np.uint8);cv2.fillConvexPoly(m,np.int32(q),255)
    pm=np.array(cv2.mean(im,mask=m)[:3],np.float32)
    shade=cv2.GaussianBlur(im,(0,0),max(1.0,w/40))/np.maximum(pm,1)
    shade=np.clip(shade.mean(2,keepdims=True),0.6,1.35)
    # tinta: color del logo con la luz del parche y una pizca del tono crema (aspecto de impresión en tela)
    ink=np.clip(col*np.minimum(shade,1.05),0,255)
    g=ink.mean(2,keepdims=True);ink=np.clip(g+(ink-g)*1.25,0,255)
    grain=(im-cv2.GaussianBlur(im,(0,0),1.2))   # textura de la tela
    out=im*(1-a)+(ink+grain*0.5)*a
    cv2.imwrite(f'sf_logo/y{k}.png',np.clip(out,0,255).astype(np.uint8))
    c=q.mean(0).astype(int);r=int(max(w,h)*0.9)+6
    crop=np.clip(out,0,255).astype(np.uint8)[c[1]-r:c[1]+r,c[0]-r:c[0]+r]
    tiles.append(cv2.resize(crop,(300,300),interpolation=cv2.INTER_CUBIC))
cv2.imwrite('chk/logos2.jpg',np.hstack(tiles))
