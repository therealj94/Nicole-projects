# quita una franja ajena al pie del cuadro estirando el suelo de encima. uso: barra.py dir desde hasta y_limpio
import cv2,sys,numpy as np
d,a,b,y=sys.argv[1],*map(int,sys.argv[2:5]);y0=1380
for i in range(a,b+1):
    p=f'{d}/f/{i:04d}.jpg';im=cv2.imread(p);im[y0:]=cv2.resize(im[y0:y],(im.shape[1],im.shape[0]-y0),interpolation=cv2.INTER_CUBIC);cv2.imwrite(p,im,[1,95])
