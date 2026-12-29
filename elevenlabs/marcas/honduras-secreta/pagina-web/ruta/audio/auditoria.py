"""Voces de AUDITORIA_HISTORIA.md: Oak Ridge, Copán versión 2, práctica y frases cortas de carrera. uso: auditoria.py [prefijo ...]
Los textos viven aquí; en voces.json quedan con su duración. Doña Mina y Beto suenan igual en ES y EN (en = subtítulo)."""
import sys; sys.path.insert(0,str(__import__("pathlib").Path(__file__).resolve().parents[1]/"copan/audio"))
import grabar_copan as K, grabar_familia as F, guion_copan as GU; from comun import *; import concurrent.futures as cf, huella as hu
T=[r.split("|") for r in """
cor_col_olvido|C|Eso es el Olvido. Cuando dejamos de contar nuestras historias, los lugares pierden el color.|That's the Forgetting. When we stop telling our stories, places lose their color.|[quiet, serious, tender]
cor_col_jade_1|C|Por eso existe el Corazón de Jade: guarda las voces de Honduras.|That's why there's a Heart of Jade: it keeps the voices of Honduras.|[warm, full of wonder]
cor_col_jade_2|C|Se quebró en seis pedazos… y uno está aquí, en Oak Ridge.|It broke into six pieces… and one of them is right here, in Oak Ridge.|[warm, hushed, revealing a secret]
cor_col_robo|C|¡Si se lo lleva, Oak Ridge se apaga! ¡Vamos!|If he takes it, Oak Ridge fades away! Come on!|[urgent, shouting]
cor_guaz_copan|G|Va para Copán.|It's headed for Copán.|
cor_col_copan|C|Allá hay otro pedazo.|There's another piece up there.|[decided, hopeful]
oak_regla_1|C|¡Mirá! Donde no llega la luz del jade, se va el color.|Look! Where the jade's light doesn't reach, the color goes.|[worried, amazed]
cop_v2_pro_1|B|Abuela, ¿y la letra?|Grandma, what about the words?|[curious, innocent]|-17
cop_v2_pro_2|M|Mi mamá la cantaba en ch'orti', la lengua de nosotros.|My mama used to sing it in Ch'orti', our own language.|[soft, nostalgic, proud]|-19
cop_v2_pro_3|M|A mí me daba pena que me oyeran… y dejé de hablarla.|I was embarrassed to be heard… so I stopped speaking it.|[embarrassed, low, confessing gently]|-20
cop_v2_pro_4|M|Ya se me olvidó.|Now I've forgotten it.|[very quiet, realizing it, tender]|-21
cop_v2_pro_5|B|¡Abuela… los colores!|Grandma… the colors!|[alarmed, gasping]|-16
cop_v2_pro_6|C|¡El Olvido! Cuando una lengua se calla, Copán se apaga. ¡Pero el jade guarda las voces!|The Forgetting! When a language goes quiet, Copán fades. But the jade keeps the voices!|[alarmed, then hopeful]
cop_v2_robo_0|C|¡Ahí está! El segundo pedazo.|There it is! The second piece.|[hushed, delighted]
cop_v2_robo_1|C|¿Otra vez vos? ¡Yo creí que ya éramos amigos!|You again? I thought we were friends by now!|[surprised, hurt, a little funny]
cop_regla_1|C|Oí… Donde llega el canto del jade, hay color.|Listen… Wherever the jade's song reaches, there's color.|[hushed, listening, amazed]
cop_regla_2|C|¡Mirá! Donde se deja de oír, se va el color.|Look! Where you can't hear it anymore, the color goes.|[worried, urgent]
cop_v2_libro|C|Esta escalinata guarda palabras que, por mucho tiempo, nadie pudo leer.|This stairway keeps words that, for a long time, no one could read.|[quiet awe, storyteller]
cop_v2_alc_2|G|¡No es para mí! Es para la señora que ya no se acuerda.|It's not for me! It's for the lady who can't remember anymore.|
cop_v2_alc_3|G|La oí tararear por la ventana. No le salía la letra… y esta piedra todavía se la sabe.|I heard her humming through the window. The words wouldn't come… and this stone still knows them.|
cop_v2_voz_1|B|¡Abuela… es el Himno!|Grandma… it's our anthem!|[whispering, amazed, moved]|-18
cop_v2_voz_2|M|Así la cantaba mi mamá.|That's how my mama used to sing it.|[very quiet, moved, smiling, no crying]|-21
cop_v2_voz_3|B|¿Y todavía hay quien la cante?|Does anyone still sing it?|[soft, curious, hopeful]|-18
cop_v2_voz_4|C|Sí. Se llama Rosa, y vive aquí, en La Pintada.|Yes. Her name is Rosa, and she lives right here, in La Pintada.|[quiet, warm, respectful, smiling]
cop_v2_color_1|M|No te dé pena, mijo. A mí me dio… y mirá.|Don't be embarrassed, honey. I was… and look.|[tender, encouraging, smiling]|-18
cop_v2_fin_1|C|El Olvido va para La Mosquitia… ¡Allá está el tercer pedazo!|The Forgetting is heading for La Mosquitia… That's where the third piece is!|[hushed, then determined]
cop_dato_5|C|En Honduras no hay volcanes activos… y aun así, aquí el agua brota caliente de la tierra.|Honduras has no active volcanoes… and even so, here the water comes out of the ground hot.|[warm, fascinated storyteller]
cop_dato_5b|C|Eso que ves es vapor. Y las figuras mayas del camino son réplicas, hechas de piedra y cal.|That's steam you're seeing. And the Maya figures along the path are replicas, made of stone and lime.|[warm, fascinated storyteller]
prac_0|C|¿Practicamos un ratito?|Want to practice for a bit?|[friendly, inviting]
prac_1|C|Poné el dedo y llevame a donde querás.|Put your finger down and take me anywhere you like.|[friendly, clear coach]
prac_2|C|Ahora tocá para saltar.|Now tap to jump.|[friendly, clear coach]
prac_3|C|Seguí la luz verde: es el jade.|Follow the green light: that's the jade.|[friendly, clear coach]
prac_4|C|¿Ves este rayo? Cuando se llene, tocalo y volamos.|See this bolt? When it's full, tap it and off we fly.|[friendly, excited coach]
prac_5|C|Si me quedo atrás, todo se pone gris. ¡No lo dejés ir!|If I fall behind, everything turns gray. Don't let him get away!|[friendly, a little urgent]
prac_bien_1|C|¡Eso!|That's it!|[delighted]
prac_bien_2|C|¡Qué bien, vos!|Nice one!|[delighted]
prac_otra|C|Probá otra vez, sin prisa.|Try again, no rush.|[kind, patient]
prac_fin|C|¡Eso es! Ya sabés lo que hay que hacer.|That's it! Now you know what to do.|[proud, cheerful]
prac_cop_1|C|Poné el dedo y girá el mototaxi.|Put your finger down and steer the mototaxi.|[friendly, clear coach]
prac_cop_2|C|Tocá, ¡y saltamos el charco!|Tap, and we'll hop over the puddle!|[friendly, playful coach]
prac_cop_3|C|Si el río te jala, dejate llevar y salís.|If the river pulls you, go with it, then steer out.|[friendly, calm coach]
prac_cop_4|C|¡Y ahora, a volar! Mové el dedo para arriba y para abajo.|And now, let's fly! Move your finger up and down.|[friendly, excited coach]
prac_cop_5|C|Si el canto se aleja, todo se pone gris. ¡No lo dejés ir!|If the song drifts away, everything turns gray. Don't let it go!|[friendly, a little urgent]
cop_dato_1_c|C|Un viajero escribió: cincuenta dólares… ¡por Copán!|A traveler wrote: fifty dollars… for Copán!|[amused, quick]
cop_regla_1_c|C|¡Oí! Hay canto, hay color.|Listen! Where there's song, there's color.|[hushed, quick, amazed]
cop_regla_2_c|C|¡Sin canto, no hay color!|No song, no color!|[worried, quick]
oak_regla_1_c|C|¡Sin luz, no hay color!|No light, no color!|[worried, quick]
cop_dato_2_c|C|La guara roja es nuestra ave nacional.|The scarlet macaw is our national bird.|[proud, quick]
cop_dato_3_c|C|Sembraron girasoles para darles de comer a las vacas.|They planted these sunflowers to feed the cows.|[amused, quick]
cop_dato_4_c|C|Aquí el café crece a la sombra.|Coffee grows in the shade here.|[warm, quick]
cop_dato_5_c|C|¡Aquí el agua brota caliente de la tierra!|Here the water comes out of the ground hot!|[amazed, quick]
cop_dato_7_c|C|En Copán, las guaras ya nacen libres.|In Copán, macaws are being born free again.|[moved, quick]
cop_dato_8_c|C|A Rosalila la enterraron con cuidado.|They buried Rosalila with care.|[hushed, quick]
cop_dato_10_c|C|Ocho personas aprendieron de nuevo el ch'orti'.|Eight people have learned Ch'orti' again.|[hopeful, quick]
cop_tr_4_c|C|Huele a café…|I smell coffee…|[sniffing, hushed]
cop_tr_5_c|C|¿Niebla? ¡Está calientita!|Fog? No, it's warm!|[surprised, quick]
cop_tr_6_c|C|¡Viene crecido el río!|The river's running high!|[excited, quick]
cop_tr_9_c|C|¡Volá, y no toqués nada!|Fly, and don't touch a thing!|[urgent, quick]
oak_pir_boca_1_c|C|Dicen que aquí se escondían piratas…|They say pirates hid here…|[hushed, quick]
oak_manglar_1_c|G|¡Qué oscuro!|So dark!|
oak_manglar_2_c|C|¡Yo sigo tu brillo!|I'll follow your glow!|[defiant, quick]
oak_pir_lab_2_c|G|¡Perdete, pajarito!|Get lost, little bird!|
oak_pir_barco_2_c|C|¡Se cae! ¡A la proa!|It's falling! To the bow!|[urgent, quick]
oak_pir_cofre_2_c|G|¡Llegué primero!|I got here first!|""".strip().splitlines()]
GU.VOS.update({"llevame":"lleváme","tocalo":"tocálo","Probá":"Probá","dejate":"dejáte"})
K.BAJO=K.BAJO+("cor_guaz_copan","cop_v2_alc_3"); K.NU["es"]["50"]="cincuenta"
if __name__=="__main__":
    P=tuple(sys.argv[1:]) or ("",); L=[r for r in T if r[0].startswith(P)]; txt={r[0]:r for r in T}
    K.DI={**{r[0]:r[4] for r in T if r[1]=="C"}}; K.DI=dict(sorted(K.DI.items(),key=lambda z:-len(z[0])))
    F.DI.update({r[0]:(r[4],float(r[5])) for r in T if r[1] in "MB"})
    for q in "CG": K.CEN[q]=K.centro(q)
    for q in F.VZ: F.C_[q]=hu.huella(leer(F.REF[q]))
    def uno(a):
        r,l=a
        if r[1] in "MB": return F.hacer((r[0],(r[1],r[2],r[3],"")))
        i,l,q,m,d=K.hacer((r[0],l,(r[1],r[2],r[3],""))); f=(["TEXTO: "+m["t"]] if m["s"]<.93 else [])+(["VOZ"] if m["h"]<(.45 if q=="G" else .42) else [])+(["AGUDO"] if q=="G" and m["f"]>185 else [])
        return "%-18s %s %s stt %.2f %.2fs voz %.2f tono %d %s"%(i,l,q,m["s"],d,m["h"],m["f"]," ".join(f))
    with cf.ThreadPoolExecutor(5) as ex:
        for z in ex.map(uno,[(r,l) for r in L for l in (("es",) if r[1] in "MB" else ("es","en"))]): print(z,flush=True)
    p=SND/"voces.json"; J=json.loads(p.read_text()); N={"M":"Doña Mina","B":"Beto"}
    for i,w,es,en,*_ in L:
        J[i]={"who":N.get(w,w),"es":es,"en":en,"dur_es":dur(SND/f"{i}_es.mp3"),"dur_en":dur(SND/f"{i}_en.mp3")}
        if w in N: J[i]["lengua"]="español catracho"
        if i.endswith("_c"): J[i]["corta_de"]=i[:-2]
    p.write_text(json.dumps(J,ensure_ascii=False,indent=1)); print("listas",len(L))
