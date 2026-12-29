# prueba de lugares con altura variable: cuadros amarillos clavados en el piso, aros turquesa clavados en el aire a la altura del que vuela, punto rojo = guia.
# si no resbalan contra el video, el movimiento y la altura estan bien. uso (en la carpeta del tramo): prueba_vuelo.py salida.jpg cada
import json,sys,cv2,numpy as np
D=json.load(open('datos.json'));n,F,W,H=D['n'],D['f'],D['W'],D['Hp'];Hz=np.array(D.get('Hz',[D['H']]*n));px,pz,pa,yh=[np.array(D[k]) for k in('px','pz','pa','yh')];yh=yh*H;nt=D['g']['nt']
def mundo(i,x,z):c,s=np.cos(pa[i]),np.sin(pa[i]);return px[i]+c*x+s*z,pz[i]-s*x+c*z
def cam(i,X,Z):c,s=np.cos(pa[i]),np.sin(pa[i]);a,b=X-px[i],Z-pz[i];return c*a-s*b,s*a+c*b
L=np.r_[0,np.cumsum(np.hypot(np.diff(px),np.diff(pz)))];pts=[]
for m in np.arange(8,L[-1],6):
    i=int(np.searchsorted(L,m));k=min(i//3,nt-1);x=D['guia'][k][0];pts.append((i,*mundo(i,x,6.4),Hz[i]-1.1))
o=[];ini=int(sys.argv[3]) if len(sys.argv)>3 else 0;fin=int(sys.argv[4]) if len(sys.argv)>4 else n
for i in range(ini,fin,int(sys.argv[2])):
    im=cv2.imread(f'f/{i+1:04d}.jpg');P=lambda x,y,z:(int(W/2+F*x/z),int(yh[i]+F*(Hz[i]-y)/z))
    for _,X,Z,h in pts:
        x,z=cam(i,X,Z)
        if 1.5<z<40:
            q=np.array([P(*(lambda a:(a[0],0,max(a[1],.5)))(cam(i,X+a,Z+b))) for a,b in((-.7,-.7),(.7,-.7),(.7,.7),(-.7,.7))]);cv2.polylines(im,[q],True,(0,230,255),4,16);cv2.circle(im,P(x,h,z),int(F*.8/z),(220,220,0),4,16)
    k=min(i//3,nt-1);cv2.circle(im,P(D['guia'][k][0],Hz[i]-1.1,6.4),12,(0,0,255),-1);cv2.putText(im,f'{i/24:.1f}s H{Hz[i]:.1f}',(20,50),0,1.4,(255,255,255),3)
    o.append(cv2.resize(im,(230,409)))
while len(o)%8:o.append(o[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(o[a:a+8]) for a in range(0,len(o),8)]))
