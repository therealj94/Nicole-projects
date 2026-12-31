"""Crudos de efectos y música del Gran Premio (V2), con ElevenLabs."""
from crudos import *
FX2={"cafe_usar":("Hot coffee gulp then a punchy steam burst launching a small vehicle forward, warm whoosh, exciting",1.8,0),
"cafe_viaja":("Steady rushing speed boost, hot steam jet and fast air, even level, no engine",4,1),
"cafe_esquiva":("Steam pressure releasing and dying down, soft kettle sigh, short",1,0),
"mango_usar":("Quick strong throw of a fruit, short airy arm swoosh",.6,0),
"mango_viaja":("Fruit spinning fast through the air, steady fluttering whirl, light, playful",3,1),
"mango_pega":("Ripe juicy fruit splatting on a metal vehicle, comic wet thump",.9,0),
"llanta_usar":("Heavy rubber tire dropped on cobblestones and pushed rolling, rubbery bounce",.9,0),
"pasa_cerca":("Something flies by very close and misses, quick deep airy swish",.7,0),
"jicara_viaja":("Soft warm hollow wooden shield hum, gentle shimmering steady glow, calm",4,1),
"jicara_vence":("Soft hollow wooden tone fading down and vanishing with airy shimmer",1,0),
"lodo_usar":("Scooping and flinging a big glob of wet mud, squelch then swoosh",.9,0),
"lodo_viaja":("Glob of mud wobbling through the air, slow bubbly descending swoosh, comic",1.3,0),
"lodo_fuera":("Mud glob splashing harmlessly on the ground, short wet plop",.7,0),
"abejas_usar":("Small swarm of cute cartoon bees leaving a wooden hive, cheerful buzz rising quickly",1.2,0),
"abejas_viaja":("Small swarm of cute cartoon bees buzzing, soft friendly steady buzz, not scary",4,1),
"abejas_pega":("Cute cartoon bees comic poke, quick zip and boing with small buzz",.9,0),
"abejas_esquiva":("Cute cartoon bee swarm left behind, buzz falling away in pitch and distance",1.1,0),
"ahogado":("Tiny three wheeled taxi engine choking and sputtering, comic cough and pop, wheels spin on stone",1.4,0),
"carraca":("Wooden ratchet noisemaker spinning fast then slowing down",1.6,0),
"publico_fiesta":("Large happy outdoor town square crowd at a race start, steady cheering and clapping, no words, no whistles close, wide",8,1),
"publico_grita":("Big happy crowd erupts in cheers and applause as racer crosses the finish line, no words",4,0)}
MUS={"presenta":("Grand opening fanfare of a racing championship in a Honduran colonial town. Bold original brass theme answered by virtuosic marimba, conch shell call, big Garifuna drum rolls, rising strings, ends with one huge final hit. Original melody, instrumental, 140 BPM, D minor, cinematic, family friendly",12000),
"podio":("Joyful victory celebration on the podium in a Honduran town. Happy original marimba theme, warm brass, nylon guitar, Garifuna punta hand drums, maracas, bouncy bass. Steady constant tempo, no intro, no outro, instrumental, original melody, 126 BPM, D major, family friendly",40000)}
def mus(a): k,t=a; o=TMP/f"mus/gp_{k}_{t}.mp3"; o.exists() or el("music",MUS[k][0],"-o",o,"--ms",MUS[k][1],"--instrumental"); return o.name
if __name__=="__main__":
    J=[(f"fx_{k}_{t}",p+K,d,lp) for k,(p,d,lp) in FX2.items() for t in range(3)]
    with cf.ThreadPoolExecutor(4) as ex: print(len(list(ex.map(uno,J))),list(ex.map(mus,[(k,t) for k in MUS for t in range(3)])))
