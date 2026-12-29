"""Lee GUION_OAK_V3.md: {id:(quién, es, en)}"""
import re; from pathlib import Path
def filas():
    R={}; w=None
    for r in (Path(__file__).parent/"GUION_OAK_V3.md").read_text().splitlines():
        if r.startswith("## "): m=re.search(r"\((C|G)\)",r); w=m and m[1]
        c=[x.strip() for x in r.strip("| ").split("|")]
        if c[0].startswith("oak_") and not c[0].startswith("oak_risa"):
            q,es,en=(c[1],c[2],c[3]) if c[1] in "CG" else (w,c[1],c[2]); assert q,c; R[c[0]]=(q,es,en)
    return R
RETIRADAS=("oak_gana_1","oak_gana_3","oak_olla_1","oak_pierde_1","oak_golpe_3","c1_fi_2","c1_fi_3")
