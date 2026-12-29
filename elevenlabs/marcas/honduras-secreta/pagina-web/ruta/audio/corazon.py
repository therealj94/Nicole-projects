"""Voces de la historia nueva (HISTORIA_CORAZON.md). uso: corazon.py [prefijo]
La lengua del lugar no se dobla: Miss Ivy, Junior y la mamá suenan igual en _es y _en; en voces.json van `es` y `en` como subtítulos, `lengua` y `borrador`."""
from comun import *; import concurrent.futures as cf, difflib, shutil, huella as hu; from voces import C,G,norm,limpio
IVY,JUN="aYQAm4rWuigkeuRA5i92","H2VB6CdqpxIvCmfeEgjO"; S3=AQUI/"../../../series-2027/pueblos-honduras/afro-islas/voces"; D=TMP/"cor"; D.mkdir(exist_ok=True)
# id: (quién, texto hablado o (es,en), subtítulo es, dirección, volumen LUFS)
ISLA="soft natural Caribbean island English accent"
L={
"cor_ivy_1":("I","…and that night the whole sea was shinin', Junior. You hearin' me, child?","…y esa noche todo el mar brillaba, Junior. ¿Me estás oyendo, mi niño?",f"[{ISLA}, warm, telling a bedtime story, unhurried]",-18),
"cor_junior_1":("J","Mm-hm, Granny.","Ajá, abuela.","[distracted, not looking up]",-19),
"cor_ivy_2":("I","…Never mind.","…No importa.","[very quietly, a little sad]",-22),
"cor_junior_2":("J","Granny… tell me it again?","Abuela… ¿me la contás otra vez?",f"[{ISLA}, softly, sincere]",-19),
"cor_ivy_3":("I","From the start?","¿Desde el principio?","[softly surprised, smiling]",-19),
"cor_junior_3":("J","From the start.","Desde el principio.","[softly, smiling]",-19),
"cor_ivy_corte":("I","…and that night, the whole sea was shinin' bright.","…y esa noche, todo el mar…",f"[{ISLA}, warm, telling a bedtime story]",-18),
"isla_saludo_1":("I","Mornin', child!","¡Buenos días, mi niño!",f"[{ISLA}, cheerful]",-16),
"isla_saludo_2":("J","Mornin'! Mornin'!","¡Buenas, buenas!",f"[{ISLA}, cheerful, calling out]",-16),
"isla_aviso_1":("J","Watch the boat!","¡Cuidado con la lancha!","[shouting a warning]",-16),
"isla_aviso_2":("I","Watch your step, child!","¡Fijate por dónde vas, mi niño!",f"[{ISLA}, calling out a warning]",-16),
"isla_aviso_3":("J","He gone that way, by the mangrove!","¡Se fue por allá, por el manglar!",f"[{ISLA}, shouting, excited]",-16),
"isla_animo_1":("I","Go on, child!","¡Dale, mi niño!",f"[{ISLA}, cheering]",-16),
"isla_animo_2":("J","Almost got him! Go, go!","¡Ya casi! ¡Dale, dale!","[cheering loudly]",-16),
"isla_gracias":("I","Thank you, child. Come eat somethin'.","Gracias, mi niño. Vení a comer algo.",f"[{ISLA}, warm, grateful]",-17),
"cor_col_prologo":("C",("Mi abuela decía que un lugar no se muere cuando se cae… se muere cuando nadie lo cuenta.","My grandma used to say a place doesn't die when it falls down… it dies when nobody tells its story."),0,"[quiet, thoughtful, tender]",-17),
"cor_col_naufrago":("C",("Estuvo solo, aquí mismo. Y lo sabemos… porque él lo contó.","He was all alone, right here. And we know it… because he told the story."),0,"[quiet, thoughtful]",-17),
"cor_col_mornin":("C",("¡Mornin', Miss Ivy! ¿Así se dice?","Mornin', Miss Ivy! Did I say it right?"),0,"[cheerful, playful]",-16),
"cor_guaz_olla":("G",("¡No! ¡La olla!","No! The pot!"),0,"[hoarse, suddenly frightened]",-17),
"cor_guaz_voz_1":("G",("Así sonaba…","That's how she sounded…"),0,"[very quiet, hoarse, voice breaking slightly, almost to himself]",-22),
"cor_guaz_voz_2":("G",("Ya se me estaba olvidando.","I was starting to forget."),0,"[very quiet, hoarse, voice breaking slightly, almost to himself]",-22),
"cor_guaz_color":("G",("Guardala vos. Yo ya la oí.","You keep it. I already heard her."),0,"[quiet, hoarse, tender, at peace]",-20),
"cor_guaz_agua":("G",("¿Llorando, yo? Me entró agua.","Crying? Me? I've got water in my eye."),0,"[hoarse, sniffling, pretending to be tough]",-17)}
VZ={"C":C,"G":G,"I":IVY,"J":JUN}; REF={}
def ref(w):
    if w not in REF:
        if w=="G": REF[w]=hu.huella(leer(TMP/"opc/dis1.mp3"))
        elif w=="C": REF[w]=hu.huella(np.concatenate([leer(SND/f"{i}_es.mp3") for i in ("c1_ap_1","oak_desc_ashton")]))
        else: REF[w]=hu.huella(np.concatenate([leer(S3/f"{k}.wav") for k in (("i03","i05a","i05b") if w=="I" else ("i06","i07a"))]))
    return REF[w]
def hacer(a):
    i,l=a; w,tx,_,dr,lu=L[i]; t=tx if isinstance(tx,str) else tx[l=="en"]; mo="eleven_v3" if w=="G" else "eleven_v4"; lg="en" if isinstance(tx,str) else l; B=[]
    for n in range(6 if w=="G" else 4):
        o=D/f"{i}_{l}_{n}.mp3"; tr=Path(f"{o}.txt")
        if not o.exists(): el("tts",f"{dr} {t}","-o",o,"--voice",VZ[w],"--model",mo,"--stability",(0.,.5,1.)[n%3] if w=="G" else .5)
        if w=="J":
            r=o.with_suffix(".wav")
            if not r.exists(): subprocess.run(["ffmpeg","-y","-v","error","-i",o,"-af","rubberband=pitch=1.09:tempo=1.05","-ar",str(SR),"-ac","1",r],check=True)
            y=leer(r)
        else: y=leer(o)
        if not tr.exists(): el("stt",o,"-o",tr,"--lang",lg)
        s=difflib.SequenceMatcher(None,norm(tr.read_text()),norm(t)).ratio(); y=recorta(y); v=hu.pareja(hu.huella(y),ref(w)); B.append((v-4*max(0,.93-s),n,s,v,y," ".join(tr.read_text().split()[4:])))
    q=max(B,key=lambda b:b[0]); x=q[4]
    if i=="cor_ivy_corte":   # se corta a media frase: quita «shinin' bright»
        js=D/f"{i}.json"; f=D/f"{i}_{l}_{q[1]}.mp3"; el("stt",f,"-o",js,"--lang","en"); W=[z for z in json.loads(js.read_text())["words"] if z["text"].strip()]; e=[z["start"] for z in W if z["text"].lower().startswith("shin")][0]; x=recorta(leer(f)[:int((e-.01)*SR)]); x=fundido(x,.004,.03)
    x=nivela(fundido(x-x.mean()),lu,.82); escribir(x,SND/f"{i}_{l}.mp3",64)
    if isinstance(tx,str): shutil.copy(SND/f"{i}_{l}.mp3",SND/f"{i}_es.mp3")
    return f"{i:18s}{l} toma {q[1]} stt {q[2]:.2f} voz {q[3]:.2f} {len(x)/SR:.2f}s | {q[5]}"
def filas_json():
    R={}
    for i,(w,tx,sub,_,_) in L.items():
        d=[dur(SND/f"{i}_{l}.mp3") for l in ("es","en")]; q={"C":"C","G":"G","I":"Miss Ivy","J":"Junior"}[w]
        R[i]={"who":q,"es":sub if isinstance(tx,str) else tx[0],"en":tx if isinstance(tx,str) else tx[1],"dur_es":d[0],"dur_en":d[1]}
        if isinstance(tx,str): R[i].update(lengua="inglés isleño",borrador=True,nota="Falta revisión de una persona isleña antes de publicar")
    R["cor_ivy_corte"]["en"]="…and that night, the whole sea was—"
    for n in (1,2,3):
        d=dur(SND/f"cor_mama_{n}_es.mp3"); R[f"cor_mama_{n}"]={"who":"Mamá","es":"Mijo… vení, ya está la comida. Se te va a enfriar.","en":"Honey… come on, food's ready. It's gonna get cold.","dur_es":d,"dur_en":d,"lengua":"español catracho","borrador":True,"nota":"Opción de voz; la elige la usuaria"}
    return R
def mamas():
    M=TMP/"mama"; X=[recorta(leer(M/"amparo_0.mp3"))]
    for i in (1,2):
        w=[q for q in json.loads((M/f"d{i}.json").read_text())["words"] if q["text"].strip()]; f=[q["end"] for q in w if q["text"].lower().startswith("enfriar")][0]; X.append(recorta(leer(M/f"d{i}.mp3")[:int((f+.18)*SR)]))
    for n,x in enumerate(X,1):
        escribir(nivela(fundido(x),-18,.82),SND/f"cor_mama_{n}_es.mp3",64); shutil.copy(SND/f"cor_mama_{n}_es.mp3",SND/f"cor_mama_{n}_en.mp3")
if __name__=="__main__":
    mamas(); p=sys.argv[1] if len(sys.argv)>1 else ""
    for w in "CGIJ": ref(w)
    with cf.ThreadPoolExecutor(5) as e:
        for r in e.map(hacer,[(i,l) for i in L if i.startswith(p) for l in (("en",) if isinstance(L[i][1],str) else ("es","en"))]): print(r,flush=True)
