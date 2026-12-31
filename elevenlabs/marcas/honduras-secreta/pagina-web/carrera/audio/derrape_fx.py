"""Sonidos del derrape con saltito (V2). crudos | hacer"""
from efectos_carrera import *
LP=", continuous, perfectly steady level, no start, no stop, no engine"
F4={"desliza_adoquin":("Rubber tires skidding sideways over wet cobblestones, gritty rumble with light squeal"+LP,6,1),
"desliza_tierra":("Tires sliding sideways on dry dirt road, loose gravel and dust spraying"+LP,6,1),
"desliza_madera":("Tires sliding sideways across wooden bridge planks, hollow rapid wooden rattle and rubber scrape"+LP,6,1),
"desliza_arena":("Tires plowing sideways through soft beach sand, thick soft hissing spray"+LP,6,1),
"chispas":("Shower of bright sparks from a grinding wheel, lively crackling sizzle"+LP,5,1),
"brinco":("Small three wheeled vehicle does a quick playful hop, springy suspension squeak and light air whoosh",.7,0),
"cae":("Small vehicle lands from a tiny hop, tight rubber tire thump with light rattle",.6,0)}
if __name__=="__main__" and sys.argv[1]=="crudos":
    with cf.ThreadPoolExecutor(4) as ex: list(ex.map(uno,[(f"fx_{k}_{t}",p+K,d,lp) for k,(p,d,lp) in F4.items() for t in range(3)]))
    for k in F4:
        for t in range(3):
            x=leer(D/f"fx_{k}_{t}.mp3"); h=int(.1*SR); e=np.array([20*np.log10(1e-5+np.sqrt((x[i:i+h]**2).mean())) for i in range(0,len(x)-h,h)]); S=np.abs(np.fft.rfft(x))**2; f=np.fft.rfftfreq(len(x),1/SR); print(f"{k}_{t} {lufs(x):.0f}L centro {(S*f).sum()/S.sum():.0f} grave {S[f<250].sum()/S.sum():.2f} "+" ".join("%.0f"%v for v in e[:45 if len(e)>12 else 12]))
def plano(x,v=.16):
    """quita los altibajos de volumen de la toma"""
    n=int(v*SR); e=np.sqrt(np.convolve(np.pad(x**2,n,"reflect"),np.hanning(n)/np.hanning(n).sum(),"same")[n:-n]); return x/(e+.03*e.max())
def mejorbucle(k,nom,seg,L,extra=None,tomas=range(3)):
    """el tramo cuyo timbre cambia menos de principio a fin"""
    b=None; n=int(seg*SR); c=int(.35*SR)
    for t in tomas:
        x=plano(leer(D/f"fx_{k}_{t}.mp3")); w=int(.1*SR); S=np.array([np.log(np.add.reduceat(np.abs(np.fft.rfft(x[i:i+w]*np.hanning(w)))**2,[6,15,30,60,120,240,480,960])+1e-3) for i in range(0,len(x)-w,w)]); m=(n+c)//w+1
        for q in range(2,len(S)-m-2):
            d=S[q:q+m].std(0).mean()
            if b is None or d<b[0]: b=(d,t,x[q*w:q*w+n+c])
    y=b[2] if extra is None else extra(b[2]/b[2].std()); print(nom,"toma",b[1],"variación",round(b[0],2),"late",bucle(nom,np.tile(y,3),seg,L))
mar=lambda ns,p=.05,v=100:gm([(i*p*2,0,n,.4,v) for i,n in enumerate(ns)],"d"+"_".join(map(str,ns)),{0:12},120,.25)
def hacer():
    I.clear(); mejorbucle("desliza_adoquin","desliza_adoquin",2.4,-22,lambda x:telefono(graves(x,1))); mejorbucle("desliza_tierra","desliza_tierra",2.4,-22); mejorbucle("desliza_madera","desliza_madera",2.4,-22,telefono)
    r=ruido(6,1800,1800,lambda u:u*0+1,4); r/=r.std(); mejorbucle("desliza_arena","desliza_arena",2.4,-23,lambda x:x+.6*r[:len(x)],(0,)); mejorbucle("chispas","chispas",2,-29)
    ch=plano(leer(D/"fx_chispas_2.mp3")); ch/=np.abs(ch).max(); bj=lambda d,p:ch[int(.5*SR):int((.5+d)*SR)]*np.linspace(1,0,int(d*SR))**p
    saca("saltito",telefono(pega((recorta(leer(D/"fx_brinco_2.mp3"),-26,.002,.08)[:int(.34*SR)],0,1),(ruido(.3,500,1500,lambda u:np.sin(np.pi*u)),0,.35),(mad(70,90),0,.3)))[:int(.38*SR)],-18)
    saca("saltito_cae",telefono(graves(pega((recorta(leer(D/"fx_cae_0.mp3"),-30,.002,.06),0,1),(recorta(leer(D/"fx_cae_1.mp3"),-30,.002,.06),.012,.7)),3))[:int(.4*SR)],-17,.8)
    # tres niveles: la misma llamada de marimba, cada vez más arriba, con más notas y más chispa (re menor, como la música)
    for n,(ns,d,g,L) in enumerate((((69,74),.28,.35,-19),((74,77,81),.4,.5,-17.5),((77,81,86,89),.6,.7,-16)),1): saca(f"chispa_{n}",pega((mar(ns,.04,92+n*8),0,.85),(bj(d,1.2),0,g),(ruido(d,1200*n**.4,3600*n**.4,lambda u:np.sin(np.pi*u)),0,.18*n))[:int((.45+.15*n)*SR)],L)
    im=leer(D/"fx_impulso_0.mp3"); im=recorta(im,-34,.003,.1)
    for n,(d,L,ns,gr) in enumerate(((.65,-18.5,(74,81),1),(.95,-16.5,(74,81,86),3),(1.35,-14.8,(74,81,86,93),5)),1):
        v=[(im,0,.85),(ruido(d,380+60*n,2600+900*n,lambda u:np.minimum(1,u*18)*(1-u)**1.4),0,.55),(mar(ns,.03,100),.02,.3)]
        if n==3: v+=[(gm([(0,1,k,.9,110) for k in(62,69,74)]+[(0,2,38,.9,118)],"turbo3",{1:61,2:47},120,.4),0,.5)]
        saca(f"turbo_{n}",telefono(graves(pega(*v),gr))[:int(d*SR)],L,.82)
    S=PAG/"borrador/snd/carrera"; J=json.loads((S/"sonidos.json").read_text()); u=J.pop("_uso"); VO=dict(chispas=.45,saltito=.7,saltito_cae=.75,turbo_1=.8,turbo_2=.85,turbo_3=.95)
    for k,v in I.items():
        lo=dict(loop=True,loop_start=MARGEN,loop_end=round(MARGEN+v["dur"],5)) if v.get("loop") else {}; J[k]={"f":[k+".mp3"],"vol":.5 if k.startswith("desliza") else VO.get(k,.75),**lo,"dur":v["dur"],"uso":"v2"}
        x=leer(S/f"{k}.mp3"); m=np.abs(x); F=np.abs(np.fft.rfft(x))**2; f=np.fft.rfftfreq(len(x),1/SR); print(f"{k:16s} {v['dur']:.2f}s {lufs(x):.1f}L arranca {np.nonzero(m>m.max()*.1)[0][0]/SR*1000:.0f}ms tono {np.sqrt((F*f*f).sum()/F.sum()):.0f} tel {10*np.log10(F[f>300].sum()/F.sum()):.1f}",end="")
        if lo: a,b=round(.1*SR),round(lo["loop_end"]*SR); w=int(.08*SR); print(" empalme %.2f"%max(np.corrcoef(x[a-w:a+w],x[b-w+o:b+w+o])[0,1] for o in(-1,0,1)),end="")
        print()
    u["v2_derrape"]="desliza_<adoquin|tierra|madera|arena> (bucle) según el piso, con playbackRate 0.9 a 1.15 según lo cerrado de la curva. chispas (bucle) encima desde el nivel 1, con playbackRate 1 / 1.15 / 1.3 por nivel. chispa_1.._3 una vez al llegar a cada nivel. turbo_1.._3 al soltar."; J["_uso"]=u; (S/"sonidos.json").write_text(json.dumps(J,ensure_ascii=False,indent=1))
if __name__=="__main__" and sys.argv[1]=="hacer": 
    mad=lambda n,v=110:gm([(0,9,n,.2,v)],f"mad{n}",{},120,.2); hacer()
