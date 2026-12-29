"""Pruebas de voz para Doña Mina y Beto (capítulo 2)."""
import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"audio"))
from comun import *; import concurrent.futures as cf, huella as hu
AQ=Path(__file__).resolve().parent; T=TMP/"copan"; T.mkdir(exist_ok=True)
M="[remembering, moved, smiling a little] Es mi mamá… Yo le preguntaba: ¿y eso qué quiere decir? Y ella se reía. Mañana te digo, me decía. [long pause, very quiet] …Entonces sí le entendí."
B="[curious] Abuela… ¿y eso qué dice? [cheeky] Llevátelo, pues. ¡Pero me lo devolvés!"
MINA={"lucia":"pPM4mM2SeUKR5pdrzgwS","luisa":"efcRUax7uSa9kpBwtDPe","maria":"HRi5Prm2B3PevwpDmVLP"}
BETO={"betty":"iV6xDQ4wcM3ZcXDx30GB","natalia":"zJtOCbdQjTZt7YZtkRDP","blackie":"iFhPOZcajR7W3sDL39qJ","carito":"WtRYgQbAJ4i0AckgdVbq","kate":"U9tZtg3uJtVgXPkvosWR"}
def f(a):
    q,n,v,t=a; o=T/f"{q}_{n}.mp3"
    if not o.exists(): el("tts",t,"-o",o,"--voice",v,"--lang","es","--stability",.5)
    return q,n
if __name__=="__main__":
    with cf.ThreadPoolExecutor(5) as e: R=list(e.map(f,[("mina",n,v,M) for n,v in MINA.items()]+[("beto",n,v,B) for n,v in BETO.items()]))
    R=[("mina",f"d{i}") for i in range(3)]+R; H={}
    for q,n in R:
        o=T/f"{q}_{n}.mp3"; s=Path(f"{o}.txt"); 
        if not s.exists(): el("stt",o,"-o",s,"--lang","es")
        x=recorta(leer(o)); H[f"{q}_{n}"]=hu.huella(x); print(q,n,"%.1fs tono %d"%(len(x)/SR,hu.tono(x))," ".join(re.sub(r"\d\d:\d\d:\d\d,\d+ -->.*|\[speaker_\d\]","",s.read_text()).split()))
    H["ivy"]=hu.huella(leer(SND/"cor_ivy_1_en.mp3")); H["mama1"]=hu.huella(leer(SND/"cor_mama_1_es.mp3")); H["junior"]=hu.huella(leer(SND/"isla_aviso_3_en.mp3")); H["colmillin"]=hu.huella(leer(SND/"oak_desc_ashton_es.mp3"))
    k=list(H); print(" "*13," ".join("%6s"%a[-6:] for a in k))
    for a in k: print("%13s"%a," ".join("%6.2f"%hu.pareja(H[a],H[b]) for b in k))
