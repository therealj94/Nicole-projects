"""voces_mina.mp3 y voces_beto.mp3: tres opciones numeradas por personaje."""
import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"audio"))
from comun import *; T=TMP/"copan"; D=TMP/"num"; AQ=Path(__file__).resolve().parent; s=lambda t: np.zeros(int(t*SR))
for q,V in (("mina",("d0","d2","luisa")),("beto",("natalia","carito","blackie"))):
    m=[s(.2)]
    for n,v in enumerate(V,1): m+=[nivela(recorta(leer(D/f"op{n}.mp3")),-20,.8),s(.4),nivela(fundido(recorta(leer(T/f"{q}_{v}.mp3"))),-17,.82),s(1.0)]
    escribir(np.concatenate(m),AQ/f"voces_{q}.mp3",128); print(q,dur(AQ/f"voces_{q}.mp3"))
