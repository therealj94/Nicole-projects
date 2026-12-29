"""Graba a Colmillín y a Don Guazalo del capítulo 2 en borrador/snd/ruta/. uso: grabar_copan.py [prefijo ...]
Varias tomas por frase; gana la que más se parece a su voz, con el texto bien dicho y dentro del tiempo."""
import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"audio"))
from comun import *; import concurrent.futures as cf, difflib, huella as hu; from voces import C,G,norm; from guion_copan import *
AQ=Path(__file__).resolve().parent; V=SND; D=TMP/"copv"; D.mkdir(exist_ok=True)
DI={"cop_pro_5":"[quiet, trying to remember, trailing off]","cop_robo_1":"[surprised, indignant]","cop_robo_3":"[baffled]","cop_prest":"[confident, cheerful]","cop_libro_1":"[quiet awe, storyteller]","cop_libro":"[quiet, thoughtful]","cop_alc_1":"[triumphant, out of breath]","cop_alc_4":"[quiet, disarmed]","cop_alc_6":"[quiet, decided]","cop_color_4":"[shy, playful]","cop_color_9":"[sheepish, funny]","cop_pierde":"[worried, then encouraging]","cop_tr_3":"[amazed, dreamy]","cop_tr_4":"[hushed, sniffing]","cop_tr_5":"[puzzled, then delighted]","cop_tr_8":"[hushed, echoing cave]","cop_tr_9":"[urgent, shouting]","cop_tr_10":"[urgent, tender]","cop_tr":"[excited, shouting]","cop_ojo_jade":"[worried, urgent]","cop_ojo":"[shouting a quick warning]","cop_man":"[playful, thrilled]","cop_bien":"[excited, funny]","cop_control":"[proud]","cop_cae":"[dizzy, funny, upbeat]","cop_tip":"[kind coach, warm]","cop_cacao":"[delighted]","cop_boleto":"[amazed]","cop_cofre":"[curious]","cop_atajo":"[curious, hushed]","cop_fin":"[joyful, proud]","cop_dato":"[warm, fascinated storyteller]"}
BAJO=("cop_alc_2","cop_alc_3","cop_voz_4","cop_voz_5","cop_color_7")
GD={0:["[low, hoarse, urgent, out of breath, desperate]","[deep raspy growl, rushed, worried]"],1:["[very quiet, low, hoarse, sincere, tired]","[murmuring, low raspy voice, tender]"]}
JA=json.loads((SND/"voces.json").read_text())
def centro(q):
    if q=="G": return hu.huella(leer(TMP/"opc/dis1.mp3"))
    H=[hu.huella(leer(SND/f"{i}_{l}.mp3")) for i,v in JA.items() if v["who"]=="C" and v["dur_es"]>2.5 for l in ("es","en")]; c=[np.mean([h[e] for h in H],0) for e in (0,1)]; return [x/np.linalg.norm(x) for x in c]
CEN={}
N=int(os.environ.get("TOMAS","6"))
NU={"es":{"1839":"mil ochocientos treinta y nueve","1993":"mil novecientos noventa y tres","1989":"mil novecientos ochenta y nueve","2011":"dos mil once","98":"noventa y ocho","50":"cincuenta","15":"quince","8 ":"ocho ","°":" grados","$":""},"en":{"1839":"eighteen thirty nine","1993":"nineteen ninety three","1989":"nineteen eighty nine","2011":"twenty eleven","208":"two hundred and eight","$50":"fifty dollars","50":"fifty","15":"fifteen","°":" degrees"}}
def letras(s,l):
    s=re.sub(r"\d\d:\d\d:\d\d,\d+ -->.*","",s)
    for a,b in NU[l].items(): s=s.replace(a,b)
    return s
def pausa(f,l):
    """cop_voz_5: un segundo entero antes de «Así se le habla»"""
    js=TMP/f"copv/pausa_{l}.json"; el("stt",f,"-o",js,"--lang",l); W=[w for w in json.loads(js.read_text())["words"] if w["text"].strip()]; k=max(i for i,w in enumerate(W) if w["text"].lower().startswith(("así","that"))); a,b=W[k-1]["end"],W[k]["start"]; x=leer(f); m=int((a+b)/2*SR); z=int(max(0,1.0-(b-a))*SR); escribir(np.concatenate([fundido(x[:m],.001,.03),np.zeros(z),fundido(x[m:],.03,.01)]),f,64)
def techo(i): return 1.45 if i.startswith("cop_ojo") and not i.startswith(("cop_ojo_abeja","cop_ojo_flor","cop_ojo_jade")) else 99
def toma(i,l,n,q,t):
    dec=dicho(t); o=D/f"{i}_{l}_{n}.mp3"; p=o
    if q=="G":
        g=GD[i in BAJO]; 
        if not o.exists(): el("tts",f"{g[n%2]} {dec}","-o",o,"--voice",G,"--model","eleven_v3","--lang",l,"--stability",(0.,.5,1.)[n//2%3])
        p=D/f"{i}_{l}_{n}_vc.mp3"
        if not p.exists(): el("vc",o,"-o",p,"--voice",G,"--stability",.75,"--similarity",1,"--style",0,"--no-isolate")
    elif not o.exists(): el("tts",f"{next((v for k,v in DI.items() if i.startswith(k)),'')} {dec}","-o",o,"--voice",C,"--lang",l,"--stability",.5)
    R=[]
    for z in {o,p}:
        tr=Path(f"{z}.txt")
        if not tr.exists(): el("stt",z,"-o",tr,"--lang",l)
        x=recorta(leer(z)); h=hu.pareja(hu.huella(x),CEN[q]); f=hu.tono(x); d=len(x)/SR; s=difflib.SequenceMatcher(None,norm(letras(tr.read_text(),l)),norm(t)).ratio()
        R.append(dict(x=x,s=s,d=d,h=h,f=f,n=z.stem[-5:],t=" ".join(re.sub(r"\d\d:\d\d:\d\d,\d+ -->.*|\[speaker_\d\]","",tr.read_text()).split()),nota=h-3*max(0,.93-s)-1.2*max(0,d-techo(i))-(max(0,f-165)/300 if q=="G" else 0)))
    return R
def hacer(a):
    i,l,(q,es,en,_)=a; t=es if l=="es" else en; R=[]
    for n in range(N):
        R+=toma(i,l,n,q,t); m=max(R,key=lambda r:r["nota"])
        if n>=(3 if q=="G" else 1) and m["s"]>=.93 and m["d"]<=techo(i) and m["h"]>(.55 if q=="G" else .6 if m["d"]>1.6 else .48) and (q=="C" or m["f"]<170): break
    x=m["x"]; mx=techo(i)
    if mx<m["d"]<=mx*1.25:
        k=m["d"]/(mx-.03); x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-f","f32le","-ac","1","-ar",str(SR),"-i","-","-af",f"atempo={k:.4f}","-f","f32le","-"],input=x.astype(np.float32).tobytes(),capture_output=True,check=True).stdout,np.float32).astype(np.float64)
    escribir(nivela(fundido(x-x.mean()),-21 if i in BAJO else -16,.82),V/f"{i}_{l}.mp3",64)
    if i=="cop_voz_5": pausa(V/f"{i}_{l}.mp3",l); x=leer(V/f"{i}_{l}.mp3")
    return i,l,q,m,len(x)/SR
if __name__=="__main__":
    P=tuple(sys.argv[1:]) or ("cop_",); Q={i:v for i,v in listas("CG").items() if i.startswith(P)}
    for q in "CG": CEN[q]=centro(q)
    with cf.ThreadPoolExecutor(6) as ex:
        for i,l,q,m,d in ex.map(hacer,[(i,l,v) for i,v in Q.items() for l in ("es","en")]):
            f=(["TEXTO: "+m["t"]] if m["s"]<.93 else [])+(["LARGO"] if d>techo(i)+.02 else [])+(["VOZ"] if m["h"]<(.45 if q=="G" else .42) else [])+(["AGUDO"] if q=="G" and m["f"]>185 else [])
            print("%-17s %s %s toma %-5s stt %.2f %.2fs voz %.2f tono %d %s"%(i,l,q,m["n"],m["s"],d,m["h"],m["f"]," ".join(f)),flush=True)
    subprocess.run([sys.executable,str(AQ/'indice.py')],check=True)
