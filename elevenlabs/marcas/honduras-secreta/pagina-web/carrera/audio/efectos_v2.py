"""Efectos del Gran Premio (V2): pule los crudos de crudos_v2.py, compone los avisos y añade todo a sonidos.json."""
import efectos_carrera as E; from efectos_carrera import *; import musica as U; from crudos_v2 import FX2; from guion_v2 import V1
E.I.clear(); I=E.I; HZ=np.fft.rfftfreq
def medir():
    for k in FX2:
        for t in range(3):
            x=leer(D/f"fx_{k}_{t}.mp3"); y=recorta(x,-40,.003,.1); m=np.abs(y); S=np.abs(np.fft.rfft(y))**2; f=HZ(len(y),1/SR); h=int(.1*SR); e=[20*np.log10(1e-5+np.sqrt(np.mean(y[i:i+h]**2))) for i in range(0,max(1,len(y)-h),h)]
            print(f"{k}_{t} {len(y)/SR:.2f}s {lufs(x):.0f}L grave {S[f<250].sum()/S.sum():.2f} centro {np.sqrt((S*f).sum()/S.sum() if 0 else (S*f*f).sum()/S.sum()):.0f} "+" ".join("%.0f"%v for v in e[:22]))
def mejor(k):
    """la toma con el ataque más pronto que además llega con buen volumen"""
    C=[]
    for t in range(3):
        x=leer(D/f"fx_{k}_{t}.mp3"); r=recorta(x,-34,.004,.12); C.append((np.abs(r).argmax()/SR+max(0,-30-lufs(x))*.05,t,r-r.mean()))
    return min(C,key=lambda c:c[:2])[2]
def parejo(k):
    """para los bucles: la toma más estable"""
    C=[]
    for t in range(3):
        x=leer(D/f"fx_{k}_{t}.mp3"); h=2205; e=np.array([np.sqrt((x[i:i+h]**2).mean()) for i in range(0,len(x)-h,h)]); C.append((e.std()/e.mean(),t,x))
    return min(C,key=lambda c:c[:2])[2]
mad=lambda n,v=110:gm([(0,9,n,.2,v)],f"mad{n}",{},120,.2)
def mar(ns,p=.07,v=96): return gm([(k*p*2,0,n,.4,v) for k,n in enumerate(ns)],"m"+"_".join(map(str,ns)),{0:12},120,.25)
def hacer():
    cor=recorta(leer(FXG/"isl_tambor_golpe.mp3"),-45,.001,.05); cor/=np.abs(cor).max(); bajo=np.interp(np.arange(0,len(cor)-1,2**(-5/12)),np.arange(len(cor)),cor); grita=mejor("publico_grita")
    # objetos
    saca("cafe_usar",telefono(graves(pega((mejor("cafe_usar"),0,1),(ruido(.9,500,3600,lambda u:np.minimum(1,u*12)*(1-u)**1.5),.12,.45)),2))[:int(1.5*SR)],-16)
    saca("cafe_esquiva",mejor("cafe_esquiva")[:int(.9*SR)],-22); saca("mango_usar",mejor("mango_usar")[:int(.55*SR)],-19); saca("mango_pega",telefono(graves(pega((mejor("mango_pega"),0,1),(leer(D/"fx_choque_suave_0.mp3")[:int(.4*SR)],.0,.4)),3))[:int(.9*SR)],-16,.78)
    saca("llanta_usar",telefono(graves(mejor("llanta_usar"),2))[:int(.8*SR)],-18); q=mejor("pasa_cerca")
    for k,p in (("mango_esquiva",1.12),("llanta_esquiva",.82),("cascara_esquiva",1.3)): saca(k,telefono(pega((np.interp(np.arange(0,len(q)-1,p),np.arange(len(q)),q),0,1),(ruido(.32,900*p,2600*p,lambda u:np.sin(np.pi*u)**2),0,.6))),-19)
    saca("jicara_esquiva",mejor("jicara_vence")[:int(.95*SR)],-22); saca("lodo_usar",telefono(mejor("lodo_usar"))[:int(.8*SR)],-18); saca("lodo_viaja",mejor("lodo_viaja")[:int(1.25*SR)],-22); saca("lodo_esquiva",mejor("lodo_fuera")[:int(.6*SR)],-20)
    saca("abejas_usar",mejor("abejas_usar")[:int(1.1*SR)],-19); saca("abejas_pega",mejor("abejas_pega")[:int(.8*SR)],-18); saca("abejas_esquiva",mejor("abejas_esquiva")[:int(1.*SR)],-21)
    vap=parejo("cafe_viaja"); vap=vap/np.abs(vap).max(); n=int(5*SR); base=ruido(5,900,900,lambda u:u*0+1,5); agu=ruido(5,2600,2600,lambda u:u*0+1,9); bucle("cafe_viaja",base/base.std()+.5*agu/agu.std(),2,-24)      # las tomas venían con altibajos: chorro de vapor parejo
    s_=np.arange(int(2.4*SR))/SR; w=2*np.pi/2.4; ho=sum(a*np.sin(w*k*s_+f)*(1+.25*np.sin(w*q*s_+f)) for k,a,f,q in ((528,1,0,2),(1056,.35,1,3),(1585,.18,2,5),(2640,.07,3,7),(530,.5,4,1))); ho=nivela(ho,-29,.5); escribir(con_margen(ho),SAL/"jicara_viaja.mp3",48); I["jicara_viaja"]=dict(dur=2.4,loop=True)
    print("bucles",bucle("mango_viaja",parejo("mango_viaja"),1.6,-24),bucle("abejas_viaja",parejo("abejas_viaja"),2,-25),bucle("publico",parejo("publico_fiesta"),5,-25,56))
    # ruleta: carraca de madera que frena; la parada cae exacta en 1.25 s (archivo aparte)
    t=0; P=[(np.zeros(int(1.25*SR))+1e-9,0,1e-9)]; k=0
    while t<1.17: P.append((mad(77 if k%2 else 76,100),t,.5+.3*t/1.25)); t+=.045+.11*(t/1.25)**2.2; k+=1
    r=pega(*P)[:int(1.25*SR)]; r=nivela(r,-20,.7); escribir(r,SAL/"ruleta.mp3",56); I["ruleta"]=dict(dur=1.25)
    saca("ruleta_para",pega((mad(76,120),0,.6),(cor,0,.6),(mar((69,76),.05),.02,.8)),-17)
    # salida: tambor garífuna y marimba por farol; caracol y platillo en el ¡YA!
    for n,no in ((3,57),(2,57),(1,64)): saca(f"semaforo_{n}",pega((bajo,0,.9),(mar((no,no+12),.0),0,.6),(mad(76),0,.35))[:int(.7*SR)],-16,.78)
    saca("semaforo_ya",pega((gm([(0,0,69,1.3,120),(0,0,76,1.3,108)]+[(0,1,n,1.1,112) for n in (57,64,69)]+[(0,2,45,1.2,118)]+[(0,9,49,1.2,100)],"gp_ya",{0:60,1:61,2:47},120,.5),0,1),(bajo,0,.6),(cor,.12,.4),(cor,.24,.5))[:int(1.5*SR)],-14.5,.82)
    saca("turbo_salida",telefono(graves(pega((leer(D/"fx_impulso_0.mp3"),0,.9),(ruido(1.1,400,4200,lambda u:np.minimum(1,u*16)*(1-u)**1.4),.02,.6),(mar((69,74,81),.04),.02,.35)),3))[:int(1.3*SR)],-15,.8); saca("turbo_ahogado",telefono(mejor("ahogado"))[:int(1.2*SR)],-17)
    # avisos
    saca("peligro",gm([(0,0,64,.18,112),(.3,0,64,.18,116),(0,1,52,.2,90),(.3,1,52,.2,96)],"gp_pel",{0:56,1:58},120,.25)[:int(.6*SR)],-17)
    saca("vuelta",pega((mar((69,74,76,81),.055,100),0,.8),(bajo,0,.5),(cor,.33,.5),(gm([(.7,9,49,.8,80)],"gp_pl",{},120,.4),.33,.3))[:int(1.2*SR)],-16)
    b=60/157.5; R=[(cor if i%3 else bajo,b*4*(1-(1-i/20)**1.0),.3+.6*i/20) for i in range(20)]; F=gm([(i*.5,0,n,.45,96+i*4) for i,n in enumerate((62,64,65,67,69,71,72,74))]+[(4,0,81,1.6,120)]+[(4,1,n,1.6,112) for n in (62,69,74)]+[(4,2,38,1.5,120),(4,9,49,1.5,110)],"gp_ult",{0:56,1:61,2:47},157.5,.5)
    x=pega(*R,(F,0,1),(ruido(4*b,300,4500,lambda u:u**2),0,.35),(bajo,4*b,.8)); saca("ultima_vuelta",x[:int((4*b+1.1)*SR)],-14.5,.82,64); I["ultima_vuelta"]["entra"]=round(4*b,3)
    saca("publico_grita",grita[:int(3.4*SR)],-18,fin=1.2)
    e=[(t,0,n,d,116) for t,n,d in ((0,69,.3),(.33,69,.3),(.66,74,.3),(1,81,2))]+[(1,1,n,2,110) for n in (62,66,69,74)]+[(1,2,38,2,120),(1,9,49,2,112),(0,2,45,.4,96),(.66,2,45,.3,104)]+[(1+k*.125,3,[74,78,81,86][k%4]+12*(k//4%2),.2,92) for k in range(12)]
    saca("meta",pega((gm(e,"gp_meta",{0:56,1:61,2:47,3:12},140,.6),0,1),(grita[:int(3*SR)],.3,.5))[:int(3.2*SR)],-15,.82,64,.9)
    e=[(k*.25,0,n,.3,98+k) for k,n in enumerate((62,66,69,74,69,74,78,81))]+[(2,0,86,1.2,110),(2,2,38,1.2,114),(0,2,45,.6,92)]+[(t,1,n,d,108) for t,c,d in ((0,(62,66),.9),(1,(64,67),.9),(2,(66,69,74),1.5)) for n in c]
    saca("pasaste",gm(e,"gp_pasa",{0:12,1:61,2:47},150,.5)[:int(2*SR)],-15.5)
    e=[(0,0,69,.6,92),(.66,0,66,.6,88),(1.33,0,64,.6,86),(2,0,62,1,88),(3,0,66,.4,84),(3.5,0,69,1.2,94)]+[(0,1,54,2,70),(2,1,50,1,72),(3,1,57,1.4,78),(3,1,62,1.4,74)]; saca("no_pasaste",gm(e,"gp_nop",{0:12,1:24},128,.5)[:int(2.5*SR)],-17.5)
def musica_extra():
    """presentación (una vez, 7 s) y podio (bucle de 8 compases)"""
    B=[]
    for t in range(3):
        x=leer(TMP/f"mus/gp_presenta_{t}.mp3",2); h=int(.05*SR); m=np.abs(x).max(1); e=np.array([np.sqrt((x[i:i+h]**2).mean()) for i in range(0,len(x)-h,h)]); print("presenta",t,round(len(x)/SR,1),lufs(x),[round(20*np.log10(v+1e-5)) for v in e[::10]]); B.append(x)
    U.M["gp_podio"]=(126,""); C=[]
    for t in range(3):
        x=leer(TMP/f"mus/gp_podio_{t}.mp3",2)
        for nb in (8,): 
            q=U.busca(x,126,nb*240/126-.05,nb*240/126+.05)
            if q: C.append((q[2]+.3*q[4],t,q)); print("podio",t,q)
    n,t,(a,L,*_)=max(C,key=lambda c:c[0]); x=leer(TMP/f"mus/gp_podio_{t}.mp3",2); y=U.corta(x,a,L); y=y*10**((-17.5-lufs(y))/20); escribir(con_margen(limita(y,.7)),SAL/"musica_podio.mp3",80); I["musica_podio"]=dict(dur=round(L/SR,5),loop=True); return B
def presenta(t,ini=0,fin=8): x=leer(TMP/f"mus/gp_presenta_{t}.mp3",2)[int(ini*SR):int(fin*SR)]; x=fundido(x,.01,.8); x=x*10**((-16.5-lufs(x))/20); escribir(limita(x,.8),SAL/"musica_presenta.mp3",96); I["musica_presenta"]=dict(dur=round(len(x)/SR,3))
if __name__=="__main__":
    if sys.argv[1]=="medir": medir()
    if sys.argv[1]=="hacer":
        hacer(); musica_extra(); presenta(2,0,9.2)
        for k,v in I.items(): x=leer(SAL/f"{k}.mp3"); m=np.abs(x); S=np.abs(np.fft.rfft(x))**2; f=HZ(len(x),1/SR); print(f"{k:16s} {v['dur']:.2f}s {lufs(x):.1f} LUFS pico {m.max():.2f} arranca {np.nonzero(m>m.max()*.1)[0][0]/SR*1000:.0f}ms tel {10*np.log10(S[f>300].sum()/S.sum()):.1f}")
        (D/"efectos_v2.json").write_text(json.dumps(I))
