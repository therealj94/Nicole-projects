"""Genera los crudos de motores y efectos de la carrera (ElevenLabs Sound Effects). Quedan en la carpeta temporal; los pulen motores.py y efectos_carrera.py."""
import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"ruta/audio"))
from comun import *; import concurrent.futures as cf
D=TMP/"carrera"; D.mkdir(exist_ok=True)
EB=", perfectly steady constant rpm, no gear changes, no acceleration, close onboard recording, dry, no music, no voices, no horn, no wind"
MO={"mototaxi":("small three wheeled auto rickshaw with a single cylinder four stroke engine, light body rattle",("idling slowly, putt putt putt","driving at medium speed","at full throttle, high buzzing rpm")),
"moto":("small 150cc dirt motorcycle, single cylinder, crisp exhaust",("idling, slow distinct pops","cruising at medium rpm","screaming at full throttle, very high rpm")),
"buggy":("off-road dune buggy with an air cooled flat four engine, throaty exhaust",("idling, burbling","driving at medium rpm","racing at full throttle, high rpm")),
"busito":("small old passenger minibus van with a four cylinder engine, warm and round",("idling softly","driving at medium rpm","pushed at full throttle, high rpm, straining")),
"pickup":("old off-road pickup truck with a deep diesel engine, clattering",("idling, slow diesel clatter","driving at medium rpm, deep growl","at full throttle, strong roaring diesel")),
"chatarra":("funny homemade junk vehicle engine with loose pots, pans and tin plates rattling in rhythm",("idling, clumsy putt putt with tin clinks","running at medium speed, rattling","at full speed, frantic clattering and sputtering"))}
K=", high quality cinematic video game sound effect, clean, dry, no music, no voice"
FX={"derrape_piedra":("Car tires drifting sideways on cobblestone street, continuous tire skid with small stones scraping, steady",6,1),
"derrape_lodo":("Car tires drifting sideways in wet mud, continuous squelchy sliding and mud spray, steady",6,1),
"rebufo":("Fast air rushing around a vehicle drafting right behind another, steady deep slipstream wind, no engine",6,1),
"llanta_rueda":("Huge loose rubber tire rolling fast on cobblestones, rhythmic bouncing rumble, steady",6,1),
"impulso":("Racing speed boost kicks in, punchy ignition thump then bright rising whoosh of speed, exciting",1.6,0),
"choque_suave":("Two small vehicles bumping side by side, light rubber and plastic bump, playful",.9,0),
"choque_fuerte":("Cartoon vehicle crash into wooden market crates and tin, big punchy thud, wood and metal clatter, funny, not violent",1.8,0),
"salto":("Vehicle launching off a wooden ramp, plank thud then airy whoosh upwards",1.3,0),
"caida":("Small vehicle landing hard on cobblestones after a jump, heavy suspension thump and rattle",1.1,0),
"llanta_golpe":("Heavy rubber tire hitting a vehicle, deep rubbery boing bounce, comic",1.0,0),
"cascara":("Slipping on a banana peel, quick comic squeaky slide and spin whoosh",1.2,0),
"cascara_suelta":("Banana peel thrown and landing on the ground with a small wet slap, comic",.7,0),
"lodo":("Big splat of thick wet mud hitting a windshield, squelchy, comic",1.1,0),
"cohete":("Firework rocket ignites behind a small vehicle, fuse hiss then powerful launching whoosh with crackling sparks, exciting",2.4,0),
"escudo":("Magical wooden gourd shield forming around you, hollow resonant wooden tone with warm shimmering swell",1.4,0),
"escudo_rompe":("Hollow dried gourd cracking open and shattering, woody crunch with bright magical sparkle burst",1.1,0),
"bocina":("Very loud funny old bus air horn, two short powerful honks",1.4,0),
"bocina_onda":("Round powerful air pressure shockwave pushing outward, soft deep whoomp",1.2,0),
"caja":("Wooden surprise crate bursting open, cheerful wood crack and sparkling reveal",1.1,0),
"rebase":("Very fast vehicle passing by close, quick airy whoosh with doppler",.9,0),
"lluvia":("Steady tropical rain falling on tin roofs and cobblestones, no thunder, even",8,1),
"publico":("Happy small town street market crowd cheering and clapping at a race, warm, distant, no words",3,0)}
def uno(a):
    n,p,d,lp=a; o=D/f"{n}.mp3"
    if not o.exists(): el("sfx",p[:445],"-o",o,"--dur",d,*(["--loop"] if lp else []))
    return o.name
if __name__=="__main__":
    J=[(f"mot_{k}_{r}_{t}",f"{b}, {q}{EB}"[0].upper()+f"{b}, {q}{EB}"[1:],8,1) for k,(b,R) in MO.items() for r,q in enumerate(R,1) for t in range(3)]+[(f"fx_{k}_{t}",p+K,d,lp) for k,(p,d,lp) in FX.items() for t in range(2)]
    with cf.ThreadPoolExecutor(5) as ex: print(len(list(ex.map(uno,J))))
