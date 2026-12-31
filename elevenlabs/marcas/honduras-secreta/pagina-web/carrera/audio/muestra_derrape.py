"""muestra_derrape.mp3: Colmillín enseña el derrape y luego suena en los cuatro pisos."""
from crudos import *
S=PAG/"borrador/snd/carrera"; J=json.loads((S/"sonidos.json").read_text()); VJ=json.loads((S/"voces.json").read_text()); FIN=27.; N=int(FIN*SR); T=np.arange(N)/SR; X=np.zeros((N,2)); MU=np.zeros((N,2)); duck=np.ones(N)
def cru(k,ch=1): v=J[k]; x=leer(S/v["f"][0],ch); return x[round(v["loop_start"]*SR):round(v["loop_end"]*SR)] if v.get("loop") else x
def curva(P): return np.interp(T,[p[0] for p in P],[p[1] for p in P])
def x(k,t,g=1,pan=0.):
    v=J[k]; y=leer(S/v["f"][0]); a=int(t*SR); y=y[:N-a]; X[a:a+len(y)]+=g*v["vol"]*y[:,None]*np.array([1-max(0,pan),1+min(0,pan)])
def bu(k,a,b,g=1): y=cru(k); c=curva([(0,0),(a,0),(a+.12,1),(b,1),(b+.15,0),(FIN,0)]); X[:]+=(g*J[k]["vol"]*y[np.arange(N)%len(y)]*c)[:,None]
def voz(k,t,pan=0.,l="es"):
    y=leer(S/VJ[k][l]); a=int(t*SR); y=y[:N-a]; X[a:a+len(y)]+=y[:,None]*np.array([1-max(0,pan),1+min(0,pan)]); duck[max(0,a-2500):a+len(y)+6000]=.42; return t+len(y)/SR
def mus(k,a,b,t0,g=1.,c=1.2):
    y=cru(k,2); i=np.maximum(0,((T-t0)*SR).astype(int))%len(y); s=curva([(0,0),(max(1e-4,a-c/2),0),(a+c/2,1),(b-c/2,1),(b+c/2,0),(FIN+9,0)]); MU[:]+=g*J[k]["vol"]*y[i]*np.sin(s*np.pi/2)[:,None]


def pisa(p,a,b_):
    y=cru("desliza_"+p); c=curva([(0,0),(a,0),(a+.08,1),(b_,1),(b_+.1,0),(FIN,0)]); X[:]+=(J["desliza_"+p]["vol"]*y[np.arange(N)%len(y)]*c)[:,None]
def derr(t,p,nv,voces=0,d=(.55,1.1,1.8)):
    """saltito en t; cae a .3; niveles; suelta"""
    x("saltito",t); x("saltito_cae",t+.32); a=t+.34; f=a+(d[nv-1]+.45); pisa(p,a,f); y=cru("chispas"); c=curva([(0,0),(a+d[0],0),(a+d[0]+.05,1),(f,1),(f+.05,0),(FIN,0)]); X[:]+=(J["chispas"]["vol"]*y[np.arange(N)%len(y)]*c)[:,None]
    for n in range(nv): x(f"chispa_{n+1}",a+d[n])
    x(f"turbo_{nv}",f); return f
mus("circuito_calle",0.01,FIN+3,-2,.75,.02)
voz("derrape_salta",1.0); e=derr(2.1,"adoquin",3,d=(1.5,2.6,3.7)); voz("derrape_gira",2.6); voz("derrape_solta",e-.75)
E1=derr(9.2,"adoquin",1); E2=derr(12.0,"tierra",2); E3=derr(15.6,"madera",2); E4=derr(19.2,"arena",3); voz("derrape_bien_2",E4+.9); print([round(v,2) for v in (e,E1,E2,E3,E4)])
P=[(0,48)]; 
for g,u in ((e,82),(E1,68),(E2,74),(E3,74),(E4,84)): P+=[(g-1,52),(g,54),(g+.4,u),(g+1.3,60)]
f=curva(P+[(FIN,64)]); ks=[f"motor_mototaxi_{r}" for r in(1,2,3)]; h=[J[k]["hz"] for k in ks]; w=[np.clip((h[1]-f)/(h[1]-h[0]),0,1)]; w+=[1-w[0]-np.clip((f-h[1])/(h[2]-h[1]),0,1),np.clip((f-h[1])/(h[2]-h[1]),0,1)]
for k,qq,z in zip(ks,w,h): y=cru(k); ph=np.cumsum(f/z)%len(y); X+=(.17*np.sqrt(np.clip(qq,0,1))*np.interp(ph,np.arange(len(y)+1),np.append(y,y[0])))[:,None]
g=np.convolve(duck,np.hanning(6000)/np.hanning(6000).sum(),"same"); Y_=(X+MU*g[:,None])*np.minimum(1,(FIN-T)/1.2)[:,None]; o=Path(__file__).parent/"muestra_derrape.mp3"; escribir(nivela(Y_,-15,.85),o,128); print("ok",dur(o))
