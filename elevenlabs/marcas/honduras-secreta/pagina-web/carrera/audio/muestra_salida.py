"""muestra_salida.mp3: la salida completa como en el juego (marcas 3.7 s antes, listos 1.75, ¡FUERA! en 0 y después el ánimo): español y luego inglés."""
from crudos import *
S=PAG/"borrador/snd/carrera"; J=json.loads((S/"sonidos.json").read_text()); VJ=json.loads((S/"voces.json").read_text()); FIN=26.5; N=int(FIN*SR); T=np.arange(N)/SR; X=np.zeros((N,2)); MU=np.zeros((N,2)); duck=np.ones(N)
def cru(k,ch=1): v=J[k]; x=leer(S/v["f"][0],ch); return x[round(v["loop_start"]*SR):round(v["loop_end"]*SR)] if v.get("loop") else x
def curva(P): return np.interp(T,[p[0] for p in P],[p[1] for p in P])
def x(k,t,g=1,pan=0.):
    v=J[k]; y=leer(S/v["f"][0]); a=int(t*SR); y=y[:N-a]; X[a:a+len(y)]+=g*v["vol"]*y[:,None]*np.array([1-max(0,pan),1+min(0,pan)])
def bu(k,a,b,g=1): y=cru(k); c=curva([(0,0),(a,0),(a+.12,1),(b,1),(b+.15,0),(FIN,0)]); X[:]+=(g*J[k]["vol"]*y[np.arange(N)%len(y)]*c)[:,None]
def voz(k,t,pan=0.,l="es"):
    y=leer(S/VJ[k][l]); a=int(t*SR); y=y[:N-a]; X[a:a+len(y)]+=y[:,None]*np.array([1-max(0,pan),1+min(0,pan)]); duck[max(0,a-2500):a+len(y)+6000]=.42; return t+len(y)/SR
def mus(k,a,b,t0,g=1.,c=1.2):
    y=cru(k,2); i=np.maximum(0,((T-t0)*SR).astype(int))%len(y); s=curva([(0,0),(max(1e-4,a-c/2),0),(a+c/2,1),(b-c/2,1),(b+c/2,0),(FIN+9,0)]); MU[:]+=g*J[k]["vol"]*y[i]*np.sin(s*np.pi/2)[:,None]

def salida(Y,l,fin):
    bu("publico",Y-6 if l=="en" else .2,Y,.8); x("publico_espera",Y-3.7); x("semaforo_3",Y-3.75,.5); voz("mina_marcas",Y-3.7,0,l); x("semaforo_1",Y-1.8,.5); voz("mina_listos",Y-1.75,0,l)
    voz("mina_fuera",Y,0,l); x("bandera",Y+.02); x("publico_salida",Y+.1); x("semaforo_ya",Y+.12,.5); x("turbo_salida",Y+.3,.8); voz("mina_animo",Y+.95,-.15,l); mus("circuito_calle",Y,fin,Y,.9,.1)
p=leer(S/"musica_presenta.mp3",2); MU[:len(p)]+=.75*p; voz("presenta_1",.5); A1,A2=11.2,20.6; salida(A1,"es",15.6); salida(A2,"en",FIN+2)
HZ=[(0,18),(A1-4,20),(A1-2,34),(A1-1.6,22),(A1-.3,40),(A1+.6,60),(A1+3.5,76),(15.6,60),(16.6,18),(A2-2,34),(A2-1.6,22),(A2-.3,40),(A2+.6,60),(FIN,80)]; f=curva(HZ); ks=[f"motor_mototaxi_{r}" for r in(1,2,3)]; h=[J[k]["hz"] for k in ks]; w=[np.clip((h[1]-f)/(h[1]-h[0]),0,1)]; w+=[1-w[0]-np.clip((f-h[1])/(h[2]-h[1]),0,1),np.clip((f-h[1])/(h[2]-h[1]),0,1)]; am=curva([(0,0),(6,0),(7.5,.6),(A1,1),(15.4,1),(16.2,.5),(A2,1),(FIN,1)])
for k,qq,z in zip(ks,w,h): y=cru(k); ph=np.cumsum(f/z)%len(y); X+=(.2*am*np.sqrt(np.clip(qq,0,1))*np.interp(ph,np.arange(len(y)+1),np.append(y,y[0])))[:,None]
g=np.convolve(duck,np.hanning(6000)/np.hanning(6000).sum(),"same"); Y_=(X+MU*g[:,None])*np.minimum(1,(FIN-T)/1.2)[:,None]; o=Path(__file__).parent/"muestra_salida.mp3"; escribir(nivela(Y_,-15,.85),o,128); print("ok",dur(o))
