"""Música de carrera del capítulo 2. copan_1..3 = capas del mismo tema (mismo largo); copan_gris = la capa sin color; carrera_gris = tramo 9."""
import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"audio"))
from comun import *; import musica as U
AQ=Path(__file__).resolve().parent; U.SND=AQ
U.M={"copan":(132,"Joyful, mischievous mototaxi chase down the cobblestone streets of a small Honduran mountain town and through sunflower fields. Bright virtuosic wooden concert marimba plays a catchy original tune, always present in front, with strummed acoustic guitar, bouncy upright bass, light brass accents, hand drums, scraper and shakers, snare with brushes. Warm, sunny, family adventure movie. 132 BPM, F major."),
"carrera_gris":(144,"Racing against a silent grey wave of forgetting that covers an ancient valley, tense and moving but gentle for children, never horror. Fast muted marimba ostinato, low strings pulse, deep soft tom drums, hollow airy pads, a brave French horn line that keeps rising, hopeful undertone. 144 BPM, D minor.")}
U.CAPAS={"copan":{"copan_1":("other","vocals","piano"),"copan_2":("bass","guitar"),"copan_3":("drum",)}}
if __name__=="__main__":
    p=AQ/"mus/loops.json"; J=json.loads(p.read_text()) if p.exists() else {}
    for i in sys.argv[1:] or U.M:
        r=U.hacer(i); print(*r[:-1],flush=True); J.update(r[-1])
        if i=="copan":   # la marimba manda: el bajo salía 5 dB por encima
            for k,o in (("copan_1",-20.5),("copan_2",-23.5),("copan_3",-22.5)):
                f=AQ/f"mus/{k}.mp3"; v=J[k]; x=leer(f,2)[round(v["loop_start"]*SR):round(v["loop_end"]*SR)]; escribir(con_margen(limita(x*10**((o-lufs(x))/20),.72)),f,96)
    if "copan_1" in J:
        v=J["copan_1"]; a,b=round(v["loop_start"]*SR),round(v["loop_end"]*SR); x=leer(AQ/"mus/copan_1.mp3",2)[a:b]; n=len(x); f=np.fft.rfftfreq(n,1/SR)[:,None]; r=np.random.default_rng(7)
        e=np.zeros((n,2)); k=int(3.2*SR); e[:k]=r.normal(size=(k,2))*np.exp(-np.arange(k)/SR*1.9)[:,None]; e/=np.sqrt((e**2).sum(0)); e[0]+=.35
        y=np.fft.irfft(np.fft.rfft(x,axis=0)*np.fft.rfft(e,axis=0)/(1+(f/700)**4)*(f**4/(f**4+90**4)),n,axis=0); escribir(con_margen(nivela(y,-27,.5)),AQ/"mus/copan_gris.mp3",96); J["copan_gris"]=dict(v)
    p.write_text(json.dumps(dict(sorted(J.items())),indent=1))
    for k,v in J.items():
        x=leer(AQ/f"mus/{k}.mp3"); m=int(.09*SR); a,b=int(v["loop_start"]*SR),int(v["loop_end"]*SR); print(k,v["dur"],"LUFS",round(lufs(x),1),"empalme",round(max(np.corrcoef(x[a-m:a+m],x[b-m+o:b+m+o])[0,1] for o in (-1,0,1)),2))
