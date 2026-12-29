"""Frase tr_col_olvido_b del tráiler: Colmillín con eleven_v4 (versiones _b, escogidas por la usuaria)."""
import sys
from trailer import *
t="Cuando dejamos de contar nuestras historias, los lugares pierden el color."
R=[hu.huella(leer(SAL/f"{i}_b.mp3")) for i in("tr_col_color","tr_col_sorteo","tr_col_titulo")]; R=[(lambda x:x/np.linalg.norm(x))(np.mean([h[e] for h in R],0)) for e in(0,1)]
def uno(n):
    o=D/f"tr_col_olvido_v4_{n}.mp3"
    if not o.exists(): el("tts",("[whispering softly, intimate, sad but tender]","[low, close, tender, melancholic]")[n%2]+" "+t,"-o",o,"--voice",C,"--model","eleven_v4","--lang","es","--stability",.5)
    j=Path(f"{o}.json"); j.exists() or el("stt",o,"-o",j,"--lang","es"); W=[w for w in json.loads(j.read_text())["words"] if w.get("type","word")=="word"]
    s=" ".join(w["text"] for w in W); k=next((k for k,w in enumerate(W) if w["text"].lower().startswith("historias")),None); p=W[k+1]["start"]-W[k]["end"] if k and k+1<len(W) else -1
    x=recorta(leer(o)); return n,len(x)/SR,p,hu.pareja(hu.huella(x),R),hu.tono(x),difflib.SequenceMatcher(None,nz(s),nz(t)).ratio(),x,s
with cf.ThreadPoolExecutor(4) as ex: Z=list(ex.map(uno,range(8)))
for z in Z: print(z[0],f"{z[1]:.2f}s pausa {z[2]:.2f} voz {z[3]:.2f} tono {z[4]:.0f} stt {z[5]:.2f}",z[7])
z=max(Z,key=lambda z:z[3]-4*max(0,.98-z[5])-1*max(0,3.8-z[1],z[1]-4.6)-.5*max(0,.12-z[2],z[2]-.6)-.002*max(0,z[4]-130))
k=1 if 3.8<=z[1]<=4.6 else z[1]/(3.9 if z[1]<3.8 else 4.5); x=z[6]
if k!=1: x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-f","f32le","-ac","1","-ar",str(SR),"-i","-","-af",f"rubberband=tempo={k:.4f}","-f","f32le","-"],input=x.astype(np.float32).tobytes(),capture_output=True,check=True).stdout,np.float32).astype(float)
f=SAL/"tr_col_olvido_b.mp3"; escribir(nivela(fundido(recorta(x-x.mean())),-18,.82),f,128); print("->",z[0],"tempo",round(k,2),dur(f))
