# quita el frenon del final de un tramo ya publicado: en los ultimos SEG segundos salta cuadros para no bajar de VEL m/s. uso: recorta.py id vel seg
import sys,os,json,base64,cv2,numpy as np,subprocess
B=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../../../../../borrador');i,vel,seg=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]);J=f'{B}/data/ruta_real/{i}.json';D=json.load(open(J));n=D['n']
s=np.r_[0,np.cumsum(np.hypot(np.hypot(np.diff(D['px']),np.diff(D['pz'])),np.diff(D['Hz']) if 'Hz' in D else 0))];a=int(n-1-seg*24);K=list(range(a+1));v0=(s[a]-s[a-4])*6
while K[-1]<n-1:
    v=v0+(vel-v0)*min(1,(K[-1]-a)/10) if v0>vel else vel;q=s[K[-1]]+v/24;k=max(K[-1]+1,int(np.abs(s-q).argmin()));K.append(min(k,n-1))
if s[K[-1]]-s[K[-2]]<vel/48:K.pop(-2)
K=np.array(K);m=len(K);print(i,n,'->',m,'ultimos',K[-16:],'vel fin',(np.diff(s[K])[-12:]*24).round(1))
for k in('yh','px','pz','pa','Hz'):
    if k in D:D[k]=[D[k][j] for j in K]
g=D['g'];nt=g['nt'];hz=g['hz'];NT=int(np.ceil(m/24*hz));Q=[min(nt-1,int(round(K[min(m-1,int(round(t*24/hz)))]/24*hz))) for t in range(NT)]
for k in('guia','guazalo','libre','estrecho'):D[k]=[D[k][q] for q in Q]
for k in('agua','vuelo'):
    A=np.unpackbits(np.frombuffer(base64.b64decode(D[k]),'u1'),bitorder='little')[:nt*g['nz']*g['nx']].reshape(nt,-1);D[k]=base64.b64encode(np.packbits(A[Q].reshape(-1),bitorder='little').tobytes()).decode()
g['nt']=NT;L=D.get('luz')
if L:
    M=int(np.ceil(m/24*L['hz']))+0;q=[min(L['n']-1,int(round(K[min(m-1,int(round(t*24/L['hz'])))]/24*L['hz']))) for t in range(M)]
    for k in L:
        if isinstance(L[k],list):L[k]=[L[k][x] for x in q]
    L['n']=M
t=lambda x:round(float(np.interp(x*24,K,np.arange(m)))/24,2)
for z in D['anclas']:z['t']=t(z['t'])
for z in D['modos']:z[0]=t(z[0])
D['n']=m;D['fin']=round((m-1)/24,3);S=set(K.tolist());Z=[]
for q,W,kb in(('a',864,3900),('b',540,1400)):
    f=f'{B}/vid/ruta_real/{i}_{q}';c=cv2.VideoCapture(f+'.mp4');W=int(c.get(3));H=int(c.get(4));p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 24 -i - -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -profile:v high -preset slow -b:v {kb}k -maxrate {kb*17//10}k -bufsize {kb*2}k -g 12 -keyint_min 12 -sc_threshold 0 -bf 2 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -movflags +faststart {f}.n.mp4'.split(),stdin=subprocess.PIPE);j=0
    while True:
        ok,x=c.read()
        if not ok:break
        if j in S:p.stdin.write(x.tobytes())
        j+=1
    p.stdin.close();assert p.wait()==0 and j==n;os.replace(f+'.n.mp4',f+'.mp4')
json.dump(D,open(J,'w'),ensure_ascii=False,separators=(',',':'));I=f'{B}/data/ruta_real/indice_copan.json';X=json.load(open(I))
for t in X['tramos']:
    if t['id']==i:t['peso']={q:os.path.getsize(f'{B}/vid/ruta_real/{i}_{q}.mp4') for q in 'ab'}
json.dump(X,open(I,'w'),ensure_ascii=False,indent=1);print('fin',D['fin'],'nt',NT)
