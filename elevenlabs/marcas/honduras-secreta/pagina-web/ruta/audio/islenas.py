"""Voces isleñas con acento caribeño (decisión de la usuaria): Miss Ivy, Junior y el lanchero. Suenan igual en ES y EN; los textos salen de corazon.py.
uso: islenas.py casting | islenas.py [prefijo]   ·  Junior: no hay voz de niño caribeño y la herramienta no diseña voces de niño; lo actúa una voz joven adulta de la isla."""
import sys, requests; from comun import *; import concurrent.futures as cf, difflib, shutil, huella as hu; from voces import norm; import corazon as Z
D=TMP/"isla"; D.mkdir(exist_ok=True)
CAS={"I":{"sheila":"Mixqa5Edc5YiKtR1Z6NG","paulette":"Q9Vh1SycNbxygVIup9vI","melissa":"dbMRkYguN03D7S4YMnqO","audia":"WYVniJaavJI7evLoE5Xn"},"J":{"annakay":"RRIjxt3K1iKEkfsLGRXU","trina":"wnh4gTthGGP5f9T4zpVs","kerron":"mb6rCO8dTYeCdKn1BZ7r"},"S":{"donovan":"GLpuYaUYNnusyOVvP3PM","osmond":"7oYxdwScIOJFps2lOXJ0","sinclair":"fx5le4FFKvx12m8z2cAr"}}
SAM=("isla_aviso_1","isla_aviso_3")   # avisa desde la lancha
DIR={"I":"[warm elderly grandmother, natural Caribbean island accent, unhurried]","J":"[young boy, natural Caribbean island accent, light voice]","S":"[boatman, natural Caribbean island accent, friendly]"}
def quien(i): return "S" if i in SAM else Z.L[i][0]
def frase(i): return Z.L[i][1]
def voz(n,q,tx,extra,o):
    if not o.exists(): el("tts",f"{DIR[q]}{extra} {tx}","-o",o,"--voice",CAS[q][n],"--model","eleven_v3","--stability",.5)
    return o
def mide(o,tx):
    tr=Path(f"{o}.txt")
    if not tr.exists(): el("stt",o,"-o",tr,"--lang","en")
    x=recorta(leer(o)); return x,difflib.SequenceMatcher(None,norm(tr.read_text()),norm(tx)).ratio(),hu.tono(x)," ".join(tr.read_text().split()[4:])
if __name__=="__main__" and sys.argv[1:2]==["casting"]:
    P={"I":["cor_ivy_1","isla_gracias"],"J":["cor_junior_2","isla_saludo_2"],"S":["isla_aviso_3","isla_aviso_1"]}
    def u(a):
        q,n,i=a; o=voz(n,q,frase(i),"",D/f"cas_{n}_{i}.mp3"); x,s,f,t=mide(o,frase(i)); return "%s %-9s %-14s stt %.2f %.2fs tono %d | %s"%(q,n,i,s,len(x)/SR,f,t)
    with cf.ThreadPoolExecutor(5) as e:
        for r in e.map(u,[(q,n,i) for q in P for n in CAS[q] for i in P[q]]): print(r,flush=True)
ELIGE={"I":"paulette","J":"annakay","S":"donovan"}; NOM={"I":"Miss Ivy","J":"Junior","S":"Lanchero"}   # no «Samuel»: ese nombre ya es un niño isleño de 12 años en las series, con voz aprobada
TOPE={"cor_ivy_1":7.3,"cor_ivy_corte":4.3,"isla_aviso_3":2.7,"cor_ivy_3":2.2,"isla_gracias":4,"isla_aviso_2":2.2,"isla_animo_1":1.7}; OTRA=("cor_ivy_3","cor_ivy_corte","isla_gracias","cor_junior_3","isla_aviso_3","isla_aviso_2")
def hacer(i):
    q=quien(i); tx=frase(i); B=[]; ex=Z.L[i][3].split(",",1)[-1].strip("[] ") if "," in Z.L[i][3] else Z.L[i][3].strip("[]"); ref=REF[q]
    for n in range(12 if i in OTRA else 6):
        o=voz(ELIGE[q],q,tx,f"[{ex}]",D/f"{i}_{ELIGE[q]}_{n}.mp3"); p=o
        if q=="J":
            p=o.with_suffix(".wav")
            if not p.exists(): subprocess.run(["ffmpeg","-y","-v","error","-i",o,"-af","rubberband=pitch=1.09:tempo=1.04","-ar",str(SR),"-ac","1",p],check=True)
        x,s,f,t=mide(p,tx); h=hu.pareja(hu.huella(x),ref); d=len(x)/SR; B.append((h-4*max(0,(.98 if i in OTRA else .9)-s)-(max(0,225-f)/120 if q=="J" else 0)-.5*max(0,d-TOPE.get(i,99)),n,s,h,f,x,t,p))
    m=max(B,key=lambda b:b[0]); x=m[5]
    if i=="cor_ivy_corte":   # se corta a media frase: quita «shinin' bright»
        js=D/"corte.json"; el("stt",m[7],"-o",js,"--lang","en"); W=[z for z in json.loads(js.read_text())["words"] if z["text"].strip()]; e=[z["start"] for z in W if z["text"].lower().startswith("shin")][0]; x=fundido(recorta(leer(m[7])[:int((e-.01)*SR)]),.004,.03)
    x=nivela(fundido(x-x.mean()),Z.L[i][4],.82)
    for l in ("es","en"): escribir(x,SND/f"{i}_{l}.mp3",64)
    return i,q,"%-14s %-8s toma %d stt %.2f voz %.2f tono %d %.2fs | %s"%(i,NOM[q],m[1],m[2],m[3],m[4],len(x)/SR,m[6])
if __name__=="__main__" and sys.argv[1:2]!=["casting"]:
    REF={}
    for q,a in (("I",("cor_ivy_1","isla_gracias")),("J",("cor_junior_2","isla_saludo_2")),("S",("isla_aviso_3","isla_aviso_1"))):
        X=np.concatenate([leer(D/f"cas_{ELIGE[q]}_{i}.mp3") for i in a]); REF[q]=hu.huella(X)
        if q=="J": w=D/"rj.wav"; escribir(X,D/"rj.mp3",128); subprocess.run(["ffmpeg","-y","-v","error","-i",D/"rj.mp3","-af","rubberband=pitch=1.09:tempo=1.04","-ar",str(SR),"-ac","1",w],check=True); REF[q]=hu.huella(leer(w))
    L=[i for i,v in Z.L.items() if v[0] in "IJ" and i.startswith(tuple(sys.argv[1:]) or "")]; p=SND/"voces.json"; J=json.loads(p.read_text())
    with cf.ThreadPoolExecutor(5) as e:
        for i,q,r in e.map(hacer,L): print(r,flush=True); J[i].update({"who":NOM[q],"dur_es":dur(SND/f"{i}_es.mp3"),"dur_en":dur(SND/f"{i}_en.mp3"),"lengua":"inglés isleño (acento caribeño)"}); J[i].pop("borrador",None)
    p.write_text(json.dumps(J,ensure_ascii=False,indent=1))
