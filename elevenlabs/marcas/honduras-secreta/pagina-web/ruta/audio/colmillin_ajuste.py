"""Repasa los clips de Colmillín que se salen de su voz con el cambiador (misma voz) y los reemplaza solo si mejoran y se entienden."""
from comun import *; import concurrent.futures as cf, difflib; import huella as hu; from voces import C, norm
J=json.loads((SND/"voces.json").read_text()); D=TMP/"col"; D.mkdir(exist_ok=True)
c={f"{i}_{l}":(leer(TMP/f"v1/{i}_{l}.mp3"),v[l],l) for i,v in J.items() if v["who"]=="C" and (TMP/f"v1/{i}_es.mp3").exists() for l in ("es","en")}
H={k:hu.huella(x) for k,(x,_,_) in c.items()}
cen=[np.mean([h[e] for h in H.values()],0) for e in (0,1)]; cen=[v/np.linalg.norm(v) for v in cen]
s={k:hu.pareja(h,cen) for k,h in H.items()}; print("parecido al centro: media %.3f, peor %.3f"%(np.mean(list(s.values())),min(s.values())))
malos=[k for k in s if s[k]<.52]; print(len(malos),"fuera de rango")
def f(k):
    x,t,l=c[k]; o=D/f"{k}.mp3"; v=D/f"{k}_vc.mp3"
    if not v.exists():
        escribir(np.concatenate([np.zeros(9000),x,np.zeros(9000)]),o,128); el("vc",o,"-o",v,"--voice",C,"--stability",.7,"--similarity",1,"--style",0,"--no-isolate"); el("stt",v,"-o",str(v)+".txt","--lang",l)
    y=recorta(leer(v)); q=difflib.SequenceMatcher(None,norm(Path(str(v)+".txt").read_text()),norm(t)).ratio(); return k,y,q
with cf.ThreadPoolExecutor(4) as ex: R=list(ex.map(f,malos))
n=0
for k,y,q in R:
    z=hu.pareja(hu.huella(y),cen); ok=z>s[k]+.05 and q>=.93
    print("%-14s %.3f -> %.3f stt %.2f %s"%(k,s[k],z,q,"CAMBIO" if ok else "igual"))
    if ok: s[k]=z; n+=1; escribir(nivela(fundido(y-y.mean()),-16,.82),SND/f"{k}.mp3",64)
print(n,"cambiados; ahora media %.3f, peor %.3f"%(np.mean(list(s.values())),min(s.values())))
