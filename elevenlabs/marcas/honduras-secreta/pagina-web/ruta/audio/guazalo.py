"""Don Guazalo con una sola identidad: cada idioma se graba en UNA toma, se corta por frase y pasa por el cambiador de voz.
uso: guazalo.py prueba | guazalo.py final <metodo> """
from comun import *; import base64, requests, concurrent.futures as cf, difflib
import huella as hu; from voces import L, limpio, norm, G
KEY=os.environ.get("ELEVEN_API_KEY") or os.environ["ELEVENLABS_API_KEY"]; API="https://api.elevenlabs.io/v1"
from guion import filas
OAK=filas()
ALIAS={"oak_prov_1":"c1_ri_1","oak_golpe_2":"m5_f3","oak_gana_3":"c1_fi_2"}
TX={**{i:(limpio(v[1]),limpio(v[2])) for i,v in L.items() if v[0]=="G"},**{i:(v[1],v[2]) for i,v in OAK.items() if v[0]=="G" and i not in ALIAS and "risa" not in i}}
PREF=sys.argv[2] if len(sys.argv)>2 else ""   # solo un grupo, p. ej. oak_pir
IDS=[i for i in TX if i.startswith(PREF)] if PREF else list(TX)
D=TMP/("gua2"+PREF); D.mkdir(exist_ok=True)
FR={i:{"es":TX[i][0],"en":TX[i][1]} for i in IDS}
GUIA="[low, hoarse, raspy, sly menacing villain]"
def toma(modelo,l,n,aj,guia=False):
    """toma única; devuelve {id: audio}"""
    o=D/f"{modelo}{'_g' if guia else ''}_{l}_{n}"; mp=o.with_suffix(".mp3"); js=o.with_suffix(".json")
    txt="\n\n".join((GUIA+" " if guia else "")+FR[i][l] for i in IDS)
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
    ref=[hu.huella(leer(TMP/"opc/dis1.mp3"))]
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

def candidatos():
    P=[("eleven_v3",n,True,{"stability":.5,"similarity_boost":1.0}) for n in range(3)]+[("eleven_v3",10+n,True,{"stability":1.0,"similarity_boost":1.0}) for n in range(3)]+[("eleven_v4",10+n,True,AJ["eleven_v4"]) for n in range(3)]+[("eleven_v3",n,False,AJ["eleven_v3"]) for n in range(2)]+[("eleven_v4",n,False,AJ["eleven_v4"]) for n in range(2)]
    W=[(l,)+p for p in P for l in ("es","en")]
    with cf.ThreadPoolExecutor(4) as ex:
        T=list(ex.map(lambda q:toma(q[1],q[0],q[2],q[4],q[3]),W)); V=list(ex.map(lambda t:cambia(t[0],.75),T))
    c={}
    for w,(mp,js,tx),v in zip(W,T,V):
        for i,x in corta_frases(v,js,tx,w[0]).items(): c.setdefault((i,w[0]),[]).append(dict(x=x,t=f"{w[1][7:]}{'g' if w[3] else ''}{w[2]}"))
    return c
if __name__=="__main__" and sys.argv[1]=="final":
    ref=hu.huella(leer(TMP/"opc/dis1.mp3")); P=candidatos()
    def pre(p): p["h"]=hu.huella(p["x"]); p["f"]=hu.tono(p["x"]); p["d"]=len(p["x"])/SR
    for v in P.values():
        for p in v: pre(p)
    res={}
    for v in P.values():
        for p in v: res.setdefault(p["t"],[]).append((hu.pareja(p["h"],ref),p["f"]))
    for t,r in res.items(): r=np.array(r); print(t,"a la voz elegida %.3f tono %d"%(r[:,0].mean(),np.median(r[:,1])))
    def oye(a):
        (i,l),p=a; f=D/f"c_{i}_{l}_{p['t']}"
        if not Path(f"{f}.txt").exists(): escribir(np.concatenate([np.zeros(6000),p["x"],np.zeros(6000)]),f"{f}.mp3",128); el("stt",f"{f}.mp3","-o",f"{f}.txt","--lang",l)
        p["s"]=difflib.SequenceMatcher(None,norm(Path(f"{f}.txt").read_text()),norm(FR[i][l])).ratio(); p["txt"]=Path(f"{f}.txt").read_text()
    # centro = voz que eligió la usuaria; se afina con lo elegido, siempre anclado a ella
    cen=ref
    if PREF: B0=[hu.huella(leer(SND/f"{i}_{l}.mp3")) for i in TX if i not in IDS for l in ("es","en")]; ref=cen=[ref[e]+np.mean([h[e] for h in B0],0) for e in (0,1)]; ref=cen=[c/np.linalg.norm(c) for c in cen]
    for vuelta in range(5):
        EL={}
        for k,v in P.items():
            mx=2.2 if k[0].startswith(("burla","oak_prov","oak_nervio","oak_golpe")) else 9
            nota=lambda p:hu.pareja(p["h"],cen)-.03*max(0,12*np.log2(max(p["f"],60)/135))-.25*max(0,p["d"]-mx)-3*max(0,.93-p.get("s",1))
            while True:   # solo se transcribe lo que va ganando
                m=max(v,key=nota)
                if "s" in m: break
                oye((k,m))
            EL[k]=m
        cen=[ref[e]+np.mean([p["h"][e] for p in EL.values()],0) for e in (0,1)]; cen=[c/np.linalg.norm(c) for c in cen]
    for (i,l),p in EL.items():
        escribir(nivela(fundido(p["x"]-p["x"].mean()),-16,.82),SND/f"{i}_{l}.mp3",64); print("%-14s %s %-14s stt %.2f %.1fs tono %3d centro %.2f %s"%(i,l,p["t"],p["s"],p["d"],p["f"],hu.pareja(p["h"],cen),"" if p["s"]>=.93 else " ".join(p["txt"].split()[3:])))
    import shutil
    for a,b in ALIAS.items():
        for l in ("es","en"): shutil.copy(SND/f"{b}_{l}.mp3",SND/f"{a}_{l}.mp3")
    G={f"{i}_{l}":(leer(SND/f"{i}_{l}.mp3"),TX[i][l=="en"]) for i in TX if (SND/f"{i}_es.mp3").exists() for l in ("es","en")}; R,H=hu.mide(G); print("CONJUNTO",hu.resumen(R),"a la voz elegida %.3f"%np.mean([hu.pareja(ref,h) for h in H.values()]))
    V8={k:v for k,v in G.items() if not k.startswith("oak")}; print("8 FRASES",hu.resumen(hu.mide(V8)[0]))
    print("peores",sorted((round(r[0],2),k) for k,r in R.items())[:6])
