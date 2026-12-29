"""Seis líneas de práctica de Colmillín para la v18 (Copán y La Mosquitia), con el mismo proceso de datos.py."""
import datos as d, json, sys, concurrent.futures as cf
N={"cop_prac_esquiva":("¡Ojo, un bache! Movete a un lado.","Watch out, a pothole! Steer to one side.","friendly, alert"),
"cop_prac_rampa":("Subite a la rampa, ¡y agarrate!","Get on the ramp, and hold on!","friendly, excited coach"),
"cop_prac_derrape":("Movelo rápido de un lado al otro, ¡y derrapa!","Swing it fast from side to side, and it drifts!","friendly, playful coach"),
"mos_prac_mueve":("Llevá el dedo despacio y el pipante te sigue.","Move your finger slowly and the canoe follows.","friendly, calm coach"),
"mos_prac_tronco":("¡Un tronco! Deslizá hacia arriba y lo saltamos.","Watch out, a log! Swipe up to jump it.","friendly, alert"),
"mos_prac_laguna":("Ya nadie silba aquí. Mirá las plumas y repetilas.","No one whistles here. Watch the feathers, then repeat them.","friendly, soft, clear")}
if __name__=="__main__":
    for i,(a,b,c) in N.items(): d.T[i]=(a,b,3.0); d.DI[i]=c
    with cf.ThreadPoolExecutor(4) as ex:
        for z in ex.map(d.hacer,[(i,l) for i in (sys.argv[1:] or N) for l in("es","en")]): print(z,flush=True)
    p=d.SND/"voces.json"; J=json.loads(p.read_text())
    for i,(a,b,_) in N.items(): J[i]={"who":"C","es":a,"en":b,"dur_es":d.dur(d.SND/f"{i}_es.mp3"),"dur_en":d.dur(d.SND/f"{i}_en.mp3")}
    p.write_text(json.dumps(J,ensure_ascii=False,indent=1))
# mos_prac_laguna_es: toma 6 (en la 9 se oía «Miré»); correr con TOMAS=9.
