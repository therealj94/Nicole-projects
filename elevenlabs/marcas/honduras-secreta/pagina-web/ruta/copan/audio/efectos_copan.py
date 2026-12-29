"""Efectos del capítulo 2. uso: efectos_copan.py [id ...]  -> copan/audio/fx/ y fx.json"""
import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"audio"))
import efectos as E; from comun import *; import concurrent.futures as cf
AQ=Path(__file__).resolve().parent; (TMP/"fx").mkdir(exist_ok=True); E.SND=AQ
# id: (prompt, segundos, máximo, pico, graves dB, bucle), LUFS
F={
"mototaxi_arranca":("Small three wheeled auto rickshaw tuk tuk starting, starter motor whirr then single cylinder engine catching and revving twice, funny and friendly",3,2.8,.65,1,0),
"mototaxi_ralenti_loop":("Small three wheeled auto rickshaw tuk tuk engine idling, single cylinder putt putt, light sheet metal rattle, steady",10,6,.4,1,1),
"mototaxi_marcha_loop":("Small three wheeled auto rickshaw tuk tuk driving at medium speed, single cylinder engine steady rpm, onboard, constant pitch",12,7,.45,1,1),
"mototaxi_rapido_loop":("Small three wheeled auto rickshaw tuk tuk at full throttle, single cylinder engine high steady rpm, rattling body, onboard, constant pitch",12,7,.5,1,1),
"mototaxi_derrape":("Small three wheeled vehicle drifting on wet cobblestones, short rubber tire skid with water hiss, playful",1.8,1.6,.65,1,0),
"mototaxi_bocina":("Small rickshaw horn, two short cheerful beeps, comic",1.0,.9,.5,0,0),
"mototaxi_frena":("Small three wheeled vehicle braking to a stop, light squeaky brakes, engine putters down",1.8,1.6,.55,0,0),
"mototaxi_dosruedas":("Small three wheeled vehicle tilting on two wheels, metal frame creaking, one wheel spinning, then dropping back with a bouncy thump",2.4,2.2,.65,2,0),
"mototaxi_salta":("Small three wheeled vehicle flying off a wooden ramp, plank thump, engine revving free in the air",1.6,1.5,.65,1,0),
"mototaxi_cae":("Small three wheeled vehicle landing on stone street, bouncy suspension thump, metal rattle, toolbox clatter",1.2,1.1,.7,2,0),
"llanta_charco":("Tire hitting a puddle at speed, wide splash and droplets falling on stone",1.3,1.2,.6,1,0),
"empedrado_loop":("Small tires rolling fast over cobblestone street, rhythmic bumpy rumble, steady, no engine",10,6,.4,1,1),
"tierra_loop":("Small tires rolling over wet dirt road with gravel, soft crunch and mud, steady, no engine",10,6,.4,1,1),
"piedra_golpe":("Tire hitting a stone, short dull knock and pebbles flying",.9,.8,.6,2,0),
"piedras_ruedan":("A few round river stones rolling and knocking down a dirt slope",2.2,2.0,.6,2,0),
"rio_loop":("Wide mountain river running strong and full after rain, deep steady water rush with splashes over rocks",15,10,.45,1,1),
"rio_cruza":("Small vehicle plunging into a shallow river crossing, big splash, engine struggling in water, coming out dripping",3,2.8,.75,2,0),
"tunel_loop":("Inside a narrow ancient stone tunnel, very quiet cool air, single water drips with long echo, distant low hush, calm not scary, steady",15,10,.35,0,1),
"tunel_entra":("Bright outdoor air closing into a narrow stone tunnel, soft whoosh becoming muffled with echo",1.8,1.6,.6,1,0),
"guacamayas_vuelan":("Three scarlet macaws flying overhead, big wing flaps and two natural raucous calls, open valley",3,2.8,.55,0,0),
"guacamayas_loop":("Tropical valley at morning with ceiba trees, distant scarlet macaws calling now and then, soft birds and breeze, steady",15,11,.38,0,1),
"cocina_loop":("Rural adobe kitchen at dawn, wood fire crackling softly, corn being ground on a stone in slow rhythm, a rooster very far, no speech",15,11,.38,0,1),
"piedra_moler":("Corn being ground on a stone metate, three slow strokes then stop",3,2.8,.5,0,0),
"mercado_loop":("Small town market street in the morning, distant indistinct crowd murmur, baskets, a broom sweeping, birds, no clear words, no music",15,11,.36,0,1),
"toldo_rebota":("Bouncing on a stretched canvas market awning, springy cloth whump, comic",1.0,.9,.6,2,0),
"cafetal_loop":("Misty coffee plantation on a mountain in early morning, leaves dripping, small birds, soft breeze, steady",15,11,.34,0,1),
"rama_azota":("Leafy branch whipping past, quick swish and leaves",.8,.7,.5,0,0),
"caldera_revienta":("Homemade junk machine steam boiler bursting, comic pressure hiss then big round boom, lids and pots flying and landing",3.6,3.4,.8,3,0),
"gris_avanza_loop":("Soft hollow wave of forgetting creeping closer, low airy hush with fading distant echoes, mysterious, gentle, not scary, steady",12,8,.4,2,1),
"girasoles_loop":("Wind moving through a big field of tall sunflowers, dry leaves rustling softly in slow waves, warm open morning, steady",15,11,.36,0,1),
"girasoles_roza":("Fast passing through tall sunflowers, big leaves and stems brushing and slapping the side, quick rustle",1.3,1.2,.55,0,0),
"abejas_loop":("Friendly bees buzzing around flowers, a few soft individual bees near and far, gentle, steady",12,8,.35,0,1),
"abejas_pasan":("Small friendly swarm of bees passing by from left to right, comic buzz, not scary",1.8,1.6,.5,0,0),
"termales_loop":("Natural hot springs in the forest, warm water trickling between stones, soft bubbling and gentle steam hiss, steady",15,11,.38,0,1),
"vapor_chorro":("Burst of warm steam from hot spring rocks, soft rising hiss, playful",1.6,1.4,.55,0,0),
"termales_burbuja":("Big hot spring bubbles rising and popping, warm gloopy, comic",1.8,1.6,.55,1,0),
"sombrero_vuela":("Straw hat blown off by the wind, quick airy flutter whoosh, then caught with a soft pat",1.4,1.3,.55,0,0),
"carreta_pasa":("Old wooden ox cart rolling slowly over cobblestones, wooden wheels creaking and knocking",3,2.8,.55,1,0),
"carreta_esquiva":("Fast swerve past a wooden cart, whoosh, wooden rattle, a surprised hen flapping, comic",1.6,1.5,.6,1,0),
"tomates_caen":("Many ripe tomatoes tumbling out of a crate and rolling on stone, soft little thuds, a couple of comic squishes",2.2,2.0,.6,1,0),
"teja_color":("Clay roof tile regaining its color, warm ceramic clink blooming into a soft marimba-like sparkle",1.3,1.2,.55,0,0),
"tejas_ola":("Many clay roof tiles clinking softly one after another in a wave across a town, warm magical shimmer rising",3.5,3.3,.65,1,0),
"girasoles_voltean":("Hundreds of tall sunflowers slowly turning together, stems and leaves creaking gently, soft magical warm swell",3.2,3.0,.6,1,0),
"comal_loop":("Corn tortillas cooking on a hot clay griddle over wood fire, soft sizzle and gentle crackle, steady",12,8,.35,0,1),
"tortilla_palmea":("Hands patting a corn tortilla into shape, five quick soft claps, then laid on a hot griddle with a short sizzle",2.6,2.4,.55,0,0),
"jade_debil":("Magical jade crystal losing its power, weak glassy flicker, three fading shimmers",2.2,2.0,.5,0,0),
}
N={"mototaxi_ralenti_loop":-26,"mototaxi_marcha_loop":-23,"mototaxi_rapido_loop":-21,"empedrado_loop":-25,"tierra_loop":-25,"mototaxi_derrape":-18,"mototaxi_bocina":-19,"mototaxi_cae":-17,"llanta_charco":-18,"piedra_golpe":-19,"rio_loop":-23,"rio_cruza":-16,"tunel_loop":-28,"guacamayas_vuelan":-20,"caldera_revienta":-14,"piedra_moler":-23,"rama_azota":-21,"jade_debil":-22,"sombrero_vuela":-21,"carreta_pasa":-21,"tejas_ola":-19,"girasoles_voltean":-20,"comal_loop":-26,"tortilla_palmea":-21,"teja_color":-20,"girasoles_loop":-26,"abejas_loop":-28,"termales_loop":-25,"abejas_pasan":-21,"vapor_chorro":-21,"gris_avanza_loop":-23,"mercado_loop":-26,"cafetal_loop":-27,"cocina_loop":-25,"guacamayas_loop":-26}
E.F=F; E.N=N; E.U={k:-20 for k in ("llanta_charco","mototaxi_bocina","mototaxi_cae","piedra_golpe","toldo_rebota","mototaxi_derrape","mototaxi_salta","rama_azota")}; E.ARM={"caldera_revienta":.4,"rio_cruza":.3,"mototaxi_cae":.35,"piedra_golpe":.4,"piedras_ruedan":.35,"toldo_rebota":.4,"gris_avanza_loop":.4}
if __name__=="__main__":
    with cf.ThreadPoolExecutor(5) as e:
        for r in e.map(E.hacer,sys.argv[1:] or list(F)): print(*r,flush=True)
    if not sys.argv[1:] or "caldera_revienta" in sys.argv:   # el golpe grave del cap. 1 le da cuerpo a la caldera
        x=leer(AQ/"fx/caldera_revienta.mp3"); m=int(.05*SR); v=np.array([np.abs(x[i:i+m]).max() for i in range(0,len(x)-m,m)]); y=E.mezcla(x,leer(SND/"fx/bum_grave.mp3"),max(0,int(v.argmax())*.05-.02),.8); escribir(nivela(fundido(y[:int(3.4*SR)],.002,.5),-14,.8),AQ/"fx/caldera_revienta.mp3",64)
    J={}
    for p in sorted((AQ/"fx").glob("*.mp3")):
        x=leer(p); L=len(x)/SR; lp=F[p.stem][5]; J[p.stem]={"dur":round(L-2*MARGEN,5),"loop":True,"loop_start":MARGEN,"loop_end":round(L-MARGEN,5)} if lp else {"dur":round(L,2),"loop":False}
        if lp:
            n=int(.045*SR); a=int(MARGEN*SR); b=int((L-MARGEN)*SR); r=max(np.corrcoef(x[a-n:a+n],x[b-n+o:b+n+o])[0,1] for o in (-1,0,1)); r<.9 and print("OJO empalme",p.stem,round(r,2))
    (AQ/"fx.json").write_text(json.dumps(J,ensure_ascii=False,indent=1))
