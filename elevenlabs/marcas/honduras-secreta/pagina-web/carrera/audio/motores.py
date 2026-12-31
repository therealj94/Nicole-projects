"""Bucles de motor por vehículo y régimen (1 lento, 2 marcha, 3 a fondo). El timbre sale de los crudos; las explosiones se ponen a paso exacto, así el bucle
no tiene costura y aguanta cambios de tono de 0,7x a 1,6x. Uso: motores.py"""
from crudos import *
SAL=PAG/"borrador/snd/carrera"; rg=np.random.default_rng(11)
# explosiones por segundo por régimen, patrón de fuerza (cilindros), aspereza (ruido entre explosiones), filo del pulso (ms), cuánto crudo se deja, brillo dB
P={"mototaxi":((17,38,70),(1,.84),.55,1.6,.16,2),"moto":((15,46,96),(1,.93),.40,1.1,.10,9),"buggy":((26,58,112),(1,.72,.95,.66),.45,1.4,.22,4),
"busito":((30,62,104),(1,.93,.97,.9),.38,2.2,.20,3),"pickup":((22,44,74),(1,.86,.96,.8),.75,2.0,.24,1),"chatarra":((11,24,44),(1,.62,.9,.35),.80,1.5,.30,0)}
def parejo(x,L):
    """tramo de L muestras con el volumen más estable del crudo"""
    b=2205; e=np.array([np.sqrt((x[i:i+b]**2).mean()) for i in range(0,len(x)-b,b)]); n=L//b+1; k=min(range(3,len(e)-n-3),key=lambda k:e[k:k+n].std()/e[k:k+n].mean()); return k*b,e[k:k+n].std()/e[k:k+n].mean()
def timbre(x,n):
    """respuesta de fase mínima con el espectro suavizado del crudo"""
    N=8192; S=np.mean([np.abs(np.fft.rfft(x[i:i+N]*np.hanning(N)))**2 for i in range(0,len(x)-N,N//2)],0); f=np.fft.rfftfreq(N,1/SR)
    lf=np.log(np.maximum(f,20)); G=np.geomspace(35,SR/2,64); s=np.array([np.average(np.log(S+1e-12),weights=np.exp(-.5*((lf-np.log(g))/.16)**2)) for g in G]); s=np.interp(lf,np.log(G),s)/2
    s-=np.where(f<45,(45-f)*.12,0); c=np.fft.irfft(s,N); c[1:N//2]*=2; c[N//2+1:]=0; h=np.fft.irfft(np.exp(np.fft.rfft(c)),N); h*=np.exp(-np.arange(N)/SR*28); return np.pad(h,(0,n-N)) if n>N else h[:n]
def motor(v,r):
    fs,pat,asp,filo,cr,bri=P[v]; hz=fs[r-1]; cic=len(pat); rev=max(1,round(2.0*hz/cic)); np_=rev*cic; L=int(round(np_/hz*SR)); hz=np_/(L/SR)
    X=[(parejo(z:=leer(D/f"mot_{v}_{r}_{t}.mp3"),L),z) for t in range(3)]; (a,vr),x=min(X,key=lambda q:q[0][1]); x=x-x.mean()
    t=np.arange(L); e=np.zeros(L); w=int(filo*SR/1000); p=np.diff(np.hanning(2*w+3))*np.linspace(1,.55,2*w+2); g=np.zeros(L)
    for k in range(np_):
        A=pat[k%cic]*(1+.07*rg.normal()); pos=int(round(k*L/np_+rg.normal()*.012*L/np_*(.5 if r>1 else 1))); i=(pos+np.arange(len(p)))%L; e[i]+=A*p
        d=int(L/np_); i=(pos+np.arange(d))%L; g[i]=np.maximum(g[i],A*np.exp(-np.arange(d)/d*(3.2 if r==1 else 2)))
    n=np.diff(rg.normal(size=L+1)); e=e/np.sqrt((e**2).mean())+asp*n*(.25+g)/np.sqrt(((n*(.25+g))**2).mean())
    H=np.fft.rfft(timbre(x[a:],L)); y=np.fft.irfft(np.fft.rfft(e)*H,L)
    c=int(.25*SR); q=x[a:a+L].copy(); u=np.linspace(0,np.pi/2,c); q[:c]=q[:c]*np.sin(u)+x[a+L:a+L+c][:c]*np.cos(u) if len(x)>=a+L+c else q[:c]
    y=y/np.sqrt((y**2).mean())+cr*(1.6 if v=="chatarra" else 1)*q/np.sqrt((q**2).mean())
    F0=np.fft.rfft(y); f=np.fft.rfftfreq(L,1/SR)
    for _ in range(30):      # que también se oiga en el parlante de un teléfono: sube el brillo hasta que lo de más de 300 Hz pese lo justo
        F=F0*(f**4/(f**4+42**4))*10**((bri*(f**2/(f**2+350**2)))/20)/(1+(f/9500)**8); E=np.abs(F)**2
        if 10*np.log10(E[f>300].sum()/E.sum())>-4.5: break
        bri+=1
    y=np.fft.irfft(F,L)
    y=np.tanh(y/np.abs(y).max()*1.6); y=nivela(np.tile(y,2),-19,.8)[L//2:L//2+L]; y=np.roll(y,-int(np.abs(y[:2000]).argmin()))
    escribir(con_margen(y),SAL/f"motor_{v}_{r}.mp3",56); return hz,L/SR,y
def medida(y):
    e=[np.sqrt((y[i:i+4410]**2).mean()) for i in range(0,len(y)-4410,4410)]; F=np.abs(np.fft.rfft(y))**2; f=np.fft.rfftfreq(len(y),1/SR); z=np.abs(np.diff(np.concatenate([y,y[:1]]))); return f"var {np.std(e)/np.mean(e):.2f} centro {(F*f).sum()/F.sum():.0f}Hz tel {10*np.log10(F[f>300].sum()/F.sum()):.1f}dB costura {z[-1]/np.percentile(z,99):.2f}"
if __name__=="__main__":
    SAL.mkdir(exist_ok=True); J={}
    for v in P:
        for r in (1,2,3): hz,L,y=motor(v,r); J[f"motor_{v}_{r}"]=dict(hz=round(hz,2),dur=round(L,5)); print(v,r,f"{hz:.1f}Hz {L:.2f}s",medida(y))
    (D/"motores.json").write_text(json.dumps(J))
