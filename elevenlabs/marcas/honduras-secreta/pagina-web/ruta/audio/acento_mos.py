"""Nely y Apawsa en español con eleven_multilingual_v2 (opción 2, escogida por la usuaria). eleven_v3 les ponía entonación rioplatense.
1) python3 acento_mos.py tomas      genera y transcribe (solo API)
2) clasificador de acento (Jzuluaga/accent-id-commonaccent_xlsr-es-spanish) -> acento.json {toma:P(rioplatense)}
3) python3 acento_mos.py elige      escoge, ajusta a la MISMA duración que ya está montada en los videos y escribe en snd/ruta"""
import sys,os,re,json,time,difflib,subprocess,unicodedata,requests,concurrent.futures as cf,numpy as np
from pathlib import Path
from comun import leer,escribir,nivela,recorta,fundido,dur,el,SR
import huella as hu
from cap3_islas import loro,QUEDO,SND
K=os.environ.get("ELEVEN_API_KEY") or os.environ["ELEVENLABS_API_KEY"]; TM=Path("/tmp/claude-0/-home-user-Nicole-projects/dd5b2fc2-184e-5514-b789-f8432119b327/scratchpad/ruta_audio"); D=TM/"acmos"; D.mkdir(exist_ok=True); AC=D/"acento.json"; N=int(os.environ.get("TOMAS","8"))
VOZ={"Nely":("w5PKY7huSJMqJYezgUtI",282),"Apawsa":("WOY6pnQ1WCg0mrOZ54lM",292)}
# id: quién, texto para grabar, contexto que NO se oye (el modelo lo usa para la emoción)
L={"mos_prologo_1":("Nely","Calláte, Apáusa. Esa voz no es tuya.","La niña se tapó los oídos, dolida, a punto de llorar:"),
"mos_prologo_2":("Nely","¡Apáusa… no era en serio!","La niña gritó al cielo, arrepentida, con la voz quebrada:"),
"mos_contesta_1":("Nely","Ese silbido no es de Apáusa.","La niña se quedó quieta, confundida, y dijo bajito:"),
"mos_contesta_2":("Nely","Es de mi papá. Así avisaba que ya iba llegando.","La niña sonrió con los ojos llenos de lágrimas y dijo, con la voz quebrada:"),
"mos_voz_1":("Nely","Otra vez.","Entre risa y llanto, la niña pidió bajito:"),"mos_voz_2":("Nely","Otra vez.","En paz, sonriendo, la niña susurró:"),
"mos_color_1":("Nely","Perdonáme. No era que no quería oírla. Era que sí.","La niña abrazó a la guacamaya y le dijo al oído, llorando:"),
"mos_tercero_2":("Nely","Ya sos pana.","La niña le dijo con cariño, sonriendo:"),
"mos_capitan_3":("Apawsa","No puedo evitarlo. Así se baja este río.","La guacamaya dijo, orgullosa y con un poco de pena:"),
"mos_piedras_2":("Apawsa","Mirá… se repite.","La guacamaya susurró, asombrada:"),
"mos_miedo_1":("Apawsa","¿Y si un día la repito mal?","La guacamaya bajó la cabeza y confesó, con miedo, casi sin voz:"),
"mos_miedo_4":("Apawsa","¿Ves?","La guacamaya dijo con ternura:"),"mos_voz_4":("Apawsa","Guacamaya.","La guacamaya corrigió, muy digna y seca:"),
"mos_color_2":("Apawsa","Mañana a la misma hora.","La guacamaya prometió, tierna y orgullosa:"),
"mos_tercero_1":("Apawsa","¡Quitáte, que no hay tiempo!","La guacamaya gritó, mandona y apurada:")}
norm=lambda s:re.sub(r"[^a-z]","",unicodedata.normalize("NFD",re.sub(r"\[.*?\]|\d\d:\d\d:\d\d,\d+ -->.*","",s).lower()).encode("ascii","ignore").decode())
EST=[(.3,.45),(.45,.3),(.2,.6),(.5,0)]
def toma(a):
    i,n=a; q,t,c=L[i]; o=D/f"{i}_{n}.mp3"
    if not o.exists():
        s,e=EST[n%4]
        for k in range(6):
            r=requests.post(f"https://api.elevenlabs.io/v1/text-to-speech/{VOZ[q][0]}?output_format=mp3_44100_128",headers={"xi-api-key":K},json={"text":t,"model_id":"eleven_multilingual_v2","previous_text":c if n%3 else "","seed":900+n,"voice_settings":{"stability":s,"similarity_boost":.85,"style":e,"use_speaker_boost":True}},timeout=120)
            if r.ok: o.write_bytes(r.content); break
            time.sleep(3*(k+1))
        else: return f"{o.name} {r.status_code} {r.text[:150]}"
    tr=Path(f"{o}.txt")
    if not tr.exists(): el("stt",o,"-o",tr,"--lang","es")
    return None
def mov(x):
    """recorrido del tono (semitonos entre percentiles 10 y 90): cuánto se mueve la voz"""
    f=[]
    for k in range(0,len(x)-4096,1024):
        z=x[k:k+4096]; v=hu.tono(np.tile(z,8)) if np.sqrt((z**2).mean())>.02 else 0
        if v: f.append(v)
    return 12*np.log2(np.percentile(f,90)/np.percentile(f,10)) if len(f)>5 else 0
# tomas descartadas: «cállate/perdóname» (tú) en vez de voseo, o «pana» mal dicho
# mos_tercero_2: toma 58, cortada de «No tengás pena. Ya sos pana. Ya sos de aquí.» porque suelta no se entendía. mos_tercero_1: toma 11. Voseo medido: en «callate/perdoname/quitate» el tono SUBE a la 2.a sílaba (en «cállate» baja)
FUERA={*(f"mos_tercero_2_{n}" for n in (0,2,3,4,8,10,11,13,14,15,16)),"mos_prologo_1_1","mos_prologo_1_3","mos_prologo_1_6","mos_prologo_1_2","mos_color_1_0","mos_color_1_2","mos_color_1_3","mos_tercero_1_0","mos_tercero_1_6","mos_tercero_1_7","mos_piedras_2_3","mos_piedras_2_6"}
def elige():
    A=json.loads(AC.read_text()) if AC.exists() else {}; J=json.loads((SND/"voces.json").read_text()); PR=json.loads((D/"prefijo.json").read_text()) if (D/"prefijo.json").exists() else {}
    for i,(q,t,_) in L.items():
        mx=J[i]["dur_es"]; R=[]
        for o in sorted(D.glob(f"{i}_[0-9]*.mp3")):
            if o.stem in FUERA: continue
            x=recorta(leer(o)); f=hu.tono(x) or VOZ[q][1]; r=difflib.SequenceMatcher(None,norm(Path(f"{o}.txt").read_text()),norm(t)).ratio(); d=len(x)/SR; w=VOZ[q][1]/f; a=A.get(o.stem,0); m=mov(x)
            R.append(dict(o=o.stem,x=x,s=r,d=d,p=float(np.clip(w,.86,1.15)),a=a,m=m,nota=min(m,8)/8*.6+.15*(int(o.stem.split('_')[-1])%3>0)-.4*('?' in Path(f'{o}.txt').read_text() and '?' not in t)-3*max(0,.95-r)-1.2*a-3*max(0,a-.15)-1.5*max(0,d/mx-1.15)-.6*max(0,mx/d-1.35)-2*max(0,w-1.2)-2*max(0,.8-w)))
        R.sort(key=lambda z:-z["nota"]); m=next((z for z in R if z["o"]==PR.get(i)),R[0]); k=float(np.clip(m["d"]/mx,.88,1.2))
        x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-f","f32le","-ac","1","-ar",str(SR),"-i","-","-af",f"rubberband=pitch={m['p']:.4f}:tempo={k:.4f}","-f","f32le","-"],input=m["x"].astype(np.float32).tobytes(),capture_output=True,check=True).stdout,np.float32).astype(float)
        if i=="mos_tercero_1": x=loro(x)
        x=nivela(fundido(recorta(x)-x.mean()),QUEDO.get(i,-16),.82); n=round(mx*SR); corte=len(x)/SR-mx; x=fundido(x[:n]) if len(x)>=n else np.concatenate([x,np.zeros(n-len(x))])   # misma duración exacta
        escribir(x,SND/f"{i}_es.mp3",64); J[i]["modelo_es"]="eleven_multilingual_v2"; J[i].pop("por_aprobar",None)
        print(f"{i:15s} {m['o'][-2:]} stt {m['s']:.2f} rio {m['a']:.2f} mov {m['m']:.1f} tono x{m['p']:.2f} tempo {k:.2f} {m['d']:.2f}->{dur(SND/f'{i}_es.mp3')}/{mx} {'CORTA %.2f'%corte if corte>.04 else ''} otras "+" ".join(f"{z['o'].split('_')[-1]}:{z['a']:.2f}/{z['m']:.0f}/{z['s']:.2f}" for z in R[1:5]))
    (SND/"voces.json").write_text(json.dumps(J,ensure_ascii=False,indent=1)); P=SND.parents[2]/"ruta/mosquitia/audio/voces.json"; P.write_text(json.dumps({i:v for i,v in J.items() if i.startswith("mos_")},ensure_ascii=False,indent=1))
if __name__=="__main__":
    if sys.argv[1]=="tomas":
        with cf.ThreadPoolExecutor(4) as ex: print([z for z in ex.map(toma,[(i,n) for i in L if len(sys.argv)<3 or i in sys.argv[2:] for n in range(N)]) if z])
    else: elige()
