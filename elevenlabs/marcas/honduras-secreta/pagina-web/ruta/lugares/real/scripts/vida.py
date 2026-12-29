# devuelve la viveza del cuadro aprobado a las tomas (Seedance las apaga). vida(img bgr u1, k 0..1)
import cv2,numpy as np
def vida(im,k=1.):
    if k<=0:return im
    a=im.astype('f4')/255;l=np.clip(a,1e-4,1)
    L=(a*[.0722,.7152,.2126]).sum(2,keepdims=True).astype('f4')
    M=cv2.resize(cv2.GaussianBlur(cv2.resize(L[...,0],None,fx=.125,fy=.125,interpolation=cv2.INTER_AREA),(0,0),5),(im.shape[1],im.shape[0]))[...,None]                       # luz del entorno: levanta sombras grandes, no el detalle
    g=1/(1+.42*np.clip(1-M/.62,0,1));L2=np.clip(L,1e-4,1)**g
    L2=L2+.10*np.sin((L2-.5)*np.pi)*(L2*(1-L2)*4)                         # contraste suave
    b=l*(L2/np.clip(L,1e-3,1));mx,mn=b.max(2,keepdims=True),b.min(2,keepdims=True);s=(mx-mn)/np.clip(mx,1e-3,None)
    b=L2+(b-L2)*(1+.42*(1-s))                                             # color: sube mas lo apagado
    w=np.clip((L2-.45)/.5,0,1);b=b*(1+w*(np.float32([-.035,.0,.03])))     # sol calido en lo claro
    return np.clip((a*(1-k)+b*k)*255+.5,0,255).astype('u1')
if __name__=='__main__':
    o=[]
    for i in(1,50,130,300,360,500,610):
        x=cv2.resize(cv2.imread(f'can2/f/{i:04d}.jpg'),(324,576),interpolation=cv2.INTER_AREA);o.append(np.vstack([x,vida(x)]))
    cv2.imwrite('m17.jpg',np.hstack(o))
