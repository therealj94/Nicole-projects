"""Datos curiosos de Colmillín: oak_dato_1..7 y mos_dato_1..10, larga y corta (_c). Textos: ../lugares/datos_voz.json y la larga de mos en borrador/js/ruta5-mosquitia.js.
Uso: python3 datos.py [prefijos]. Solo API. OJO: no pedir «Honduran accent»: v3 lo vuelve más rioplatense."""
import sys,os,re,json,difflib,subprocess,unicodedata,concurrent.futures as cf,numpy as np
from pathlib import Path
from comun import leer,escribir,nivela,recorta,fundido,dur,el,SR
import huella as hu
AQ=Path(__file__).resolve().parent; PAG=AQ.parents[1]; SND=PAG/"borrador/snd/ruta"; D=Path("/tmp/claude-0/-home-user-Nicole-projects/dd5b2fc2-184e-5514-b789-f8432119b327/scratchpad/ruta_audio/datos"); D.mkdir(parents=True,exist_ok=True)
C="5rpOswWClIYBLr0xKelj"; DZ=json.loads((PAG/"ruta/lugares/datos_voz.json").read_text()); T={}
js=(PAG/"borrador/js/ruta5-mosquitia.js").read_text(); m=re.search(r"\n datos:(\[\[.*\]\]),\n",js)[1]; LG=re.findall(r"\['((?:[^'\\]|\\.)*)','((?:[^'\\]|\\.)*)'\]",m); assert len(LG)==10
for a in DZ["oak"]: T[a["id"]]=(a["larga_es"],a["larga_en"],6.0); T[a["id"]+"_c"]=(a["corta_es"],a["corta_en"],3.0)
for n,a in enumerate(DZ["mos"]): T[a["id"]]=(*LG[n],99); T[a["id"]+"_c"]=(a["corta_es"],a["corta_en"],3.0)
# práctica y consejos de La Mosquitia, con el texto que ya sale en pantalla
g=r"'(mos_%s\w+)'?[,:]\[?(?:'C',)?'((?:[^'\\]|\\.)*)','((?:[^'\\]|\\.)*)'"
for k in ("prac_","tip_"): T.update({a:(b,c,99) for a,b,c in re.findall((g%k).replace("'(mos","'?(mos"),js)})
DI={"mos_prac_1":"friendly, clear","mos_prac_2":"friendly, upbeat","mos_prac_3":"friendly, lower voice","mos_prac_4":"encouraging, playful","mos_tip_mira":"helpful, warm","mos_tip_serie":"helpful, clear","mos_tip_una":"playful, confiding","mos_tip_falta":"helpful, clear","mos_tip_mel":"warm, encouraging","oak_dato_1":"proud, playful","oak_dato_2":"curious, amused","oak_dato_3":"intrigued, like telling a secret","oak_dato_4":"curious, tender","oak_dato_5":"amazed","oak_dato_6":"amused, surprised","oak_dato_7":"asking seriously, then calm",
"mos_dato_1":"amused, excited","mos_dato_2":"intrigued","mos_dato_3":"like telling an old story","mos_dato_4":"curious, respectful","mos_dato_5":"proud","mos_dato_6":"hushed, amazed","mos_dato_7":"warm","mos_dato_8":"friendly","mos_dato_9":"amused","mos_dato_10":"warm, respectful"}
# solo para grabar: números en letras y nombres como se oyen
DIC={"es":{"115":"ciento quince","1982":"mil novecientos ochenta y dos","75":"setenta y cinco"},"en":{"115":"one hundred and fifteen","1982":"nineteen eighty-two","75":"seventy-five"}}
def dicho(t,l):
    for a,b in DIC[l].items(): t=t.replace(a,b)
    return t.replace("’","'")
norm=lambda s:re.sub(r"[^a-z0-9]","",unicodedata.normalize("NFD",s.lower()).encode("ascii","ignore").decode())
H=[hu.huella(leer(SND/f"cop_dato_{i}_{l}.mp3")) for i in (1,2,3,5,7,8) for l in("es","en")]; REF=[np.mean([h[e] for h in H],0) for e in (0,1)]; REF=[x/np.linalg.norm(x) for x in REF]
def hacer(a):
    i,l=a; t=dicho(T[i][l=="en"],l); mx=T[i][2]; R=[]; b=i.replace("_c","")
    for n in range(int(os.environ.get("TOMAS","6"))):
        o=D/f"{i}_{l}_{n}.mp3"; tr=Path(f"{o}.txt")
        if not o.exists(): el("tts",f"[{DI[b]}{', quick' if i.endswith('_c') or n>2 else ''}] {t}","-o",o,"--voice",C,"--lang",l,"--stability",.5)
        if not tr.exists(): el("stt",o,"-o",tr,"--lang",l)
        s=re.sub(r"\d\d:\d\d:\d\d,\d+ -->.*|\[speaker_\d\]","",tr.read_text()); x=recorta(leer(o)); d=len(x)/SR
        r=difflib.SequenceMatcher(None,norm(dicho(s,l)),norm(t)).ratio(); h=hu.pareja(hu.huella(x),REF); R.append(dict(x=x,s=r,d=d,h=h,n=n,t=" ".join(s.split()),nota=h-3*max(0,.96-r)-1.2*max(0,d-mx)))
        m=max(R,key=lambda r:r["nota"])
        if n>=1 and m["s"]>=.96 and m["d"]<=mx and m["h"]>.5: break
    x=m["x"]; k=1
    if m["d"]>mx: k=min(1.12,m["d"]/(mx-.02)); x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-f","f32le","-ac","1","-ar",str(SR),"-i","-","-af",f"rubberband=tempo={k:.4f}","-f","f32le","-"],input=x.astype(np.float32).tobytes(),capture_output=True,check=True).stdout,np.float32).astype(float)
    escribir(nivela(fundido(x-x.mean()),-16,.82),SND/f"{i}_{l}.mp3",64); d=dur(SND/f"{i}_{l}.mp3")
    return f"{i:14s} {l} t{m['n']} stt {m['s']:.2f} voz {m['h']:.2f} {d:.2f}s x{k:.2f} {'LARGO ' if d>mx+.03 else ''}| {m['t'] if m['s']<.98 else ''}"
if __name__=="__main__":
    P=tuple(sys.argv[1:]) or ("",); L=[i for i in T if i.startswith(P)]
    with cf.ThreadPoolExecutor(4) as ex:
        for z in ex.map(hacer,[(i,l) for i in L for l in("es","en")]): print(z,flush=True)
    p=SND/"voces.json"; J=json.loads(p.read_text())
    for i in L:
        J[i]={"who":"C","es":T[i][0],"en":T[i][1],"dur_es":dur(SND/f"{i}_es.mp3"),"dur_en":dur(SND/f"{i}_en.mp3")}
        if i.endswith("_c"): J[i]["corta_de"]=i[:-2]
    p.write_text(json.dumps(J,ensure_ascii=False,indent=1)); print("listas",len(L))
