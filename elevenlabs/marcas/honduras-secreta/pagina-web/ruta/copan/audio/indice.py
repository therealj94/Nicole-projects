"""Pone las frases cop_* en borrador/snd/ruta/voces.json con textos y duraciones."""
import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"audio"))
from comun import *; from guion_copan import filas,RETIRADAS
p=SND/"voces.json"; J=json.loads(p.read_text()); N={"M":"Doña Mina","B":"Beto"}
F={**filas(),"cop_risa_m":("M","(risa)","(laugh)",""),"cop_risa_b":("B","(risa)","(laugh)","")}
for i,(w,es,en,_) in F.items():
    f=[SND/f"{i}_{l}.mp3" for l in ("es","en")]
    if all(q.exists() for q in f):
        J[i]={"who":N.get(w,w),"es":es,"en":en,"dur_es":dur(f[0]),"dur_en":dur(f[1])}
        if i in RETIRADAS: J[i]["retirada"]="historia versión 2"
        if w in N: J[i]["lengua"]="español catracho"
p.write_text(json.dumps(J,ensure_ascii=False,indent=1)); print("cop_ en voces.json:",sum(k.startswith("cop_") for k in J))
