"""Voces de la carrera. tomas [modelo...] | elige. Entre las dos se mide el acento con ruta/audio/tomas_acento/acento.py -> acento.json {toma: P(rioplatense)}"""
import sys,os,re,json,time,difflib,subprocess,unicodedata,requests,concurrent.futures as cf; from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"ruta/audio"))
from comun import *; import huella as hu; from guion_carrera import L,QUIEN
K=os.environ.get("ELEVEN_API_KEY") or os.environ["ELEVENLABS_API_KEY"]; D=TMP/"carrera/voz"; D.mkdir(parents=True,exist_ok=True); SAL=PAG/"borrador/snd/carrera"
VZ={"col":("5rpOswWClIYBLr0xKelj",1,1),"guazalo":("Qhbp8SQ9mTHPRWTDOvBm",1,1),"kevin":("H2VB6CdqpxIvCmfeEgjO",1,1),"camila":("JLjbyFxQ9y50fnjDTvoD",1.06,1),"lucia":("anxpogu2yu4T91ajAsSp",1.19,1),"apawsa":("WOY6pnQ1WCg0mrOZ54lM",1.06,1.15),"dulce":("xYrwTY3IRh6VBodoZUNN",1.08,1),"beto":("zJtOCbdQjTZt7YZtkRDP",1,1)}
M={"v2":"eleven_multilingual_v2","v3":"eleven_v3","v4":"eleven_v4"}; EST=[(.35,.4),(.5,.25),(.3,.55),(.45,.1)]
# solo para grabar: el voseo con su tilde (v2 lo dice mejor así)
VOS=[("Agarrate","Agarráte"),("Apurate","Apuráte"),("Soltalo","Soltálo"),("Pegate","Pegáte"),("pasalo","pasálo"),("Contáselo","Contáselo"),("Metele","Metéle"),("Esperame","Esperáme"),("agarrate","agarráte")]
norm=lambda s:re.sub(r"[^a-z]","",unicodedata.normalize("NFD",re.sub(r"\[.*?\]|\d\d:\d\d:\d\d,\d+ -->.*","",s).lower()).encode("ascii","ignore").decode())
def toma(a):
    i,l,m,n=a; q=L[i]; t=q[l]; o=D/f"{i}_{l}_{m}_{n}.mp3"
    if not o.exists():
        if l=="es" and m=="v2":
            for x,y in VOS: t=t.replace(x,y)
        if l=="en": t=t.replace("Moski","Mohskey")
        if m=="v2": s,e=EST[n%4]; b=dict(text=t,previous_text=f"({q['dir']})" if n%2 else "",voice_settings=dict(stability=s,similarity_boost=.85,style=e,use_speaker_boost=True))
        else: b=dict(text=f"[{q['dir']}] {t}",voice_settings=dict(stability=.5),language_code=l)
        b.update(model_id=M[m],seed=700+n)
        for k in range(6):
            r=requests.post(f"https://api.elevenlabs.io/v1/text-to-speech/{VZ[q['quien']][0]}?output_format=mp3_44100_128",headers={"xi-api-key":K},json=b,timeout=120)
            if r.ok: o.write_bytes(r.content); break
            time.sleep(3*(k+1))
        else: return print(o.name,r.status_code,r.text[:150],flush=True)
    tr=Path(f"{o}.txt"); tr.exists() or el("stt",o,"-o",tr,"--lang",l)
def cola(J):
    with cf.ThreadPoolExecutor(6) as ex: list(ex.map(toma,J))
    print("tomas",len(J))
if __name__=="__main__" and sys.argv[1]=="solo":      # solo es v4 0-5 id,id
    lg,ms,r,ids=sys.argv[2:6]; a,b=map(int,r.split("-")); cola([(i,l,m,n) for i in ids.split(",") for l in lg.split(",") for m in ms.split(",") for n in range(a,b+1)])
if __name__=="__main__" and sys.argv[1]=="tomas":     # tomas es v2,v3 0-1 [col,kevin]
    lg,ms,r=sys.argv[2:5]; a,b=map(int,r.split("-")); qs=sys.argv[5].split(",") if len(sys.argv)>5 else list(QUIEN)
    cola([(i,l,m,n) for i in L if L[i]["quien"] in qs for l in lg.split(",") for m in ms.split(",") for n in range(a,b+1)])
TU=re.compile(r"ag[áa]rrate(?<!agarrate)|ap[úu]rate(?<!apurate)|p[ée]gate(?<!pegate)|p[áa]salo(?<!pasalo)|m[ée]tele(?<!metele)|\bmira\b|\bpasa a\b|\bprende\b|\btoma,",re.I)
FUERA=set((Path(__file__).parent/"tomas_fuera.txt").read_text().split()) if (Path(__file__).parent/"tomas_fuera.txt").exists() else set()
def rub(x,p,k): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-f","f32le","-ac","1","-ar",str(SR),"-i","-","-af",f"rubberband=pitch={p:.4f}:tempo={k:.4f}","-f","f32le","-"],input=x.astype(np.float32).tobytes(),capture_output=True,check=True).stdout,np.float32).astype(float)
MP=dict(col='_v4_',guazalo='_v4_',kevin='_v3_',camila='_v3_',lucia='_v4_',apawsa='_v2_',dulce='_v4_',beto='_v2_')
def elige():
    AC=json.loads((D/"acento.json").read_text()); Q={}; J={}; H={}
    for o in sorted(D.glob("*.mp3")):
        m=re.match(r"(.+)_(es|en)_(v\d)_(\d+)$",o.stem)
        if not m or m[1] not in L or not Path(f"{o}.txt").exists() or o.stem in FUERA: continue
        x=recorta(leer(o),-40,.015,.07); s=" ".join(re.sub(r"\d\d:\d\d:\d\d,\d+ -->.*|\[speaker_\d\]|^\d+$","",Path(f"{o}.txt").read_text(),flags=re.M).split()); q=L[m[1]]
        Q.setdefault((m[1],m[2]),[]).append(dict(o=o.stem,x=x,s=difflib.SequenceMatcher(None,norm(s),norm(q[m[2]])).ratio(),d=len(x)/SR,h=hu.huella(x),t=s,f=hu.tono(x),a=AC.get(o.stem,[0]*6)[4]))
    for q in VZ:
        h=[z["h"] for (i,l),Z in Q.items() if L[i]["quien"]==q for z in Z]
        if q=="col": h=[hu.huella(leer(PAG/f"trailer/fuente/juego/snd/{n}_b.mp3")) for n in("tr_col_color","tr_col_sorteo","tr_col_titulo","tr_col_olvido")]+h
        H[q]=[(lambda v:v/np.linalg.norm(v))(np.mean([z[e] for z in h],0)) for e in(0,1)]; H[q+"f"]=np.median([z["f"] for (i,l),Z in Q.items() if L[i]["quien"]==q for z in Z if z["f"]])
    for i,v in L.items():
        q=v["quien"]; _,p,k0=VZ[q]; J[i]=dict(q=QUIEN[q])
        for l in("es","en"):
            Z=Q[(i,l)]; mx=v["max"]
            for z in Z:
                z["pa"]=hu.pareja(z["h"],H[q]); kb=k0 if l=="es" else 1; k=z["k"]=max(kb,min(1.15*kb,z["d"]/mx)); z["dd"]=z["d"]/k; vt=12*abs(np.log2((z["f"] or H[q+"f"])/H[q+"f"]))
                z["n"]=z["pa"]-4*max(0,.97-z["s"])-(.9*z["a"]+1.5*max(0,z["a"]-.4) if l=="es" else 0)-1.5*max(0,z["dd"]-mx)-.06*max(0,vt-4)-.4*(k/kb-1)+(.08 if MP[q] in z['o'] else 0)-(.35 if l=="es" and TU.search(z["t"]) else 0)
            z=max(Z,key=lambda z:z["n"]); x=z["x"]; x=x-x.mean()
            if p!=1 or z["k"]!=1: x=rub(x,p,z["k"])
            f=SAL/f"{i}_{l}.mp3"; escribir(nivela(fundido(recorta(x,-42,.012,.06)),-16,.82),f,48); J[i][l]=f.name; J[i]["t_"+l]=v[l]; J[i]["dur_"+l]=dur(f)
            al=[w for c,w in ((z["s"]<.97,"TEXTO"),(l=="es" and z["a"]>.5,"ACENTO"),(J[i]["dur_"+l]>mx+.08,"LARGO"),(l=="es" and bool(TU.search(z["t"])),"TU"),(z["pa"]<.35,"VOZ")) if c]
            print(f"{i:20s} {l} {z['o'].split('_')[-2]}_{z['o'].split('_')[-1]} n{len(Z)} stt {z['s']:.2f} voz {z['pa']:.2f} rio {z['a']:.2f} {J[i]['dur_'+l]:.2f}s x{z['k']:.2f} {' '.join(al)} | {z['t']}")
    (SAL/"voces.json").write_text(json.dumps(J,ensure_ascii=False,indent=1)); print("total",len(J),round(sum((SAL/J[i][l]).stat().st_size for i in J for l in("es","en"))/1e6,2),"MB")
if __name__=="__main__" and sys.argv[1]=="elige": elige()
