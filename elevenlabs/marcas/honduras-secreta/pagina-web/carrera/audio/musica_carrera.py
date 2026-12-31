"""Música de la carrera, por lugar. Tema original (ElevenLabs Music) separado en capas del mismo compás + dos capas de tensión compuestas aquí sobre sus acordes.
  <lugar>_1 melodía y guitarra con percusión ligera · _2 bajo y tambores · _3 tensión: manos a doble tiempo y pulso grave · _4 a fondo: cuerdas, metales y timbal
uso: musica_carrera.py [lugar ...]"""
import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"ruta/audio"))
from comun import *; import musica as U, tonada as TO
SAL=PAG/"borrador/snd/carrera"; (TMP/"mus").mkdir(exist_ok=True); FXG=PAG/"borrador/snd/ruta/fx"
R=", instrumental, original melody, high energy arcade racing through Honduras seen from a tiny vehicle in a giant world, family friendly, cinematic, tight modern mix"
U.M.update({
"mercado":(140,"Festive and cheeky chase through a giant Honduran town market. Fast virtuosic wooden marimba riff always in front, rhythmic nylon guitar strums, punchy electric bass, Garifuna hand drums with punta groove, maracas, bright short brass stabs. 140 BPM, D minor"+R),
"cafetal":(132,"Racing downhill through misty coffee mountains. Bouncy marimba and plucked strings, driving acoustic guitar, warm upright bass, hand drums, scraper and woodblocks, joyful accordion touches. 132 BPM, G minor"+R),
"selva":(146,"Racing through a giant Honduran rainforest and river. Low wooden marimba ostinato, deep log drums, ocarina flute calls, turtle shell percussion, driving bass, mysterious but fun. 146 BPM, E minor"+R),
"playa":(136,"Racing on a sunny Caribbean beach of Honduras. Garifuna punta drums, call of the conch shell, happy marimba, clean electric guitar offbeats, bouncy bass, maracas. 136 BPM, A minor"+R),
"calle":(150,"Night race on cobblestone streets of a colonial Honduran town, final and epic. Furious marimba runs, fast nylon guitar strumming, bold brass, big drums, driving bass, tense and heroic. 150 BPM, C minor"+R)})
NOTAS="C C# D Eb E F F# G Ab A Bb B".split()
def croma(m,lo=160,hi=1800,n=16384):
    f=np.fft.rfftfreq(n,1/SR); b=(f>lo)&(f<hi); pc=np.round(12*np.log2(f[b]/440)+69).astype(int)%12; r=np.zeros(12)
    for i in range(0,max(1,len(m)-n),n//4): np.add.at(r,pc,np.sqrt(np.abs(np.fft.rfft(m[i:i+n]*np.hanning(n)))[b]))
    return r-r.min()
MAY=np.array([6.35,2.23,3.48,2.33,4.38,4.09,2.52,5.19,2.39,3.66,2.29,2.88]); MEN=np.array([6.33,2.68,3.52,5.38,2.60,3.53,2.54,4.75,3.98,2.69,3.34,3.17])
def tono_de(C):
    """tonalidad (tónica, menor?) por perfil de Krumhansl"""
    return max((np.corrcoef(np.roll(p,t),C)[0,1],t,m) for m,p in ((0,MAY),(1,MEN)) for t in range(12))
def acordes(m,L,nb,bajo):
    """un acorde (fundamental, menor?) por compás, solo entre los de la tonalidad: una tensión que choque con la melodía es peor que una simple"""
    C=[croma(m[int(k*L/nb):int((k+1)*L/nb)]) for k in range(nb)]; C=[c/np.linalg.norm(c) for c in C]; G=sum(C)/nb; q,t0,mn=tono_de(G)
    D=[(0,1),(3,0),(5,1),(7,1),(8,0),(10,0)] if mn else [(0,0),(2,1),(4,1),(5,0),(7,0),(9,1)]; r=[]
    B=[croma(bajo[int(k*L/nb):int((k+1)*L/nb)],38,170,32768) for k in range(nb)]; B=[b/(np.linalg.norm(b)+1e-9) for b in B]      # la fundamental la dice el bajo
    for c,bj in zip(C,B):
        c=c+.2*G; r.append(max((c[(t0+g)%12]*1.2+c[(t0+g+(3 if mi else 4))%12]+c[(t0+g+7)%12]+(.08 if g==0 else 0)+.9*bj[(t0+g)%12]+.3*bj[(t0+g+7)%12],(t0+g)%12,mi) for g,mi in D)[1:])
    print("   tonalidad",NOTAS[t0],"menor" if mn else "mayor",round(q,2)); return r
def fase(d,L,nt):
    """desfase (s) del primer pulso dentro del bucle, por los ataques de los tambores"""
    h=256; e=np.array([np.sqrt((d[i:i+h]**2).mean()) for i in range(0,L-h,h)]); o=np.maximum(0,np.diff(np.log(e+1e-3),prepend=0)); per=L/nt/h
    P=[o[(np.round(np.arange(nt)*per+q).astype(int))%len(o)].mean() for q in np.arange(0,per,.5)]; k=int(np.argmax(P)); g=[]
    for c in range(4):   # ¿deriva? la misma fase en cada cuarto del bucle
        i0=c*nt//4; Q=[o[(np.round(np.arange(i0,i0+nt//4)*per+q).astype(int))%len(o)].mean() for q in np.arange(0,per,.5)]; g.append(int(np.argmax(Q)))
    dv=max(abs((x-k+per)%(2*per)-per)*.5*h/SR*1000 for x in g); return k*.5*h/SR,dv,P[k]/np.mean(P)
def tension(i,L,nt,f0,AC):
    """_3 y _4 sobre la rejilla del tema; todo da la vuelta en el bucle"""
    seg=L/SR; bpm=nt/seg*60; q=60/bpm; X=np.zeros((L,2)); rg=np.random.default_rng(3)
    def pon(X,y,t,g,pan=0.):
        y=np.repeat(y[:,None],2,1) if y.ndim==1 else y; k=(int(round(t*SR))+np.arange(len(y)))%L; np.add.at(X,k,g*y*np.array([1-max(0,pan),1+min(0,pan)]))
    mano=recorta(leer(FXG/"isl_tambor_golpe.mp3"),-50,.001,.1); mano/=np.abs(mano).max(); T=lambda s:np.interp(np.arange(0,len(mano)-1,2**(s/12)),np.arange(len(mano)),mano); AG,ME,GR=T(8),T(4),T(-2)
    n=int(.045*SR); mar=np.diff(rg.normal(size=n)*np.exp(-np.arange(n)/SR*80),prepend=0); mar/=np.abs(mar).max()
    for b in range(nt):
        t=f0+b*q
        for k,(d,g) in enumerate(((GR,.9),(AG,.35),(ME,.6),(AG,.5)) if b%2==0 else ((ME,.75),(AG,.4),(GR,.6),(AG,.6))): pon(X,d,t+k*q/4+abs(TO.h(b*7+k,.003)),g*(1+TO.h(b+k,.06)),(-.4 if d is AG else .35 if d is ME else 0))
        for k in range(4): pon(X,mar,t+k*q/4,.16*(1.5 if k==2 else 1),.5 if k%2 else -.5)
        if b%16==15:
            for k in range(8): pon(X,(ME,AG)[k%2],t+k*q/8,.3+.06*k,(-.5,.5)[k%2])
    def orq(e,progs,nom):
        w=TO.suena([(t+8,c,n,d,v) for t,c,n,d,v in e],nom,bpm,progs,.45)[int(8*q*SR):]; Y=np.zeros((L,2)); m=len(w); k=(np.arange(m)+int(round(f0*SR)))%L; np.add.at(Y,k,w); return Y/np.abs(Y).max()
    nb=len(AC); e3=[]; e4=[]
    for b,(t,mi) in enumerate(AC):
        ba=33+(t-9)%12; ba=ba if ba<40 else ba-12; tri=[0,7,12]      # sin tercera: suena épico y nunca choca con el modo de la melodía
        for k in range(8): e3.append((b*4+k*.5,0,ba+(12 if k%4==3 else 0),.32,96+(14 if k%4==0 else 0)))
        for k in range(16): e4.append((b*4+k*.25,0,ba+24+[0,7,12,7][k%4],.2,84+(18 if k%4==0 else 0)+b%4*2))
        for u,d in ((0,.7),(1.5,.35),(2.5,.9)) if b%2 else ((0,1.2),(3,.4),(3.5,.4)):
            for z in tri: e4.append((b*4+u,1,ba+12+z,d,98))
            e4.append((b*4+u,2,ba+24+tri[(b)%3],d,92))
        e4+=[(b*4,3,ba if ba>=36 else ba+12,1.5,112),(b*4+2.5,3,ba if ba>=36 else ba+12,.5,96)]
        if b%4==3: e4+=[(b*4+3+k*.125,3,ba if ba>=36 else ba+12,.12,70+k*6) for k in range(8)]
    X=X/np.abs(X).max()+.55*orq(e3,{0:43},f"car_{i}_3"); return X,orq(e4,{0:48,1:61,2:56,3:47},f"car_{i}_4")
def nivel(s,a,L): return 20*np.log10(np.sqrt((s[a:a+L]**2).mean())+1e-9)
def hacer(i,tomas=3):
    """escoge toma y bucle: largo de 16 o 20 compases, que cierre bien y que de verdad traiga bajo, tambores y melodía"""
    bpm=U.M[i][0]; comp=240/bpm; O=[]; (TMP/"mus").mkdir(exist_ok=True)
    for t in range(tomas):
        o=TMP/f"mus/{i}_{t}.mp3"; o.exists() or el("music",U.M[i][1]+U.BASE,"-o",o,"--ms",64000,"--instrumental"); x=leer(o,2)
        S={p.stem.lower():leer(p,2) for p in U.capas(o).rglob("*.mp3")}; n=min(map(len,S.values())); S={k:v[:n] for k,v in S.items()}
        for nb in (16,20):
            q=U.busca(x[:n],bpm,nb*comp-.06,nb*comp+.06)
            if not q: continue
            a,L,sim,r,cor=q; N={k:nivel(v,a,L) for k,v in S.items()}; mel=max(N.get(k,-99) for k in("other","guitar","piano","vocals")); no=sim+.3*cor-.05*max(0,-27-N["bass"])-.05*max(0,-27-N["drums"])-.05*max(0,-27-mel)
            O.append((no,t,nb,a,L,S)); print(i,"toma",t,nb,"compases nota",round(no,2),"parecido",sim,"corr",cor,"bajo",round(N["bass"]),"tambores",round(N["drums"]),"melodía",round(mel),flush=True)
    no,t,r,a,L,S=max(O,key=lambda z:z[0]); n=min(map(len,S.values()))
    dr=next(k for k in S if "drum" in k); F=np.fft.rfft(S[dr],axis=0); f=np.fft.rfftfreq(n,1/SR)[:,None]; hi=np.fft.irfft(F*(f/3000)**6/(1+(f/3000)**6),n,axis=0)
    ba=next(k for k in S if "bass" in k); Y1=sum(v for k,v in S.items() if k not in (dr,ba))+hi; Y2=S[dr]-hi+S[ba]
    Y1,Y2=U.corta(Y1,a,L),U.corta(Y2,a,L); d=U.corta(S[dr],a,L).mean(1); nb=round(r); nt=nb*4; f0,dv,fu=fase(d,L,nt)
    # el tiempo 1 del compás: donde el bajo cambia de nota y más pesa
    b=U.corta(S[ba],a,L).mean(1); w=int(.12*SR); q=L/nt; pe=[np.mean([np.sqrt((np.take(b,np.arange(int(f0*SR+(k+j)*q),int(f0*SR+(k+j)*q)+w),mode="wrap")**2).mean()) for k in range(0,nt,4)]) for j in range(4)]; j=int(np.argmax(pe)); f0+=j*q/SR
    m=np.roll((Y1+Y2).mean(1)-d*.7,-int(f0*SR)); AC=acordes(m,L,nb,np.roll(b,-int(f0*SR))); print(i,"compases",nb,"bpm",round(nt/(L/SR)*60,2),"desfase",round(f0,3),"deriva ms",round(dv),"firmeza",round(fu,2),"tiempo fuerte",np.round(np.array(pe)/max(pe),2)," ".join(NOTAS[t]+("m" if mi else "") for t,mi in AC),flush=True)
    Y3,Y4=tension(i,L,nt,f0,AC); G=10**((-19.5-lufs(Y1))/20); G2=10**((-20-lufs(Y2))/20); Z={1:Y1*G,2:Y2*G2,3:Y3*10**((-23-lufs(Y3))/20),4:Y4*10**((-22.5-lufs(Y4))/20)}; J={}
    for k,y in Z.items(): escribir(con_margen(limita(y.mean(1) if k==3 else y,.62)),SAL/f"mus_{i}_{k}.mp3",KB[k]); J[f"mus_{i}_{k}"]=dict(dur=round(L/SR,5),bpm=round(nt/(L/SR)*60,3),compas=round(f0,3))
    tot=sum(limita(y,.62) for y in Z.values()); print(i,"suma",round(lufs(tot),1),"pico",round(np.abs(tot).max(),2)); return J
TOM={"calle":6,"cafetal":5,"selva":4}
KB={1:64,2:56,3:40,4:48}   # la 3 es mono
if __name__=="__main__":
    p=TMP/"carrera/musica.json"; J=json.loads(p.read_text()) if p.exists() else {}
    for i in sys.argv[1:] or ["mercado"]: J.update(hacer(i,TOM.get(i,3))); p.write_text(json.dumps(J))
