"""Muestra del recorrido de Oak Ridge (surf y vuelo) y comparación antes/ahora de Don Guazalo."""
from comun import *
N=int(64*SR); B={k:np.zeros((N,2)) for k in ("voz","fx","mus")}; J=json.loads((SND/"mus/loops.json").read_text()); FX=json.loads((SND/"fx.json").read_text())
def pon(b,x,t,g=1):
    a=int(t*SR); x=x[:max(0,N-a)]; B[b][a:a+len(x)]+=(np.repeat(x[:,None],2,1) if x.ndim==1 else x)*g
def V(i,t,l="es"): pon("voz",leer(SND/f"{i}_{l}.mp3"),t)
def X(i,t,g=.6): pon("fx",leer(SND/f"fx/{i}.mp3"),t,g)
def trozo(x,v): return x[round(v["loop_start"]*SR):round(v["loop_end"]*SR)]
def A(i,t,d,g=.7,e=.5):
    x=trozo(leer(SND/f"fx/{i}.mp3"),FX[i]); n=int(d*SR); x=np.concatenate([x]*(n//len(x)+1))[:n]; pon("fx",fundido(x,e,e),t,g)
def M(k,entra,sale=62):
    x=trozo(leer(SND/f"mus/oakridge_{k}.mp3",2),J[f"oakridge_{k}"]); x=np.concatenate([x]*4)[:N]; t=np.arange(N)/SR
    B["mus"]+=x*(np.clip((t-entra)/2.5,0,1)*np.clip((sale-t)/2,0,1))[:,None]
M(1,-1); M(2,11); M(3,29.5)
A("pueblo_loop",0,18); X("gaviotas",1,.6); A("tabla_loop",2,10); V("lug_m1_llegada",3); X("pelicano_vuela",9); A("tabla_rapida_loop",11.5,9); X("giro",12.6); V("lug_m1_canales",13); X("giro",15.6); X("muelle_golpe",18); A("muelle_loop",18.1,1.2,.8,.05); X("techo_golpe",19.4); A("techo_lamina_loop",19.5,1.6,.8,.05); X("chapuzon",21.6)
A("manglar_loop",22,7.5); A("tabla_loop",22.4,6.6); X("garza",23); V("lug_m1_manglar",23.2); X("tunel_sale",28.6,.8)
X("despegue",30.2,.8); X("alas_abre",31.4,.8); A("planeo_suave_loop",31.4,8); X("alas_bate",33.5); X("alas_bate",34.6); V("lug_m1_vuelo",32.6); A("planeo_rapido_loop",38,4); X("roce_agua",40); X("roce_agua",41)
A("chatarra_loop",43,8,.6); V("c1_ri_1",43.6); V("c1_ri_2",46.4); X("lancha_pasa",45,.4)
X("slowmo_in",50.6,.7); X("tiburon_salta",51.4,.85); V("tiburon",51.8); X("slowmo_out",55.2,.7); X("salpicon_grande",56.2,.8); V("m2_fin",58.8)
e=np.convolve(np.abs(B["voz"]).max(1),np.ones(8820)/8820,"same"); d=(1-.5*np.clip(e/.05,0,1))[:,None]
z=nivela(fundido(B["voz"]+B["fx"]*(.4+.6*d)+B["mus"]*d*.85,.01,1.5),-16,.85); escribir(z,AQUI/"muestra_oakridge.mp3",128)
S=np.zeros(int(.45*SR)); G=[f"{i}_{l}" for l in ("es","en") for i in ("c1_ap_2","c1_ri_1","m5_f2","m5_f3","burla_1","burla_2","burla_3","c1_fi_2")]
u=lambda b:np.concatenate([w for g in G for w in (leer(b/f"{g}.mp3"),S)])
tono=.15*np.sin(2*np.pi*660*np.arange(int(.35*SR))/SR); escribir(np.concatenate([u(TMP/"v1"),tono,S,u(SND)]),AQUI/"guazalo_antes_ahora.mp3",96)
print(dur(AQUI/"muestra_oakridge.mp3"),dur(AQUI/"guazalo_antes_ahora.mp3"))
