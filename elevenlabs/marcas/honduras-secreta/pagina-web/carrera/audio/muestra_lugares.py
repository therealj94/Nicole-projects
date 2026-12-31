"""muestra_lugares.mp3: 16 s de cada lugar (cafetal, selva, playa, calle); las capas entran una por una cada 4 s."""
from crudos import *
S=PAG/"borrador/snd/carrera"; J=json.loads((S/"sonidos.json").read_text()); Y=[]
for g in ("cafetal","selva","playa","calle"):
    n=int(16*SR); z=np.zeros((n,2))
    for k,c in enumerate(("","_ritmo","_tension","_fondo")):
        v=J[f"musica_{g}{c}"]; x=leer(S/v["f"][0],2)[round(v["loop_start"]*SR):round(v["loop_end"]*SR)]; i=(np.arange(n)+int(v["compas"]*SR))%len(x); z+=x[i]*np.clip((np.arange(n)/SR-4*k)/.8+(k==0),0,1)[:,None]
    Y+=[fundido(z,.01,.6),np.zeros((int(.4*SR),2))]
escribir(nivela(np.concatenate(Y),-15,.88),Path(__file__).parent/"muestra_lugares.mp3",128)
