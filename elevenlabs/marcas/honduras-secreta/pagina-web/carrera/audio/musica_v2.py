"""Música del Gran Premio: los temas de cada lugar, llevados al mismo tempo, compás y a tonos vecinos, para pasar de zona en zona sin corte.
  circuito_<zona>        16 o 20 compases a 140, empieza en el tiempo 1
  circuito_<zona>_final  última vuelta: 8 compases a 157.5, misma altura, con toda la fuerza
  circuito_tension       percusión sin notas, común a todas las zonas"""
import sys; A_=sys.argv[1:]; sys.argv=["x"]
from musica_carrera import *
Z="mercado cafetal selva playa calle".split(); COM=int(240/140*SR); COMF=int(240/157.5*SR); J=json.loads((SAL/"sonidos.json").read_text())   # 75600 y 67200 muestras por compás, exactas
def rb(x,p,n):
    """bucle -> n muestras, p semitonos. Se estira con vuelta de sobra a los dos lados y se corta el centro"""
    L=len(x); m=L//4; y=np.concatenate([x[-m:],x,x[:m]]); t=L/n
    b=subprocess.run(["ffmpeg","-v","error","-f","f32le","-ac","2","-ar",str(SR),"-i","-","-af",f"rubberband=pitch={2**(p/12):.6f}:tempo={t:.8f}:transients=crisp:detector=percussive:pitchq=quality:channels=together","-f","f32le","-"],input=y.astype(np.float32).tobytes(),capture_output=True,check=True).stdout
    w=np.frombuffer(b,np.float32).reshape(-1,2).astype(float); a=int(round(m/t)); d=len(w)-int(round(len(y)/t)); return w[a:a+n],w[a+n:a+n+int(.1*SR)],d
def capa(z,k): 
    v=J["musica" if z=="mercado" else "musica_"+z]; x=leer(SAL/f"mus_{z}_{k}.mp3",2); x=x[round(v["loop_start"]*SR):round(v["loop_end"]*SR)]; return np.roll(x,-round((v["compas"])*SR),0),round(v["bpm"]*v["dur"]/240)
def env(x):
    h=256; m=x.mean(1) if x.ndim>1 else x; e=np.array([np.sqrt((m[i:i+h]**2).mean()) for i in range(0,len(m)-h,h)]); return np.maximum(0,np.diff(np.log(e+1e-3),prepend=0))
def fase_ms(x,com):
    """a cuántos ms del pulso caen los ataques"""
    o=env(x); per=com/4/256; n=int(len(x)/com*4); P=[o[np.round(np.arange(n)*per+q).astype(int)%len(o)].mean() for q in np.arange(-per/4,per/4,.5)]; return round((np.argmax(P)*.5-per/4)*256/SR*1000)
def cierra(y,sig):
    """el empalme: la cola que seguiría entra fundida al principio"""
    y=y.copy(); k=int(.03*SR); t=np.linspace(0,1,k)[:,None]; y[:k]=y[:k]*np.sqrt(t)+sig[:k]*np.sqrt(1-t); return y
if "tonos" in A_:
    C={z:croma((capa(z,1)[0]+capa(z,2)[0]).mean(1)) for z in Z}; n=lambda c:(c-c.mean())/np.linalg.norm(c-c.mean())
    for a,b in (("calle","mercado"),("mercado","cafetal"),("cafetal","selva"),("selva","playa"),("playa","calle")): print(a,"->",b,{s:round(float(n(C[a])@n(np.roll(C[b],s))),2) for s in range(-4,5)})
TON=dict(mercado=0,cafetal=0,selva=0,playa=0,calle=0)
if (AQ:=Path(__file__).with_name("tonos.json")).exists(): TON=json.loads(AQ.read_text())
def hacer():
    O={}
    for z in Z:
        X=[capa(z,k) for k in(1,2,3,4)]; nb=X[0][1]; b=X[0][0]+X[1][0]*1.05; y,s,d=rb(b,TON[z],nb*COM); y=cierra(y,s); f1=fase_ms(y,COM); y=y*10**((-17.5-lufs(y))/20)
        escribir(con_margen(limita(y,.7)),SAL/f"circuito_{z}.mp3",80); O[f"circuito_{z}"]=dict(dur=round(nb*240/140,6),bpm=140,compas=0,compases=nb)
        t=b+X[2][0]*.8+X[3][0]*.75; w,s,d2=rb(t,TON[z],nb*COMF); w2=np.concatenate([w,s]); best=max(range(0,nb-8+1,1),key=lambda q:(lambda A,B:float((A*B).sum()/np.sqrt((A**2).sum()*(B**2).sum())))(croma(np.resize(w,(2*len(w),2))[q*COMF:q*COMF+COMF].mean(1)),croma(np.resize(w,(2*len(w),2))[(q+8)*COMF:(q+9)*COMF].mean(1))))
        WW=np.concatenate([w,w]); v=cierra(WW[best*COMF:(best+8)*COMF],WW[(best+8)*COMF:(best+8)*COMF+int(.1*SR)]); v=v*10**((-16.5-lufs(v))/20)
        escribir(con_margen(limita(v,.75)),SAL/f"circuito_{z}_final.mp3",80); O[f"circuito_{z}_final"]=dict(dur=round(8*240/157.5,6),bpm=157.5,compas=0,compases=8); print(z,nb,"compases, desde el",best,"| pulso a ms",f1,fase_ms(v,COMF),"| sobra",d,d2,flush=True)
    # percusión común: 4 compases sin notas
    mano=recorta(leer(FXG/"isl_tambor_golpe.mp3"),-50,.001,.1); mano/=np.abs(mano).max(); T=lambda s:np.interp(np.arange(0,len(mano)-1,2**(s/12)),np.arange(len(mano)),mano); AG,ME,GR=T(8),T(4),T(-2); rg=np.random.default_rng(3)
    for com,nom,bpm in ((COM,"circuito_tension",140),(COMF,"circuito_tension_final",157.5)):
        L=4*com; q=com//4; Y=np.zeros(L); n=int(.045*SR); mar=np.diff(rg.normal(size=n)*np.exp(-np.arange(n)/SR*80),prepend=0); mar/=np.abs(mar).max()
        def pon(y,t,g): np.add.at(Y,(int(t)+np.arange(len(y)))%L,g*y)
        for b in range(16):
            for k,(d,g) in enumerate(((GR,.9),(AG,.35),(ME,.6),(AG,.5)) if b%2==0 else ((ME,.75),(AG,.4),(GR,.6),(AG,.6))): pon(d,(b+k/4)*q+abs(TO.h(b*7+k,.003))*SR,g*(1+TO.h(b+k,.06))); pon(mar,(b+k/4)*q,.16*(1.5 if k==2 else 1))
            if b==15:
                for k in range(8): pon((ME,AG)[k%2],(b+k/8)*q,.3+.06*k)
        Y=nivela(Y,-20,.7); escribir(con_margen(Y),SAL/f"{nom}.mp3",48); O[nom]=dict(dur=round(4*240/bpm,6),bpm=bpm,compas=0,compases=4)
    (TMP/"carrera/musica_v2.json").write_text(json.dumps(O)); print(round(sum((SAL/f"{k}.mp3").stat().st_size for k in O)/1e6,2),"MB")
if "hacer" in A_: hacer()
