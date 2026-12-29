"""todo_ap_2 (Don Guazalo, inicio único): "Solo un ratito… Ups." Tomas enteras; el hueco se fija en 0,8 s."""
import re,difflib,sys,concurrent.futures as cf
from trailer import *
OUT=Path(sys.argv[1]); T=TMP/"apertura"; T.mkdir(exist_ok=True)
L={"es":("Solo un ratito…","Ups.",["solo un ratito","ups"]),"en":("Just for a little while…","Oops.",["just for a little while","oops"])}
DR=[("[tender, smug, purring, hugging a treasure]","[tiny, startled, sheepish]"),("[sweetly, satisfied, low voice]","[small scared voice]"),("[cooing, delighted, sly]","[gulps, tiny voice]")]
R=refe("G")
def partes(x):
    n=int(.01*SR); e=np.array([np.sqrt((x[i:i+n]**2).mean()) for i in range(0,len(x)-n,n)]); v=e>e.max()*.03
    I=np.nonzero(v)[0]; g=np.diff(I); k=g.argmax(); return x[:(I[k]+5)*n],x[max(0,I[k+1]-3)*n:],g[k]*.01
def uno(a):
    l,n=a; p,u,_=L[l]; d=DR[n%3]; o=T/f"{l}_{n}.mp3"; vc=T/f"{l}_{n}_vc.mp3"
    o.exists() or el("tts",f"{d[0]} {p} [long pause] {d[1]} {u}","-o",o,"--voice",G,"--model","eleven_v3","--lang",l,"--stability",.5)
    vc.exists() or el("vc",o,"-o",vc,"--voice",G,"--stability",.75,"--similarity",1,"--style",0,"--no-isolate")
    x=recorta(leer(vc)); a1,b,g=partes(x); a1=recorta(a1); b=recorta(b)
    b=b*min(1,.8*np.abs(a1).max()/np.abs(b).max()); a1,b=fundido(a1,.004,.04),fundido(b,.004,.05)
    y=np.concatenate([a1,np.zeros(int(.8*SR)),b]); f=T/f"{l}_{n}_f.mp3"; escribir(nivela(y-y.mean(),-16,.82),f,64)
    tr=Path(f"{f}.txt"); el("stt",f,"-o",tr,"--lang",l); t=" ".join(tr.read_text().split("]")[-1].split())
    return l,n,len(a1)/SR,(len(a1)/SR+.8),len(b)/SR,dur(f),g,hu.pareja(hu.huella(y),R),t
if __name__=="__main__":
    with cf.ThreadPoolExecutor(4) as ex:
        for z in ex.map(uno,[(l,n) for l in L for n in range(6)]): print("%s_%d frase %.2f ups en %.2f (dura %.2f) total %.2f hueco orig %.2f voz %.2f | %s"%z)
# Elegidas: es_4 y en_0 -> todo_ap_2_es.mp3 / todo_ap_2_en.mp3 (las entrega a Cine en su carpeta temporal).
