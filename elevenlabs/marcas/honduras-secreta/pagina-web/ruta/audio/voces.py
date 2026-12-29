"""Genera, transcribe, elige y nivela todas las voces.  uso: voces.py [prefijo ...]"""
from comun import *; import concurrent.futures as cf, difflib, unicodedata
C="5rpOswWClIYBLr0xKelj"; G=(AQUI/"voz_guazalo.txt").read_text().split()[0]
# id: (quién, es dirigido, en dirigido, duración máxima)
L={
"c1_ap_1":("C","[warm, mysterious storyteller] Dicen que Honduras tiene un corazón… [awe] y que brilla más que el sol.","[warm, mysterious storyteller] They say Honduras has a heart… [awe] and it shines brighter than the sun.",9),
"c1_ap_2":("G","[grandiose, theatrical] ¡Todo fríamente calculado! [pause] [sheepish] Ups.","[grandiose, theatrical] It's all coldly calculated! [pause] [sheepish] Oops.",6),
"c1_ap_3":("C","[panicked, shouting] ¡No, no, no! ¡El Corazón de Jade!","[panicked, shouting] No, no, no! The Heart of Jade!",5),
"c1_ri_1":("G","[mocking, laughing] ¡Alcanzame si podés, plumero con sombrero!","[mocking, laughing] Catch me if you can, you feather duster in a hat!",6),
"c1_ri_2":("C","[offended] ¿Plumero? [determined] ¡Ahora sí te pasaste, guazalo!","[offended] Feather duster?! [determined] Oh, now you've crossed the line, possum!",6),
"c1_an_1":("C","[whispers] Shhh… ahí está. Y hoy no se me escapa.","[whispers] Shhh… there he is. And today, he's not getting away.",7),
"c1_fi_1":("C","[triumphant] ¡Uno! [playful] Faltan cinco.","[triumphant] That's one! [playful] Five to go.",5),
"c1_fi_2":("G","[whispers] [serious, sad] No entendés, pajarito… yo lo estaba escondiendo.","[whispers] [serious, sad] You don't understand, little bird… I was hiding it.",9),
"c1_fi_3":("C","[uneasy, hushed] ¿Escondiendo… de quién?","[uneasy, hushed] Hiding it… from who?",5),
"m1_ini":("C","[shouting, brave] ¡Alto ahí, Don Guazalo! ¡Eso no es suyo!","[shouting, brave] Stop right there, Don Guazalo! That's not yours!",6),
"m1_fin":("C","[excited] ¡Púchica! Se fue por el mar. ¡Pasame la tabla!","[excited] Oh, come on! He took off across the sea. Somebody pass me my board!",7),
"m2_ini":("C","[confident, playful] Tres chispas de jade. En orden, y sin mojarme el sombrero.","[confident, playful] Three jade sparks. In order, and without getting my hat wet.",8),
"m2_fin":("C","[out of breath, laughing] ¿Vieron ese animalón? ¡Casi soy ceviche!","[out of breath, laughing] Did you see the size of that thing? I was almost ceviche!",7),
"m3_ini":("C","[worried] Esa tormenta no es normal. [determined] ¡Alas, no me fallen!","[worried] That is no normal storm. [determined] Wings, don't fail me now!",7),
"m3_fin":("C","[relieved, joyful] ¡Tierra! [in awe] La Mosquitia… qué cosa más linda.","[relieved, joyful] Land! [in awe] La Mosquitia… would you look at that beauty.",9),
"m4_ini":("C","[gentle, playful] Tortuguitas, síganme los buenos pasos. [cheerful] ¡Al mar!","[gentle, playful] Follow my moves, little turtles. [cheerful] To the sea!",8),
"m4_fin":("C","[cheering] ¡Todas al agua! [sniffles, touched] Creo que tengo arena en el ojo…","[cheering] Everybody made it! [sniffles, touched] I think I've got sand in my eye…",8),
"m5_ini":("C","[determined, shouting] ¡Se acabó el paseo, Don Guazalo!","[determined, shouting] The ride is over, Don Guazalo!",5),
"m5_f2":("G","[grandiose] ¡Fase dos! [hesitant] ¡Bueno… la inventé ahorita!","[grandiose] Phase two! [hesitant] Well… I just made it up!",7),
"m5_f3":("G","[panicked, dramatic] ¡La olla de mi mamá no!","[panicked, dramatic] Not my mama's cooking pot!",4),
"m5_fin":("C","[triumphant, shouting] ¡Ese pedazo vuelve a casa!","[triumphant, shouting] That piece is coming home!",5),
"tiburon":("C","[screaming in terror] ¡Púúúchicaaa… un tiburóóóón!","[screaming in terror] Hoooly smokes… a shaaaark!",3.7),
"cohetes":("C","[amazed, shouting] ¡Mi madre, qué luces!","[amazed, shouting] Oh my, look at those lights!",3.5),
"rayo":("C","[yelping] ¡Ay, mis plumas!","[yelping] Yikes, my feathers!",3),
"ola":("C","[shouting, excited] ¡Agárrense, que ahí viene!","[shouting, excited] Hold on tight, here it comes!",3.5),
"tronco":("C","[shouting] ¡Tronco va!","[shouting] Timber!",2.5),
}
R={"pelito":("C",[("[relieved] ¡Por un pelito!","[relieved] That was close!"),("[laughing] ¡Uy! ¡Casi, casi!","[laughing] Whoa! Almost!"),("[smug] ¡Ni me despeinó!","[smug] Missed me by a feather!")]),
"choque":("C",[("[yelping] ¡Ay, mi pico!","[yelping] Ow, my beak!"),("[yelping] ¡Púchica, qué golpe!","[groaning, funny] Okay, that one hurt!"),("[indignant] ¿Quién puso eso ahí?","[indignant] Who put that there?")]),
"combo":("C",[("[excited] ¡Macizo!","[excited] Smooth moves!"),("[excited] ¡Qué bárbaro, vos!","[excited] Look at me go!"),("[cocky] ¡A mí nadie me para!","[cocky] Nobody stops this bird!")]),
"iman":("C",[("[playful] ¡Vengan, moneditas!","[playful] Come here, little coins!"),("[gleeful] ¡Todo para acá!","[gleeful] Bring it all here!"),("[smug] ¡Soy irresistible!","[smug] I'm irresistible!")]),
"turbo":("C",[("[shouting] ¡Agarrate, que voy!","[shouting] Hold on tight!"),("[excited] ¡Fuego en las patas!","[excited] My feet are on fire!"),("[shouting] ¡Quítense, voy sin frenos!","[shouting, laughing] Move it! No brakes!")]),
"escudo":("C",[("[cocky] ¡Ni cosquillas me hacen!","[cocky] That tickles!"),("[brave] ¡Escudo puesto!","[brave] Shield's up!"),("[proud] ¡Duro como coco!","[proud] Tough as a coconut!")]),
"lento":("C",[("[smug] ¡Qué galán me veo!","[smug] Ooh, my best angle!"),("[impressed] ¡Hasta el tiempo me espera!","[impressed] Even time waits for me!"),("[relaxed] Tranquilos… hay tiempo.","[relaxed] Easy… plenty of time.")]),
"estrella":("C",[("[joyful] ¡Una estrella para mí!","[joyful] A star for me!"),("[proud] ¡Así brillamos, cipotes!","[proud] That's how we shine!"),("[excited] ¡Esa estrella es mía!","[excited] That star's all mine!")]),
"perder":("C",[("[warm, encouraging] ¡Dale otra vez, vos podés!","[warm, encouraging] Try again, you've got this!"),("[cheerful] ¡Casi! ¡Ya la tenés!","[cheerful] So close! One more try!"),("[encouraging] ¡Arriba! ¡Esto no se acaba!","[encouraging] Up we go! We're not done yet!")]),
"record":("C",[("[ecstatic] ¡Récord nuevo!","[ecstatic] New record!"),("[amazed] ¡Nadie había llegado tan lejos!","[amazed] Nobody's ever made it this far!"),("[ecstatic] ¡Púchica, qué recordazo!","[ecstatic] Wow, what a record!")]),
"burla":("G",[("[grandiose] ¡Soy un genio! ¡Un genio!","[grandiose] I'm a genius! A genius!"),("[mocking] ¡Comé polvo, emplumado!","[mocking] Eat my dust, feathers!"),("[mocking, laughing] ¡Qué lento, plumero!","[mocking, laughing] Too slow, feather duster!")])}
for k,(w,v) in R.items():
    for i,(a,b) in enumerate(v,1): L[f"{k}_{i}"]=(w,a,b,2.0)
limpio=lambda s: re.sub(r"\s+"," ",re.sub(r"\[[^\]]*\]","",s)).strip()
def norm(s):
    s=re.sub(r"\d\d:\d\d:\d\d,\d+ -->.*|\[[^\]]*\]","",s)
    s="".join(c for c in unicodedata.normalize("NFD",s.lower()) if c.isalnum() or c==" " or c=="\n")
    return re.sub(r"(.)\1+",r"\1"," ".join(s.split()))
def hacer(a):
    i,l=a; w,es,en,mx=L[i]; txt=es if l=="es" else en
    if l=="es": TX=limpio(txt)
    else: TX=limpio(txt)
    mejor=None
    for t in range(5):
        o=TMP/f"voz/{i}_{l}_{t}.mp3"; tr=Path(str(o)+".txt")
        if not o.exists() or not tr.exists():
            el("tts",txt,"-o",o,"--voice",C if w=="C" else G,"--lang",l); el("stt",o,"-o",tr,"--lang",l)
        s=difflib.SequenceMatcher(None,norm(tr.read_text()),norm(TX)).ratio(); x=recorta(leer(o)); d=len(x)/SR
        nota=s-max(0,d-mx)*.35
        if mejor is None or nota>mejor[0]: mejor=(nota,s,d,x,t,tr.read_text())
        if s>=.93 and d<=mx: break
    nota,s,d,x,t,tr=mejor
    if mx<d<=mx*1.22:   # aprieta un poco el ritmo sin cambiar el tono
        k=d/(mx-.03); x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-f','f32le','-ac','1','-ar',str(SR),'-i','-','-af',f'atempo={k:.4f}','-f','f32le','-'],input=x.astype(np.float32).tobytes(),capture_output=True,check=True).stdout,np.float32).astype(np.float64); d=len(x)/SR
    x=x-x.mean(); x=nivela(fundido(x),-16,.82)
    escribir(x,SND/f"{i}_{l}.mp3",64)
    return i,l,round(s,2),round(d,2),t,"" if s>=.93 and d<=mx else "REVISAR: "+" ".join(re.sub(r"\d\d:\d\d:\d\d,\d+ -->.*","",tr).split())
if __name__=="__main__":
    # Don Guazalo se graba con guazalo.py (una sola toma por idioma)
    ids=[i for i in L if L[i][0]=="C" and (not sys.argv[1:] or any(i.startswith(p) for p in sys.argv[1:]))]
    with cf.ThreadPoolExecutor(5) as e:
        for r in e.map(hacer,[(i,l) for i in ids for l in ("es","en")]): print(*r,sep=" | ",flush=True)
    vj=SND/'voces.json'; J={k:v for k,v in (json.loads(vj.read_text()) if vj.exists() else {}).items() if k.startswith(('lug_','cop_'))}
    from guion import filas,RETIRADAS
    T={**{i:(w,limpio(es),limpio(en)) for i,(w,es,en,_) in L.items()},**filas(),**{f"oak_risa_{n}":("G","(risa)","(laugh)") for n in (1,2,3)}}
    for i,(w,es,en) in T.items():
        f=[SND/f"{i}_{l}.mp3" for l in ("es","en")]
        if all(p.exists() for p in f): J[i]={"who":w,"es":es,"en":en,"dur_es":dur(f[0]),"dur_en":dur(f[1])}
    for i in RETIRADAS: J[i]['retirada']=True
    import corazon; J.update(corazon.filas_json())
    vj.write_text(json.dumps(J,ensure_ascii=False,indent=1))
