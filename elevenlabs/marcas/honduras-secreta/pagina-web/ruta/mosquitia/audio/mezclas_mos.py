"""Efectos armados con piezas: trompetilla, tambor que se corta, risas. Actualiza fx.json con todo lo de La Mosquitia e Islas."""
import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"audio"))
from comun import *; import silbidos as SI, efectos_mos as EM; F=EM.F
def suma(P,L):
    y=np.zeros(int(L*SR))
    for x,t,g in P: p=max(0,int(t*SR)); m=min(len(x),len(y)-p); y[p:p+m]+=x[:m]*g
    return y
def trompetilla():
    a=SI.nota(.30,SI.E6,SI.C6,"nely")*.5; a=a/np.abs(a).max()*.35; n=int(.25*SR); aire=np.diff(np.random.default_rng(2).normal(size=n+1))*np.hanning(n)*.05; b=leer(SND/"fx/mos_boca.mp3"); SI.sale(suma([(a,0,1),(aire,.30,1),(b/np.abs(b).max(),.52,.7)],.52+len(b)/SR),"mos_trompetilla",-18)
def tambor():
    g=leer(SND/"fx/isl_tambor_golpe.mp3"); P=[]; r=np.random.default_rng(4)
    for k,(t,v) in enumerate(((0,1),(.5,.55),(.75,.7),(1.,1),(1.5,.55),(1.75,.7),(2.,1),(2.5,.6))): P.append((g if v==1 else np.interp(np.arange(0,len(g),1.26),np.arange(len(g)),g),t+float(r.normal())*.006,v*.7))
    y=suma(P,2.62); k=int(.05*SR); y[-k:]*=np.linspace(1,0,k)   # el último golpe se queda a medias
    X=np.fft.rfft(y); f=np.fft.rfftfreq(len(y),1/SR); y=np.fft.irfft(X/(1+(f/2200)**4),len(y)); SI.sale(SI.sala(y,1.6,.55,2200,.75),"mos_tambor_corta",-22,.6,.4)
def risas():
    R={q:leer(TMP/f"cap3/risa_{q}.mp3") for q in ("Nely","Dulce","Colmillín") if (TMP/f"cap3/risa_{q}.mp3").exists()}
    if len(R)<3:
        import cap3_islas as V
        for q,t in (("Nely","Ja, ja, ja, ja."),("Dulce","Je, je, je."),("Colmillín","¡Ja, ja, ja!")):
            o=TMP/f"cap3/risa_{q}_s.mp3"; o.exists() or el("tts",f"[{'giggles, little girl' if q=='Nely' else 'soft chuckle' if q=='Dulce' else 'laughs'}] {t}","-o",o,"--voice",V.VZ[q][0],"--model","eleven_v3","--lang","es","--stability",.5); R[q]=recorta(leer(V.tuerce(o,q)))
    n=lambda x:nivela(x,-20,.7); L=2.6; y=suma([(n(R["Nely"]),0,1),(n(R["Dulce"]),.22,.7),(n(R["Colmillín"]),.40,.8)],L); SI.sale(recorta(y),"mos_risas",-18,.7,.5)
if __name__=="__main__":
    trompetilla(); tambor(); risas(); p=SND/"fx.json"; J=json.loads(p.read_text())
    for i in [*F,"mos_trompetilla","mos_tambor_corta","mos_risas"]:
        x=leer(SND/f"fx/{i}.mp3"); L=len(x)/SR; J[i]={"dur":round(L-.2,5),"loop":True,"loop_start":.1,"loop_end":round(L-.1,5)} if i.endswith("_loop") else {"dur":round(L,2),"loop":False}; print(i,J[i]["dur"],round(lufs(x),1))
    p.write_text(json.dumps(dict(sorted(J.items())),ensure_ascii=False,indent=1))
