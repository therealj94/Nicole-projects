"""muestra_v2.mp3: el Gran Premio en unos 48 s, con los archivos y las reglas que usa el juego (t0 común, cruces de zona, última vuelta)."""
from crudos import *
S=PAG/"borrador/snd/carrera"; J=json.loads((S/"sonidos.json").read_text()); VJ=json.loads((S/"voces.json").read_text()); FIN=47.5; N=int(FIN*SR); T=np.arange(N)/SR; X=np.zeros((N,2)); MU=np.zeros((N,2)); duck=np.ones(N)
def cru(k,ch=1): v=J[k]; x=leer(S/v["f"][0],ch); return x[round(v["loop_start"]*SR):round(v["loop_end"]*SR)] if v.get("loop") else x
def curva(P): return np.interp(T,[p[0] for p in P],[p[1] for p in P])
def x(k,t,g=1,pan=0.):
    v=J[k]; y=leer(S/v["f"][0]); a=int(t*SR); y=y[:N-a]; X[a:a+len(y)]+=g*v["vol"]*y[:,None]*np.array([1-max(0,pan),1+min(0,pan)])
def bu(k,a,b,g=1): y=cru(k); c=curva([(0,0),(a,0),(a+.12,1),(b,1),(b+.15,0),(FIN,0)]); X[:]+=(g*J[k]["vol"]*y[np.arange(N)%len(y)]*c)[:,None]
def voz(k,t,pan=0.):
    y=leer(S/VJ[k]["es"]); a=int(t*SR); y=y[:N-a]; X[a:a+len(y)]+=y[:,None]*np.array([1-max(0,pan),1+min(0,pan)]); duck[max(0,a-2500):a+len(y)+6000]=.42; return t+len(y)/SR
def mus(k,a,b,t0,g=1.,c=1.2):
    y=cru(k,2); i=np.maximum(0,((T-t0)*SR).astype(int))%len(y); s=curva([(0,0),(max(1e-4,a-c/2),0),(a+c/2,1),(b-c/2,1),(b+c/2,0),(FIN+9,0)]); MU[:]+=g*J[k]["vol"]*y[i]*np.sin(s*np.pi/2)[:,None]
p=leer(S/"musica_presenta.mp3",2); MU[:len(p)]+=.75*p; bu("publico",.2,14,1); e=voz("presenta_1",.5); 
Y=11.2; x("semaforo_3",Y-3); voz("cuenta_3",Y-3.0); x("semaforo_2",Y-2); voz("cuenta_2",Y-2.0); x("semaforo_1",Y-1); voz("cuenta_1",Y-1.0); x("semaforo_ya",Y); voz("cuenta_ya",Y+.05); x("turbo_salida",Y+.25); voz("arranque_bien_1",Y+1.25)
U=33.; en=J["ultima_vuelta"]["entra"]
Z=[("calle",Y,14.4),("mercado",14.4,19.6),("cafetal",19.6,24.4),("selva",24.4,28.8),("playa",28.8,U+.3)]
for k,(z,a,b) in enumerate(Z): mus(f"circuito_{z}",a,b,Y,1,1.2 if k else .1)
F=U+en; mus("circuito_calle_final",F,40.6,F,1.05,.1); mus("circuito_playa_final",40.6,43.4,F,1.05); 
x("caja",14.8); x("ruleta",15.1); x("ruleta_para",16.35); voz("explica_mango",16.5); x("mango_usar",18.6); bu("mango_viaja",18.7,19.4); x("mango_pega",19.5); voz("le_diste_kevin",19.75); voz("kevin_choca_2",21.9,-.35)
x("abejas_usar",23.7,.6,.5); bu("abejas_viaja",24.0,26.4); x("peligro",24.2); voz("te_tiran_abejas",24.6); x("cafe_usar",26.4); bu("cafe_viaja",26.6,28.4); x("abejas_esquiva",26.6)
x("jicara_usar",28.9); x("llanta_usar",29.7,.7,-.5); bu("llanta_viaja",29.8,30.7,.8); x("jicara_pega",30.7); voz("te_salva_jicara",31.0)
x("ultima_vuelta",U); voz("ultima_vuelta_1",U+.35); voz("te_pasa_guazalo",36.6); x("lodo_usar",38.6); x("lodo_viaja",38.8); x("lodo_pega",39.9); voz("guazalo_choca_2",40.2,.3); bu("circuito_tension_final",38.5,43.3,.8)
x("meta",43.4); voz("meta_1",43.5); q=cru("musica_podio",2); a=int(45.0*SR); w=q[:N-a]*np.minimum(1,np.arange(N-a)/SR/.5)[:,None]; MU[a:]+=.55*w; voz("podio_1",45.4)
f=curva([(0,20),(Y,22),(Y+.6,60),(16,70),(18,64),(26.4,66),(27,84),(28.4,74),(33,70),(40,84),(43.4,80),(45,20),(FIN,15)]); ks=[f"motor_mototaxi_{r}" for r in(1,2,3)]; h=[J[k]["hz"] for k in ks]; w=[np.clip((h[1]-f)/(h[1]-h[0]),0,1)]; w+=[1-w[0]-np.clip((f-h[1])/(h[2]-h[1]),0,1),np.clip((f-h[1])/(h[2]-h[1]),0,1)]; am=curva([(0,0),(7,0),(8,.7),(Y,1),(43.4,1),(45.5,0),(FIN,0)])
for k,qq,z in zip(ks,w,h): y=cru(k); ph=np.cumsum(f/z)%len(y); X+=(.24*am*np.sqrt(np.clip(qq,0,1))*np.interp(ph,np.arange(len(y)+1),np.append(y,y[0])))[:,None]
g=np.convolve(duck,np.hanning(6000)/np.hanning(6000).sum(),"same"); Y_=(X+MU*g[:,None])*np.minimum(1,(FIN-T)/1.4)[:,None]; o=Path(__file__).parent/"muestra_v2.mp3"; escribir(nivela(Y_,-15,.85),o,128); print("ok",lufs(Y_),dur(o))
