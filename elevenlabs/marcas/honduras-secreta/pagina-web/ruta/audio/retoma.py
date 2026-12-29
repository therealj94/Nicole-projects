"""Retomas de Don Guazalo ancladas a la voz elegida: varias direcciones graves + cambiador de voz; mide parecido, tono y texto.
uso: retoma.py [prefijo]   (lista) | retoma.py elegir id_lang=toma ..."""
from comun import *; import concurrent.futures as cf, difflib, huella as hu; from voces import G,norm
D=TMP/"retoma"; D.mkdir(exist_ok=True)
SUAVE=["[very quiet, hoarse, voice breaking slightly, almost to himself]","[quiet, low, hoarse, moved, gentle]","[murmuring, low raspy voice, choked up]"]
Q={"cor_guaz_olla_es":("¡No…! ¡La olla!",["[low, hoarse, gravelly voice, alarmed, breathless]","[deep raspy growl, afraid, chest voice]","[deep hoarse gasp of fear]"],-17),
"cor_guaz_olla_en":("No…! The pot!",["[low, hoarse, gravelly voice, alarmed, breathless]","[deep raspy growl, afraid, chest voice]","[deep hoarse gasp of fear]"],-17),
"cor_guaz_agua_es":("¿Llorando, yo? Me entró agua.",["[low, hoarse, gravelly, gruff, hiding emotion]","[deep raspy voice, sniffs, pretending to be tough]","[low hoarse grumble, choked up]"],-17),
"cor_guaz_voz_1b_es":("Así sonaba mi mamá…",SUAVE,-22),
"cor_guaz_voz_1b_en":("That's how my mama sounded…",SUAVE,-22)}
MAX={"cor_guaz_voz_1b_es":1.88,"cor_guaz_voz_1b_en":1.88}
def f(a):
    k,g,n,vc=a; t,G_,_=Q[k]; o=D/f"{k}_{g}_{n}.mp3"
    if not o.exists(): el("tts",f"{G_[g]} {t}","-o",o,"--voice",G,"--model","eleven_v3","--lang",k[-2:],"--stability",(.0,.5,1.)[n%3])
    p=o
    if vc:
        p=D/f"{k}_{g}_{n}_vc.mp3"
        if not p.exists(): el("vc",o,"-o",p,"--voice",G,"--stability",.75,"--similarity",1,"--style",0,"--no-isolate")
    x=recorta(leer(p)); tr=Path(f"{p}.txt")
    if not tr.exists(): el("stt",p,"-o",tr,"--lang",k[-2:])
    tx=" ".join(tr.read_text().split()[4:]); return k,p.stem,hu.pareja(hu.huella(x),ref),hu.tono(x),len(x)/SR,difflib.SequenceMatcher(None,norm(tr.read_text()),norm(t)).ratio(),tx
ref=hu.huella(leer(TMP/"opc/dis1.mp3"))
if __name__=="__main__":
    if sys.argv[1:2]==["elegir"]:
        for z in sys.argv[2:]:
            k,p=z.split("="); x=recorta(leer(D/f"{p}.mp3")); x=nivela(fundido(x-x.mean()),Q[k][2],.82); escribir(x,SND/f"{k}.mp3",64); y=leer(SND/f"{k}.mp3"); print(k,p,"voz %.2f tono %d %.2fs"%(hu.pareja(hu.huella(y),ref),hu.tono(y),len(y)/SR))
        sys.exit()
    PRE=sys.argv[1] if len(sys.argv)>1 else ""
    W=[(k,g,n,0) for k in Q if k.startswith(PRE) for g in range(3) for n in range(6)]
    with cf.ThreadPoolExecutor(6) as e: list(e.map(f,W)); R=list(e.map(f,[(*w[:3],v) for w in W for v in (0,1)]))
    for k in [k for k in Q if k.startswith(PRE)]:
        for r in sorted([r for r in R if r[0]==k and r[5]>=.9 and r[4]<=MAX.get(k,99)],key=lambda r:-(r[2]-max(0,r[3]-150)/300))[:9]: print("%s %-26s voz %.2f tono %d %.2fs stt %.2f %s"%r)
