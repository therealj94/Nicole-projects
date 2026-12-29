# junta color + profundidad (girada) en un solo video. uso: video.py salida ancho kbps
import sys,cv2,numpy as np,subprocess
fin_=sys.argv[1];sys.argv[1]=fin_[:-4]+'.tmp.mp4'
o,w,kb=sys.argv[1],int(sys.argv[2]),sys.argv[3];h=w*16//9;s=w//2;L=h//2;TH=h+s;Pn=np.load('plano.npy');F=1536/2/np.tan(np.radians(73.7/2));N=len(Pn);import os;HZ=np.load('Hz.npy') if os.path.exists('Hz.npy') else np.full(N,2.4)
p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {w}x{TH} -r 24 -i - -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -profile:v high -preset slow -b:v {kb}k -maxrate {int(kb)*17//10}k -bufsize {int(kb)*2}k -g 12 -keyint_min 12 -sc_threshold 0 -bf 2 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -movflags +faststart {o}'.split(),stdin=subprocess.PIPE)
D=[np.load(f'd/{i+1:04d}.npy').astype('f4')/Pn[i,0]/(F*HZ[i]) for i in range(N)]
for i in range(N):
    im=cv2.imread(f'f/{i+1:04d}.jpg');im=im if w==864 else cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA)
    q=cv2.resize(D[i],(s,L),interpolation=cv2.INTER_CUBIC);q=(np.clip(q*3,0,1)*255).astype('u1');q=cv2.rotate(q,cv2.ROTATE_90_COUNTERCLOCKWISE)
    c=np.zeros((TH,w,3),'u1');c[:h]=im;c[h:h+s,:L]=q[...,None];p.stdin.write(c.tobytes())
p.stdin.close();c=p.wait()
n=subprocess.run(['ffprobe','-v','error','-count_packets','-show_entries','stream=nb_read_packets','-of','csv=p=0',o],capture_output=True,text=True).stdout.strip()
assert c==0 and n.startswith(str(N)),(c,n)
os.replace(o,fin_);print('ok',fin_,os.path.getsize(fin_))
