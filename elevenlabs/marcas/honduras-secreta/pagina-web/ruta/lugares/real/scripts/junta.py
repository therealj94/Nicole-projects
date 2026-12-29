# iguala el color en la union de dos tomas. uso: junta.py dir i:nombre:k  (i = primer cuadro de la toma nueva, 1..; nombre:k = cuadro gemelo que se quito)
import cv2,numpy as np,subprocess,sys
d=sys.argv[1]
for a in sys.argv[2:]:
    i,n,k=a.split(':');i=int(i);subprocess.run(['ffmpeg','-v','error','-y','-i',f'cl/{n}.mp4','-vf',f'select=eq(n\\,{k}),scale=864:1536','-frames:v','1','_x.png'])
    A,B=[cv2.resize(x,(27,48),interpolation=cv2.INTER_AREA).astype('f4') for x in(cv2.imread('_x.png'),cv2.imread(f'{d}/f/{i:04d}.jpg'))]
    D=cv2.GaussianBlur(B-A,(0,0),6);print(a,D.mean((0,1)).round(2))
    for j in range(1,31):
        p=f'{d}/f/{i-j:04d}.jpg';im=cv2.imread(p).astype('f4')+cv2.resize(D,(864,1536),interpolation=cv2.INTER_CUBIC)*(1-(j-1)/30)
        cv2.imwrite(p,np.clip(im+.5,0,255).astype('u1'),[1,96])
