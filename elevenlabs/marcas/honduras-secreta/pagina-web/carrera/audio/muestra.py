"""muestra.mp3: una carrera de 42 s con todo sonando junto, para escuchar el conjunto."""
from crudos import *
S=PAG/"borrador/snd/carrera"; J=json.loads((S/"sonidos.json").read_text()); N=int(42*SR); T=np.arange(N)/SR; X=np.zeros((N,2)); duck=np.ones(N)
def sin(k,ch=1): v=J[k]; x=leer(S/v["f"][0],ch); return x[round(v["loop_start"]*SR):round(v["loop_end"]*SR)] if v.get("loop") else x
def curva(P): return np.interp(T,[p[0] for p in P],[p[1] for p in P])
def x(k,t,g=1,pan=0.): y=leer(S/(k if k.endswith("mp3") else J[k]["f"][0])); a=int(t*SR); y=y[:N-a]; X[a:a+len(y)]+=g*(J[k]["vol"] if k in J else 1)*y[:,None]*np.array([1-max(0,pan),1+min(0,pan)])
def voz(k,t,pan=0.): f=f"{k}_es.mp3"; d=len(leer(S/f)); a=int(t*SR); duck[max(0,a-2000):a+d+4000]=.6; x(f,t,1,pan)
M=[(0,0),(3.4,0),(3.5,1),(42,1)]; C=[M,[(0,0),(3.5,0),(4,.75),(14,.75),(15,1),(42,1)],[(0,0),(15,0),(16,.8),(24,.8),(26,1),(42,1)],[(0,0),(24,0),(26,.8),(36,1),(42,1)]]
for k,c in zip(J["_uso"]["orden_capas"],C): y=sin(k,2); i=(np.arange(N)-int((3.5-J[k]["compas"])*SR))%len(y); X+=.55*y[i]*curva(c)[:,None]
for tipo,g,hz,p in (("mototaxi",.34,[(0,17),(3.4,20),(6,48),(9,62),(9.6,48),(13,64),(18,70),(18.6,50),(22,68),(27,84),(30,70),(36,76),(40,82),(41,30),(42,20)],0),("chatarra",.0,[(0,11),(42,11)],0)):
    if not g: continue
    f=curva(hz); ks=[f"motor_{tipo}_{r}" for r in(1,2,3)]; h=[J[k]["hz"] for k in ks]; w=[np.clip((h[1]-f)/(h[1]-h[0]),0,1)]; w+=[1-w[0]-np.clip((f-h[1])/(h[2]-h[1]),0,1),np.clip((f-h[1])/(h[2]-h[1]),0,1)]
    for k,q,z in zip(ks,w,h): y=sin(k); ph=np.cumsum(f/z)%len(y); X+=(g*np.sqrt(np.clip(q,0,1))*np.interp(ph,np.arange(len(y)+1),np.append(y,y[0])))[:,None]
y=sin("derrape"); d=y[np.arange(N)%len(y)]*curva([(0,0),(9,0),(9.2,1),(10.9,1),(11.1,0),(18,0),(18.2,1),(19.4,1),(19.6,0),(42,0)])*.5; X+=d[:,None]
for t in (.5,1.5,2.5): x("cuenta",t)
x("cuenta_ya",3.5); voz("salida_1",4.3); voz("kevin_salida_1",6.6,-.4); x("nivel1",9.8); x("nivel2",10.5); x("impulso",11.05); voz("derrape_bien_2",11.5); x("roce",13.4,1,.6); voz("guazalo_pasa_1",13.6,.4); x("caja",15.6); x("cohete",16.4); x("roce",17.1); voz("rebasa_1",17.4); x("aviso",20); x("llanta",21.3); voz("choque_1",21.6); voz("camila_pasa_1",23.6,-.4)
voz("ultimo_1",25.4); x("reloj",27.6); x("salto",28.8); x("voltereta",29.3); x("cae_bien",30.2); x("fuera",32.6); voz("guazalo_fuera_1",32.8,.4); voz("fuera_rival_4",35.2); x("ronda",36.6); voz("ronda_2",37.6); x("portal",39.9)
X*=1; X=X*np.minimum(1,(42-T)/1.2)[:,None]; escribir(nivela(X,-15,.85),Path(__file__).parent/"muestra.mp3",128); print("ok",lufs(X))
