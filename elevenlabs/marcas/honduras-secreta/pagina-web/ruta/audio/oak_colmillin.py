"""Frases oak_* de Colmillín: varias tomas por frase; gana la que más se parece a su voz, se entiende y cabe en el tiempo."""
from comun import *; import concurrent.futures as cf, difflib; import huella as hu; from voces import C, norm; from guion import filas
D=TMP/"oakc"; D.mkdir(exist_ok=True); PREF=tuple(sys.argv[1:]) or ("oak_",)
Q={i:v for i,v in filas().items() if v[0]=="C" and i.startswith(PREF)}
def tono_(i):
    for k,t in {"oak_intro_1":"[warm, mysterious storyteller]","oak_intro_3":"[alarmed, urgent]","oak_meta":"[determined, urgent]","oak_manglar_2":"[defiant, playful]","oak_gana_2":"[moved, tender]","oak_gana":"[triumphant]","oak_pierde_2":"[sad, then encouraging]","oak_ruta":"[urgent, clear]","oak_ojo":"[shouting a quick warning]","oak_bien":"[excited]","oak_turbo":"[thrilled, shouting]","oak_vuelo":"[thrilled, joyful]","oak_emb":"[fierce, triumphant]","oak_control":"[proud]","oak_cae":"[wet, funny, upbeat]","oak_tip":"[kind coach, warm]","oak_fin":"[joyful, proud]","oak_bum_1":"[amazed]","oak_bum_2":"[joking]","oak_cohetes":"[amazed, joyful]","oak_cacao_ve":"[curious, hushed]","oak_cacao":"[delighted]","oak_pir_boca":"[mysterious, hushed]","oak_pir_barco_2":"[urgent, shouting]","oak_pir":"[curious, adventurous]","oak_desc":"[warm, fascinated storyteller]"}.items():
        if i.startswith(k): return t
    return ""
def techo(i): return 1.45 if i.startswith(("oak_ruta","oak_ojo")) else 12 if i.startswith("oak_desc") else 99
DI={"es":{"1723":"mil setecientos veintitrés","1782":"mil setecientos ochenta y dos"},"en":{"1723":"seventeen twenty-three","1782":"seventeen eighty-two"}}
def nums(t):
    for l in DI:
        for a,b in DI[l].items(): t=t.replace(b,a) if l else t
    return t
J=json.loads((SND/"voces.json").read_text())
H=[hu.huella(leer(SND/f"{i}_{l}.mp3")) for i,v in J.items() if v["who"]=="C" and v["dur_es"]>2 and not i.startswith("oak_") for l in ("es","en")]
cen=[np.mean([h[e] for h in H],0) for e in (0,1)]; cen=[c/np.linalg.norm(c) for c in cen]
def una(i,l,n):
    t=Q[i][1 if l=="es" else 2]; dec=t
    for a,b in DI[l].items(): dec=dec.replace(a,b)
    o=D/f"{i}_{l}_{n}.mp3"; tr=Path(str(o)+".txt")
    if not tr.exists(): el("tts",tono_(i)+" "+dec,"-o",o,"--voice",C,"--lang",l,"--stability",.5); el("stt",o,"-o",tr,"--lang",l)
    x=recorta(leer(o)); s=difflib.SequenceMatcher(None,norm(nums(tr.read_text())),norm(t)).ratio(); d=len(x)/SR; h=hu.pareja(hu.huella(x),cen)
    return dict(x=x,s=s,d=d,h=h,n=n,t=" ".join(tr.read_text().split()[3:]),nota=h-3*max(0,.93-s)-1.2*max(0,d-techo(i)))
def hacer(a):
    i,l=a; R=[]
    for n in range(6):
        R.append(una(i,l,n)); m=max(R,key=lambda r:r["nota"])
        if n>=1 and m["s"]>=.93 and m["d"]<=techo(i) and m["h"]>(.6 if m["d"]>1.6 else .48): break
    x=m["x"]; mx=techo(i)
    if mx<m["d"]<=mx*1.25:
        k=m["d"]/(mx-.03); x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-f","f32le","-ac","1","-ar",str(SR),"-i","-","-af",f"atempo={k:.4f}","-f","f32le","-"],input=x.astype(np.float32).tobytes(),capture_output=True,check=True).stdout,np.float32).astype(np.float64)
    escribir(nivela(fundido(x-x.mean()),-16,.82),SND/f"{i}_{l}.mp3",64); return i,l,m,len(x)/SR
if __name__=="__main__":
    with cf.ThreadPoolExecutor(5) as ex:
        for i,l,m,d in ex.map(hacer,[(i,l) for i in Q for l in ("es","en")]):
            f=[] if m["s"]>=.93 else ["TEXTO: "+m["t"]]
            if d>techo(i): f.append("LARGO")
            if m["h"]<.42: f.append("VOZ")
            print("%-20s %s toma %d stt %.2f %.2fs voz %.2f %s"%(i,l,m["n"],m["s"],d,m["h"]," ".join(f)),flush=True)
