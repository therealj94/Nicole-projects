"""Añade a sonidos.json lo del Gran Premio (V2) y revisa que todo exista y que los bucles cierren. Se corre después de indice.py si este se vuelve a usar."""
from crudos import *
SAL=PAG/"borrador/snd/carrera"; J=json.loads((SAL/"sonidos.json").read_text()); E=json.loads((D/"efectos_v2.json").read_text()); U=json.loads((TMP/"carrera/musica_v2.json").read_text()); uso=J.pop("_uso")
VOL=dict(cafe_viaja=.5,mango_viaja=.45,jicara_viaja=.35,abejas_viaja=.55,publico=.5,publico_grita=.7,ruleta=.6,mango_esquiva=.7,llanta_esquiva=.7,cascara_esquiva=.7,ultima_vuelta=.95,meta=.95,semaforo_ya=.95,musica_presenta=.7,musica_podio=.6)
lp=lambda d:dict(loop=True,loop_start=MARGEN,loop_end=round(MARGEN+d,5),dur=d)
for k,v in E.items(): J[k]={"f":[k+".mp3"],"vol":VOL.get(k,.8),**(lp(v["dur"]) if v.get("loop") else dict(dur=v["dur"])),**({"entra":v["entra"]} if "entra" in v else {}),"uso":"v2"}
for k,o in dict(llanta_viaja="llanta_rueda",llanta_pega="llanta",cascara_usar="suelta",cascara_pega="platano",jicara_usar="jicara",jicara_pega="jicara_rompe",lodo_pega="lodo").items(): J[k]={**{a:b for a,b in J[o].items() if a!="uso"},"uso":"v2"}
for k,v in U.items(): J[k]={"f":[k+".mp3"],"vol":.42 if "tension" in k else .55,**lp(v["dur"]),"bpm":v["bpm"],"compas":0,"compases":v["compases"],"uso":"v2"}
for k in ("reloj","fuera","ronda","bocina","cohete"): J[k]["uso"]="v1"
uso["v2_circuito"]="Un solo reloj t0 para toda la carrera. Cada zona: start(ahora, loop_start + ((ahora - t0) % dur)) y cruce de 1.2 s; todas van a 140 en el mismo compás y en tonos vecinos. plaza y calle = circuito_calle; puente y selva = circuito_selva. circuito_tension va encima de cualquiera (último puesto o recta final) con el mismo t0."
uso["v2_ultima_vuelta"]="Sonar el efecto ultima_vuelta, bajar la música normal en 0.3 s y arrancar circuito_<zona>_final a los 'entra' segundos con t0 nuevo. Misma altura, 12.5 % más rápida: no tocar playbackRate."
uso["uso"]="v1 = solo el modo viejo (se guardan); v2 = Gran Premio; sin marca = los dos."
J["_uso"]=uso; (SAL/"sonidos.json").write_text(json.dumps(J,ensure_ascii=False,indent=1)); mal=[]
for k,v in J.items():
    if k[0]=="_": continue
    f=SAL/v["f"][0]
    if not f.exists(): mal.append(k+" falta"); continue
    if v.get("loop"):
        x=leer(f); a,b=round(v["loop_start"]*SR),round(v["loop_end"]*SR); w=int(.08*SR); c=max(np.corrcoef(x[a-w:a+w],x[b-w+o:b+w+o])[0,1] for o in (-1,0,1)) if len(x)>=b+w else -1
        if c<.9: mal.append(f"{k} empalme {c:.2f}")
fs={v["f"][0] for k,v in J.items() if k[0]!="_"}; S=lambda q:round(sum((SAL/f).stat().st_size for f in q)/1e6,2)
print("claves",len(J)-1,"mal:",mal,"| V2 música",S({v["f"][0] for k,v in J.items() if k.startswith("circuito") or k in("musica_presenta","musica_podio")}),"MB, efectos V2",S({v["f"][0] for k,v in J.items() if v.get("uso")=="v2" and not k.startswith(("circuito","musica"))}))
