"""Voces educativas lug_* de Colmillín desde borrador/data/ruta_lugares.json.  uso: lugares.py 1-1"""
from comun import *; import concurrent.futures as cf, difflib; import huella as hu; from voces import C, norm
D=TMP/"lug"; D.mkdir(exist_ok=True); mis=sys.argv[1]
Q=[q for q in json.loads((PAG/"borrador/data/ruta_lugares.json").read_text()) if q["mision"]==mis]
TONO={"m1_llegada":"[warm, proud, smiling]","m1_canales":"[playful, delighted]","m1_familias":"[warm, affectionate storyteller]","m1_manglar":"[softly, hushed, tender]","m1_vuelo":"[in awe, joyful]","m1_bahia":"[amused, warm]"}
J=json.loads((SND/"voces.json").read_text())
H=[hu.huella(leer(SND/f"{i}_{l}.mp3")) for i,v in J.items() if v["who"]=="C" and not i.startswith("lug_") and v["dur_es"]>2 for l in ("es","en")]
cen=[np.mean([h[e] for h in H],0) for e in (0,1)]; cen=[c/np.linalg.norm(c) for c in cen]
def f(a):
    q,l,n=a; o=D/f"{q['id']}_{l}_{n}.mp3"; t=Path(str(o)+".txt")
    if not t.exists(): el("tts",TONO.get(q["id"],"[warm, playful]")+" "+q[f"voz_{l}"],"-o",o,"--voice",C,"--lang",l,"--stability",.5); el("stt",o,"-o",t,"--lang",l)
    x=recorta(leer(o)); return x,difflib.SequenceMatcher(None,norm(t.read_text()),norm(q[f"voz_{l}"])).ratio(),hu.pareja(hu.huella(x),cen),n,t.read_text()
A=[(q,l,n) for q in Q for l in ("es","en") for n in range(4)]
with cf.ThreadPoolExecutor(4) as ex: R=list(ex.map(f,A))
for q in Q:
    v={"who":"C"}
    for l in ("es","en"):
        x,s,h,n,t=max((r for a,r in zip(A,R) if a[0] is q and a[1]==l),key=lambda r:r[2]-3*max(0,.95-r[1]))
        p=SND/f"{q['voz']}_{l}.mp3"; escribir(nivela(fundido(x-x.mean()),-16,.82),p,64); v[l]=q[f"voz_{l}"]; v[f"dur_{l}"]=dur(p)
        print(q["voz"],l,"toma",n,"stt %.2f parecido %.2f dur %.1f"%(s,h,len(x)/SR),"" if s>.97 else " ".join(t.split()[3:]))
    J[q["voz"]]={k:v[k] for k in ("who","es","en","dur_es","dur_en")}
(SND/"voces.json").write_text(json.dumps(J,ensure_ascii=False,indent=1))
