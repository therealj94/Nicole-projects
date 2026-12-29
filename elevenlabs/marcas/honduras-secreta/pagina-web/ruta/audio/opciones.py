"""Pruebas de voz ronca y malvada para Don Guazalo."""
from comun import *; import concurrent.futures as cf; import huella as hu
D=TMP/"opc"; D.mkdir(exist_ok=True)
T="[deep, raspy evil laugh] Je, je, je… [mocking, menacing] ¡Alcanzame si podés, plumero con sombrero! [low, sinister, slow] Aquí hasta la luz se pierde…"
def graba(n,v,k,stab=.5):
    o=D/f"{n}_{k}.mp3"; t=Path(str(o)+".txt")
    if not t.exists(): el("tts",T,"-o",o,"--voice",v,"--lang","es","--stability",stab); el("stt",o,"-o",t,"--lang","es")
    return recorta(leer(o))," ".join(re.sub(r"\d\d:\d\d:\d\d,\d+ -->.*?\]","",t.read_text()).split())
if __name__=="__main__":
    V=dict(a.split("=") for a in sys.argv[1:]); J=json.loads((SND/"voces.json").read_text())
    cen=[hu.huella(leer(SND/f"{i}_es.mp3")) for i,v in J.items() if v["who"]=="C" and v["dur_es"]>2.5]
    with cf.ThreadPoolExecutor(4) as ex: R=list(ex.map(lambda a:(a[0],a[1],*graba(a[0],V[a[0]],a[1])),[(n,k) for n in V for k in (0,1)]))
    H={}
    for n,k,x,t in R:
        h=hu.huella(x); H[n,k]=h; print(n,k,"dur %.1f tono %d Hz a Colmillín %.2f"%(len(x)/SR,hu.tono(x),np.mean([hu.pareja(h,c) for c in cen])),t)
    ks=list(H); print("entre voces:",{f"{a[0]}-{b[0]}":round(hu.pareja(H[a],H[b]),2) for i,a in enumerate(ks) for b in ks[i+1:] if a[1]==b[1]==0},"\nmisma voz:",{n:round(hu.pareja(H[n,0],H[n,1]),2) for n in V})
def final():
    """guazalo_opciones.mp3: número hablado (otra voz) + misma prueba en las 3 voces"""
    S=lambda s:np.zeros(int(s*SR)); y=[S(.2)]
    a=leer(D/"dis1.mp3"); w=json.loads((D/"dis1.json").read_text())["words"]; fin=next(q["end"] for q in w if q["text"].startswith("pierde")); a=a[:int((fin+.22)*SR)]
    for i,(n,x) in enumerate([("uno",a),("dos",leer(D/"murdock_0.mp3")),("tres",leer(D/"fausto_1.mp3"))]):
        o=D/f"num_{n}.mp3"
        if not o.exists(): el("tts",f"Opción {n}.","-o",o,"--voice","WuNBPlzQuFUTrVyyG1G3","--lang","es")
        y+=[nivela(recorta(leer(o)),-18),S(.5),nivela(fundido(recorta(x)),-16,.82),S(1.1)]
    escribir(np.concatenate(y),AQUI/"guazalo_opciones.mp3",128); print(dur(AQUI/"guazalo_opciones.mp3"))
