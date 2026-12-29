"""Muestra antes/después del acento de Nely y Apawsa. Uso: python3 muestra_acento.py CARPETA_TOMAS (g/ y an/). No toca los archivos del juego."""
import sys,subprocess,numpy as np
from pathlib import Path
from comun import leer,escribir,nivela,recorta,fundido
T=Path(sys.argv[1]); AQ=Path(__file__).parent; S=AQ.parents[1]/"borrador/snd/ruta"; SR=44100
def mueve(x,p,k): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-f","f32le","-ac","1","-ar",str(SR),"-i","-","-af",f"rubberband=pitch={p}:tempo={k}","-f","f32le","-"],input=x.astype(np.float32).tobytes(),capture_output=True,check=True).stdout,np.float32).astype(float)
h=lambda s:np.zeros(int(s*SR)); g=lambda n,p=1,k=1:mueve(recorta(leer(T/f"g/{n}.mp3")),p,k); j=lambda n:recorta(leer(S/f"{n}_es.mp3"))
an=lambda n:nivela(recorta(leer(T/f"an/{n}.mp3")),-20)
# (anuncio, frases). Nely: voz actual, misma con multilingual_v2, diseñada YkNoRUrXvhGNbcQcohCE, Michelle MbMvLOFbicjtQwgx0j2r (guatemalteca)
B=[("n1",[j("mos_contesta_1"),j("mos_contesta_2"),j("mos_color_1")]),("2",[g("nely0_a_m2_2",1.06),g("nely0_b_m2_A_2",1.06)]),("3",[g("nelyD_a_v3_1",1.18),g("nelyD_b_v3_A_0",1.18)]),("4",[g("nelyG_a_v3_0",1.15,1.22),g("nelyG_b_v3_0",1.2,1.22)]),
# Apawsa: voz actual, misma con multilingual_v2, diseñadas 692cJKY8yax0pymWUIVS y QOpGGBYktTTpzs6Cj4gf
   ("a1",[j("mos_piedras_2"),j("mos_miedo_1")]),("2",[g("apa0_a_m2_0",.85),g("apa0_b_m2_1",1)]),("3",[g("apaD_a_v3_1",1.25),g("apaD_b_v3_0",1.25)]),("4",[g("apaE_a_v3_0",1.4),g("apaE_b_v3_2",1.3)])]
R=[h(.2)]; t=.2
for a,L in B:
    x=an(a); print(f"{sum(map(len,R))/SR:5.1f}s {a}"); R+=[x,h(.25)]
    for z in L: R+=[fundido(nivela(z,-16)),h(.28)]
    R.append(h(.15))
x=np.concatenate(R); escribir(x,AQ/"muestra_acento.mp3",96); print("dura",len(x)/SR)
