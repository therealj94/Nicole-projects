# uniones.py [a|n] : compara 1 s antes y 1 s después de cada union de Oak Ridge (luz, color, velocidad, horizonte, altura)
import json,cv2,numpy as np,sys
B='/home/user/Nicole-projects/elevenlabs/marcas/honduras-secreta/pagina-web/borrador/';I={t['id']:t for t in json.load(open(B+'data/ruta_real/indice.json'))['tramos']}
O=sys.argv[1].split(',') if len(sys.argv)>1 else ['llegada','canales','boca','manglar','arrecife','vuelo','bahia'];D={};V={}
for k in O:
    D[k]=json.load(open(B+I[k]['json']));c=cv2.VideoCapture(B+I[k]['video']['b']);F=[]
    while 1:
        o,f=c.read()
        if not o:break
        F.append(f[:960])
    V[k]=F
def med(fs):
    x=np.mean([cv2.resize(f,(54,96),interpolation=cv2.INTER_AREA) for f in fs],0).astype('u1');h=cv2.cvtColor(x,cv2.COLOR_BGR2HSV);return x.mean((0,1)).round(0)[::-1],round(float(h[...,1].mean())),x[:40].mean().round(),x[40:].mean().round()
def vel(d,i):
    x,z=np.array(d['px']),np.array(d['pz']);s=np.hypot(np.diff(x),np.diff(z))*24;return s[max(0,i):i+24].mean().round(1)
T=[]
for a,b in zip(O,O[1:]):
    A,Bb=V[a],V[b];d=np.abs(A[-1].astype(int)-cv2.resize(Bb[0],A[-1].shape[1::-1])).mean()
    H=lambda k,i:(D[k]['Hz'][i] if D[k].get('Hz') else D[k].get('H',2.4))
    print(f'{a}>{b} dif {d:.1f} | rgb {med(A[-24:])[0]} {med(Bb[:24])[0]} sat {med(A[-24:])[1]} {med(Bb[:24])[1]} | vel {vel(D[a],len(D[a]["px"])-25)} {vel(D[b],0)} | hor {D[a]["yh"][-24]:.3f} {D[a]["yh"][-1]:.3f} {D[b]["yh"][0]:.3f} {D[b]["yh"][24]:.3f} | alt {H(a,-1)} {H(b,0)}')
    T.append(np.hstack([cv2.resize(f,(230,409)) for f in(A[-24],A[-12],A[-4],A[-1],Bb[0],Bb[3],Bb[11],Bb[23])]))
for i in range(0,len(T),3):cv2.imwrite(f'un{i//3}.jpg',np.vstack(T[i:i+3]))
