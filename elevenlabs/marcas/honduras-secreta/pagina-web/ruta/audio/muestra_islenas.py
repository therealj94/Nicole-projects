"""muestra_islenas.mp3 + .srt: antes y después de las voces isleñas, para la usuaria"""
from comun import *; import corazon as Z
A=TMP/"isla/antes"; N={"I":"Miss Ivy","J":"Junior"}; x=[]; t=0; S=[]
def pon(y,s=None):
    global t
    if s: S.append((t,t+len(y)/SR,s))
    x.append(y); t+=len(y)/SR
def cartel(s): 
    o=TMP/f"isla/c_{abs(hash(s))%9999}.mp3"; el("tts",s,"-o",o,"--voice","WuNBPlzQuFUTrVyyG1G3","--model","eleven_v3","--lang","es"); pon(nivela(recorta(leer(o)),-18,.8),f"[{s}]"); pon(np.zeros(int(.4*SR)))
for ti,C in (("Antes.",lambda i:A/f"{i}_en.mp3"),("Ahora, con acento caribeño.",lambda i:SND/f"{i}_en.mp3")):
    cartel(ti)
    for i in ("cor_ivy_1","cor_junior_1","cor_ivy_2","cor_junior_2","cor_ivy_3","cor_junior_3","isla_aviso_3"):
        w="Un lanchero" if i=="isla_aviso_3" and ti[0:2]=="Ah" else N[Z.L[i][0]]; pon(leer(C(i)),f"{w}: {Z.L[i][1]}\n{Z.L[i][2]}"); pon(np.zeros(int(.45*SR)))
f=lambda s:"%02d:%02d:%02d,%03d"%(s//3600,s//60%60,s%60,s*1000%1000)
escribir(np.concatenate(x),AQUI/"muestra_islenas.mp3",96); (AQUI/"muestra_islenas.srt").write_text("\n".join(f"{k}\n{f(a)} --> {f(b)}\n{s}\n" for k,(a,b,s) in enumerate(S,1))); print(round(t,1),"s")
