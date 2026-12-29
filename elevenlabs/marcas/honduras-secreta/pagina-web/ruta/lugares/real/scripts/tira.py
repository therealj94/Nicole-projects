# tira.py carpeta salida ancho c1,c2,... : cuadros con regla de altura
import cv2,sys,numpy as np
d,o,w,c=sys.argv[1:5];L=[]
for k in c.split(','):
    im=cv2.imread(f'{d}/f/{int(k)+1:04d}.jpg')
    for y in range(300,900,50):cv2.line(im,(0,y),(40 if y%100 else 110,y),(0,255,255),4);y%100 or cv2.putText(im,str(y),(8,y-8),0,1.3,(0,255,255),3)
    cv2.putText(im,k,(300,90),0,3,(255,255,255),6);L.append(cv2.resize(im,(int(w),int(int(w)*16/9)),interpolation=cv2.INTER_AREA))
n=len(L);r=9 if n>9 else n;L+=[L[0]*0]*((-n)%r);cv2.imwrite(o,np.vstack([np.hstack(L[i:i+r]) for i in range(0,len(L),r)]))
