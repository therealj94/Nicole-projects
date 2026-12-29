"""La tonada de Doña Mina: el coro del Himno Nacional de Honduras (música de Carlos Hartling, 1869-1920, dominio público), sus 8 primeros compases.
Melodía leída de dos grabaciones de banda que coinciden (nationalanthems.info/hn.htm y Victor 79472 de 1927, archive.org/details/himno-nacional-de-honduras).
Aquí en sol mayor y 28 centésimas abajo: el tono en que canta Rosa. Arreglo propio. Reemplaza a tonada_copan.py. uso: himno_copan.py"""
import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"audio"))
from comun import *; import tonada as Q, pyworld as pw, huella as hu, concurrent.futures as cf
AQ=Path(__file__).resolve().parent; S=AQ/"mus"; T=TMP/"himno"; T.mkdir(exist_ok=True); Q.T=T; CENT=-.28; MINA="lAAMgdmSFDX9YjFySHvd"
# en mi bemol, como las bandas: un tiempo de anacrusa y 8 compases de 4/4
M=[(70,.75),(70,.25), (75,1.5),(70,.25),(70,.25),(67,1),(75,.75),(75,.25), (79,1.5),(75,.5),(70,1),(70,.75),(70,.25), (72,1),(70,1),(68,1),(67,1), (70,1),(68,1),(65,1),(65,.75),(65,.25),
 (68,1.5),(67,.5),(65,1),(68,.75),(68,.25), (72,1.5),(70,.5),(68,1),(77,.5),(75,.5), (74,1),(70,1),(72,1),(74,1), (75,3)]
A=[(1,4,(51,58,63,67)),(5,4,(51,58,63,67)),(9,1,(56,60,63,68)),(10,1,(51,58,63,67)),(11,1,(58,62,65,68)),(12,1,(51,58,63,67)),(13,1,(51,58,63,67)),(14,3,(46,58,62,65)),(17,4,(46,58,62,68)),(21,2,(56,60,63,68)),(23,2,(46,58,62,68)),(25,4,(46,58,62,65)),(29,3,(51,58,63,67))]
def notas(tr=0,fin=32):
    t=0; r=[]
    for n,d in M:
        if t<fin: r.append((t,n+tr,d))
        t+=d
    return r
def baja(x,c=CENT):   # afina el archivo entero al tono de Rosa
    k=2**(c/12); n=x.shape[0]; return np.apply_along_axis(lambda y:np.interp(np.arange(int(n/k))*k,np.arange(n),y),0,x)
def marimba(o=0,c=0,tr=4,v=84):   # las largas con trémolo suave
    e=[]
    for t,n,d in notas(tr):
        if d<1.5: e.append((max(0,o+t+Q.h(t*9)),c,n,d,v+2))
        else: k=int(d*6); e+=[(o+t+i*d/k,c,n,.2,v-22+16*np.sin(np.pi*min(1,i/k+.1))) for i in range(k)]
    return e
def acomp(o=0,c=1,tr=4,v=44):
    e=[]
    for t,d,(r,x,y,z) in A:
        e.append((o+t,c,r+tr,d,v+8)); e+=[(o+t+u,c,(x,y,z,y)[u%4]+tr,1.1,v) for u in range(1,d)]
    return e
def tema():
    o=32; e=marimba()+acomp(v=50)+marimba(o)+acomp(o,2,4,56)+[(o+t,4,n,d*1.02,56) for t,n,d in notas(4)]+[(o+t,5,n-12,d,62) for t,n,d in notas(4)]
    for t,d,(r,*_) in A: e+=[(o+t+u,3,(r if u%2==0 else r+7 if r<50 else r-5)+4-(12 if r>50 else 0),.9,74) for u in range(d)]
    e+=[(o+float(t),9,42 if t%1 else 70,.2,26 if t%1 else 36) for t in np.arange(1,32,.5)]
    return e+[(64+i*.12,0,n,3,66) for i,n in enumerate((67,71,74,79))]
def mmm(k):
    o=T/f"mina_{k}.mp3"
    if not o.exists(): el("tts","[humming softly with mouth closed, tender, an old song] Mmm-mmm-mmmm… mmm-mmm-mmmm… mmmmmmmm… mmmmmmm…","-o",o,"--voice",MINA,"--stability",.5,"--model","eleven_v3")
    x=leer(o); f0,t=pw.harvest(x,SR,f0_floor=90,f0_ceil=450,frame_period=5); v=f0>0; s=[]; i=0
    while i<len(v):
        if v[i]:
            j=i+1
            while j<len(v) and v[j] and abs(np.log2(f0[j]/f0[j-1]))<.08: j+=1
            if j-i>=70 and np.std(np.log2(f0[i:j]))<.12: s.append((i*.005+.05,j*.005-.05,float(np.std(np.log2(f0[i:j]))),float(np.median(f0[i:j]))))
            i=j
        else: i+=1
    return o,sorted(s,key=lambda q:q[0]-q[1])[:4]
def tarareo(src,segs,bpm,tr,frases=(0,8,16,20,32),fin=32):
    """Un «mmm» real de su voz con la melodía puesta por el vocoder WORLD (como en el capítulo 1)"""
    P=.005; x=leer(src); f0,t=pw.harvest(x,SR,f0_floor=80,f0_ceil=450,frame_period=5); sp=pw.cheaptrick(x,f0,t,SR); ap=pw.d4c(x,f0,t,SR); s=60/bpm
    N=int((fin*s+.6)/P); F=np.zeros(N); idx=np.zeros(N,int); G=np.zeros(N); rg=np.random.default_rng(7)
    for t0,n,d in notas(tr,fin):
        i,j=int(t0*s/P),min(N,int((t0+d)*s/P)); F[i:j]=np.log2(440)+(n+CENT-69)/12; k=np.arange(j-i); G[i:j]=.45+.55*np.minimum(1,k/16)*np.minimum(1,(j-i-k)/20)
    fr=[f for f in frases if f<fin]+[fin]
    for q in range(len(fr)-1):
        i,j=int(fr[q]*s/P),min(N,int(fr[q+1]*s/P)); u,v=[int(z/P) for z in segs[q%len(segs)]]; L=v-u; z=np.arange(j-i)*.5; z=np.where(z<L*.25,z,L*.25+np.abs((z-L*.25)%L-L/2)); idx[i:j]=u+np.clip(z,0,L-1).astype(int)
        c=int(.26/P); G[j-c:j]*=np.linspace(1,0,c)**1.3; G[i:i+14]*=np.linspace(.1,1,14)
    F[F==0]=F[F>0][-1]; g=np.hanning(19); g/=g.sum(); F=np.convolve(np.pad(F,19,"edge"),g,"same")[19:-19]; T0=np.arange(N)*P; dr=np.convolve(rg.normal(size=N//50+3),np.ones(3)/3,"same")
    F=F+.013*np.interp(T0,np.arange(len(dr))*50*P,dr)+.008*np.sin(2*np.pi*4.6*T0); e=np.sqrt(sp.sum(1))+1e-9; S2=sp[idx]/(e[idx]**2)[:,None]*(G**2)[:,None]+1e-14; f=2**F; f[int(fin*s/P):]=0
    y=pw.synthesize(f,np.ascontiguousarray(S2),np.ascontiguousarray(ap[idx]),SR,5); y=y/np.abs(y).max()*.6; er=[]
    for t0,n,d in notas(tr,fin):
        z=y[int((t0+.25*d)*s*SR):int((t0+.85*d)*s*SR)]; h=hu.tono(np.tile(z,5)); er.append(round(12*np.log2(h/440)+69-n-CENT,1) if h>0 else None)
    return y,er
if __name__=="__main__":
    pul=lambda x,L,k,f=1.: escribir(nivela(fundido(recorta(baja(x),-55,.01,.4),.004,f),L,.8),S/k,96)
    Q.midi([(t,0,n,d,80) for t,n,d in notas(4)]+[(t,1,n+4,d,55) for t,d,a in A for n in a],S/"tonada_mina.mid",76)
    (S/"tonada_mina.json").write_text(json.dumps({"obra":"Himno Nacional de Honduras, coro, 8 primeros compases","musica":"Carlos Hartling (1869-1920), dominio público","compas":"4/4 con un tiempo de anacrusa","tono":"sol mayor, 28 centésimas abajo para calzar con Rosa","melodia":[{"t":t,"midi":n,"tiempos":d} for t,n,d in notas(4)]},ensure_ascii=False,indent=1))
    pul(Q.suena(marimba()+acomp(),"marimba",72,{0:12,1:12},rev=.6),-19,"tonada_mina_marimba.mp3")
    pul(Q.suena([(t,0,n,d+1,70) for t,n,d in notas(16)]+acomp(tr=16,v=34),"caja",66,{0:10,1:10},rev=.7),-21,"tonada_mina_jade.mp3",1.2)   # caja de música: el jade sin voz
    pul(Q.suena(tema(),"tema",92,{0:12,1:12,2:24,3:32,4:48,5:73},rev=.6),-17,"tema_copan_marimba.mp3",1.4)
    with cf.ThreadPoolExecutor(3) as e: R=list(e.map(mmm,range(5)))
    for o,s in R: print(o.name,[tuple(round(z,2) for z in q) for q in s])
    o,s=max(R,key=lambda r:sum(q[1]-q[0] for q in r[1][:3])); sg=[q[:2] for q in s[:3]]
    for k,fin,b in (("tonada_mina_tarareo",32,72),("himno_mina_tarareo",8,64)):   # la corta: la primera frase entera, para el prólogo
        y,er=tarareo(o,sg,b,-20,fin=fin); print(k,o.name,"error semitonos",er); escribir(nivela(fundido(recorta(y,-50,.02,.2),.01,.3),-20,.8),S/f"{k}.mp3",64)
    for p in sorted(S.glob("*.mp3")): print(p.name,dur(p),"LUFS",round(lufs(leer(p)),1))
