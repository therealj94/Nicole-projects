"""Genera y pule los efectos.  uso: efectos.py [id ...]"""
from comun import *; import concurrent.futures as cf
K=", high quality cinematic game sound effect, clean, no music, no voice"
# id: (prompt, segundos de generación, máximo final, pico, graves dB, bucle)
F={
"moneda":("Single bright gold coin pickup, short sparkling two-note metallic chime",.8,.55,.55,0,0),
"jade":("Magical jade crystal gem collected, warm glassy shimmering chime with soft sparkle tail",1.6,1.4,.6,0,0),
"salto":("Cartoon character light jump, quick soft airy whoosh with feather flutter",.7,.5,.5,0,0),
"aterriza":("Soft landing on wooden dock planks, small thump, light",.7,.45,.6,2,0),
"desliza":("Quick slide on wooden boards and sand, short swish",1.0,.8,.5,0,0),
"aleteo":("Large parrot wings flapping three times, soft feathery whoosh",1.2,1.0,.55,2,0),
"remo":("Single canoe paddle stroke in water, gentle splash and swirl",1.2,1.0,.5,0,0),
"olas_loop":("Calm tropical Caribbean ocean waves and gentle water lapping, steady ambience",12,8,.35,0,1),
"viento_loop":("Strong steady airy wind while flying high, smooth ambience, no whistles",12,8,.35,0,1),
"selva_loop":("Tropical rainforest ambience, distant birds, soft insects, calm river, steady",12,8,.35,0,1),
"trueno":("Distant deep rolling thunder, warm low rumble, not scary",4,3.5,.7,3,0),
"rayo":("Lightning bolt strike, bright electric crack followed by round deep boom, cinematic",2.5,2.2,.75,3,0),
"cohete_sube":("Single firework rocket launching and rising with a playful whistle, no explosion",1.5,1.4,.5,0,0),
"cohete_revienta":("Single firework bursting in the sky, warm pop and long crackling sparkles",2.5,2.3,.7,3,0),
"explosion":("Huge cinematic fireworks warehouse explosion, deep clean bass boom, then colorful crackles and debris",4,3.6,.85,4,0),
"bum_grave":("Deep cinematic sub bass impact boom, clean, round, long tail",2.5,2.3,.85,3,0),
"tiburon_salta":("Gigantic shark breaching out of the ocean in slow motion, massive wall of water erupting, heavy water mass, deep whoosh overhead, cascading spray",4.5,4.2,.85,4,0),
"chapuzon":("Very big body splash falling into the sea, deep plunge, bubbles and droplets",2.5,2.2,.75,3,0),
"vaca":("Funny cow mooing once, friendly cartoon",1.6,1.5,.6,0,0),
"claxon":("Old colorful bus horn, two short funny honks",1.2,1.0,.5,0,0),
"perro":("Small friendly dog barking twice, playful",1.0,.9,.55,0,0),
"cangrejos":("Many little crabs scuttling and clicking claws quickly on sand, comic",1.6,1.4,.5,0,0),
"pelicano":("Pelican squawk once with wing flap, comic",1.3,1.2,.55,0,0),
"choque":("Cartoon crash into wooden crates, soft bonk and wooden clatter, funny, not violent",1.2,1.1,.7,2,0),
"roce":("Very fast near miss whoosh passing by the ear",.7,.55,.6,0,0),
"poder":("Power-up collected, magical rising shimmer with warm energetic swell",1.4,1.3,.6,0,0),
"slowmo_in":("Cinematic time slowing down, deep descending whoosh, pitch dropping into a low airy hum",1.6,1.5,.75,3,0),
"slowmo_out":("Cinematic time speeding back up, rising reverse whoosh ending in a soft punch",1.2,1.1,.75,2,0),
"corazon":("Magical glowing heart crystal, warm ethereal swell with soft bells and gentle shimmer",3,2.8,.6,0,0),
"latido":("Single warm deep heartbeat, lub dub, soft and round",1.0,.9,.75,2,0),
"estrella":("Golden star awarded, triumphant bright ding with sparkle burst",1.4,1.3,.6,0,0),
"victoria":("Short joyful victory fanfare with marimba, guitar strum and hand drums, tropical",4,3.8,.7,0,0),
"derrota":("Short gentle funny fail sting, marimba notes going down, soft and friendly",2.2,2.0,.6,0,0),
"chatarra_loop":("Funny homemade junk vehicle engine putt-putt running steadily, ceiling fan whirring, pots and pans rattling rhythmically",10,6,.45,2,1),
"madera_cruje":("Old wooden dock plank creaking under weight, single slow creak",1.4,1.2,.55,0,0),
"salpica":("Medium object falling in water, one plop with short splash and droplets",1.2,1.1,.6,0,0),
# --- Oak Ridge: surf y vuelo ---
"tabla_loop":("Wooden surfboard gliding slowly over calm lagoon water, soft continuous water hiss and tiny ripples, steady",12,8,.35,0,1),
"tabla_rapida_loop":("Wooden surfboard planing very fast over water, rushing spray and foam, continuous powerful water rush, steady",12,8,.45,2,1),
"giro":("Hard surf carve turn, board edge slicing water and throwing a wide fan of spray",1.5,1.4,.6,1,0),
"salpicon_grande":("Huge splash landing in the sea from great height, deep plunge, tall column of water, rain of droplets falling after",3.5,3.3,.85,4,0),
"despegue":("Launching off a wave into the air, water spray ripping away then big rising airy whoosh opening into the sky",2.4,2.2,.75,3,0),
"planeo_suave_loop":("Gentle high altitude air while gliding slowly, soft warm breeze, steady, no whistle",12,8,.35,0,1),
"planeo_rapido_loop":("Fast gliding dive wind rushing past ears, strong deep air rush, steady, no whistle",12,8,.45,2,1),
"alas_abre":("Large bird wings snapping open like a sail catching wind, feathers rustling, one deep soft whump",1.0,.9,.65,3,0),
"alas_bate":("Single powerful slow wing beat of a very large bird, deep feathery whoosh",.9,.7,.6,2,0),
"techo_lamina_loop":("Wooden board sliding fast over corrugated tin metal roof, rhythmic ridges rattle, steady",8,4,.45,1,1),
"techo_golpe":("Wooden board landing on a corrugated tin roof, resonant metal bang, playful",1.2,1.1,.65,2,0),
"muelle_loop":("Wooden board sliding fast over wooden dock planks, rhythmic clacking of planks, steady",8,4,.45,1,1),
"muelle_golpe":("Wooden board landing on wooden dock planks, hollow thump, small creak",1.0,.9,.65,2,0),
"roce_agua":("Wingtip skimming the water surface, light quick spray ripple",1.0,.9,.5,0,0),
"manglar_loop":("Inside a dark mangrove tunnel over water, echoing water drips, soft insects, small ripples under roots, cool reverberant space, steady",15,11,.4,0,1),
"tunel_sale":("Bursting out of a dark tunnel into wide open sea, muffled air opening into bright airy whoosh",2,1.8,.7,2,0),
"pueblo_loop":("Distant small island fishing village over the water at dawn, faint far away dishes and hammering, a rooster far away, small boat engine far, gentle water under houses, no speech",15,11,.35,0,1),
"gaviotas":("Three seagull calls passing overhead, open sea, distant and natural",2.4,2.2,.5,0,0),
"pelicano_vuela":("Big pelican taking off from the water, heavy wing flaps and feet slapping water",2.2,2.0,.55,1,0),
"garza":("Heron startled in mangrove, one short croak and soft wing flaps",1.6,1.5,.5,0,0),
"lancha_pasa":("Small wooden motor boat passing by from left to right, soft outboard motor, wake splash",4,3.6,.5,0,0),
# --- Oak Ridge V3: explosiones, peligros, color y cacao ---
"explosion_barriles":("Old wooden dock with air barrels bursting apart, huge clean cinematic boom, barrels popping, wood splintering, planks and water raining down after",4,3.8,.85,4,0),
"madera_cae":("Wooden planks and boards falling and splashing in water, clattering",2.4,2.2,.65,1,0),
"gas_burbuja":("Swamp gas bubbles rising and popping in thick mud, gloopy, comic",2.2,2.0,.55,1,0),
"gas_puf":("Big comic magical swamp gas poof, deep soft whump with fizzing green smoke cloud",2,1.8,.75,3,0),
"cohetes_cielo":("Many festival fireworks launching and bursting one after another high in the sky, warm booms, whistles and long crackles",6,5.8,.8,3,0),
"columna_agua":("Tall water column erupting from the sea, deep underwater thump then big geyser spray and falling water",2.8,2.6,.8,4,0),
"remolino_loop":("Large sea whirlpool swirling, deep spinning water roar with gurgles, steady",12,7,.45,2,1),
"corriente_loop":("Strong river current rushing past wooden posts, steady water rush",10,7,.4,1,1),
"tronco_rueda":("Huge heavy log rolling down and splashing into water, deep wooden rumble",2.8,2.6,.75,3,0),
"rafaga":("Sudden strong gust of wind sweeping past, deep airy whoosh, no whistle",2.2,2.0,.65,2,0),
"rayo_mastil":("Lightning striking a wooden ship mast, bright electric crack, wood splitting, deep round thunder tail",3,2.8,.8,3,0),
"puente_cierra":("Old wooden drawbridge lowering, chains rattling, heavy wooden slam",2.6,2.4,.7,2,0),
"red_cae":("Heavy wet fishing net falling through the air and landing on water, ropes and small weights",1.5,1.4,.6,1,0),
"chatarra_desarma":("Funny homemade machine falling apart piece by piece, springs, pots, bolts and boards bouncing, last hubcap wobbling to rest",5,4.8,.7,1,0),
"olla_flota":("Someone landing seated in a big metal pot floating on water, comic clang, splash and wobble",1.8,1.6,.65,1,0),
"color_vuelve":("Magical wave of color sweeping outward over a whole town, deep warm whoosh blooming into bright glittering bells and airy choir-like shimmer",4.5,4.3,.8,2,0),
"pueblo_apaga":("Town losing its light, soft descending magical power down, lamps switching off one after another, fading into hollow quiet air",3.5,3.3,.6,2,0),
"turbo":("Speed boost burst, punchy airy ignition whoosh with water spray and rising energy",1.8,1.6,.75,3,0),
"cacao_brilla":("Rare hidden golden treasure glowing nearby, soft warm magical twinkle, inviting",1.8,1.7,.5,0,0),
"cacao_halla":("Rare golden cacao pod found, woody crack opening into a rich warm magical chime flourish with marimba sparkle",2.4,2.3,.7,0,0),
# --- El manglar de los piratas ---
"pirata_manglar_loop":("Deep hidden mangrove jungle, slow water drips echoing, frogs and insects, distant bird calls, still water, mysterious calm, steady",15,11,.4,0,1),
"lianas":("Pushing through a thick curtain of hanging vines and wet leaves, rustling swish",1.4,1.3,.55,0,0),
"casco_cruje":("Old sunken wooden ship hull creaking and groaning slowly, deep timber",3.5,3.3,.6,2,0),
"cuerda_cruje":("Old thick ship rope stretching and creaking under weight, wooden pulley squeak",2.2,2.0,.5,0,0),
"barco_desploma":("Old wooden shipwreck collapsing, deep timber cracks, deck boards breaking one after another, water rushing",4.5,4.3,.8,3,0),
"fogata_loop":("Small campfire crackling gently, warm and cozy, steady",10,7,.4,0,1),
"cofre_abre":("Old wooden treasure chest unlatching and creaking open, then a soft magical shimmer",2.6,2.4,.6,0,0),
"olla":("Metal cooking pot falling on wood and bouncing, comic clang and wobble",1.4,1.3,.6,0,0),
}
# sonoridad objetivo por efecto (LUFS); lo que no está usa -19
N={"tabla_rapida_loop":-21,"explosion_barriles":-13,"cohetes_cielo":-16,"columna_agua":-14,"rayo_mastil":-15,"color_vuelve":-15,"turbo":-16,"barco_desploma":-15,"gas_puf":-16,"tronco_rueda":-16,"puente_cierra":-17,"chatarra_desarma":-17,"rafaga":-18,"cacao_halla":-17,"cacao_brilla":-23,"remolino_loop":-22,"casco_cruje":-20,"cuerda_cruje":-23,"lianas":-21,"planeo_rapido_loop":-21,"tabla_loop":-26,"planeo_suave_loop":-26,"giro":-18,"salpicon_grande":-14,"despegue":-15,"alas_abre":-18,"alas_bate":-20,"techo_golpe":-18,"muelle_golpe":-18,"roce_agua":-23,"tunel_sale":-17,"gaviotas":-24,"garza":-23,"pelicano_vuela":-20,"lancha_pasa":-22,"madera_cruje":-22,"salpica":-19,"moneda":-21,"salto":-23,"aterriza":-22,"desliza":-23,"aleteo":-23,"remo":-23,"cangrejos":-22,"roce":-20,"explosion":-13,"bum_grave":-14,"tiburon_salta":-13,"rayo":-15,"cohete_revienta":-18,"chapuzon":-16,"trueno":-18,"choque":-17,"slowmo_in":-16,"slowmo_out":-16,"victoria":-16,"vaca":-18,"cohete_sube":-20}
# umbral de recorte: los que responden a un toque arrancan de inmediato
U={k:-20 for k in ("explosion_barriles","gas_puf","rayo_mastil","turbo","olla_flota","cacao_halla","moneda","salto","choque","roce","olla","explosion","rayo","bum_grave","perro","chapuzon","aterriza","vaca","jade","salpica","giro","salpicon_grande","alas_abre","techo_golpe","muelle_golpe","roce_agua")}
ARM={"explosion_barriles":.5,"gas_puf":.4,"columna_agua":.4,"rayo_mastil":.35,"tronco_rueda":.4,"turbo":.4,"rafaga":.3,"barco_desploma":.3,"color_vuelve":.25,"alas_bate":.6,"tunel_sale":.5,"salpicon_grande":.4,"despegue":.35,"alas_abre":.3,"explosion":.55,"bum_grave":.5,"tiburon_salta":.35,"slowmo_in":.6,"slowmo_out":.6,"latido":.8,"trueno":.45,"salto":.2}
def mezcla(x,y,t,g):
    a=int(t*SR); z=np.zeros(max(len(x),a+len(y))); z[:len(x)]+=x/np.abs(x).max(); z[a:a+len(y)]+=y/np.abs(y).max()*g; return z
def bucle(x,cruce=.6):
    """Funde el final sobre el principio con igual potencia: empalme exacto."""
    c=int(cruce*SR); t=np.linspace(0,np.pi/2,c); n=len(x)-c; y=x[:n].copy(); y[:c]=x[:c]*np.sin(t)+x[n:]*np.cos(t); return y
def graves(x,db,fc=110):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); g=10**(db/20)
    X*=(1+(g-1)/(1+(f/fc)**4))*(f**4/(f**4+28**4))   # realce suave y corte por debajo de 28 Hz
    return np.fft.irfft(X,len(x))
def envio(o,d): (SND/"fx").mkdir(parents=True,exist_ok=True)
def hacer(i):
    p,s,mx,pk,g,lp=F[i]; o=TMP/f"fx/{i}.mp3"
    if not o.exists(): el("sfx",(p+K)[:445],"-o",o,"--dur",max(.5,s),*(["--loop"] if lp else []))
    x=leer(o); x=x-x.mean()
    if lp:
        x=graves(x,g); x=x[int(.3*SR):int((.3+mx+.6)*SR)] if len(x)>(mx+1.2)*SR else x; x=bucle(x)
        x=nivela(x,N.get(i,-24),pk)
    else:
        x=graves(recorta(x,U.get(i,-42),.004,.1,-46),g)
        if i in ARM:   # armónicos de los graves: que el golpe también se sienta en el parlante de un teléfono
            X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); B=np.fft.irfft(X/(1+(f/160)**6),len(x)); A=x-B
            h=np.tanh(B/np.abs(B).max()*4); H=np.fft.rfft(h); H*=(f/200)**4/(1+(f/200)**4)/(1+(f/900)**2); h=np.fft.irfft(H,len(x))
            rb=np.sqrt((B**2).mean()); x=.62*B+A*1.5+h*rb*ARM[i]/max(1e-9,np.sqrt((h**2).mean()))
        if i=="explosion": x=mezcla(x,recorta(leer(TMP/"fx/cohete_revienta.mp3"),-30,.004,.1,-50),.12,.35)
        x=x[:int(mx*SR)]; x=fundido(x,.002,min(.35,mx*.3)); x=x/np.abs(x).max()
        x=nivela(x,N.get(i,-19),pk)
    escribir(con_margen(x) if lp else x,SND/f"fx/{i}.mp3",64)
    b=np.abs(np.fft.rfft(x))**2; f=np.fft.rfftfreq(len(x),1/SR)
    return i,round(len(x)/SR,2),"LUFS",lufs(x),"graves%",round(100*b[f<150].sum()/b.sum()),"tel dB",round(10*np.log10(b[f>300].sum()/b.sum()),1),"ataque ms",int(np.argmax(np.abs(x))/SR*1000)
def combos():
    """Cinco notas de marimba que suben (pentatónica), sintetizadas para que afinen entre sí."""
    for n,m in enumerate([72,74,76,79,84],1):
        t=np.arange(int(.55*SR))/SR; y=0
        for k,(nota,ini) in enumerate([(m,0),(m+7 if n<5 else m+12,.07)]):
            f=440*2**((nota-69)/12); u=np.maximum(0,t-ini); on=(t>=ini)
            y=y+on*(np.sin(2*np.pi*f*u)*np.exp(-u*9)+.35*np.sin(2*np.pi*3.93*f*u)*np.exp(-u*26)+.12*np.sin(2*np.pi*9.2*f*u)*np.exp(-u*60))*(1-np.exp(-u*1500))
        y=fundido(y,.001,.08); escribir(y*(.55+.03*n)/np.abs(y).max(),SND/f"fx/combo_{n}.mp3",64)
def latidos():
    """latido_loop: 1 latido por segundo; el motor lo acelera con playbackRate según el peligro"""
    y=np.zeros(4*SR)
    for b in range(4):
        for ini,a,f in ((.05,1,62),(.31,.7,54)):
            t=np.arange(int(.32*SR))/SR; g=a*(1-np.exp(-t*220))*np.exp(-t*13)*(np.sin(2*np.pi*f*t*(1+.5*np.exp(-t*30)))+.45*np.sin(2*np.pi*3*f*t)+.25*np.sin(2*np.pi*5*f*t)); k=int((b+ini)*SR); y[k:k+len(g)]+=g
    escribir(con_margen(nivela(y,-20,.75)),SND/"fx/latido_loop.mp3",64)
if __name__=="__main__":
    q=sys.argv[1:] or list(F)
    with cf.ThreadPoolExecutor(4) as e:
        for r in e.map(hacer,q): print(*r,flush=True)
    combos(); latidos()
    B=[k for k in F if F[k][5]]+['latido_loop']
    V=json.loads((SND/"fx.json").read_text()); FC=set(json.loads((PAG/"ruta/copan/audio/fx.json").read_text()))   # los de Copán traen sus propios datos
    J={p.stem:V[p.stem] if p.stem in FC and p.stem in V else ({"dur":round(len(leer(p))/SR-2*MARGEN,5),"loop":True,"loop_start":MARGEN,"loop_end":round(len(leer(p))/SR-MARGEN,5)} if p.stem in B else {"dur":dur(p),"loop":False}) for p in sorted((SND/"fx").glob("*.mp3"))}
    (SND/"fx.json").write_text(json.dumps(J,ensure_ascii=False,indent=1))
