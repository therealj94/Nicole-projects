"""Efectos de la carrera: pule los crudos (crudos.py) y compone con instrumentos los avisos que llevan ritmo. Uso: efectos_carrera.py"""
from crudos import *; import tonada as TO
SAL=PAG/"borrador/snd/carrera"; FXG=PAG/"borrador/snd/ruta/fx"; I={}
def graves(x,db,fc=120):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); X*=(1+(10**(db/20)-1)/(1+(f/fc)**4))*(f**4/(f**4+38**4)); return np.fft.irfft(X,len(x))
def pega(*p):
    """(señal, segundo, ganancia)…"""
    N=max(int(t*SR)+len(y) for y,t,_ in p); z=np.zeros(N)
    for y,t,g in p: a=int(t*SR); z[a:a+len(y)]+=y/np.abs(y).max()*g
    return z
def telefono(x):
    """armónicos de los graves, para que el golpe se sienta en un parlante chico"""
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); B=np.fft.irfft(X/(1+(f/170)**6),len(x)); h=np.tanh(B/np.abs(B).max()*4); H=np.fft.rfft(h); H*=(f/200)**4/(1+(f/200)**4)/(1+(f/950)**2); h=np.fft.irfft(H,len(x)); return .65*B+1.35*(x-B)+h*np.sqrt((B**2).mean())/max(1e-9,np.sqrt((h**2).mean()))*.8
def saca(k,x,L=-18,pk=.72,kb=56,fin=None): x=fundido(x,.002,fin or min(.2,len(x)/SR*.3)); x=nivela(x,L,pk); escribir(x,SAL/f"{k}.mp3",kb); I[k]=dict(dur=round(len(x)/SR,3))
def bucle(k,x,seg,L=-24,kb=48):
    """tramo más parejo, cruzado con igual potencia"""
    c=int(.35*SR); n=int(seg*SR); b=2205; e=np.array([np.sqrt((x[i:i+b]**2).mean()) for i in range(0,len(x)-b,b)]); m=(n+c)//b; q=min(range(4,len(e)-m-2),key=lambda q:e[q:q+m].std()/e[q:q+m].mean()); x=x[q*b:q*b+n+c]
    g=np.sqrt(np.convolve(np.pad(x**2,b*2,"reflect"),np.hanning(b*4)/np.hanning(b*4).sum(),"same")[b*2:-b*2]); x=x/(g+.05*g.max())**.85     # empareja el volumen: el bucle no late
    t=np.linspace(0,np.pi/2,c); y=x[:n].copy(); y[:c]=x[:c]*np.sin(t)+x[n:n+c]*np.cos(t); y=nivela(y,L,.6); escribir(con_margen(y),SAL/f"{k}.mp3",kb); I[k]=dict(dur=round(n/SR,5),loop=True); v=[np.sqrt((y[i:i+b]**2).mean()) for i in range(0,n-b,b)]; return round(np.std(v)/np.mean(v),2)
def cr(n,t=None,um=-40):
    """la toma con el ataque más pronto y claro"""
    C=[recorta(leer(D/f"fx_{n}_{k}.mp3"),um,.003,.12) for k in (range(2) if t is None else [t])]; C=[x-x.mean() for x in C]
    return min(C,key=lambda x:np.abs(x).argmax()/SR+.0*len(x))
def gm(e,nom,progs,bpm=120,rev=.4):
    x=TO.suena(e,"car_fx_"+nom,bpm,progs,rev).mean(1); return recorta(x,-46,.002,.15)
def ruido(seg,f0,f1,env,semilla=1):
    n=int(seg*SR); r=np.random.default_rng(semilla).normal(size=n); w=1024; o=np.zeros(n+w); u=np.hanning(w); f=np.fft.rfftfreq(w,1/SR)
    for i in range(0,n-w,w//4): c=f0*(f1/f0)**(i/n); o[i:i+w]+=np.fft.irfft(np.fft.rfft(r[i:i+w]*u)*np.exp(-.5*(np.log(np.maximum(f,20)/c)/.35)**2),w)*u
    return o[:n]*env(np.linspace(0,1,n))
def todo():
    print("bucles",bucle("derrape",graves(cr("derrape_piedra"),1),2.4,-23),bucle("derrape_lodo",graves(cr("derrape_lodo"),1),2.4,-23),bucle("viento",cr("rebufo"),3,-25),bucle("llanta_rueda",graves(cr("llanta_rueda"),2),2,-22))
    ll=leer(D/"fx_lluvia_0.mp3") if (D/"fx_lluvia_0.mp3").exists() else None
    if ll is not None: print("lluvia",bucle("lluvia",ll,5,-26))
    for k,n,L in (("impulso","impulso",-16),("salto","salto",-19),("choque","choque_suave",-18),("roce","rebase",-21),("caja","caja",-17),("llanta","llanta_golpe",-17),("platano","cascara",-18),("suelta","cascara_suelta",-21),("lodo","lodo",-18),("cohete","cohete",-16),("jicara","escudo",-18),("jicara_rompe","escudo_rompe",-17)):
        x=cr(n)
        if k=="cohete": x=x[int(.24*SR):]
        if k=="impulso": x=pega((x,0,1),(ruido(1.15,500,3800,lambda u:np.minimum(1,u*14)*(1-u)**1.6),.04,.5))
        saca(k,telefono(graves(x,2))[:int({"cohete":1.9,"impulso":1.5}.get(k,1.2)*SR)],L)
    saca("choque_fuerte",telefono(graves(cr("choque_fuerte"),4))[:int(1.5*SR)],-15,.8)
    c=cr("caida"); saca("cae_mal",telefono(graves(c,3))[:int(.9*SR)],-16,.78)
    mar=lambda ns,p=.07,v=96:gm([(k*p*2,0,n,.4,v) for k,n in enumerate(ns)],"m"+"_".join(map(str,ns)),{0:12},120,.25)
    saca("cae_bien",pega((graves(c,2)[:int(.35*SR)]*np.linspace(1,0,int(.35*SR)),0,.7),(mar((74,81)),.06,.6))[:int(.7*SR)],-17)
    saca("bocina",pega((cr("bocina"),0,.9),(graves(cr("bocina_onda"),3),.02,.45))[:int(1.3*SR)],-15)
    # derrape: la carga se oye subir; tres marimbas afinadas con la música (re menor)
    saca("nivel1",pega((mar((74,)),0,.8),(ruido(.25,900,2600,lambda u:np.sin(np.pi*u)),0,.25)),-19); saca("nivel2",pega((mar((74,81,86),.045),0,.85),(ruido(.35,1200,5000,lambda u:np.sin(np.pi*u)),0,.35)),-17)
    al=recorta(leer(FXG/"aleteo.mp3"),-40,.002,.1); saca("voltereta",pega((ruido(.62,350,2400,lambda u:np.sin(np.pi*u)**1.3*(1+.6*np.sin(2*np.pi*3*u))),0,.8),(al[:int(.6*SR)],.02,.45),(mar((69,74,77,81),.09,80),.05,.35)),-18)
    # aviso: dos toques de caracol corto y grave; no espanta
    e=[(0,0,57,.35,105),(.45,0,64,.6,112),(0,1,45,.3,80),(.45,1,45,.4,80)]; saca("aviso",gm(e,"aviso",{0:60,1:43},150),-18)
    mad=lambda n,v=110:gm([(0,9,n,.2,v)],f"mad{n}",{},120,.2)
    tic=pega((mad(76),0,.8),(mar((81,)),0,.6)); saca("cuenta",tic[:int(.35*SR)],-17); saca("cuenta_ya",pega((mar((86,)),0,.8),(gm([(0,0,n,.9,112) for n in (62,69,74,78)]+[(0,1,50,.8,110)],"ya",{0:61,1:47},120),0,.9))[:int(1.1*SR)],-15)
    # reloj: 5 s exactos, un golpe por segundo, luego dos y luego cuatro; el último cae en el segundo 5
    ts=[0,1,2,2.5,3,3.5,4,4.25,4.5,4.75]; cor=recorta(leer(FXG/"isl_tambor_golpe.mp3"),-45,.001,.05); z=[(np.zeros(5*SR)+1e-9,0,1e-9)]
    for k,t in enumerate(ts): z+=[(mad(76 if k%2==0 else 77),t,.45+.04*k),(cor,t,.4+.05*k),(mar((62+[0,0,2,2,3,3,5,5,7,9][k],),.07,90),t,.35+.03*k)]
    r=pega(*z)[:5*SR]; r=nivela(r,-20,.75); escribir(r,SAL/"reloj.mp3",56); I["reloj"]=dict(dur=5.0)
    pub=recorta(leer(D/"fx_publico_0.mp3"),-40,.01,.2)
    saca("fuera",pega((cor,0,.8),(mar((74,69,65,62),.075),.02,.8),(cr("cascara_suelta"),.3,.25)),-17)
    saca("fin",gm([(0,0,69,.5,92),(.5,0,67,.5,88),(1,0,65,.5,84),(1.5,0,62,1.6,90),(1.5,0,57,1.6,70),(0,1,50,1.4,80),(1.5,1,45,1.5,84),(1.5,2,38,.6,90)],"fin",{0:12,1:43,2:47},110,.5)[:int(2.2*SR)],-18)
    e=[(k*.25,3,45,.2,70+k*7) for k in range(6)]+[(1.5,3,45,.8,120)]+[(t,0,n,d,112) for t,n,d in ((0,69,.4),(.5,74,.4),(1,77,.4),(1.5,81,1.4))]+[(1.5,1,n,1.4,105) for n in (62,65,69)]+[(1.5,2,38,1.2,110)]+[(k*.125,4,62+[0,3,7,12][k%4]+(12 if k>7 else 0),.2,84+k*2) for k in range(12)]
    saca("ronda",pega((gm(e,"ronda",{0:56,1:61,2:43,3:47,4:12},140,.5),0,1),(cor,.64,.5))[:int(1.9*SR)],-15,.8)
    e=[(k*.125,0,[62,66,69,74,78,81,86,90][k%8]+0,.3,90+k) for k in range(16)]+[(t,1,n,d,114) for t,n,d in ((0,74,.45),(.5,74,.2),(.75,74,.2),(1,78,.5),(1.5,81,.45),(2,86,1.8))]+[(2,2,n,1.8,108) for n in (62,66,69,74)]+[(0,2,n,.9,92) for n in (57,62,66)]+[(1,2,n,.9,96) for n in (59,62,67)]+[(2,3,38,1.5,115),(0,3,45,.5,95),(1,3,43,.5,100)]+[(1.5+k*.125,4,38,.12,80+k*9) for k in range(4)]+[(2,4,38,1,122)]
    saca("record",pega((gm(e,"record",{0:12,1:56,2:61,3:43,4:47},132,.6),0,1),(pub[:int(2.4*SR)],.75,.42),(cr("cohete"),.5,.18))[:int(3*SR)],-15,.8,64,.5)
    saca("portal",pega((ruido(1.1,250,4200,lambda u:u**1.5*(1-u)**.35),0,.8),(mar((62,69,74,81,86),.09,86),.25,.5),(cor,.93,.6)),-17)
    saca("toque",mad(77)[:int(.12*SR)],-22,.5)
if __name__=="__main__":
    todo(); (D/"efectos.json").write_text(json.dumps(I))
    for k,v in I.items():
        x=leer(SAL/f"{k}.mp3"); m=np.abs(x); F=np.abs(np.fft.rfft(x))**2; f=np.fft.rfftfreq(len(x),1/SR); on=np.nonzero(m>m.max()*.1)[0][0]/SR*1000; print(f"{k:14s} {v['dur']:.2f}s {lufs(x):.1f} LUFS pico {m.max():.2f} arranca {on:.0f}ms tel {10*np.log10(F[f>300].sum()/F.sum()):.1f}")
