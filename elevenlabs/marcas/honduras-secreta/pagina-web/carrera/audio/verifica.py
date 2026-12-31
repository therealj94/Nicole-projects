"""Transcribe otra vez los archivos finales de voz y mide volumen."""
from voces_carrera import *
J=json.loads((SAL/"voces.json").read_text()); S=sys.argv[1:]
def v(a):
    i,l=a; f=SAL/J[i][l]; t=D/f"fin_{f.stem}.txt"; el("stt",f,"-o",t,"--lang",l); s=" ".join(re.sub(r"\d\d:\d\d:\d\d,\d+ -->.*|\[speaker_\d\]|^\d+$","",t.read_text(),flags=re.M).split()); return f.stem,difflib.SequenceMatcher(None,norm(s),norm(J[i]["t_"+l])).ratio(),lufs(leer(f)),s,J[i]["t_"+l]
with cf.ThreadPoolExecutor(6) as ex: R=list(ex.map(v,[(i,l) for i in J for l in("es","en")]))
print("exactas",sum(r[1]>=.99 for r in R),"de",len(R),"LUFS",min(r[2] for r in R),"a",max(r[2] for r in R))
for r in R:
    if r[1]<.99: print(r)
