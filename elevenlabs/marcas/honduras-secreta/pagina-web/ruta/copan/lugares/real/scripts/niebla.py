# neblina clara segun la profundidad, para que un cambio de lugar dentro de la toma no brinque.
# carpeta (antes de geo1):  niebla.py carpeta c0 cmax0 cmax1 c1 fuerza      (cuadros, desde 0)
# tramo publicado:          niebla.py id:cop_vado c0 cmax0 cmax1 c1 fuerza  (rehace _a y _b; los datos no cambian)
import sys,os,cv2,numpy as np,subprocess
w=sys.argv[1];C=[int(x) for x in sys.argv[2:6]];K=float(sys.argv[6]);A=lambda i:float(np.interp(i,C,[0,K,K,0]));s=lambda x:x*x*(3-2*x)
rng=np.random.default_rng(3);N=cv2.GaussianBlur(rng.random((96,160)).astype('f4'),(0,0),7);N=(N-N.min())/(N.max()-N.min())
def pone(im,d,i):
    a=K*s(A(i)/K)
    if a<=.003:return im
    h,W=im.shape[:2];r=d/np.median(d[int(d.shape[0]*.93):,int(d.shape[1]*.3):int(d.shape[1]*.7)]);z=3.4/np.maximum(r,.012);al=1-np.exp(-z/9)
    o=int(i*.45)%60;n=cv2.resize(N[:,o:o+54],(d.shape[1],d.shape[0]),interpolation=3);al=cv2.GaussianBlur(cv2.resize((al*a*(.72+.5*n)).astype('f4'),(W,h),interpolation=3),(0,0),W/72)[...,None].clip(0,.97)
    c=np.array([226,226,224.]);return (im*(1-al)+c*al).clip(0,255).astype('u1')
if not w.startswith('id:'):
    for i in range(C[0],C[3]+1):
        p=f'{w}/f/{i+1:04d}.jpg';cv2.imwrite(p,pone(cv2.imread(p),np.load(f'{w}/d/{i+1:04d}.npy').astype('f4'),i),[1,96])
else:
    V=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../../../../../borrador/vid/ruta_real');w=w[3:];cap=cv2.VideoCapture(f'{V}/{w}_a.mp4');P=[]
    for q,W,kb in(('a',864,3900),('b',540,1400)):
        H=W*16//9+W//2;P.append((W,H,q,subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 24 -i - -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -profile:v high -preset slow -b:v {kb}k -maxrate {kb*17//10}k -bufsize {kb*2}k -g 12 -keyint_min 12 -sc_threshold 0 -bf 2 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -movflags +faststart {V}/{w}_{q}.n.mp4'.split(),stdin=subprocess.PIPE)))
    i=0
    while True:
        ok,f=cap.read()
        if not ok:break
        if C[0]<=i<=C[3]:
            d=cv2.rotate(f[1536:1968,:768,0],cv2.ROTATE_90_CLOCKWISE).astype('f4');f[:1536]=pone(f[:1536].copy(),cv2.resize(d,(322,574),interpolation=cv2.INTER_AREA)+.3,i)
        for W,H,q,p in P:
            g=f
            if W!=864:
                g=np.zeros((H,W,3),'u1');h=W*16//9;g[:h]=cv2.resize(f[:1536],(W,h),interpolation=cv2.INTER_AREA);g[h:h+W//2,:h//2]=cv2.resize(f[1536:1968,:768],(h//2,W//2),interpolation=cv2.INTER_AREA)
            p.stdin.write(g.tobytes())
        i+=1
    for W,H,q,p in P:p.stdin.close();assert p.wait()==0;os.replace(f'{V}/{w}_{q}.n.mp4',f'{V}/{w}_{q}.mp4')
    print(w,i,'cuadros')
