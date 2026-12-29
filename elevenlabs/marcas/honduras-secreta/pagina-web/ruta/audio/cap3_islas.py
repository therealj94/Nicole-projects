"""Voces de La Mosquitia (mos_*) y de las cinemáticas de Islas (isl_*). uso: cap3_islas.py [prefijo ...]
Apawsa, Dulce, abuelo Fermín, Yeyo y Samuel: voz y tono aprobados en series-2027 (REGLAS_PERSONAJES_Y_ESTILO.md, VOCES.md, wanaragua). Nely, Nora y Mr. Wes: nuevas, por aprobar.
Samuel: su voz de catálogo (Ricky Morales, tono +26 % en inglés), NO el clon del niño: ese permiso se dio para Rutas Secretas, no para el juego.
Nada en miskito ni en garífuna: la frase del papá de Nely y la del abuelo Fermín quedan vacías para una persona hablante."""
import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"copan/audio"))
import grabar_copan as K, guion_copan as GU; from comun import *; import concurrent.futures as cf, difflib, shutil, huella as hu; from voces import C,G,norm
D=TMP/"cap3"; D.mkdir(exist_ok=True); W=PAG.parent/"series-2027/wanaragua/voces"; IS="natural Caribbean island accent"
# quién: voz, tono, tempo, dirección base, referencia de timbre, isleño (suena en inglés en los dos idiomas)
VZ={"Colmillín":(C,1,1,"",None,0),"Don Guazalo":(G,1,1,"deep raspy low voice",None,0),
"Apawsa":("WOY6pnQ1WCg0mrOZ54lM",1.06,1.15,"slightly hoarse, proud",("Me llamo Apawsa. Llevo años esperando a alguien con ese mapa.",),0),
"Dulce":("xYrwTY3IRh6VBodoZUNN",1.08,1,"young girl",("Aquí los animales casi nunca han visto personas.",),0),
"Yeyo":("H2VB6CdqpxIvCmfeEgjO",1.12,1.04,"young boy",[W/"w04.wav",W/"w05a.wav"],0),"Abuelo Fermín":("YExhVa4bZONzeingloMX",1,1,"warm old man",[W/"w07b.wav",W/"w08a.wav"],0),
"Samuel":("NcsYuFDomtPipTwqZ4Dc",1.26,1,"twelve year old boy, light youthful voice, "+IS,sorted((PAG.parent/"series-2027/rutas-secretas/ep1-arrecife-roatan/parte3/voces/v2").glob("*_samuel_en.wav")),1),
"Nely":("w5PKY7huSJMqJYezgUtI",1.06,1,"little girl, natural and simple",("Es de mi papá. Así avisaba que ya iba llegando.",),0),
"Capitana Nora":("Mixqa5Edc5YiKtR1Z6NG",1,1,"fifty year old boat captain, "+IS,[D/"cas_nora_sheila_0.mp3"],1),"Mr. Wes":("SpRW2POSc7NSHo2Dtnex",1,1,"old man in his seventies, quiet, slow, "+IS,[D/"cas_wes_damion_0.mp3"],1),
"Miss Ivy":("Q9Vh1SycNbxygVIup9vI",1,1,"warm elderly grandmother, unhurried, "+IS,[SND/"cor_ivy_1_en.mp3",SND/"isla_gracias_en.mp3"],1)}
M=[[c.strip() for c in r.split("|")] for r in """
mos_prologo_0|Colmillín|quiet storyteller, serious|2.6|Un día, su papá se fue a trabajar lejos.|One day, her dad went away to work.
mos_prologo_1|Nely|hurt, upset, covering her ears|3.5|Callate, Apawsa. Esa voz no es tuya.|Hush, Apawsa. That voice isn't yours.
mos_prologo_2|Nely|shouting to the sky, sorry, voice breaking|2.8|¡Apawsa… no era en serio!|Apawsa… I didn't mean it!
mos_prologo_3|Colmillín|quiet storyteller, serious|4|Donde alguien deja de repetir, entra el Olvido.|Where someone stops repeating, the Forgetting gets in.
mos_encuentro_1|Dulce|worried, soft|2|Se le están apagando las plumas.|His feathers are fading.
mos_encuentro_2|Colmillín|alarmed, affectionate|1.8|¡Primo! ¿Qué te pasó?|Cousin! What happened to you?
mos_encuentro_3|Don Guazalo|quiet, respectful, it hurts him|5.2|Ahí adentro hay un papá. Y si a este se le olvida, no queda quién lo repita.|There's a dad in there. And if this one forgets him, there's no one left to repeat him.
mos_encuentro_6|Dulce|surprised, talking fast, low voice|2.6|Y el tercer pedazo del Corazón… lo anda él.|And the third piece of the Heart… he's carrying it.
mos_encuentro_4|Dulce|decided|1.8|La casa de Nely está río abajo.|Nely's house is downriver.
mos_encuentro_5|Colmillín|excited, setting off|1.5|Entonces, ¡río abajo!|Downriver, then!
mos_capitan_1|Don Guazalo|pompous, self-important|1.2|Yo capitaneo.|I'm the captain.
mos_capitan_2|Dulce|dry, deadpan, brisk|1.8|Señor… vamos amarrados.|Sir… we're still tied up.
mos_capitan_3|Apawsa|proud, a little embarrassed|3|No puedo evitarlo. Así se baja este río.|Can't help it. That's how you ride this river.
mos_olla_1|Don Guazalo|very fast heroic shout, urgent, ridiculous|1.6|¡La olla de mi mamá SÍ!|Use my mama's POT!
mos_olla_2|Colmillín|puzzled|1.8|¿Y la olla no era sagrada?|Wasn't that pot sacred?
mos_olla_3|Don Guazalo|very quiet, tender, hugging it|0.9|Por eso.|That's why.
mos_piedras_1|Dulce|whispers, respectful|2.8|Aquí se pasa calladito. Y no se toca.|We pass quietly here. And we don't touch.
mos_piedras_2|Apawsa|whispers, amazed|2|Mirá… se repite.|Look… it repeats.
mos_muerto_1|Dulce|calm, amused|1.5|Ya se le va a pasar.|He'll get over it.
mos_muerto_2|Don Guazalo|mumbling through clenched teeth, very quiet, comic|1.5|Sigo desmayado.|Still fainted.
mos_miedo_1|Apawsa|confessing, fragile, quiet|2.3|¿Y si un día la repito mal?|What if one day I repeat it wrong?
mos_miedo_2|Colmillín|starts confident, trails off|2|Mi abuela decía…|My grandma used to say…
mos_miedo_3|Colmillín|sad little chuckle, resigned, quiet|1.4|…Algo decía.|…She said something.
mos_miedo_4|Apawsa|soft, gentle|0.7|¿Ves?|See?
mos_miedo_5|Colmillín|warm, tender, quiet|2.6|Pero me acuerdo de cómo me lo decía.|But I remember how she said it to me.
mos_silencio_1|Colmillín|quiet, intimate, encouraging|4|Vos también lo venís oyendo desde arriba. Hacelo.|You've been hearing it all the way down too. You do it.
mos_contesta_1|Nely|confused, quiet|2.3|Ese silbido no es de Apawsa.|That whistle isn't Apawsa's.
mos_contesta_2|Nely|voice breaking, smiling, moved|4|Es de mi papá. Así avisaba que ya iba llegando.|It's my dad's. That's how he told us he was almost home.
mos_voz_1|Nely|between laughing and crying, quiet|1|Otra vez.|Again.
mos_voz_2|Nely|whispers, at peace, smiling|1|Otra vez.|Again.
mos_voz_3|Don Guazalo|moved, hiding it, quiet|5|Yo tuve que andar una olla toda la vida pa' acordarme. Vos tenés una lora.|I had to lug a pot around my whole life to remember. You've got a parrot.
mos_voz_4|Apawsa|dignified, dry|0.9|Guacamaya.|Macaw.
mos_color_1|Nely|whispering close, sincere, tender|4|Perdoname. No era que no quería oírla. Era que sí.|I'm sorry. It wasn't that I didn't want to hear it. It's that I did.
mos_color_2|Apawsa|tender, proud|1.8|Mañana a la misma hora.|Same time tomorrow.
mos_tercero_1|Apawsa|shouting, bossy, rushed|1.8|¡Quitate, que no hay tiempo!|Move! There's no time!
mos_tercero_2|Nely|affectionate, smiling|1.6|Ya sos pana.|You're pana now.
mos_enlace_1|Colmillín|uneasy, quiet|2.2|Eso no era el final de la canción.|That wasn't the end of the song.
mos_pierde_1|Colmillín|tender, encouraging|2.2|Respirá, primo. Otra vez.|Breathe, cousin. Again.""".strip().splitlines()]
T={r[0]:(r[1],r[2],float(r[3]),r[4],r[5]) for r in M}
DI=dict(r.split("|") for r in """
isl_olla_1|shy, searching for the words, low
isl_olla_2|fond, one eyebrow up
isl_olla_3|dry, teasing
isl_olla_4|tender, small pause before the end
isl_we_entra_1|alarmed, shouting
isl_we_entra_2|puzzled, innocent
isl_we_entra_3|lowering his voice, respectful
isl_we_entra_4|quiet wonder, then worried
isl_we_entra_5|determined
isl_we_mision_1|cheerful, in a hurry
isl_we_cierra_1|full of wonder, almost a secret
isl_we_cierra_2|soft, smiling
isl_we_cierra_3|proud, then doubtful
isl_gu_entra_1|curious, quiet
isl_gu_entra_2|curt
isl_gu_entra_3|tired, holding it in
isl_gu_entra_4|very quiet, gentle
isl_gu_entra_5|barely a voice
isl_gu_mision_1|flying, thrilled
isl_gu_cierra_1|serene, pause after the first sentence
isl_gu_cierra_2|dry humor
isl_gu_cierra_3|pause, sincere, low
isl_pg_entra_1|telling it with love
isl_pg_entra_2|worried
isl_pg_entra_3|tired, no reproach
isl_pg_entra_4|simple, firm, quiet
isl_pg_mision_1|hushed, as if in the mist
isl_pg_cierra_1|telling a bedtime story, voice left open, unfinished
isl_pg_cierra_2|hungry for the story
isl_pg_cierra_3|mischievous, smiling
isl_pg_cierra_4|desperate, comic
isl_ut_entra_1|cheerful, proud
isl_ut_entra_2|curious
isl_ut_entra_3|playful mystery
isl_ut_entra_4|voice fading, sad
isl_ut_entra_5|encouraging
isl_ut_mision_1|hushed, careful
isl_ut_cierra_1|recognizing him, voice trembling slightly, long pause
isl_ut_cierra_2|soft
isl_ut_cierra_3|smiling, gentle
isl_mesa_1|calling everyone to the table, happy loud warm shout, singsong
isl_mesa_2|very soft, tender
isl_mesa_3|holding back tears, tiny joke, quiet""".strip().splitlines())
for r in json.loads((PAG/"ruta/islas/cine/voces_islas.json").read_text()): T[r["id"]]=(r["quien"],DI[r["id"]],float(r["max_s"]),r["es"],r["en"])
QUEDO={"mos_olla_3":-20,"mos_encuentro_6":-19,"mos_piedras_1":-20,"mos_piedras_2":-20,"mos_muerto_2":-20,"mos_miedo_1":-19,"mos_miedo_3":-19,"mos_miedo_4":-19,"mos_miedo_5":-18,"mos_voz_1":-19,"mos_voz_2":-21,"mos_voz_3":-18,"mos_color_1":-19,"mos_contesta_1":-18,"mos_encuentro_3":-18,"isl_gu_entra_5":-20,"isl_gu_entra_4":-19,"isl_gu_cierra_3":-19,"isl_mesa_2":-19,"isl_mesa_3":-19,"isl_ut_entra_4":-19,"isl_ut_cierra_1":-18,"isl_we_cierra_1":-18}
ACENTO={"tercer pedazo del Corazón… lo":"tercer pedazo del Corazón, lo","piece of the Heart… he":"piece of the Heart, he","no es de Apawsa":"no es… de Apáusa","Señor… vamos":"Señor, vamos","Sir… we":"Sir, we","Pues agarrá el":"Pues, agarrá… el","Callate":"Calláte","Perdoname":"Perdonáme","Hacelo":"Hacélo","contalo":"contálo","soltalas":"soltálas","Traeme":"Traéme","1797":"mil setecientos noventa y siete","el 12 de":"el doce de","SÍ!":"sí!","POT!":"pot!"}
K.NU["es"].update({"1797":"mil setecientos noventa y siete","12 ":"doce "}); K.NU["en"].update({"1797":"seventeen ninety seven","12th":"twelfth","'98":"ninety eight","98":"ninety eight","3 ":"three "})
TONO={"Samuel":175,"Apawsa":285,"Nely":315,"Dulce":225}   # para que un personaje no cambie de altura entre frases
def dicho(t):
    t=GU.dicho(t)
    for a,b in ACENTO.items(): t=t.replace(a,b)
    return t.replace("mil setecientos noventa y siete","seventeen ninety-seven") if "April" in t else t
def tuerce(o,q):
    _,p,s,*_=VZ[q]
    if p==1 and s==1: return o
    w=o.with_suffix(".wav")
    if not w.exists(): subprocess.run(["ffmpeg","-y","-v","error","-i",o,"-af",f"rubberband=pitch={p}:tempo={s}","-ar",str(SR),"-ac","1",w],check=True)
    return w
def ref(q):
    if q in("Colmillín","Don Guazalo"): return K.centro(q[0])if q[0]=="C" else K.centro("G")
    r=VZ[q][4]
    if isinstance(r,tuple):
        X=[]
        for n in range(2):
            o=D/f"ref_{q}_{n}.mp3"
            if not o.exists(): el("tts",r[0],"-o",o,"--voice",VZ[q][0],"--stability",1. if n else .5)
            X.append(leer(tuerce(o,q)))
        return hu.huella(np.concatenate(X))
    return hu.huella(np.concatenate([leer(f) for f in r]))
REF={}
def toma(i,l,n):
    q,d,mx,es,en=T[i]; t=es if l=="es" else en; imita=i=="mos_tercero_1"; v="Don Guazalo" if imita else q; o=D/f"{i}_{l}_{n}.mp3"
    if not o.exists(): el("tts",f"[{', '.join(z for z in (VZ[v][3],d) if z)}] {dicho(t)}","-o",o,"--voice",VZ[v][0],"--model","eleven_v4" if n%2 and v!="Don Guazalo" else "eleven_v3","--lang",l,"--stability",(.5,.5,0.,1.)[n%4])
    P=[o]
    if v=="Don Guazalo":
        c=D/f"{i}_{l}_{n}_vc.mp3"
        if not c.exists(): el("vc",o,"-o",c,"--voice",G,"--stability",.75,"--similarity",1,"--style",0,"--no-isolate")
        P.append(c)
    R=[]
    for z in P:
        tr=Path(f"{z}.txt")
        if not tr.exists(): el("stt",z,"-o",tr,"--lang",l)
        x=recorta(leer(tuerce(z,v))); dd=len(x)/SR; s=difflib.SequenceMatcher(None,norm(K.letras(tr.read_text(),l)),norm(K.letras(t.replace("Apawsa","Apausa"),l))).ratio(); h=hu.pareja(hu.huella(x),REF[v]); f=hu.tono(x)
        R.append(dict(x=x,s=s,h=h,f=f,d=dd,n=z.stem[-5:],t=" ".join(re.sub(r"\d\d:\d\d:\d\d,\d+ -->.*|\[speaker_\d\]","",tr.read_text()).split()[1:]),nota=h-3*max(0,.95-s)-.8*max(0,dd/mx-1)-(max(0,f-165)/300 if v=="Don Guazalo" else 0)-(.6*abs(np.log2(f/TONO[v])) if v in TONO and f>0 else 0)))
    return R
def loro(x):
    """la voz de Don Guazalo sacada por una guacamaya: más aguda, nasal y con aspereza"""
    b=subprocess.run(["ffmpeg","-v","error","-f","f32le","-ac","1","-ar",str(SR),"-i","-","-af","rubberband=pitch=1.42:formant=preserved,highpass=f=380,equalizer=f=1700:width_type=q:w=1.1:g=7,lowpass=f=6500","-f","f32le","-"],input=x.astype(np.float32).tobytes(),capture_output=True,check=True).stdout
    y=np.frombuffer(b,np.float32).astype(float); t=np.arange(len(y))/SR; y=y/np.abs(y).max(); return np.tanh(2.2*y*(1+.28*np.sin(2*np.pi*46*t)))
def aprieta(x,mx=.14):
    """recorta pausas internas largas"""
    w=int(.01*SR); n=len(x)//w; r=np.sqrt((x[:n*w].reshape(n,w)**2).mean(1)); q=r<r.max()*.03; o=[]; i=0; k=int(mx/.01)
    while i<n:
        j=i
        while j<n and q[j]==q[i]: j+=1
        if q[i] and j-i>k: h=k//2; a=x[i*w:(i+h)*w].copy(); b=x[(j-h)*w:j*w].copy(); a*=np.linspace(1,0,len(a)); b*=np.linspace(0,1,len(b)); o+=[a,b]
        else: o.append(x[i*w:j*w])
        i=j
    return np.concatenate(o)
APRIETA=("mos_contesta_1_es",)   # toma 8 fija: es donde «de Apawsa» se oye separado
def hacer(a):
    i,l=a; q,d,mx,es,en=T[i]; R=[]
    ap=f"{a[0]}_{a[1]}" in APRIETA
    for n in range(int(os.environ.get("TOMAS","8"))):
        R+=[r for r in toma(i,l,n) if not ap or n==8] or ([dict(nota=-9,s=0,d=99)] if not R else [])
        m=max(R,key=lambda r:r["nota"])
        if n>=int(os.environ.get("MIN","3")) and m["s"]>=.95 and m["d"]<=mx: break
    x=aprieta(m["x"]) if ap else m["x"]
    if i=="mos_tercero_1": x=loro(x)
    if len(x)/SR>mx:
        k=min(1.12 if ap else 1.18,len(x)/SR/mx); x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-f","f32le","-ac","1","-ar",str(SR),"-i","-","-af",f"rubberband=tempo={k:.4f}","-f","f32le","-"],input=x.astype(np.float32).tobytes(),capture_output=True,check=True).stdout,np.float32).astype(float)
    x=recorta(x); escribir(nivela(fundido(x-x.mean()),QUEDO.get(i,-16),.82),SND/f"{i}_{l}.mp3",64)
    if VZ[q][5]: shutil.copy(SND/f"{i}_en.mp3",SND/f"{i}_es.mp3")
    return "%-18s %s %-13s %-5s stt %.2f voz %.2f tono %d %.2f/%.1fs %s| %s"%(i,l,q,m["n"],m["s"],m["h"],m["f"],len(x)/SR,mx,"LARGO " if len(x)/SR>mx+.05 else "",m["t"])
if __name__=="__main__":
    P=tuple(sys.argv[1:]) or ("",); L=[i for p in P for i in T if i.startswith(p)]
    for q in {T[i][0] for i in L}|{"Don Guazalo"}: REF[q]=ref(q)
    with cf.ThreadPoolExecutor(6) as ex:
        for z in ex.map(hacer,[(i,l) for i in L for l in (("en",) if VZ[T[i][0]][5] else ("es","en"))]): print(z,flush=True)
    p=SND/"voces.json"; J=json.loads(p.read_text()); CL={"Colmillín":"C","Don Guazalo":"G"}
    for i in L:
        q,_,_,es,en=T[i]; J[i]={"who":CL.get(q,q),"es":es,"en":en,"dur_es":dur(SND/f"{i}_es.mp3"),"dur_en":dur(SND/f"{i}_en.mp3")}
        if VZ[q][5]: J[i]["lengua"]="inglés isleño (acento caribeño)"
        if q in("Nely","Capitana Nora","Mr. Wes"): J[i]["por_aprobar"]=True
    p.write_text(json.dumps(J,ensure_ascii=False,indent=1))
    A=PAG/"ruta/mosquitia/audio"; (A/"voces.json").write_text(json.dumps({i:v for i,v in J.items() if i.startswith("mos_")},ensure_ascii=False,indent=1)); print("listas",len(L))
