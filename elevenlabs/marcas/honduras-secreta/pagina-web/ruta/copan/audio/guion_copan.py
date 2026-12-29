"""Lee GUION_COPAN.md. filas() -> {id:(quién,es,en,cuándo)}. LISTAS = lo que ya se puede grabar."""
import re; from pathlib import Path
FUERA=("cop_tip_gris","cop_fin_record")   # mecánica sin confirmar, reusada del cap. 1
def filas():
    R={}; w=None
    for r in (Path(__file__).parent/"GUION_COPAN.md").read_text().splitlines():
        if r.startswith("## "): w="G" if "Don Guazalo" in r else (re.search(r"\((C|G)\)",r) or [0,None])[1]
        c=[x.strip() for x in r.strip("| ").split("|")]
        if not c[0].startswith("cop_") or len(c)<3: continue
        if c[0].startswith("cop_dato_"): R[c[0]]=("C",c[2],c[3],c[1])
        elif w: R[c[0]]=(w,c[1],c[2],c[3] if len(c)>3 else "")
        else: R[c[0]]=(c[1],c[2],c[3],c[4] if len(c)>4 else "")
    return R
def listas(quien): return {i:v for i,v in filas().items() if v[0] in quien and not i.startswith(FUERA) and v[0] in ("C","G","M","B") and "FRASE" not in v[1]}
# el acento del vos: la voz tiende a decir «quítate»; se escribe la tilde donde cae la fuerza (solo para grabar)
VOS={"Quitate":"Quitáte","Agarrate":"Agarráte","Imaginate":"Imagináte","Subite":"Subíte","Seguime":"Seguíme","Agachate":"Agacháte","Dejate":"Dejáte","Fijate":"Fijáte"}
def dicho(t):
    for a,b in {**VOS,"ch'orti'":"chortí","Ch'orti'":"Chortí"}.items(): t=t.replace(a,b)
    return t
