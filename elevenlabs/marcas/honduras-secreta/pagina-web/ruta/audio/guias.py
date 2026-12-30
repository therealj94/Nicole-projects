"""Voces de Colmillín para los 4 videos guía (es/en), con el proceso de datos.py. Uso: guias.py CARPETA [ids]"""
import datos as d, re, sys, concurrent.futures as cf
from pathlib import Path
d.SND=Path(sys.argv[1]); norm0=d.norm
L="""gui_ini_1|3.8|¿Viste eso? ¡Ey, vos! Sí, a vos te hablo.|Did you see that? Hey, you! Yes, I'm talking to you.|playful, friendly, to a kid
gui_ini_2|4.6|Soy Colmillín. Sin esos pedazos, Honduras pierde sus colores.|I'm Colmillín. Without those pieces, Honduras loses its colors.|warm, friendly, a little worried
gui_ini_3|3.8|¡Ayudame a recuperarlos! Vamos a surfear, manejar y volar.|Help me get them back! We'll surf, drive and fly.|cheerful, inviting
gui_ini_4|2.6|No te preocupés: yo te enseño.|Don't worry: I'll teach you.|warm, reassuring
gui_oak_1|3.6|¡Don Guazalo se lleva el jade! Vamos a alcanzarlo.|Don Guazalo is taking the jade! Let's catch him.|friendly, excited
gui_oak_2|2.2|Mové el dedo y yo te sigo.|Move me with your finger.|friendly, clear
gui_oak_3|1.8|Tocá, ¡y salto!|Tap, and I jump!|friendly, playful
gui_oak_4|3.8|Seguí la luz verde. Si se aleja mucho, perdemos.|Follow the green light. If it gets too far, we lose.|friendly, clear
gui_cop_1|3.6|¡Aquí se maneja! Don Guazalo va adelante con el jade.|Time to drive! Don Guazalo is up ahead with the jade.|cheerful, excited
gui_cop_2|2.4|Llevá el dedo a los lados y manejás.|Slide your finger side to side to steer.|friendly, clear
gui_cop_3|2.2|Tocá, ¡y saltamos los charcos!|Tap, and we jump over puddles!|friendly, playful
gui_cop_4|3.8|Seguí la luz verde. Si se aleja mucho, perdemos.|Follow the green light. If it gets too far, we lose.|warm, encouraging
gui_mos_1|3.4|Él es Apawsa. ¡Llevémoslo a la casa de Nely!|This is Apawsa. Let's take him to Nely's house!|warm, cheerful
gui_mos_2|3.2|Él silba lo que viene. Repetilo con el dedo.|He whistles what's coming. Repeat it with your finger.|friendly, clear
gui_mos_3|3.4|¿Arriba? ¡Saltamos! … ¿Abajo? ¡Nos agachamos!|Up? We jump! … Down? We duck!|playful, clear
gui_mos_4|2.6|Si no le contestás, pierde color.|If you don't answer him, he loses his color.|gentle, a little worried
gui_prac|1.6|¡Ahora practiquemos!|Now let's practice!|cheerful, friendly"""
for z in L.split("\n"):
    i,m,a,b,c=z.split("|"); d.T[i]=(a,b,float(m)); d.DI[i]=d.DI[i.replace("_c","")]=c   # datos.py quita «_c» del id
G=[z.split("|")[0] for z in L.split("\n")]; di0=d.dicho
d.dicho=lambda t,l:di0(t,l).replace("Apawsa","Apausa" if l=="es" else "Apowsa")      # se oye «apáu-sa» en los dos idiomas
def norm(s):
    s=norm0(s)
    for a,b in ((r"ap(au|aw|ow|ou|o)s+a","apausa"),(r"nell?(y|i|ie)","nely"),("gua[sz]+al+o|wa[sz]+al+o","guazalo"),("colmil+in|colmi[yl]+ine?","colmillin")): s=re.sub(a,b,s)
    return s
d.norm=norm
if __name__=="__main__":
    with cf.ThreadPoolExecutor(4) as ex:
        for z in ex.map(d.hacer,[(i,l) for i in (sys.argv[2:] or G) for l in("es","en")]): print(z,flush=True)
