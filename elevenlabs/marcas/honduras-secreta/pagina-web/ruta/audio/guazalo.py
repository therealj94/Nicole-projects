"""Don Guazalo con una sola identidad: cada idioma se graba en UNA toma, se corta por frase y pasa por el cambiador de voz.
uso: guazalo.py prueba | guazalo.py final <metodo> """
from comun import *; import base64, requests, concurrent.futures as cf, difflib
import huella as hu; from voces import L, limpio, norm, G
KEY=os.environ.get("ELEVEN_API_KEY") or os.environ["ELEVENLABS_API_KEY"]; API="https://api.elevenlabs.io/v1"
IDS=[i for i,v in L.items() if v[0]=="G"]
D=TMP/"gua"; D.mkdir(exist_ok=True)
FR={i:{"es":limpio(L[i][1]),"en":limpio(L[i][2])} for i in IDS}
def toma(modelo,l,n,aj):
    """toma única; devuelve {id: audio}"""
    o=D/f"{modelo}_{l}_{n}"; mp=o.with_suffix(".mp3"); js=o.with_suffix(".json")
    txt="\n\n".join(FR[i][l] for i in IDS)
    if not js.exists():
        b={"text":txt,"model_id":modelo,"voice_settings":aj,"seed":1000+n}
        if modelo!="eleven_multilingual_v2": b["language_code"]=l
        r=requests.post(f"{API}/text-to-speech/{G}/with-timestamps?output_format=mp3_44100_192",headers={"xi-api-key":KEY},json=b,timeout=300)
        if not r.ok: raise RuntimeError(modelo+r.text[:300])
        j=r.json(); mp.write_bytes(base64.b64decode(j["audio_base64"])); js.write_text(json.dumps(j["alignment"]))
    return mp,js,txt
def cambia(mp,stab=.75):
    o=mp.with_name(mp.stem+f"_vc{int(stab*100)}.mp3")
    if not o.exists(): el("vc",mp,"-o",o,"--voice",G,"--stability",stab,"--similarity",1,"--style",0,"--no-isolate")
    return o
def corta_frases(mp,js,txt,l):
    x=leer(mp); A=json.loads(js.read_text()); s="".join(A["characters"]); t0=A["character_start_times_seconds"]; t1=A["character_end_times_seconds"]; R={}; p=0; q=[]
    for i in IDS:
        k=s.index(FR[i][l],p); p=k+len(FR[i][l]); q.append((i,t0[k],t1[p-1]))
    e=np.sqrt(np.convolve(x**2,np.ones(882)/882,"same"))
    def valle(a,b):
        a,b=int(max(0,a)*SR),int(min(len(x)/SR,b)*SR); return a+int(e[a:b].argmin()) if b>a else a
    c=[0]+[valle(q[j][2]-.1,q[j+1][1]+.1) for j in range(len(q)-1)]+[len(x)]
    for j,(i,_,_) in enumerate(q): R[i]=recorta(x[c[j]:c[j+1]],-38,.02,.08)
    return R
AJ={"eleven_v3":{"stability":1.0,"similarity_boost":1.0},"eleven_v4":{"stability":.8,"similarity_boost":1.0},"eleven_multilingual_v2":{"stability":.5,"similarity_boost":1.0,"style":.35,"use_speaker_boost":True}}
if __name__=="__main__" and sys.argv[1]=="prueba":
    ref=[hu.huella(leer(TMP/"v1/c1_ri_1_es.mp3"))]
    def g(a):
        m,n=a
        try: return m,n,{l:toma(m,l,n,AJ[m]) for l in ("es","en")}
        except Exception as e: return m,n,str(e)
    with cf.ThreadPoolExecutor(3) as ex: T=list(ex.map(g,[(m,n) for m in AJ for n in range(2)]))
    for m,n,t in T:
        if isinstance(t,str): print(m,n,"ERROR",t); continue
        for vc in (None,.75):
            c={}
            for l,(mp,js,tx) in t.items():
                for i,x in corta_frases(cambia(mp,vc) if vc else mp,js,tx,l).items(): c[f"{i}_{l}"]=(x,FR[i][l])
            R,H=hu.mide(c); print(m,n,"VC" if vc else "--",hu.resumen(R),"a la ref %.3f"%np.mean([hu.pareja(ref[0],h) for h in H.values()]),"seg",{k:round(len(x)/SR,1) for k,(x,_) in c.items() if k.endswith("es")},flush=True)
if __name__=="__main__" and sys.argv[1]=="final":
    m="eleven_v3"
    with cf.ThreadPoolExecutor(4) as ex:
        Q=list(ex.map(lambda a:(a,toma(m,a[0],a[1],AJ[m])),[(l,n) for l in ("es","en") for n in range(6)]))
        V=list(ex.map(lambda q:cambia(q[1][0],.75),Q))
    cand={}
    for ((l,n),(mp,js,tx)),v in zip(Q,V):
        for i,x in corta_frases(v,js,tx,l).items(): cand.setdefault((i,l),[]).append((n,x))
    def oye(a):
        (i,l),n,x=a; f=D/f"c_{i}_{l}_{n}"; 
        if not Path(f"{f}.txt").exists(): escribir(np.concatenate([np.zeros(6000),x,np.zeros(6000)]),f"{f}.mp3",128); el("stt",f"{f}.mp3","-o",f"{f}.txt","--lang",l)
        return difflib.SequenceMatcher(None,norm(Path(f"{f}.txt").read_text()),norm(FR[i][l])).ratio()
    A=[(k,n,x) for k,v in cand.items() for n,x in v]
    with cf.ThreadPoolExecutor(5) as ex: S=list(ex.map(oye,A))
    P={}
    for (k,n,x),s in zip(A,S):
        h=hu.huella(x); P.setdefault(k,[]).append(dict(n=n,x=x,s=s,h=h,d=len(x)/SR))
    # identidad de referencia = centro de todas las tomas; se elige la toma por frase más cercana, y se afina el centro 3 veces
    cen=[np.mean([p["h"][e] for v in P.values() for p in v],0) for e in (0,1)]
    for _ in range(4):
        cen=[c/np.linalg.norm(c) for c in cen]; EL={}
        for k,v in P.items():
            mx=2.0 if k[0].startswith("burla") else 9
            EL[k]=max(v,key=lambda p:hu.pareja(p["h"],cen)-3*max(0,.93-p["s"])-.25*max(0,p["d"]-mx))
        cen=[np.mean([p["h"][e] for p in EL.values()],0) for e in (0,1)]
    for (i,l),p in EL.items():
        x=nivela(fundido(p["x"]-p["x"].mean()),-16,.82); escribir(x,SND/f"{i}_{l}.mp3",64); print(i,l,"toma",p["n"],"stt",round(p["s"],2),"dur",round(p["d"],2),"a centro",round(hu.pareja(p["h"],cen),3))
