# luz.py id [prueba.jpg] : retoque de luz de un tramo ya publicado (rehace _a y _b; tiempos y datos no cambian). Con prueba.jpg solo dibuja una hoja.
import sys,os,cv2,numpy as np,subprocess
t=sys.argv[1];pr=sys.argv[2] if len(sys.argv)>2 else '';V=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../../../../../borrador/vid/ruta_real')
S=lambda x,a,b:(lambda u:u*u*(3-2*u))(float(np.clip((x-a)/(b-a),0,1)))
lab=lambda x:cv2.cvtColor(x.astype('f4')/255,cv2.COLOR_BGR2LAB)
def lee(n):
    c=cv2.VideoCapture(f'{V}/{t}_a.mp4');c.set(1,n);return c.read()[1][:1536]
yy,xx=np.mgrid[0:1536,0:864].astype('f4')
if t=='mos_rapidos': # de mediodia a tarde en 4 s: el color de la tarde entra poco a poco desde los 4,3 s
    q=lab(cv2.resize(lee(214),(216,384)));M=[(q[a:b].reshape(-1,3).mean(0),q[a:b].reshape(-1,3).std(0)) for a,b in((0,130),(170,384))]
    def f(im,s):
        if round(s*24) in(167,168): # borde de abajo estirado por la interpolacion
            k=np.clip((yy-1330)/90,0,1)[...,None];im=(im*(1-k)+cv2.GaussianBlur(im,(0,0),38)*k).astype('u1')
        w=.88*S(s,4.3,7.7)*(1-S(s,8.2,9.2))
        if w<.004:return im
        L=lab(im);l=cv2.resize(L,(216,384),interpolation=3);o=[]
        for (m,d),(a,b) in zip(M,((0,130),(170,384))):
            r=l[a:b].reshape(-1,3);k=np.clip(d/(r.std(0)+1e-3),[.75,.6,.6],[1.15,1.3,1.3]);o.append((L-r.mean(0))*k+m)
        g=np.clip((yy-480)/260,0,1)[...,None];X=o[0]*(1-g)+o[1]*g
        return (cv2.cvtColor((L*(1-w)+X*w).astype('f4'),cv2.COLOR_LAB2BGR)*255).clip(0,255)
elif t=='mos_garganta': # sombras mas abiertas de 5,5 a 12 s y contraluz en la boca de la cueva
    rad=np.exp(-(((xx-400)/330)**2+((yy-640)/520)**2))[...,None];C=np.array([236,247,255.],'f4')
    def f(im,s):
        a=S(s,5,6.4)*(1-S(s,11.4,13));b=.8*S(s,13.7,15)*(1-S(s,15.1,16.1));x=im.astype('f4')
        if a>.004:u=x/255;Y=u.max(2,keepdims=True);x=x*(1+a*1.5*np.exp(-Y*7.5))+a*np.array([15,13,8])*np.exp(-Y*9)
        if b>.004:e=cv2.GaussianBlur(cv2.resize(np.clip(x-120,0,255),(108,192),interpolation=3),(0,0),9);x=x+cv2.resize(e,(864,1536))*b*.9;k=b*rad*(1.0);x=x*(1-k*.8)+C*k*.8
        return x.clip(0,255)
elif t=='mos_copas': # el sol se apaga poco a poco desde los 7,6 s; la noche ya no cae de golpe
    def f(im,s):
        w=.85*S(s,7.6,9.9)*(1-S(s,9.9,11))
        if w<.004:return im
        x=im.astype('f4')/255;return ((x*(1-w)+x**1.35*np.array([.78,.56,.44],'f4')*w)*255).clip(0,255)
elif t=='mos_noche': # la niebla del caño se aclara antes y la sabana entra mas despacio
    def f(im,s):
        w=.62*S(s,7,8.7)*(1-S(s,8.7,8.9))+.55*S(s,8.7,8.9)*(1-S(s,8.95,10.1))
        if w<.004:return im
        g=np.clip((1180-yy)/700,.25,1)[...,None]*w;return (im*(1-g)+np.array([214,206,222.])*g).clip(0,255)
c=cv2.VideoCapture(f'{V}/{t}_a.mp4');i=0;o=[];P=[]
if not pr:
    for q,W,kb in(('a',864,3900),('b',540,1400)):
        H=W*16//9+W//2;P.append((W,H,q,subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 24 -i - -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -profile:v high -preset slow -b:v {kb}k -maxrate {kb*17//10}k -bufsize {kb*2}k -g 12 -keyint_min 12 -sc_threshold 0 -bf 2 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -movflags +faststart {V}/{t}_{q}.n.mp4'.split(),stdin=subprocess.PIPE)))
while True:
    ok,g=c.read()
    if not ok:break
    if pr:
        if i%6==0 and i/24>{'mos_rapidos':4,'mos_copas':7.2,'mos_noche':6.4}.get(t,5.4):o.append(cv2.resize(f(g[:1536],i/24).astype('u1'),(162,288),interpolation=3))
    else:
        g[:1536]=f(g[:1536],i/24)
        for W,H,q,p in P:
            z=g
            if W!=864:z=np.zeros((H,W,3),'u1');h=W*16//9;z[:h]=cv2.resize(g[:1536],(W,h),interpolation=3);z[h:h+W//2,:h//2]=cv2.resize(g[1536:1968,:768],(h//2,W//2),interpolation=3)
            p.stdin.write(z.tobytes())
    i+=1
if pr:
    while len(o)%11:o.append(o[0]*0)
    cv2.imwrite(pr,np.vstack([np.hstack(o[k:k+11]) for k in range(0,len(o),11)]))
for W,H,q,p in P:p.stdin.close();assert p.wait()==0;os.replace(f'{V}/{t}_{q}.n.mp4',f'{V}/{t}_{q}.mp4')
print(t,i,'cuadros')
