"""La tonada de la mamá de Don Guazalo: melodía original, 8 compases de 3/4. Empieza en la menor (inquieta) y llega a do mayor (casa).
  python3 tonada.py                          -> guitarra, caja de música, completa y tarareo (necesita pip install pyworld)
  python3 tonada.py instrumento marimba 12 [bpm] [transporte]   -> la misma tonada con otro instrumento (número General MIDI)
La partitura para músicos queda en tonada/tonada.mid y tonada/tonada.json."""
from comun import *; import struct,sys, huella as hu; from guazalo import G
T=TMP/"tonada"; T.mkdir(exist_ok=True); S=AQUI/"tonada"; BPM=72
MEL=[[(64,1),(69,1),(71,1)],[(72,2),(71,1)],[(67,1.5),(69,.5),(64,1)],[(65,2),(64,1)],[(62,1),(65,1),(69,1)],[(67,2),(72,1)],[(64,1),(67,1),(62,1)],[(60,3)]]
ACO=[(45,57,60,64),(41,57,60,65),(48,55,60,64),(41,57,60,65),(38,57,62,65),(48,55,60,64),(43,55,59,62),(48,55,60,64)]
CIFRA=["Am","F","C/G","F","Dm","C","G","C"]
def notas():
    t=0; r=[]
    for c in MEL:
        for n,d in c: r.append((t,n,d)); t+=d
    return r
def midi(ev,p,bpm=BPM,progs={}):
    q=480; E=[(0,b"\xff\x51\x03"+int(6e7/bpm).to_bytes(3,"big")),(0,b"\xff\x58\x04\x03\x02\x18\x08")]+[(0,bytes([0xC0|c,g])) for c,g in progs.items()]
    for t,c,n,d,v in ev: E+=[(int(t*q),bytes([0x90|c,n,int(v)])),(int((t+d)*q),bytes([0x80|c,n,0]))]
    E.sort(key=lambda e:(e[0],e[1][0]&0xF0==0x90)); b=b""; u=0
    def vl(x):
        o=[x&127]; x>>=7
        while x: o.append(x&127|128); x>>=7
        return bytes(o[::-1])
    for t,m in E: b+=vl(t-u)+m; u=t
    b+=vl(q*3)+b"\xff\x2f\x00"; Path(p).write_bytes(b"MThd"+struct.pack(">IHHH",6,0,1,q)+b"MTrk"+struct.pack(">I",len(b))+b)
def suena(ev,n,bpm=BPM,progs={},rev=.5):
    m=T/f"{n}.mid"; w=T/f"{n}.wav"; midi(ev,m,bpm,progs)
    subprocess.run(["fluidsynth","-ni","-g",".6","-r",str(SR),"-o",f"synth.reverb.room-size={rev}","-o","synth.reverb.level=0.5","-F",str(w),"/usr/share/sounds/sf2/FluidR3_GM.sf2",str(m)],check=True,capture_output=True); return leer(w,2)
h=lambda s,k=.018:np.random.default_rng(int(s)).normal()*k      # pequeñas imperfecciones de mano humana
def guitarra(t0=0,c=0,vel=0,tr=0):
    e=[(max(0,t0+t+h(k)),c,n+tr,d*1.15,82+vel+h(k+99,5)) for k,(t,n,d) in enumerate(notas())]
    for b,(r,x,y,z) in enumerate(ACO):
        t=t0+b*3; e.append((t,c,r+tr,2.9,60+vel))
        for u,n in ([(1,x),(1.5,y),(2,z),(2.5,y)] if b<7 else [(1,x),(2,y)]):
            if n not in [q for q,_ in MEL[b]]: e.append((t+u+h(b*7+n),c,n+tr,1.3,46+vel+h(b*3+n,4)))
    return e
def caja(t0=0,c=0): return [(t0+t,c,n+12,d+1,74) for t,n,d in notas()]+[(t0+b*3+u,c,a[i]+12,2,44) for b,a in enumerate(ACO) for u,i in ((0,1),(1,3),(2,2))]
def completa():
    L=24; e=guitarra(0,0,-4)+guitarra(L,0,4)
    e+=[(L+t,1,n,d*1.02,74) for t,n,d in notas()]+[(L+t,2,n+12,d,62) for t,n,d in notas()]
    for b,a in enumerate(ACO): e+=[(L+b*3,3,a[0],2.9,72)]+[(L+b*3,4,n,3.05,50) for n in a[1:]]+[(L+b*3,5,n+12,3.05,46) for n in a[2:]]
    return e+[(2*L+i*.13,0,n,5,60) for i,n in enumerate((48,55,64,72))]
def tarareo(src,segs,bpm=58,tr=-17):
    """Un «mmm» de su propia voz (toma real) al que se le pone la melodía con el vocoder WORLD: mismo timbre, afinación exacta.
    segs: tramos sonoros limpios de la toma (inicio, fin) en segundos; se usa uno por frase de dos compases"""
    import pyworld as pw
    P=.005; x=leer(src); f0,t=pw.harvest(x,SR,f0_floor=60,f0_ceil=400,frame_period=5); sp=pw.cheaptrick(x,f0,t,SR); ap=pw.d4c(x,f0,t,SR); s=60/bpm
    N=int((24*s+.6)/P); F=np.zeros(N); idx=np.zeros(N,int); A=np.zeros(N); rg=np.random.default_rng(5)
    for t0,n,d in notas():
        i,j=int(t0*s/P),int((t0+d)*s/P); F[i:j]=np.log2(440)+(n+tr-69)/12; k=np.arange(j-i); A[i:j]=.45+.55*np.minimum(1,k/18)*np.minimum(1,(j-i-k)/24)
    for q in range(4):
        i,j=int(q*6*s/P),int((q+1)*6*s/P); u,v=[int(z/P) for z in segs[q%len(segs)]]; m=j-i; L=v-u
        z=np.arange(m)*.5; z=np.where(z<L*.25,z,L*.25+np.abs((z-L*.25)%(L)-L/2)); idx[i:j]=u+np.clip(z,0,L-1)   # va y viene por el tramo: el timbre se mueve, no se congela
        c=int(.32/P); A[j-c:j]*=np.linspace(1,0,c)**1.3; A[i:i+16]*=np.linspace(.1,1,16)
    F[F==0]=F[F>0][-1]; g=np.hanning(23); g/=g.sum(); F=np.convolve(np.pad(F,23,"edge"),g,"same")[23:-23]
    T0=np.arange(N)*P; dr=np.convolve(rg.normal(size=N//50+3),np.ones(3)/3,"same"); F=F+.014*np.interp(T0,np.arange(len(dr))*50*P,dr)+.008*np.sin(2*np.pi*4.6*T0)
    e=np.sqrt(sp.sum(1))+1e-9; S2=sp[idx]/(e[idx]**2)[:,None]*(A**2)[:,None]+1e-14; f=2**F; f[int(24*s/P):]=0
    y=pw.synthesize(f,np.ascontiguousarray(S2),np.ascontiguousarray(ap[idx]),SR,5); return y/np.abs(y).max()*.6
def desafina(y,bpm=58,tr=-17):
    s=60/bpm; r=[]
    for t,n,d in notas():
        z=y[int((t+.3*d)*s*SR):int((t+.8*d)*s*SR)]; q=hu.tono(np.tile(z,3)) if len(z) else 0; r.append(round(12*np.log2(q/(440*2**((n+tr-69)/12))),1) if q and q>0 else None)
    return r
if __name__=="__main__":
    pul=lambda x,L,k,f=1.: escribir(nivela(fundido(recorta(x,-55,.01,.4),.004,f),L,.8),S/k,96)
    if sys.argv[1:2]==["instrumento"]:
        n,p=sys.argv[2],int(sys.argv[3]); b=float(sys.argv[4]) if len(sys.argv)>4 else BPM; tr=int(sys.argv[5]) if len(sys.argv)>5 else 0
        pul(suena(guitarra(tr=tr),n,b,{0:p}),-19,f"tonada_{n}.mp3"); sys.exit()
    midi([(t,0,n,d,80) for t,n,d in notas()]+[(b*3,1,n,3,55) for b,a in enumerate(ACO) for n in a],S/"tonada.mid")
    (S/"tonada.json").write_text(json.dumps({"compas":"3/4","bpm":BPM,"tono":"empieza en la menor, termina en do mayor","melodia":[{"t":t,"midi":n,"tiempos":d} for t,n,d in notas()],"acordes":CIFRA,"bajo_y_voces":ACO},ensure_ascii=False,indent=1))
    pul(suena(guitarra(),"guitarra",progs={0:24}),-19,"tonada_guitarra.mp3"); pul(suena(caja(),"caja",66,{0:10}),-20,"tonada_caja.mp3")
    pul(suena(completa(),"completa",progs={0:24,1:48,2:12,3:32,4:49,5:52},rev=.7),-17,"tonada_completa.mp3",1.2)
    y=tarareo(T/"mm1_eleven_v3.mp3",[(.35,1.75),(2.3,3.65),(4.4,5.8),(6.45,7.35)]); print("tarareo, semitonos de error",*desafina(y))
    # suelto (mono, para mezclar en el manglar) y con eco de manglar
    y=nivela(fundido(recorta(y,-50,.02,.2),.01,.3),-20,.8); escribir(y,S/"tonada_tarareo.mp3",64); w=np.concatenate([y,np.zeros(int(1.6*SR))]); z=w.copy()
    for ms,k in ((130,.22),(290,.16),(470,.11),(730,.07),(1050,.04)): n=int(ms/1000*SR); z[n:]+=np.convolve(w[:-n],np.ones(14)/14,"same")*k
    escribir(nivela(fundido(z,.01,.6),-20,.8),S/"tonada_tarareo_manglar.mp3",64)
    for p in sorted(S.glob("*.mp3")): print(p.name,round(dur(p),1))
