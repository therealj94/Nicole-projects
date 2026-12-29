import json,time,sys,glob,numpy as np
from pathlib import Path
def libre(): return int([l for l in open("/proc/meminfo") if l.startswith("MemAvail")][0].split()[1])/1e6
while libre()<5.5: time.sleep(10)
import acento as A
S=Path("/home/user/Nicole-projects/elevenlabs/marcas/honduras-secreta/pagina-web/borrador/snd/ruta"); J=json.loads((S/"voces.json").read_text()); D=Path("../acmos")
def uno(f):
    while libre()<4: time.sleep(10)
    x=A.leer16(f); return [round(float(q),3) for q in A.prob(np.tile(x,int(np.ceil(4*16000/len(x)))))]
for f in ("cal/arg_0_gma41Q8YYyk0nyuoPzig.mp3","cal/mex_0_DzKRthiKRig7AsTpo8jK.mp3"): t=time.time(); print(f,uno(f),round(time.time()-t,1),flush=True)
R={}
for f in sorted(D.glob("*_[0-9]*.mp3")): R[f.stem]=uno(f)[4]
(D/"acento.json").write_text(json.dumps(R)); print("tomas",len(R),flush=True)
O=Path("clips.json"); C=json.loads(O.read_text()) if O.exists() else {}
L=[i for i,v in J.items() if "isleño" not in v.get("lengua","") and v["who"] not in("Rosa","Nely","Apawsa") and not v.get("retirada") and not v["es"].startswith("(") and (S/f"{i}_es.mp3").exists() and i not in C]; L.sort(key=lambda i:J[i]["who"]=="C")
print("faltan",len(L),flush=True)
for n,i in enumerate(L):
    C[i]=uno(S/f"{i}_es.mp3")
    if n%20==19: O.write_text(json.dumps(C)); print(n+1,flush=True)
O.write_text(json.dumps(C)); print("fin",flush=True)
