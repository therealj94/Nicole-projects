"""Genera la música, busca el mejor punto de bucle y separa las capas de la persecución.  uso: musica.py [id ...]"""
from comun import *; import concurrent.futures as cf, io, zipfile, time
BASE=" Original instrumental video game score, adventure movie feel, Honduran flavor, wooden marimba lead. Steady constant tempo, no intro, no outro, no fade, no tempo changes, consistent energy from first to last bar, seamless loop. No vocals."
M={
"feria":(120,"Festive Caribbean island night fair chase, playful and warm. Marimba, Garifuna drums (segunda and primera) with punta groove, maracas, acoustic guitar strums, conch shell calls, light brass accents. 120 BPM, D major."),
"arrecife":(108,"Sunny turquoise reef surfing on a board, breezy yet adventurous. Marimba, nylon guitar arpeggios, Garifuna hand drums, turtle shell percussion, soft strings, airy conch shell. 108 BPM, G major."),
"tormenta":(140,"Flying through a Caribbean storm, epic and thrilling but child friendly. Driving Garifuna drums, urgent marimba ostinato, sweeping strings, heroic horns, plucked musical bow drone. 140 BPM, D minor."),
"tortugas":(96,"Leading baby turtles to the sea at pink sunrise, tender, bouncy, funny step by step rhythm with a very clear beat on every quarter note. Marimba, pizzicato strings, soft hand drums, nylon guitar, turtle shell clicks. 96 BPM, F major."),
"persecucion":(150,"High-speed final river chase in the jungle, comic and epic. Relentless Garifuna punta drums and percussion, punchy bass, fast rhythmic acoustic guitar, virtuosic marimba riff, bold brass and strings. 150 BPM, E minor."),
"oakridge":(100,"Sweeping emotional film score for surfing through a misty Caribbean island village and then flying over a turquoise reef. LOUD, PROMINENT full string orchestra and French horns carry a memorable soaring theme in front of the mix from the very first bar to the last, doubled by marimba and steel pan. Driving island hand drums, toms and shakers, clearly audible all the time. Supporting fingerpicked acoustic guitar and round bass underneath. Hopeful, spacious, wind in your wings, freedom. 100 BPM, D major."),
"piratas":(84,"Hidden pirate mangrove mystery, sneaky, curious, a little spooky but playful and safe for children. Low marimba ostinato, creaky old accordion or concertina drone, plucked nylon guitar, bowed low strings, soft wooden percussion, shaker, distant conch shell, a sly melody that hints at treasure. Original theme. 84 BPM, D minor."),
"mapa":(90,"Treasure map screen, mystery and wonder, calm. Marimba, plucked musical bow, nylon guitar, distant conch shell, gentle hand drums, soft shimmering pads. 90 BPM, A minor."),
"infinito":(128,"Endless runner groove, joyful, addictive and sunny. Marimba hook, Garifuna punta drums, acoustic guitar, bouncy bass, maracas, light brass. 128 BPM, A major."),
}
CAPAS={"persecucion":{"persecucion_1":("other","vocals","piano","agudos"),"persecucion_2":("bass","guitar"),"persecucion_3":("golpes",)},
 # agua en calma -> agua rápida -> vuelo
 "oakridge":{"oakridge_1":("guitar","piano","bass"),"oakridge_2":("drum",),"oakridge_3":("other","vocals")}}
def rasgos(x,h=512,n=4096):
    m=x.mean(1); w=np.hanning(n); f=np.fft.rfftfreq(n,1/SR); e=np.geomspace(60,9000,49)
    b=[(f>=e[i])&(f<max(e[i+1],e[i]+12)) for i in range(48)]; W=np.array(b,float)
    X=np.array([W@(np.abs(np.fft.rfft(m[i:i+n]*w))**2) for i in range(0,len(m)-n,h)])
    L=np.log10(X+1e-3); L-=L.mean(0); D=np.maximum(0,np.diff(L,axis=0,prepend=L[:1]))*2
    F=np.hstack([L,D]); return F/np.maximum(1e-9,np.linalg.norm(F,axis=1,keepdims=True)),h
def busca(x,bpm,lo=27,hi=35,pistas=()):
    """Par (a, largo) donde lo que sigue a 'a' se parece más a lo que sigue a 'a+largo'; el largo se prueba en compases enteros."""
    F,h=rasgos(x); fps=SR/h; comp=240/bpm; v=int(2*comp*fps); best=None
    for lag in range(int(lo*fps),int(hi*fps)):
        s=(F[:-lag]*F[lag:]).sum(1)
        if len(s)<=v: continue
        c=np.convolve(s,np.ones(v)/v,'valid'); c=c[:len(c)]
        for w4 in pistas:   # sin huecos: cada capa debe seguir sonando en todo el tramo
            z=np.array([w4[int(k0*h/SR):max(1,int((k0+lag)*h/SR))].min() for k0 in range(0,len(c),int(fps))]); c=c-np.repeat(np.maximum(0,-9-z)*.02,int(fps)+1)[:len(c)] if len(z)*(int(fps)+1)>=len(c) else c
        a0=int(.3*fps); c=c[a0:]
        if not len(c): continue
        k=int(c.argmax()); nota=c[k]-.0*lag; r=(lag/fps)/comp; nota-=.6*min(.25,abs(r-round(r)))
        if best is None or nota>best[0]: best=(nota,k+a0,lag,c[k],r)
    nota,a,lag,sim,r=best; a=int((a+v/2)*h)  # el empalme cae en medio de la zona parecida
    m=x.mean(1); L=lag*h; n=int(.4*SR); s0=m[a-n//2:a+n//2]; bs=(-9,L)
    for d in range(-h*2,h*2+1):
        s1=m[a+L+d-n//2:a+L+d+n//2]
        if len(s1)<n: continue
        q=(s0@s1)/np.sqrt((s0@s0)*(s1@s1)+1e-9); bs=max(bs,(q,L+d))
    return a,bs[1],round(sim,3),round(r,3),round(bs[0],2)
def corta(x,a,L,c=.06):
    """y[0..L): el inicio entra fundido con lo que venía tras el final."""
    k=int(c*SR); y=x[a:a+L].copy(); t=np.linspace(0,1,k)[:,None]; y[:k]=x[a:a+k]*np.sqrt(t)+x[a+L:a+L+k]*np.sqrt(1-t); return y
def pistas(o):
    """nivel por segundo (dB respecto a su mediana) de melodía y tambores"""
    R=[]
    for p in capas(o).rglob("*.mp3"):
        if p.stem.lower() in ("other","drums"):
            y=leer(p,2); e=np.array([20*np.log10(np.sqrt((y[k:k+3*SR]**2).mean())+1e-6) for k in range(0,len(y)-3*SR,SR)]); R.append(e-np.median(e))
    return R
def genera(i,t):
    o=TMP/f"mus/{i}_{t}.mp3"; bpm,p=M[i]
    if not o.exists(): el("music",p+BASE.replace(", wooden marimba lead","" if i=="oakridge" else ", wooden marimba lead"),"-o",o,"--ms",90000 if i=="oakridge" else 64000,"--instrumental")
    x=leer(o,2); return (*(busca(x,bpm,28,42,pistas(o)) if i=="oakridge" else busca(x,bpm)),t,x)
def capas(o):
    d=TMP/f"mus/capas_{Path(o).stem}"; 
    if d.exists() and list(d.glob("*.mp3")): return d
    import requests
    r=requests.post("https://api.elevenlabs.io/v1/music/stem-separation",headers={"xi-api-key":os.environ.get("ELEVEN_API_KEY") or os.environ["ELEVENLABS_API_KEY"]},files={"file":open(o,"rb")},data={"stem_variation_id":"six_stems_v1"},timeout=900)
    if not r.ok: raise RuntimeError(r.text[:500])
    d.mkdir(exist_ok=True); zipfile.ZipFile(io.BytesIO(r.content)).extractall(d); return d
def pon(i,y,obj=-18):
    return nivela(y,obj,.84)
def hacer(i):
    mejor=None
    for t in range(3):
        q=genera(i,t)
        if mejor is None or q[2]+.3*q[4]-.5*min(.2,abs(q[3]-round(q[3])))>mejor[0]: mejor=(q[2]+.3*q[4]-.5*min(.2,abs(q[3]-round(q[3]))),q)
        if i!="oakridge" and q[2]>.86 and abs(q[3]-round(q[3]))<.06 and q[4]>.5: break
    if i=="oakridge":
        def eq(t):
            S={p.stem.lower():leer(p,2) for p in capas(TMP/f"mus/{i}_{t}.mp3").rglob("*.mp3")}
            return min(lufs(S["other"]),lufs(S["drums"])+3)-lufs(leer(TMP/f"mus/{i}_{t}.mp3",2))
        O=[(genera(i,t),eq(t))[::-1] for t in range(7)]; print([(round(e,1),q[2:5]) for e,q in O],flush=True)
        mejor=max(((min(0,e+7)/10+q[2]+.3*q[4]-.5*min(.2,abs(q[3]-round(q[3]))),q) for e,q in O),key=lambda z:z[0])
    a,L,sim,r,cor,t,x=mejor[1]; J={"bpm":M[i][0]}
    if i not in CAPAS:
        escribir(con_margen(pon(i,corta(x,a,L))),SND/f"mus/{i}.mp3",96); sal=[i]
    else:
        d=capas(TMP/f"mus/{i}_{t}.mp3"); S={p.stem.lower():leer(p,2) for p in d.rglob("*.mp3")}
        n=min(len(s) for s in S.values()); rms={k:round(20*np.log10(np.sqrt((s**2).mean())+1e-9),1) for k,s in S.items()}; print(rms,flush=True)
        (TMP/"mus/capas.json").write_text(json.dumps(dict(a=a,L=L,rms=rms)))
        # 1 = marimba, metales y percusión ligera; 2 = bajo y guitarra; 3 = tambores con todo. Sumadas dan el tema original.
        T_=next(s for k,s in S.items() if "drum" in k)[:n]; X=np.fft.rfft(T_,axis=0); f=np.fft.rfftfreq(n,1/SR)[:,None]
        S["agudos"]=np.fft.irfft(X*(f/2500)**6/(1+(f/2500)**6),n,axis=0); S["golpes"]=T_-S["agudos"]
        g=CAPAS[i]
        Y={k:corta(sum(S[s][:n] for s in S if s not in (("drums",) if i=="persecucion" else ("agudos","golpes")) and any(z in s for z in v)),a,L) for k,v in g.items()}
        if i=="oakridge":
            for k,o in zip(Y,(-21,-22.5,-19.5)): Y[k]=Y[k]*10**(min(9,o-lufs(Y[k]))/20)
        G=10**((-17-lufs(sum(Y.values())))/20)
        pk=np.abs(sum(Y.values())*G).max()
        for k,y in Y.items(): z=limita(y*G,.7); print(k,"LUFS",lufs(z),flush=True); escribir(con_margen(z),SND/f"mus/{k}.mp3",96)
        sal=list(g)
    return i,"toma",t,"parecido",sim,"compases",r,"corr",cor,"dur",round(L/SR,3),{k:dict(J,loop_start=MARGEN,loop_end=round(MARGEN+L/SR,5),dur=round(L/SR,5)) for k in sal}
if __name__=="__main__":
    q=sys.argv[1:] or list(M); p=SND/"mus/loops.json"; p.parent.mkdir(exist_ok=True); J=json.loads(p.read_text()) if p.exists() else {}
    with cf.ThreadPoolExecutor(3) as e:
        for r in e.map(hacer,q): print(*r[:-1],flush=True); J.update(r[-1])
    p.write_text(json.dumps(dict(sorted(J.items())),indent=1))
