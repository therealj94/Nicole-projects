"""Salida del Gran Premio: Doña Mina dice "En sus marcas… listos… ¡FUERA!" (voz de siempre, la que eligió la usuaria). tomas | ver | hacer
La frase se graba entera, para que las tres partes sean la misma toma y el ánimo suba solo, y se corta con los tiempos que da ElevenLabs."""
import base64; from voces_carrera import *
MINA="lAAMgdmSFDX9YjFySHvd"; A=TMP/"carrera/mina"; A.mkdir(exist_ok=True); REF=hu.huella(leer(TMP/"copan/mina_d0.mp3"))
TX={"es":("En sus marcas… listos… ¡FUERA!",("En sus marcas","listos","FUERA")),"en":("On your marks… get set… GO!",("On your marks","get set","GO"))}
AN={"es":"¡Dale, mijo!","en":"Go get 'em, mijo!"}
DIR="[excited grandmother shouting proudly through a town fair, loud, building up to a huge final shout]"; DA="[cheering loudly for her grandson, loving, proud]"
def pide(a):
    n,l,m,k=a; o=A/f"{n}_{l}_{m}_{k}.mp3"; j=o.with_suffix(".json"); t=TX[l][0] if n=="todo" else AN[l]
    if not j.exists():
        b=dict(text=(f"{DIR if n=='todo' else DA} " if m!="v2" else "")+t,model_id=M[m],seed=40+k,voice_settings=dict(stability=.5,similarity_boost=1.0) if m!="v2" else dict(stability=(.3,.45,.2)[k%3],similarity_boost=.9,style=(.5,.3,.7)[k%3]))
        if m!="v2": b["language_code"]=l
        else: b["previous_text"]="¡Ya van a salir los corredores! ¡Todo el pueblo está gritando! "
        for z in range(6):
            r=requests.post(f"https://api.elevenlabs.io/v1/text-to-speech/{MINA}/with-timestamps?output_format=mp3_44100_128",headers={"xi-api-key":K},json=b,timeout=120)
            if r.ok: break
            time.sleep(3*(z+1))
        r.raise_for_status(); r=r.json(); o.write_bytes(base64.b64decode(r["audio_base64"])); j.write_text(json.dumps(r["alignment"]))
    tr=Path(f"{o}.txt"); tr.exists() or el("stt",o,"-o",tr,"--lang",l)
def partes(o,l):
    """corta en el silencio entre frase y frase"""
    x=leer(o); a=json.loads(o.with_suffix(".json").read_text()); c="".join(a["characters"]); s,e=a["character_start_times_seconds"],a["character_end_times_seconds"]; h=441; r=np.array([np.sqrt((x[i:i+h]**2).mean()) for i in range(0,len(x)-h,h)]); P=[]; I=[c.rindex(p) for p in TX[l][1]]; C=[max(0,s[I[0]]-.05)]
    for u,p,v in ((I[0],TX[l][1][0],I[1]),(I[1],TX[l][1][1],I[2])):
        a0=int(e[u+len(p)-2]*100); b0=max(a0+3,int((s[v]+.12)*100)); C.append((a0+int(np.argmin(np.convolve(r[a0:b0],np.ones(3)/3,"same"))))/100)
    C.append(len(x)/SR); return [recorta(x[int(p*SR):int(q*SR)],-36,.012,.1) for p,q in zip(C,C[1:])]
txt=lambda o:" ".join(re.sub(r"\d\d:\d\d:\d\d,\d+ -->.*|\[speaker_\d\]|^\d+$","",Path(f"{o}.txt").read_text(),flags=re.M).split())
if __name__=="__main__":
    if sys.argv[1]=="tomas":
        J=[("todo",l,m,k) for l in("es","en") for m,q in(("v3",7),("v4",7),("v2",3 if l=="es" else 0)) for k in range(q)]+[("animo",l,m,k) for l in("es","en") for m,q in(("v3",4),("v4",4),("v2",3 if l=="es" else 0)) for k in range(q)]
        with cf.ThreadPoolExecutor(6) as ex: list(ex.map(pide,J))
    if sys.argv[1]=="ver":
        AC=json.loads((A/"acento.json").read_text()) if (A/"acento.json").exists() else {}
        for o in sorted(A.glob("*.mp3")):
            n,l,m,k=o.stem.split("_"); x=recorta(leer(o)); f=" RIO %.2f ES %.2f"%(AC[o.stem][4],AC[o.stem][0]) if o.stem in AC else ""; q=""
            if n=="todo": P=partes(o,l); q=" ".join("%.2fs/%.0fdB/%.0fHz"%(len(p)/SR,20*np.log10(np.sqrt((p**2).mean())),hu.tono(p)) for p in P)
            print(f"{o.stem:14s} voz {hu.pareja(hu.huella(x),REF):.2f}{f} {len(x)/SR:.1f}s {q} | {txt(o)}")
ESC={"es":("todo_es_v4_6","animo_es_v4_3"),"en":("todo_en_v4_1","animo_en_v4_0")}     # suben de tono y de fuerza parejo, y son las más parecidas a su voz de siempre
if __name__=="__main__" and sys.argv[1]=="hacer":
    J=json.loads((SAL/"voces.json").read_text()); N=("mina_marcas","mina_listos","mina_fuera"); MX=(1.8,1.6,1.6); LU=(-16.5,-15.5,-13)
    for l in("es","en"):
        P=[x-x.mean() for x in partes(A/f"{ESC[l][0]}.mp3",l)]; P[2]=rub(P[2],1,.86); y=leer(A/f"{ESC[l][1]}.mp3"); P.append(recorta(y,-30,.012,.1))      # el ¡FUERA! se sostiene un poco más
        for n,x,mx,lu in zip((*N,"mina_animo"),P,(*MX,2),(*LU,-15.5)):
            x=recorta(x,-34,.012,.08)
            r=np.array([np.abs(x[i:i+220]).max() for i in range(0,len(x)-220,220)]); x=x[max(0,int(np.nonzero(r>r.max()*.06)[0][0]*220-.02*SR)):]      # la voz empieza pegada al archivo
            if len(x)/SR>mx-.03: x=rub(x,1,len(x)/SR/(mx-.05))
            x=nivela(fundido(x,.003,.04),lu,.88); f=SAL/f"{n}_{l}.mp3"; escribir(x,f,64); z=leer(f); J.setdefault(n,dict(q="mina",uso="v2")); J[n].update({l:f.name,"t_"+l:dict(mina_marcas=("En sus marcas…","On your marks…"),mina_listos=("listos…","get set…"),mina_fuera=("¡FUERA!","GO!"),mina_animo=(AN["es"],AN["en"]))[n][l=="en"],"dur_"+l:dur(f)}); m=np.abs(z); print(n,l,dur(f),round(lufs(z),1),"voz a los %.0f ms"%(np.nonzero(m>m.max()*.05)[0][0]/SR*1000))
    J["mina_animo"]["a_veces"]=.35
    for i in ("cuenta_3","cuenta_2","cuenta_1","cuenta_ya"): J[i]["uso"]="sin_uso"
    (SAL/"voces.json").write_text(json.dumps(J,ensure_ascii=False,indent=1))
