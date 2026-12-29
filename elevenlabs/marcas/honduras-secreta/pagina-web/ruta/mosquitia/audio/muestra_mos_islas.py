"""Muestra para la usuaria: silbidos, melodía escondida y las voces de La Mosquitia e Islas. -> muestra_mosquitia_islas.mp3"""
import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"audio"))
from comun import *
S=["fx/mos_silbo_izq",.3,"fx/mos_silbo_der",.3,"fx/mos_silbo_arriba",.3,"fx/mos_silbo_abajo",.7,"fx/mos_silbo_papa",.2,"mos_prologo_0_es",.4,"mos_prologo_1_es",.5,"mos_encuentro_1_es",.3,"mos_encuentro_2_es",.4,"mos_capitan_3_es",.5,"mos_miedo_1_es",.6,"fx/mos_silbo_papa_lejos",.0,"mos_contesta_1_es",.7,"mos_contesta_2_es",.6,"mos_voz_3_es",.4,"mos_voz_4_es",1.2,
"isl_pg_entra_2_es",.3,"isl_pg_entra_3_es",.5,"isl_pg_entra_4_es",.9,"isl_we_entra_2_en",.3,"isl_we_entra_3_es",.4,"isl_we_entra_4_en",.9,"isl_ut_entra_1_en",.3,"isl_ut_entra_3_en",.9,"isl_gu_entra_3_en",.6,"isl_gu_entra_5_en",1.,"isl_mesa_1_es",2.0,"isl_mesa_2_en",.6,"isl_mesa_3_es",.6]
P=[]; t=.5
for z in S:
    if isinstance(z,str): x=leer(SND/f"{z}.mp3"); P.append((t,x)); t+=len(x)/SR
    else: t+=z
L=t+2; X=np.zeros((int(L*SR),2)); 
for a,x in P: p=int(a*SR); X[p:p+len(x)]+=x[:,None]
c=leer(SND/"mus/mos_cama.mp3",2)[int(.1*SR):int(40.1*SR)]; c=np.tile(c,(int(L/40)+1,1))[:len(X)]*1.1; X+=c*np.clip((np.arange(len(X))/SR-4)/3,0,1)[:,None]
X=fundido(X,.02,2.); escribir(limita(X,.85),Path(__file__).with_name("muestra_mosquitia_islas.mp3"),96); print("muestra",round(L,1))
