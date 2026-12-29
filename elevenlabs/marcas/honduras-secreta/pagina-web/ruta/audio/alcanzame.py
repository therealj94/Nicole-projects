"""«Alcanzame» con el acento hondureño (alcanZAme): se escribe «alcanzáme» para la voz y se mide qué sílaba pesa más."""
from comun import *; import huella as hu, base64, requests, shutil, concurrent.futures as cf; from guazalo import G,KEY,API,cambia,GUIA; from guion import filas
D=TMP/"alc"; D.mkdir(exist_ok=True); ref=hu.huella(leer(TMP/"opc/dis1.mp3"))
def acento(x,A,t):
    """energía × duración de 'zá' frente a 'cán'"""
    s="".join(A["characters"]); k=s.lower().index("alcanz"); a=A["character_start_times_seconds"]; b=A["character_end_times_seconds"]
    def peso(i,j): y=x[int(a[i]*SR):int(b[j]*SR)]; return float(np.sqrt((y**2).mean())),b[j]-a[i],hu.tono(np.tile(y,6)) 
    c,z=peso(k+3,k+3),peso(k+6,k+6); return z[0]/c[0],z[1]/c[1]
def f(a):
    m,n=a; o=D/f"{m}_{n}.mp3"; js=o.with_suffix(".json")
    if not js.exists():
        r=requests.post(f"{API}/text-to-speech/{G}/with-timestamps?output_format=mp3_44100_192",headers={"xi-api-key":KEY},json={"text":GUIA+" ¡Alcanzáme si podés, plumero con sombrero!","model_id":m,"language_code":"es","seed":50+n,"voice_settings":{"stability":.5,"similarity_boost":1.0}},timeout=200); r.raise_for_status(); j=r.json(); o.write_bytes(base64.b64decode(j["audio_base64"])); js.write_text(json.dumps(j["alignment"]))
    v=cambia(o); t=Path(str(v)+".txt")
    if not t.exists(): el("stt",v,"-o",t,"--lang","es")
    x=leer(v); y=recorta(x); e,d=acento(x,json.loads(js.read_text()),0); return m,n,e,d,hu.pareja(hu.huella(y),ref),hu.tono(y)," ".join(t.read_text().split()[4:]),y
if __name__=="__main__":
    with cf.ThreadPoolExecutor(4) as ex: R=list(ex.map(f,[(m,n) for m in ("eleven_v3","eleven_v4") for n in range(6)]))
    for r in R: print(r[0],r[1],"energía za/can %.2f dur %.2f voz %.2f tono %d"%r[2:6],r[6])
    ok=[r for r in R if "lcánz" not in r[6] and "plumero con sombrero" in r[6].lower()]
    m=max(ok,key=lambda r:r[4]+.12*min(2,r[2]*r[3])-.02*max(0,12*np.log2(r[5]/135))); print("ELEGIDA",m[:7]); 
    for i in ("c1_ri_1","oak_prov_1"): escribir(nivela(fundido(m[7]-m[7].mean()),-16,.82),SND/f"{i}_es.mp3",64)
