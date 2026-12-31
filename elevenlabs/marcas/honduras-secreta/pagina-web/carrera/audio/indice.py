"""Escribe borrador/snd/carrera/sonidos.json y revisa los archivos: que existan, que los bucles cierren y cuánto pesan."""
from crudos import *
SAL=PAG/"borrador/snd/carrera"; M=json.loads((D/"motores.json").read_text()); E=json.loads((D/"efectos.json").read_text()); U=json.loads((D/"musica.json").read_text()) if (D/"musica.json").exists() else json.loads((TMP/"carrera/musica.json").read_text())
VOL={"derrape":.5,"derrape_lodo":.5,"viento":.45,"lluvia":.45,"llanta_rueda":.6,"toque":.6,"roce":.6,"reloj":.75,"nivel1":.7,"nivel2":.8,"suelta":.6,"aviso":.85,"record":1,"ronda":.95,"choque_fuerte":.95,"bocina":.9}
J={}
def pon(k,f,vol,**x): J[k]={"f":[f+".mp3"],"vol":vol,**x}
def lp(d): return dict(loop=True,loop_start=MARGEN,loop_end=round(MARGEN+d,5),dur=d)
pon("motor","motor_mototaxi_2",.4,**lp(M["motor_mototaxi_2"]["dur"]),hz=M["motor_mototaxi_2"]["hz"])
for k,v in M.items(): pon(k,k,.4,**lp(v["dur"]),hz=v["hz"])
for k,v in E.items(): pon(k,k,VOL.get(k,.8),**(lp(v["dur"]) if v.get("loop") else dict(dur=v["dur"])))
LUG=list(dict.fromkeys(k.split("_")[1] for k in U))
for g in LUG:
    for n,s in ((1,""),(2,"_ritmo"),(3,"_tension"),(4,"_fondo")):
        v=U[f"mus_{g}_{n}"]; J[("musica" if g=="mercado" else f"musica_{g}")+s]={"f":[f"mus_{g}_{n}.mp3"],"vol":.55,**lp(v["dur"]),"bpm":v["bpm"],"compas":v["compas"]}
J["_uso"]={"musica":"Las 4 capas de un lugar arrancan en el mismo instante y duran lo mismo; solo se les mueve el volumen (fundido de 0.8 s). compas = segundo dentro del bucle donde cae el primer tiempo fuerte.",
"capas_por_ronda":{"1":[1,.75,0,0],"2":[1,1,0,0],"3":[1,1,.8,0],"4":[1,1,1,.6],"5":[1,1,1,1],"ultimo":"si vas de último, sube _tension a 1 aunque la ronda sea baja"},"orden_capas":["musica","musica_ritmo","musica_tension","musica_fondo"],
"motores":"motor_<tipo>_1 lento, _2 marcha, _3 a fondo. hz = explosiones por segundo a velocidad 1. Para mezclar sin que se oiga desafinado: playbackRate = hz_deseado / hz de cada bucle, y fundido entre los dos más cercanos. Cada bucle aguanta de 0.7 a 1.6.",
"bucles":"loop_start y loop_end van en segundos; hay 0.1 s de sobra a cada lado para que el relleno del mp3 no se oiga.",
"reloj":"5 s exactos: el final cae en la eliminación. Lanzarlo cuando falten 5 s."}
(SAL/"sonidos.json").write_text(json.dumps(J,ensure_ascii=False,indent=1))
mal=[]
for k,v in J.items():
    if k[0]=="_": continue
    f=SAL/v["f"][0]
    if not f.exists(): mal.append(k+" falta"); continue
    if v.get("loop"):
        x=leer(f); a,b=round(v["loop_start"]*SR),round(v["loop_end"]*SR); w=int(.08*SR); c=max(np.corrcoef(x[a-w:a+w],x[b-w+o:b+w+o])[0,1] for o in (-1,0,1)) if len(x)>=b+w else -1
        if c<.9: mal.append(f"{k} empalme {c:.2f}")
S=lambda p:round(sum(f.stat().st_size for f in SAL.glob(p))/1e6,2)
print("claves",len(J)-1,"mal:",mal); print("música",{g:S(f"mus_{g}_*") for g in LUG},"motores",S("motor_*"),"voces es",S("*_es.mp3"),"en",S("*_en.mp3"),"todo",S("*"))
