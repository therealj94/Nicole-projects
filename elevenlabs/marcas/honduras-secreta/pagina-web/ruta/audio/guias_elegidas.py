"""Tomas escogidas a mano para las voces guía (las demás salen de guias.py). Uso: guias_elegidas.py CARPETA"""
import guias, subprocess, numpy as np; d=guias.d
E={"gui_cop_3_en":(33,2.23),"gui_cop_2_en":(3,2.4),"gui_oak_3_es":(23,1.8),"gui_ini_2_en":(1,4.6),"gui_mos_1_en":(23,3.4),"gui_mos_3_es":(0,3.4),"gui_ini_3_es":(20,3.8)}
for q,(n,mx) in E.items():
    x=d.recorta(d.leer(d.D/f"{q}_{n}.mp3")); k=max(1,len(x)/d.SR/(mx-.03))
    if k>1: x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-f","f32le","-ac","1","-ar",str(d.SR),"-i","-","-af",f"rubberband=tempo={k:.4f}","-f","f32le","-"],input=x.astype(np.float32).tobytes(),capture_output=True,check=True).stdout,np.float32).astype(float)
    d.escribir(d.nivela(d.fundido(x-x.mean()),-16,.82),d.SND/f"{q}.mp3",64); print(q,n,f"x{k:.2f}")
# gui_oak_2_es: "Llevame" se oía «Llévame» aun escrito Llevá-me/Lleváme (12 tomas); quedó "Mové el dedo y yo te sigo.", toma 3
if (d.D/"lleva_mov_3.mp3").exists(): x=d.recorta(d.leer(d.D/"lleva_mov_3.mp3")); d.escribir(d.nivela(d.fundido(x-x.mean()),-16,.82),d.SND/"gui_oak_2_es.mp3",64)
# gui_ini_4_es: "No te preocupés: yo te enseño.", toma 0 (el control "preocupes" se transcribe distinto)
if (d.D/"preoc_ctls_0.mp3").exists(): x=d.recorta(d.leer(d.D/"preoc_ctls_0.mp3")); d.escribir(d.nivela(d.fundido(x-x.mean()),-16,.82),d.SND/"gui_ini_4_es.mp3",64)
