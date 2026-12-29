"""Los 4 avisos y la melodía escondida de La Mosquitia: inventados para el juego (no son tradición miskita). Todo sale de NOTAS, así juego y cine suenan igual.
Tono La mayor: izquierda Mi6→Do#6 (cae) · derecha Do#6→Fa#6 (sube) · arriba La6 (aguda) · abajo La5 (larga, «ya llegué»). uso: silbidos.py"""
import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"audio"))
from comun import *
E6,C6,F6,A6,A5=1318.51,1108.73,1479.98,1760.,880.
NOTAS=[("izq",0.,.40,E6,C6),("der",.50,.40,C6,F6),("arriba",1.02,.30,A6,A6),("abajo",1.44,.96,A5,A5)]; TOTAL=2.40
R=np.random.default_rng(3)
def ruido(n,f0,ancho):
    """aire alrededor de la nota"""
    z=R.normal(size=n); y=0; t=np.arange(n)/SR; k=int(SR/(np.pi*ancho)); w=np.hanning(2*k+1); w/=np.sqrt((w**2).sum()); fa=2*np.pi*np.cumsum(f0)/SR
    return np.convolve(z,w,"same")*np.cos(fa)+np.convolve(R.normal(size=n),w,"same")*np.sin(fa)
def nota(d,a,b,q="papa",cae=0.):
    n=int(d*SR); u=np.linspace(0,1,n); t=np.arange(n)/SR; s=1/(1+np.exp(-(u-.5)*(11 if q!="nely" else 8))); s=(s-s[0])/(s[-1]-s[0]); f=a*(b/a)**s
    vib={"papa":.006,"apawsa":.010,"nely":.004}[q]; hz={"papa":5.2,"apawsa":7.5,"nely":4.3}[q]
    if d>.6: f=f*(1+vib*np.sin(2*np.pi*hz*t)*np.clip((t-.25)/.25,0,1))
    f=f*(1-{"papa":.05,"apawsa":.08,"nely":.07}[q]*np.exp(-t/.018))   # entra un poquito por debajo
    if q=="nely": g=np.interp(np.linspace(0,1,n),np.linspace(0,1,9),R.normal(size=9)); f=f*(1+.011*g)
    if cae: f=f*(1-cae*np.clip((u-.35)/.65,0,1)**1.6)
    fa=2*np.pi*np.cumsum(f)/SR; h={"papa":(.05,.012),"apawsa":(.22,.09),"nely":(.03,.01)}[q]
    y=np.sin(fa)+h[0]*np.sin(2*fa)+h[1]*np.sin(3*fa); y=y+{"papa":.10,"apawsa":.10,"nely":.22}[q]*ruido(n,f,130)
    if q=="apawsa": y=y*(1+.16*np.sin(2*np.pi*34*t))
    at,re={"papa":(.030,.09),"apawsa":(.012,.05),"nely":(.04,.10)}[q]; re=.30 if d>.6 else re
    e=np.minimum(1,t/at)**.7*np.minimum(1,(d-t)/re)**1.3
    if d>.6: e=e*(1-.35*u)
    if cae: e=e*(1-u)**1.2
    return y*e
def sala(x,seg,mojado,corte=4200,cola=1.):
    n=int(seg*SR); t=np.arange(n)/SR; r=np.random.default_rng(9).normal(size=n)*np.exp(-6.9*t/seg); X=np.fft.rfft(r); f=np.fft.rfftfreq(n,1/SR); r=np.fft.irfft(X*(f/500)**2/(1+(f/500)**2)/(1+(f/corte)**4),n); r[:int(.012*SR)]=0; r/=np.sqrt((r**2).sum())
    m=len(x)+int(cola*SR); N=1<<int(np.ceil(np.log2(m+n))); w=np.fft.irfft(np.fft.rfft(x,N)*np.fft.rfft(r,N),N)[:m]; y=np.zeros(m); y[:len(x)]=x; return y+mojado*w
def melodia(q,notas=NOTAS,**k):
    y=np.zeros(int(TOTAL*SR)+10)
    for i,(_,a,d,f,g) in enumerate(notas):
        dt=float(R.uniform(-.025,.03)) if q=="nely" and i else 0; z=nota(d,f,g,q,**k); p=int((a+max(0,dt))*SR); m=min(len(z),len(y)-p); y[p:p+m]+=z[:m]
    return y
def sale(x,i,l=-19,pico=.7,fin=.2): x=fundido(x,.001,fin); x=nivela(x,l,pico); escribir(x,SND/f"fx/{i}.mp3",64); return x
if __name__=="__main__":
    J=json.loads((SND/"fx.json").read_text()); D={}
    ap=sala(melodia("apawsa"),1.0,.10,cola=.5); G=nivela(ap,-19,.7); g=np.abs(G).max()/np.abs(ap).max()
    D["mos_silbo_apawsa"]=G
    # avisos del juego: las mismas notas, cortadas de la misma interpretación
    seca=melodia("apawsa")
    for n,a,d,_,_ in NOTAS:
        z=sala(seca[int(a*SR):int((a+d)*SR)],1.0,.10,cola=.25)*g; D["mos_silbo_"+(n if n!="arriba" else "arriba_1")]=z
        if n=="arriba":
            c=seca[int(a*SR):int((a+d)*SR)]; k=int(.15*SR); c=c[:k]*np.minimum(1,(k-np.arange(k))/(.04*SR)); D["mos_silbo_arriba"]=sala(np.concatenate([c,np.zeros(int(.06*SR)),c]),1.0,.10,cola=.25)*g
    for n in ("izq","der","arriba_1","arriba","abajo"):   # eco: respuesta suave cuando el jugador acierta
        D["mos_eco_"+n]=sala(D["mos_silbo_"+n]*.30,2.0,.9,3000,.9)
    D["mos_silbo_papa"]=nivela(sala(melodia("papa"),1.5,.16,cola=.9),-19,.7)
    D["mos_silbo_papa_lejos"]=nivela(sala(melodia("papa")*.5,2.6,1.0,2600,1.6),-25,.5)   # del otro lado de la laguna y desde el barco
    D["mos_silbo_nely"]=nivela(sala(melodia("nely"),1.2,.12,cola=.6),-20,.7)
    x=melodia("papa"); t=np.arange(len(x))/SR; b=np.zeros(len(x)+int(1.5*SR))
    for n,a,d,f0,f1 in NOTAS:   # campanita de jade debajo de cada nota
        f=f1; u=np.arange(int(1.5*SR))/SR; z=(np.sin(2*np.pi*f/2*u)*np.exp(-u*3.2)+.5*np.sin(2*np.pi*f*1.003*u)*np.exp(-u*4)+.2*np.sin(2*np.pi*f*2.76/2*u)*np.exp(-u*9))*(1-np.exp(-u*300)); p=int((a+d*.6)*SR); b[p:p+len(z)]+=z[:len(b)-p]
    y=sala(x*(1+.12*np.sin(2*np.pi*6*t)),2.4,.7,3200,1.5); b=sala(b,2.4,.5,5000,.0); m=max(len(y),len(b)); D["mos_silbo_papa_jade"]=nivela(np.pad(y,(0,m-len(y)))+.30*np.pad(b,(0,m-len(b))),-20,.7)
    z=np.zeros(int(1.5*SR)); a=nota(.40,E6,C6,"apawsa"); c=nota(.62,C6,F6,"apawsa",cae=.22); z[:len(a)]+=a; p=int(.5*SR); z[p:p+len(c)]+=c*.8; D["mos_silbo_medio"]=nivela(sala(z,1.0,.10,cola=.2),-20,.7)
    for i,x in D.items():
        x=fundido(x,.001,.12); escribir(x,SND/f"fx/{i}.mp3",64); J[i]={"dur":round(len(x)/SR,2),"loop":False}; print(i,J[i]["dur"],round(lufs(x),1),round(np.abs(x).max(),2))
    N=[{"nota":n,"ini":a,"dur":d} for n,a,d,_,_ in NOTAS]
    for i in ("mos_silbo_apawsa","mos_silbo_papa","mos_silbo_papa_lejos","mos_silbo_papa_jade","mos_silbo_nely"): J[i]["notas"]=N
    (SND/"fx.json").write_text(json.dumps(dict(sorted(J.items())),ensure_ascii=False,indent=1))
