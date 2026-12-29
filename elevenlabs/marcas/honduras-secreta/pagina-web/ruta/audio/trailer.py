"""Audio del tráiler del juego (58 s). Todo queda en trailer/fuente/juego/snd.
uso: trailer.py voces | fx | musica"""
import sys,re,difflib,unicodedata,json,subprocess,concurrent.futures as cf
from pathlib import Path; from comun import *; import huella as hu, tonada as TO
PAG=Path(__file__).resolve().parents[2]; SAL=PAG/"trailer/fuente/juego/snd"; SAL.mkdir(parents=True,exist_ok=True); D=TMP/"trailer"; D.mkdir(exist_ok=True)
JV=json.loads((PAG/"borrador/snd/ruta/voces.json").read_text()); FXG=PAG/"borrador/snd/ruta/fx"
C,G="5rpOswWClIYBLr0xKelj","Qhbp8SQ9mTHPRWTDOvBm"
V={"tr_col_color":("C","Hay lugares… que se están quedando sin color.",("[warm, quiet, wistful]","[soft, close, storytelling]"),-18),
"tr_col_sorteo":("C","Y jugando podés encontrar boletos para el sorteo de un viaje a Roatán.",("[excited, warm]","[happy, sharing good news]"),-16),
"tr_col_titulo":("C","Colmillín: Ruta Catracha. Próximamente.",("[confident, movie trailer title]","[proud, warm, clear]"),-16),
"tr_guaz_olla":("G","¿Y mi olla también puede ir?",("[serious, genuinely worried, low voice]","[worried, sincere, quiet]"),-17)}
nz=lambda s:re.sub(r"[^a-z]","",unicodedata.normalize("NFD",re.sub(r"\[.*?\]|\d\d:\d\d:\d\d,\d+ -->.*","",s).lower()).encode("ascii","ignore").decode())
def refe(q):
    H=[hu.huella(leer(PAG/f"borrador/snd/ruta/{i}_es.mp3")) for i,v in JV.items() if v["who"]==q and v["dur_es"]>2.5][:20]; c=[np.mean([h[e] for h in H],0) for e in(0,1)]; return [x/np.linalg.norm(x) for x in c]
def voces():
    R={q:refe(q) for q in "CG"}
    def uno(a):
        i,n,m=a; q,t,dr,_=V[i]; o=D/f"{i}_{m[-2:]}_{n}.mp3"
        if not o.exists(): el("tts",f"{dr[n%2]} {t}","-o",o,"--voice",C if q=="C" else G,"--model",m,"--lang","es","--stability",.5)
        if q=="G":
            p=o.with_name(o.stem+"_vc.mp3")
            if not p.exists(): el("vc",o,"-o",p,"--voice",G,"--stability",.75,"--similarity",1,"--style",0,"--no-isolate")
            o=p
        tr=Path(f"{o}.txt"); tr.exists() or el("stt",o,"-o",tr,"--lang","es"); x=recorta(leer(o)); s=difflib.SequenceMatcher(None,nz(tr.read_text()),nz(t)).ratio(); h=hu.pareja(hu.huella(x),R[q])
        return i,o.stem,s,h,len(x)/SR,hu.tono(x),x," ".join(tr.read_text().split("]")[-1].split())
    J=[(i,n,m) for i in V for m in (("eleven_v4","eleven_v3") if V[i][0]=="C" else ("eleven_v3",)) for n in range(4 if V[i][0]=="C" else 6)]
    with cf.ThreadPoolExecutor(4) as ex: Z=list(ex.map(uno,J))
    for i in V:
        L=sorted([z for z in Z if z[0]==i],key=lambda z:-(z[3]-4*max(0,.97-z[2])+(.06 if "_v4_" in z[1] else 0)))
        for z in L: print(f"{z[1]:24s} stt {z[2]:.2f} voz {z[3]:.2f} {z[4]:.2f}s tono {z[5]:.0f} {z[7]}")
        x=L[0][6]; escribir(nivela(fundido(x-x.mean()),V[i][3],.82),SAL/f"{i}.mp3",128); print("->",i,L[0][1],dur(SAL/f"{i}.mp3"))
F={"tr_golpe":("Huge cinematic movie trailer impact, single deep sub bass boom with a stone crack on top, long dark decaying tail, no melody",5,-15),
"tr_subida":("Cinematic reversed cymbal and reversed orchestral swell riser, two seconds, rising to an abrupt stop at the very end",2,-17),
"tr_respiro":("Cinematic whoosh being sucked in backwards into total silence, air inhale before an impact, short",1.2,-20),
"tr_tiburon_lento":("Slow motion: a big shark bursts out of the ocean, deep massive water mass rising, low muffled slowed down splash, droplets falling, cinematic, no scream",5,-16),
"tr_ola_gigante":("Gigantic ocean wave rising and curling overhead then crashing, deep rumbling roar, cinematic",6,-16),
"tr_mototaxi_aire":("Small three wheel auto rickshaw jumping through the air passing by the camera, engine revving high, whoosh pass by with doppler",2.5,-17),
"_caracol":("One single long steady note blown on a conch shell horn, warm, natural, outdoors, no other sound",4,-18),
"_tambor_bajo":("One single hit on a very large deep wooden barrel drum with skin head, hands, round low tone, natural decay, dry, nothing else",2.5,-16)}
def fx():
    def uno(i):
        t,d,L=F[i]; o=D/f"{i}.mp3"
        if not o.exists(): el("sfx",t,"-o",o,"--dur",d)
        x=leer(o,2); m=np.abs(x).max(1); on=np.nonzero(m>m.max()*.02)[0]; x=x[max(0,on[0]-200):on[-1]+1]; x=fundido(x,.003,.04 if i in("tr_subida","tr_respiro") else .3); x=nivela(x,L,.85)
        if i=="tr_subida": x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-f","f32le","-ac","2","-ar",str(SR),"-i","-","-af",f"rubberband=tempo={len(x)/SR/2:.5f}","-f","f32le","-"],input=x.astype(np.float32).tobytes(),capture_output=True,check=True).stdout,np.float32).reshape(-1,2).astype(float)
        if i[0]!="_": escribir(x,SAL/f"{i}.mp3",192)
        else: np.save(D/f"{i}.npy",x)
        m=np.abs(x).max(1); return f"{i:18s} {len(x)/SR:.2f}s pico en {m.argmax()/SR:.2f}s {lufs(x):.1f} LUFS"
    with cf.ThreadPoolExecutor(4) as ex: print(*ex.map(uno,F),sep="\n")
MIX=["bajos_cuerdas","marimba","percusion","caracol_golpes"]
def musica():
    """120 ppm: 1 s = 2 tiempos, así cada corte pedido cae justo en un pulso. Melodía propia, emparentada con la tonada de la mamá."""
    B=lambda t:t*2; L=58; h=TO.h; N=L*SR; K={k:np.zeros((N,2)) for k in MIX}
    def pon(k,y,t,g,pan=0.):
        y=np.repeat(y[:,None],2,1) if y.ndim==1 else y; y=y*np.array([1-max(0,pan),1+min(0,pan)]); p=int(round(t*SR)); m=min(len(y),N-p); K[k][p:p+m]+=g*y[:m]
    def corta(k,t,f=.03,hasta=N):
        a=int(t*SR); n=int(f*SR); K[k][a:a+n]*=np.linspace(1,0,n)[:,None]; K[k][a+n:hasta]=0
    AC=[(45,57,60,64),(41,57,60,65),(48,55,60,64),(43,55,59,62)]     # Am F C G, un acorde por compás de 2 s
    # --- marimba
    e=[(B(t),0,n,d,v) for t,n,d,v in ((1.5,64,2,50),(2.5,69,2,54),(3.,71,2,50),(3.5,72,4,58),(5.5,71,2,46),(6.25,67,3,44))]
    OST=[0,2,1,3,2,1,3,2, 0,2,3,1,2,3,1,2]
    for b in range(12):                                                  # 14 a 38
        a=AC[b%4]; z=b//4; no=[a[1],a[2],a[3],a[1]+12]; paso=.5 if z==0 else .25
        for k in range(int(4/paso)): e.append((B(14)+b*4+k*paso+h(b*31+k,.006),0,no[OST[k%16]]+12,.4,54+z*9+(12 if k%(4 if z else 2)==0 else 0)+h(b*7+k,4)))
    LLAM=[[(0,76,1),(1,74,.5),(1.5,72,.5),(2,69,2)],[(0,72,1),(1,74,.5),(1.5,76,.5),(2,77,2)],[(0,79,1.5),(1.5,76,.5),(2,72,2)],[(0,74,1),(1,71,1),(2,74,1),(3,76,1)]]
    for b in range(4,12): e+=[(B(14)+b*4+t,1,n+(12 if b>=8 else 0),d,70+(b-4)*3) for t,n,d in LLAM[b%4]]
    e+=[(B(t),0,n,d,v) for t,n,d,v in ((41,64,2,48),(41.75,69,2,52),(42.25,71,1,50),(42.75,72,3,56),(44,67,2,48),(44.5,69,1,50),(45,64,3,48))]
    TEMA=[(0,67,1.5),(1.5,69,.5),(2,72,2),(4,71,1),(5,72,1),(6,74,2),(8,76,1.5),(9.5,74,.5),(10,72,1),(11,74,1.5),(12.5,79,1.5),(14,84,3)]
    AB=[(0,4,(48,55,60,64)),(4,2,(43,55,59,62)),(6,2,(45,57,60,64)),(8,3,(41,57,60,65)),(11,3,(43,55,59,62)),(14,3,(36,60,64,67))]
    e+=[(B(46)+t,0,n,d,84) for t,n,d in TEMA]+[(B(46)+t,0,n+12,d,60) for t,n,d in TEMA[:-1]]
    for t,d,a in AB[:-1]: e+=[(B(46)+t+k*.5,0,a[1+k%3]+12,.5,48) for k in range(int(d*2))]
    e+=[(B(56.5),0,64,1.5,40)]                                       # una sola nota, para el remate
    x=TO.suena(e,"tr_marimba",120,{0:12,1:13},.6); pon("marimba",x/np.abs(x).max(),0,.62)
    # --- bajos y cuerdas
    e=[(0,0,33,B(7.6),58),(0,1,45,B(7.6),30),(B(8),0,33,6,64)]+[(B(8)+k*.5,1,45+(k//4)*(3 if k<8 else 4),.5,44+k*5) for k in range(12)]
    for b in range(12):
        a=AC[b%4]; z=b//4; r=a[0]-12; e+=[(B(14)+b*4+t,2,r+(12 if t in (1.5,3.5) else 0),d,66+z*10) for t,d in ((0,1.4),(1.5,.5),(2,1.4),(3.5,.5))]
        if z>=1: e+=[(B(14)+b*4+k*.5+h(b+k,.006),1,a[1+k%3]+(12 if z==2 else 0),.4,50+z*10+(12 if k%2==0 else 0)) for k in range(8)]
        if z==2: e+=[(B(14)+b*4,3,n+12,3.9,60+(b-8)*7) for n in a[1:]]
    for t,d,a in AB: e+=[(B(46)+t,2,a[0]-(12 if a[0]>40 else 0),d*.98,84)]+[(B(46)+t,3,n+12,d*1.02,74) for n in a[1:]]+[(B(46)+t,4,a[0],d,62)]
    e+=[(B(46)+t,3,n+12,d*1.02,64) for t,n,d in TEMA]
    x=TO.suena(e,"tr_cuerdas",120,{0:43,1:45,2:43,3:48,4:60},.75); pon("bajos_cuerdas",x/np.abs(x).max(),0,.8)
    # --- percusión: manos sobre cuero (golpe real del juego), tambor grande, maraca
    mano=recorta(leer(FXG/"isl_tambor_golpe.mp3"),-50,.001,.1); mano=mano/np.abs(mano).max(); bajo=np.load(D/"_tambor_bajo.npy"); bajo=bajo/np.abs(bajo).max()
    def tono(y,st): r=2**(st/12); i=np.arange(0,len(y)-1,r); return np.stack([np.interp(i,np.arange(len(y)),c) for c in y.T],1) if y.ndim==2 else np.interp(i,np.arange(len(y)),y)
    AG,ME,GR=tono(mano,7),tono(mano,3),tono(mano,-3)
    rg=np.random.default_rng(4); mar=rg.normal(size=int(.07*SR))*np.exp(-np.arange(int(.07*SR))/SR*60); mar=np.diff(mar,prepend=0); mar/=np.abs(mar).max()
    for b in range(12):
        z=b//4; t0=14+b*2
        for k,(q,g) in {0:(GR,1),3:(ME,.6),4:(AG,.45),6:(ME,.8),8:(GR,.85),10:(AG,.6),11:(AG,.4),12:(ME,.8),14:(AG,.7)}.items(): pon("percusion",q,t0+k*.125+abs(h(b*17+k,.004)),g*(.42+.12*z)*(1+h(b+k*3,.07)),(-.3 if q is AG else .25 if q is ME else 0))
        for k in ((0,) if z==0 else (0,10) if z==1 else (0,6,8,14)): pon("percusion",bajo,t0+k*.125,.6+.15*z)
        if z>=1:
            for k in range(0,16,2 if z==1 else 1): pon("percusion",mar,t0+k*.125,.10*(1.5 if k%4==0 else 1),.45)
        if b%4==3:
            for k in range(8): pon("percusion",(ME,AG)[k%2],t0+1.5+k*.0625,.2+.07*k,(-.3,.3)[k%2])
    for t in (46,48,49,50,51.5): pon("percusion",bajo,t,.55)
    for k in range(56): pon("percusion",mar,46+k*.125,.09*(1.4 if k%4==0 else 1),.4)
    for k in range(28):
        if k%4 in (0,3): pon("percusion",ME if k%4 else GR,46+k*.25,.34)
    for k in range(12): pon("percusion",GR,8+k*.25,.10+.05*k); 
    # --- golpes, subida y caracol
    gol=leer(SAL/"tr_golpe.mp3",2); sub=leer(SAL/"tr_subida.mp3",2); car=np.load(D/"_caracol.npy"); f=hu.tono(car.mean(1)); car=recorta(car,-50,.01,.1); k0="caracol_golpes"
    def afina(m,seg):
        r=440*2**((m-69)/12)/f
        y=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-f","f32le","-ac","2","-ar",str(SR),"-i","-","-af",f"rubberband=pitch={r:.5f}","-f","f32le","-"],input=car.astype(np.float32).tobytes(),capture_output=True,check=True).stdout,np.float32).reshape(-1,2).astype(float)[:int(seg*SR)]; return fundido(y/np.abs(y).max(),.04,.35)
    base=min((45,52,57,60,64),key=lambda m:abs(12*np.log2(440*2**((m-69)/12)/f))); print("caracol: tono",round(f),"-> nota",base)
    pon(k0,sub,11-len(sub)/SR,.75); pon(k0,gol,11,1.5); pon(k0,gol,14,.45); pon(k0,gol,22,.4); pon(k0,gol,30,.55); pon(k0,gol,53,1.1)
    pon(k0,sub,46-len(sub)/SR,.3)
    for t in (14,22,30): pon(k0,afina(base,2.2),t+.02,.30)
    pon(k0,afina(base,1.6),34,.26)
    # --- cortes y colas pedidas
    for k in MIX:
        for a,f_,b in ((7.95,.15,8 if k!="marimba" else 11),(10.86,.03,11),(52.88,.03,53),(38,.03,40.95 if k=="marimba" else 45.4 if k==k0 else 46)): corta(k,a,f_,int(b*SR))
        a=int(13.0*SR); z=int(13.97*SR); K[k][a:z]*=np.linspace(1,0,z-a)[:,None]**1.5; K[k][z:14*SR]=0
        a,z=int((53.9)*SR),int(55*SR); K[k][a:z]*=np.linspace(1,0,z-a)[:,None]**1.4; K[k][z:int(56.4*SR)]=0
        K[k][-int(.5*SR):]*=np.linspace(1,0,int(.5*SR))[:,None]
    for k,a,b,q in (("marimba",40.9,46,1.6),("marimba",46,53,1.6),("bajos_cuerdas",46,55,1.7),("percusion",46,53,1.5)): K[k][int(a*SR):int(b*SR)]*=q   # el tema abre de verdad
    G={"bajos_cuerdas":.55,"marimba":.62,"percusion":.62,"caracol_golpes":.8}; tot=sum(G[k]*K[k] for k in MIX)
    # misma ganancia para mezcla y capas: sumadas dan la mezcla (salvo el limitador)
    g=10**((-16-lufs(tot))/20); m=limita(tot*g,.85); escribir(m,SAL/"tr_musica.mp3",192)
    for k in MIX: escribir(limita(K[k]*G[k]*g,.89),SAL/f"tr_musica_{k}.mp3",192)
    print("mezcla",round(lufs(m),1),"LUFS"); r=lambda a,b:round(20*np.log10(np.sqrt((m[int(a*SR):int(b*SR)]**2).mean())+1e-9),1)
    for a,b in ((0,8),(8,11),(11,14),(14,22),(22,30),(30,38),(38.05,41),(41,46),(46,53),(53,55),(55,58)): print(f"{a:>5}-{b:<4} {r(a,b)} dB", *[f"{k[:6]} {20*np.log10(np.sqrt(((K[k]*G[k]*g)[int(a*SR):int(b*SR)]**2).mean())+1e-9):.0f}" for k in MIX])
if __name__=="__main__": globals()[sys.argv[1]]()
