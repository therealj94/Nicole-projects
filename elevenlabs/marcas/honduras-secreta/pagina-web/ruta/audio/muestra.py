"""Muestra mezclada: voces, efectos y música en orden de historia."""
from comun import *
N=int(82*SR); voz=np.zeros((N,2)); fx=voz.copy(); mus=voz.copy(); J=json.loads((SND/"mus/loops.json").read_text())
def pon(b,x,t,g=1):
    a=int(t*SR); x=x[:max(0,N-a)]; b[a:a+len(x)]+=x*g
def V(i,t,l="es"): x=leer(SND/f"{i}_{l}.mp3"); pon(voz,np.repeat(x[:,None],2,1),t); return t+len(x)/SR
def X(i,t,g=.6): x=leer(SND/f"fx/{i}.mp3"); pon(fx,np.repeat(x[:,None],2,1),t,g)
def M(i,t,d,g=.9,e=.6,entra=0):
    v=J[i]; x=leer(SND/f"mus/{i}.mp3",2)[round(v["loop_start"]*SR):round(v["loop_end"]*SR)]; n=int(d*SR)
    x=np.concatenate([x]*(n//len(x)+1))[:n].copy(); x[:int(entra*SR)]=0; pon(mus,fundido(x,e,e),t,g)
M("mapa",0,14); X("corazon",.3,.5)
t=V("c1_ap_1",.8); t=V("c1_ap_2",t+.3); X("explosion",t,.8); t=V("c1_ap_3",t+.9)
M("feria",13.5,13); t=V("m1_ini",14); [X("moneda",17+k*.35) for k in range(4)]; [X(f"combo_{k}",18.6+k*.35) for k in range(1,6)]; X("vaca",21,.6); V("pelito_1",21.8); X("cohete_sube",22.8); X("cohete_revienta",23.9); X("bum_grave",23.9); V("cohetes",24.6)
M("arrecife",26.5,14); V("m2_ini",27); X("jade",31); X("jade",31.8); X("slowmo_in",32.8,.8); X("tiburon_salta",33.6,.9); V("tiburon",34); X("slowmo_out",37.6,.8); X("chapuzon",38.5,.8); V("m2_fin",39.2)
M("tormenta",41,9.5); V("m3_ini",41.6); X("rayo",46,.9); V("rayo",46.9); X("trueno",47.5)
M("tortugas",50.5,8.5); t=V("m4_ini",51); V("perder_1",55,"en"); V("record_1",57)
M("persecucion_1",59.5,20); M("persecucion_2",59.5,20,entra=4.8); M("persecucion_3",59.5,20,entra=9.6)
V("m5_ini",60); X("chatarra_loop",61.5,.7); V("m5_f2",64); X("olla",68); V("m5_f3",68.3); V("tronco",71.2); X("explosion",72.4,.9); X("olla",73.4); V("m5_fin",74.2,"en"); X("victoria",77)
env=np.abs(voz).max(1); k=int(.05*SR); e=np.convolve(env,np.ones(k*4)/(k*4),"same"); duck=1-.5*np.clip(e/.05,0,1)
z=voz+fx+mus*duck[:,None]*.8; z=nivela(fundido(z,.01,1.2),-16,.85); escribir(z,AQUI/"muestra.mp3",128); print(dur(AQUI/"muestra.mp3"),lufs(z),np.abs(z).max())
