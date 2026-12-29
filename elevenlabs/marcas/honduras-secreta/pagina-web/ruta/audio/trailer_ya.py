"""tr_col_titulo_ya_b: "Colmillín: Ruta Catracha. Ya disponible." (reemplaza a "Próximamente"; eleven_v4 como las _b)."""
from trailer import *
t="Colmillín: Ruta Catracha. ¡Ya disponible!"; A=leer(SAL/"tr_col_titulo_b.mp3"); R=hu.huella(A)
def uno(n):
    o=D/f"titulo_ya_{n}.mp3"
    o.exists() or el("tts",("[confident, movie trailer title]","[proud, warm, clear]")[n%2]+" "+(t if n%4<2 else "Colmillín: Ruta Catracha. Ya disponible."),"-o",o,"--voice",C,"--model","eleven_v4","--lang","es","--stability",.5)
    j=Path(f"{o}.txt"); j.exists() or el("stt",o,"-o",j,"--lang","es"); s=" ".join(j.read_text().split("]")[-1].split())
    x=recorta(leer(o)); return n,len(x)/SR,hu.pareja(hu.huella(x),R),hu.tono(x),difflib.SequenceMatcher(None,nz(j.read_text()),nz(t)).ratio(),x,s
with cf.ThreadPoolExecutor(4) as ex: Z=list(ex.map(uno,range(8)))
print("anterior",round(len(A)/SR,2),"tono",round(hu.tono(A)))
for z in Z: print(z[0],f"{z[1]:.2f}s voz {z[2]:.2f} tono {z[3]:.0f} stt {z[4]:.2f}",z[6])
z=max(Z,key=lambda z:z[2]-4*max(0,.97-z[4])-3*max(0,z[1]-3.35)-.003*abs(z[3]-hu.tono(A)))
f=SAL/"tr_col_titulo_ya_b.mp3"; x=z[5]; escribir(nivela(fundido(x-x.mean()),-16,.82),f,128); y=leer(f); print("->",z[0],dur(f),lufs(y),np.abs(y).max())
