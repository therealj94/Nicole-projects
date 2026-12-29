"""Pruebas para la voz de la mamá de Don Guazalo."""
from comun import *; import concurrent.futures as cf; import huella as hu
D=TMP/"mama"; T="[casual, warm, calling from the kitchen] Mijo… vení, ya está la comida. [gently] Se te va a enfriar."
V={"amparo":"wAYEahsBfCwardPsJGC0","aurora":"aYQAm4rWuigkeuRA5i92","lucia":"pPM4mM2SeUKR5pdrzgwS","mechi":"dryRqjCZ4tHBu41j2zXc"}
def f(a):
    n,k=a; o=D/f"{n}_{k}.mp3"
    if not o.exists(): el("tts",T,"-o",o,"--voice",V[n],"--lang","es","--stability",.5); el("stt",o,"-o",str(o)+".txt","--lang","es")
    return n,k,recorta(leer(o))," ".join(Path(str(o)+".txt").read_text().split()[4:])
if __name__=="__main__":
    with cf.ThreadPoolExecutor(4) as ex: R=list(ex.map(f,[(n,k) for n in V for k in (0,1)]))
    H={}
    for n,k,x,t in R: H[f"{n}{k}"]=hu.huella(x); print(n,k,"%.1fs tono %d"%(len(x)/SR,hu.tono(x)),t)
    for i in range(3):
        w=[q for q in json.loads((D/f"d{i}.json").read_text())["words"] if q["text"].strip()]; x=leer(D/f"d{i}.mp3"); fin=[q["end"] for q in w if q["text"].lower().startswith("enfriar")][0]; y=recorta(x[:int((fin+.18)*SR)]); H[f"d{i}"]=hu.huella(y); print("d",i,"%.1fs tono %d"%(len(y)/SR,hu.tono(y))," ".join(q["text"] for q in w),"| pausas",[(q["text"],q["start"],q["end"]) for q in w[:12]])
    print({a+"-"+b:round(hu.pareja(H[a],H[b]),2) for a in H for b in H if a<b and a[-1]!="1" and b[-1]!="1" or a=="d0" and b=="d1"})
