# bruma2.py : Punta Gorda, une orilla -> laguna -> playa dentro de una bruma viva. El agua cercana nunca se pierde y una toma se funde en la otra bajo la bruma.
import cv2,numpy as np,subprocess,glob,os
rng=np.random.default_rng(7);T=lambda s,e:sum(cv2.resize(cv2.GaussianBlur(rng.random((q*3,q)).astype('f4'),(0,0),1.),(1500,2600),interpolation=cv2.INTER_CUBIC)*w for q,w in((s,1),(s*2+1,.6),(s*5,.38),(s*11,.2)))
n1,n2=T(5,0),T(7,0);n1,n2=[(n-n.min())/(n.max()-n.min()) for n in(n1,n2)]
gx,gy=np.meshgrid(np.arange(864,dtype='f4'),np.arange(1536,dtype='f4'));lado=np.abs(gx-432)/432
def rd(c):
    r=subprocess.run(['ffmpeg','-v','error','-i',f'cl/{c}.mp4','-vf','scale=864:1536:flags=lanczos','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout;return np.frombuffer(r,'u1').reshape(-1,1536,864,3)
def fog(im,t,k,col,hz):
    "t: cuadros desde que empieza (la bruma avanza y se abre hacia los lados); k 0..1"
    z=np.float32(np.exp(-.006*t));t=np.float32(t);hz=np.float32(hz);a=cv2.remap(n1,(gx-432)*z*.55+750,(gy-hz)*z*.5+900+t*1.2,1,borderMode=cv2.BORDER_REFLECT);b=cv2.remap(n2,(gx-432)*z*.9+750+t*1.5,(gy-hz)*z*.9+1300,1,borderMode=cv2.BORDER_REFLECT);m=a*.6+b*.4
    cerca=np.clip((gy-hz-60)/(1536-hz-60),0,1)  # el agua junto al cayuco se sigue viendo
    al=np.clip((k*2.3-(1-m)*.95-(1-lado)*.35)/.85,0,1);al=al*al*(3-2*al)*(1-.62*cerca**.7)*.985
    luz=1.1-.2*(gy/1536)+(m-.5)*.34;return im*(1-al[...,None])+np.clip(np.array(col,'f4')[::-1]*luz[...,None],0,255)*al[...,None]
S=lambda x,a,b:(lambda u:u*u*(3-2*u))(min(1,max(0,(x-a)/(b-a))))
A,B,C=rd('pg1b'),rd('pg2a'),rd('pg2c');print(len(A),len(B),len(C))
P1,P2=(232,200,186),(120,118,152);PM=(206,178,194)
W=lambda X,i,im:cv2.imwrite(f'{X}/f/{i+1:04d}.jpg',np.clip(im,0,255).astype('u1'),[1,95])
for f in glob.glob('p2/f/*.jpg'):os.remove(f)
for i in range(309,351):W('p1',i,fog(A[i-285].astype('f4'),i-309,S(i,309,349),P1,745))
e=[];
for i in range(0,222+134):
    if i<16:im=A[66+i]*(1-S(i,0,15))+B[i]*S(i,0,15)
    elif i<206:im=B[i].astype('f4')
    elif i<222:u=S(i,206,221);im=B[i]*(1-u)+C[i-206]*u
    else:im=C[i-206].astype('f4')
    if i<46:u=S(i,0,30);im=fog(im,i+42,1-S(i,10,46),[a*(1-u)+b*u for a,b in zip(P1,PM)],745)
    elif i>=176:im=fog(im,i-176,S(i,176,212)*(1-S(i,222,262)),P2,775)
    W('p2',i,im)
print('p2',222+134,'pg2c sigue en',222-206+134)
