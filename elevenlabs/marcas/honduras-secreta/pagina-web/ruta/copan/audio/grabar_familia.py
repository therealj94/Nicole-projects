"""Doña Mina (opción 1) y Beto (opción 1), elegidas por la usuaria. Suenan igual en ES y EN; `en` es subtítulo. uso: grabar_familia.py [prefijo]"""
import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"audio"))
from comun import *; import concurrent.futures as cf, difflib, shutil, base64, requests, huella as hu; from voces import norm; from guion_copan import *
AQ=Path(__file__).resolve().parent; V=SND; D=TMP/"copf"; D.mkdir(exist_ok=True)
VZ={"M":"lAAMgdmSFDX9YjFySHvd","B":"zJtOCbdQjTZt7YZtkRDP"}; REF={"M":TMP/"copan/mina_d0.mp3","B":TMP/"copan/beto_natalia.mp3"}
RISA={"cop_risa_m":("M","Ja, ja, ja, ja."),"cop_risa_b":("B","¡Ja, ja, ja!")}
DI={"cop_risa_m":("[short warm hearty laugh]",-17),"cop_risa_b":("[short giggle, mischievous]",-17),"cop_pro_1":("[curious, innocent]",-17),"cop_pro_2":("[laughing warmly, playful]",-17),"cop_pro_3":("[slowly realizing, the smile fading, quiet]",-20),"cop_pro_4":("[soft, nostalgic]",-20),"cop_prest_1":("[teasing, amused]",-16),"cop_prest_2":("[generous, then warning, cheeky]",-16),"cop_prest_4":("[muttering, resigned, funny]",-18),"cop_voz_1":("[softly, slowly, recognizing her voice]",-22),"cop_voz_2":("[whispering, gentle]",-22),"cop_voz_3":("[remembering, tender, smiling]",-20),"cop_voz_6":("[very quiet, moved, at peace]",-22),"cop_color_2":("[kindly correcting, warm]",-18),"cop_color_6":("[laughing heartily, warm]",-16),"cop_color_8":("[suddenly remembering, suspicious]",-17)}
KEY=os.environ.get("ELEVEN_API_KEY") or os.environ["ELEVENLABS_API_KEY"]; C_={}
def toma(i,q,t,n):
    o=D/f"{i}_{n}.mp3"; js=o.with_suffix(".json"); tr=Path(f"{o}.txt")
    if not js.exists():
        r=requests.post(f"https://api.elevenlabs.io/v1/text-to-speech/{VZ[q]}/with-timestamps?output_format=mp3_44100_192",headers={"xi-api-key":KEY},json={"text":f"{DI[i][0]} {dicho(t)}","model_id":"eleven_v4" if n%2 else "eleven_v3","language_code":"es","seed":70+n,"voice_settings":{"stability":.5,"similarity_boost":1.0}},timeout=200); r.raise_for_status(); j=r.json(); o.write_bytes(base64.b64decode(j["audio_base64"])); js.write_text(json.dumps(j["alignment"]))
    if not tr.exists(): el("stt",o,"-o",tr,"--lang","es")
    X=leer(o); x=recorta(X); s=difflib.SequenceMatcher(None,norm(tr.read_text()),norm(t)).ratio() if "risa" not in i else 1; h=hu.pareja(hu.huella(x),C_[q]); ac=None
    if "Llevátelo" in t:   # fuerza de «vá» frente a «lle»: energía x duración
        A=json.loads(js.read_text()); c="".join(A["characters"]); k=c.index("Llevátelo"); a,b=A["character_start_times_seconds"],A["character_end_times_seconds"]
        p=lambda u,v:(np.sqrt((X[int(a[u]*SR):int(b[v]*SR)]**2).mean())*(b[v]-a[u]),hu.tono(np.tile(X[int(a[u]*SR):int(b[v]*SR)],6))); l,v=p(k+2,k+2),p(k+4,k+4); ac=(round(v[0]/l[0],2),int(l[1]),int(v[1]))
    return dict(x=x,s=s,h=h,n=n,ac=ac,t=" ".join(re.sub(r"\d\d:\d\d:\d\d,\d+ -->.*|\[speaker_\d\]","",tr.read_text()).split()),nota=h-3*max(0,.93-s)+(.15*min(2.5,ac[0]) if ac else 0))
def hacer(a):
    i,(q,es,_,_)=a; R=[toma(i,q,es,n) for n in range(10 if "Llevátelo" in es else 10 if i in ("cop_voz_1","cop_voz_2","cop_voz_6","cop_pro_4","cop_v2_voz_2") else 6)]; m=max(R,key=lambda r:r["nota"]); x=m["x"]
    escribir(nivela(fundido(x-x.mean()),DI[i][1],.82),V/f"{i}_es.mp3",64); shutil.copy(V/f"{i}_es.mp3",V/f"{i}_en.mp3")
    return "%-13s %s toma %d stt %.2f voz %.2f tono %d %.2fs %s | %s"%(i,q,m["n"],m["s"],m["h"],hu.tono(x),len(x)/SR,[(r["n"],r["ac"],round(r["h"],2)) for r in R] if m["ac"] else "",m["t"])
if __name__=="__main__":
    for q in VZ: C_[q]=hu.huella(leer(REF[q]))
    with cf.ThreadPoolExecutor(3) as ex:
        for r in ex.map(hacer,[z for z in {**listas("MB"),**{k:(q,t,"","") for k,(q,t) in RISA.items()}}.items() if z[0].startswith(tuple(sys.argv[1:]) or "cop_")]): print(r,flush=True)
    subprocess.run([sys.executable,str(AQ/'indice.py')],check=True)
