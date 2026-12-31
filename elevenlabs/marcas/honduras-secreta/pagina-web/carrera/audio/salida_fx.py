"""Bandera a cuadros y reacción del público en la salida."""
from crudos import *
F3={"bandera":("Large heavy cloth flag swung down hard once, one strong whip and flap of fabric in the air",1.2,0),
"publico_salida":("Joyful small town fair crowd suddenly erupts cheering and clapping the instant a race starts, many people, no words, outdoors",4,0),
"publico_espera":("Excited small town fair crowd waiting for a race to start, rising anticipation murmur, a few claps, no words, outdoors",5,0)}
if __name__=="__main__":
    J=[(f"fx_{k}_{t}",p+K,d,lp) for k,(p,d,lp) in F3.items() for t in range(4)]
    with cf.ThreadPoolExecutor(3) as ex: list(ex.map(uno,J))
    for n,*_ in J:
        x=leer(D/f"{n}.mp3"); h=int(.1*SR); e=[20*np.log10(1e-5+np.sqrt((x[i:i+h]**2).mean())) for i in range(0,len(x)-h,h)]; print(n,round(lufs(x)),"%.1fs"%(len(x)/SR)," ".join("%.0f"%v for v in e))
    from efectos_carrera import saca,graves,telefono,pega,ruido,I
    b=recorta(leer(D/"fx_bandera_2.mp3"),-34,.005,.1); b2=recorta(leer(D/"fx_bandera_3.mp3"),-34,.005,.1); p=recorta(leer(D/"fx_publico_salida_1.mp3"),-26,.01,.2); w=recorta(leer(D/"fx_publico_espera_2.mp3"),-30,.01,.2)
    I.clear(); saca("bandera",telefono(graves(pega((b,0,1),(b2,.16,.55),(ruido(.4,350,1800,lambda u:np.sin(np.pi*u)**1.5),0,.5)),2))[:int(.8*SR)],-18)
    saca("publico_salida",p[:int(3.4*SR)],-17,fin=1.4)
    # murmullo que crece desde "En sus marcas" y se corta justo en la salida (3.7 s)
    q=w[:int(3.7*SR)]; q=np.pad(q,(0,int(3.7*SR)-len(q))); e=np.sqrt(np.convolve(q**2,np.ones(8820)/8820,"same"))+.003; q=q/e*np.linspace(.35,1,len(q))**1.5; q[-2200:]*=np.linspace(1,0,2200); saca("publico_espera",q,-22,fin=.02)
    S=PAG/"borrador/snd/carrera"; J=json.loads((S/"sonidos.json").read_text()); u=J.pop("_uso")
    for k,v in I.items(): J[k]={"f":[k+".mp3"],"vol":dict(bandera=.8,publico_salida=.75,publico_espera=.5)[k],"dur":v["dur"],"uso":"v2"}; print(k,v,round(lufs(leer(S/f"{k}.mp3")),1))
    J["_uso"]=u; (S/"sonidos.json").write_text(json.dumps(J,ensure_ascii=False,indent=1))
