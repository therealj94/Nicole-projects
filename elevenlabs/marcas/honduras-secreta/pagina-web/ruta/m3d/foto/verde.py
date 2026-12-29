import sys,cv2,numpy as np
def plano(im):
    f=im.astype(np.float32); V=np.array([64,176,0],np.float32); ex=f[...,1]-np.maximum(f[...,0],f[...,2]); m=(ex>.86*np.median(ex[:20])).astype(np.uint8); m=cv2.erode(m,np.ones((5,5))); n,lab,st,_=cv2.connectedComponentsWithStats(1-m); g=1+np.argmax(st[1:,4]); fuera=(lab!=g).astype(np.float32); fuera=cv2.GaussianBlur(fuera,(0,0),1.5)[...,None]; V=np.median(f[:20].reshape(-1,3),0); return (f*(1-fuera)+V*fuera).astype(np.uint8)
D='/home/user/Nicole-projects/elevenlabs/marcas/honduras-secreta/pagina-web/ruta/m3d/foto/ref/'
for a,b in zip(sys.argv[1::2],sys.argv[2::2]): cv2.imwrite(D+b+'.jpg',plano(cv2.imread(a)),[1,93])
