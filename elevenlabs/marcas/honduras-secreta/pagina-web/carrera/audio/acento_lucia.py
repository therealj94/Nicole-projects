"""Quita el acento de España a Lucía (y el rioplatense a una frase de Camila) sin cambiar de voz.
Dos caminos: a) la misma voz con eleven_multilingual_v2 (lo que se hizo con Nely y Apawsa); b) otra voz latina actúa la frase y se convierte a la voz de Lucía o Camila: queda su timbre con el acento de quien actúa.
uso: tomas | (medir con ruta/audio/tomas_acento/acento.py) | elige"""
from voces_carrera import *
A=TMP/"carrera/acl"; A.mkdir(exist_ok=True); IDS=[i for i in L if L[i]["quien"]=="lucia"]; CAM="camila_tira_1"
CTX={"lucia_rebasado_1":"Ay, no puede ser, ya me pasaron en la carrera. ","lucia_pasa_1":"Con permiso, que ya viene el busito. "}   # contexto que el motor lee pero no dice (tomas 30 en adelante)
ACT={"blue":"xYrwTY3IRh6VBodoZUNN","nata":"zJtOCbdQjTZt7YZtkRDP","kevin":"H2VB6CdqpxIvCmfeEgjO"}   # quienes actúan: voces ya usadas en el juego
def tts(o,v,m,t,n,dir,ctx=''):
    s,e=EST[n%4]; b=dict(text=t,seed=1300+n,model_id=M[m],voice_settings=dict(stability=s,similarity_boost=.85,style=e,use_speaker_boost=True)) if m=="v2" else dict(text=f"[{dir}] {t}",seed=1300+n,model_id=M[m],voice_settings=dict(stability=.5),language_code="es")
    if ctx: b['previous_text']=ctx
    for k in range(6):
        r=requests.post(f"https://api.elevenlabs.io/v1/text-to-speech/{v}?output_format=mp3_44100_128",headers={"xi-api-key":K},json=b,timeout=120)
        if r.ok: return o.write_bytes(r.content)
        time.sleep(3*(k+1))
    raise RuntimeError(r.text[:200])
def uno(a):
    i,cam,n=a; q=L[i]; t=q["es"]; v=VZ[q["quien"]][0]; o=A/f"{i}__{cam}_{n}.mp3"
    if not o.exists():
        if "-" not in cam: tts(o,v,cam,t,n,q["dir"],CTX.get(i,"") if n>=30 and cam=="v2" else "")
        else:
            w,m=cam.split("-"); f=A/f"{i}==act-{w}-{m}_{n}.mp3"; f.exists() or tts(f,ACT[w],m,t,n,q["dir"]); el("vc",f,"-o",o,"--voice",v,"--stability",.6,"--similarity",1,"--style",0,"--no-isolate")
    tr=Path(f"{o}.txt"); tr.exists() or el("stt",o,"-o",tr,"--lang","es")
if __name__=="__main__" and sys.argv[1]=="tomas":
    J=[(i,c,n) for i in IDS for c,m in (("v2",6),("blue-v4",3),("nata-v2",3),("kevin-v3",3)) for n in range(m)]+[(CAM,c,n) for c,m in (("v2",4),("v3",6),("v4",4),("blue-v4",3),("nata-v2",3),("kevin-v3",3)) for n in range(m)]
    with cf.ThreadPoolExecutor(6) as ex: list(ex.map(uno,J)); print("tomas",len(J))
def ref(q,ids,g):
    R=[hu.huella(recorta(leer(f))) for i in ids for f in D.glob(f"{i}_es_{g}_[01].mp3")]; return [(lambda v:v/np.linalg.norm(v))(np.mean([z[e] for z in R],0)) for e in(0,1)]
def notas(i,cams=("v2",)):
    AC=json.loads((A/"acento.json").read_text()); q=L[i]["quien"]; H=ref(q,[k for k in L if L[k]["quien"]==q],"v3" if q=="camila" else "v[234]"); Z=[]
    for f in A.glob(f"{i}__*.mp3"):
        if f.stem.split("__")[1].rsplit("_",1)[0] not in cams: continue
        x=recorta(leer(f),-40,.015,.07); s=" ".join(re.sub(r"\d\d:\d\d:\d\d,\d+ -->.*|\[speaker_\d\]|^\d+$","",Path(f"{f}.txt").read_text(),flags=re.M).split()); a=AC[f.stem]; r=difflib.SequenceMatcher(None,norm(s),norm(L[i]["es"])).ratio(); h=hu.pareja(hu.huella(x),H); tn=hu.tono(x)
        Z.append((h*.5-a[0]-a[4]-4*max(0,.97-r)-(.3 if tn and tn<205 and q=="lucia" else 0),f,x,a,h,s,tn))
    return sorted(Z,key=lambda z:-z[0])
if __name__=="__main__" and sys.argv[1]=="ver":
    for i in IDS+[CAM]:
        for z in notas(i,("v2",) if i!=CAM else ("v2","v3","v4","nata-v2","kevin-v3","blue-v4"))[:4]: print(f"{z[1].stem:30s} nota {z[0]:.2f} ES {z[3][0]:.2f} RIO {z[3][4]:.2f} voz {z[4]:.2f} {len(z[2])/SR:.2f}s tono {z[6]:.0f} | {z[5]}")
SEL={"lucia_salida_1":"v2_14","lucia_pasa_1":"v2_41","lucia_choca_1":"v2_6","lucia_tira_1":"v2_13","lucia_rebasado_1":"v2_3","lucia_fuera_1":"v2_13",CAM:"nata-v2_15"}   # escogidas con el medidor (cada toma y las 6 juntas)
OPC={"barbara":("WJvDlvlNQAsEW1JX0xFc",1.12),"betty":("iV6xDQ4wcM3ZcXDx30GB",1.06)}   # opciones para la usuaria; no están en el juego
def lista(f,i,p):
    x=recorta(leer(f),-40,.015,.07); x=x-x.mean(); return nivela(fundido(recorta(rub(x,p,max(1,min(1.15,len(x)/SR/L[i]["max"]))),-42,.012,.06)),-16,.82)
if __name__=="__main__" and sys.argv[1]=="elige":      # solo toca estas 7 frases
    J=json.loads((SAL/"voces.json").read_text())
    for i,s in SEL.items(): f=SAL/f"{i}_es.mp3"; escribir(lista(A/f"{i}__{s}.mp3",i,VZ[L[i]["quien"]][1]),f,48); J[i]["dur_es"]=dur(f); print(i,s,J[i]["dur_es"],round(lufs(leer(f)),1))
    (SAL/"voces.json").write_text(json.dumps(J,ensure_ascii=False,indent=1))
if __name__=="__main__" and sys.argv[1]=="muestra":    # 1 = voz de ahora (Lía), 2 = barbara, 3 = betty
    Q=A.parent/"opc"; AC=json.loads((Q/"ac.json").read_text()); X=[]; t0=0; sil=lambda s:np.zeros(int(s*SR))
    for n,w in enumerate((None,"barbara","betty")):
        r=A/f"rot{n}.mp3"; r.exists() or tts(r,VZ["col"][0],"v4",("Lucía, opción uno.","Opción dos.","Opción tres.")[n],1,"claro, amable"); print(n+1,w or "lia","empieza en",round(sum(map(len,X))/SR,1)); X+=[nivela(recorta(leer(r)),-18,.82),sil(.35)]
        for i in ("lucia_salida_1","lucia_pasa_1","lucia_tira_1","lucia_rebasado_1","lucia_fuera_1"):
            if w is None: x=leer(SAL/f"{i}_es.mp3")
            else:
                Z=[]
                for f in Q.glob(f"{i}__{w}-v2_*.mp3"):
                    k=f.stem.split("_")[-1]; a=AC[f"{i}|{w}|{k}"]; s=" ".join(l for l in Path(f"{f}.txt").read_text().splitlines() if "-->" not in l); Z.append((a[0]+a[4]+4*max(0,.97-difflib.SequenceMatcher(None,norm(s),norm(L[i]["es"])).ratio()),f,s,a))
                z=min(Z,key=lambda z:z[0]); print("  ",z[1].stem,"ES %.2f RIO %.2f"%(z[3][0],z[3][4]),z[2]); x=lista(z[1],i,OPC[w][1])
            X+=[x,sil(.4)]
        X.append(sil(.5))
    f=Path(__file__).parent/"muestra_lucia.mp3"; escribir(np.concatenate(X),f,96); print(f,dur(f))
