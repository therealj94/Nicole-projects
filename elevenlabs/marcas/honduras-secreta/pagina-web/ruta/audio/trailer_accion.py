"""Tráiler de acción: tr_musica45 y tr_musica20 (120 ppm, mismo tema que tr_musica) y tr_corte. uso: trailer_accion.py"""
from trailer import *
F2={"_tambor_epico":("One single hit of a massive epic war drum ensemble, deep powerful low boom with tight attack, cinematic, short decay, nothing else",2.5),
"_golpe2":("Enormous cinematic trailer impact hit, huge low braam boom, metal and stone crash on top, very powerful, dark tail, no melody",5),
"_seco":("One single short dry tight punchy drum hit with wooden crack, very short, no reverb, nothing else",1)}
def lee2(i):
    o=D/f"{i}.mp3"
    if not o.exists(): el("sfx",F2[i][0],"-o",o,"--dur",F2[i][1])
    x=leer(o,2); m=np.abs(x).max(1); on=np.nonzero(m>m.max()*.08)[0]; x=fundido(x[max(0,on[0]-60):],.001,.05); return x/np.abs(x).max()
def rub(x,a): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-f","f32le","-ac","2","-ar",str(SR),"-i","-","-af",f"rubberband={a}","-f","f32le","-"],input=x.astype(np.float32).tobytes(),capture_output=True,check=True).stdout,np.float32).reshape(-1,2).astype(float)
def rub_eq(x,a): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-f','f32le','-ac','2','-ar',str(SR),'-i','-','-af',a,'-f','f32le','-'],input=x.astype(np.float32).tobytes(),capture_output=True,check=True).stdout,np.float32).reshape(-1,2).astype(float).copy()
def tono(y,st): r=2**(st/12); i=np.arange(0,len(y)-1,r); return np.stack([np.interp(i,np.arange(len(y)),c) for c in y.T],1)
E2=lambda y:np.repeat(y[:,None],2,1) if y.ndim==1 else y
mano=recorta(leer(FXG/"isl_tambor_golpe.mp3"),-50,.001,.1); mano=E2(mano/np.abs(mano).max()); AG,ME,GR=(tono(mano,s) for s in (7,3,-3))
bajo=E2(np.load(D/"_tambor_bajo.npy")); bajo=bajo/np.abs(bajo).max(); EP,G2,SEC=lee2("_tambor_epico"),lee2("_golpe2"),lee2("_seco"); G1=leer(SAL/"tr_golpe.mp3",2); SUB=leer(SAL/"tr_subida.mp3",2); RES=leer(SAL/"tr_respiro.mp3",2)
rg=np.random.default_rng(4); n_=int(.06*SR); mar=np.diff(rg.normal(size=n_)*np.exp(-np.arange(n_)/SR*65),prepend=0); mar=E2(mar/np.abs(mar).max())
AC=[(45,57,60,64),(41,57,60,65),(48,55,60,64),(43,55,59,62)]; OST=[0,2,1,3,2,1,3,2,0,2,3,1,2,3,1,2]
TEMA=[(0,67,1),(1,69,.5),(1.5,72,1.5),(3,74,1),(4,76,1.5),(5.5,74,.5),(6,72,1),(7,74,1),(8,79,1),(9,84,4)]; AT=[(0,3,(48,55,60,64)),(3,1,(43,55,59,62)),(4,2,(45,57,60,64)),(6,1,(41,57,60,65)),(7,2,(43,55,59,62)),(9,4,(36,60,64,67))]
LL=[[(0,76,1),(1,74,.5),(1.5,72,.5),(2,69,2)],[(0,72,1),(1,74,.5),(1.5,76,.5),(2,77,2)],[(0,79,1.5),(1.5,76,.5),(2,72,2)],[(0,74,1),(1,71,1),(2,74,1),(3,76,1)]]
class Pieza:
    def __init__(s,L): s.N=int(L*SR); s.X=np.zeros((s.N,2)); s.M=np.zeros((s.N,2)); s.e=[]; s.L=L      # X golpes, M instrumentos
    def pon(s,y,t,g=1,pan=0.):
        p=int(round(t*SR)); m=min(len(y),s.N-p)
        if m>0: s.X[p:p+m]+=g*y[:m]*np.array([1-max(0,pan),1+min(0,pan)])
    def nota(s,t,c,n,d,v): s.e.append((t*2,c,n,d,min(127,v)))
    def golpe(s,t,g=1,sub=True):
        s.pon(G2,t,.95*g); s.pon(G1,t,.8*g); s.pon(EP,t,.8*g)
        if sub: s.pon(SUB,t-.12-len(SUB)/SR if t>len(SUB)/SR+.2 else 0,.5*g) if t>2.2 else s.pon(SUB[-int((t-.12)*SR):],0,.7*g)
    def escalon(s,a,b,z,b0=0):
        """percusión completa de a a b (s); acento en cada pulso de 0,5 s"""
        P=int(round((b-a)*2))
        for p in range(P):
            t=a+p*.5; c=p%4; q=AC[(b0+p//4)%4]; u=.55+.15*z
            s.pon(EP,t,u*(1. if c%2==0 else .72)); s.pon(bajo,t,.45*u)
            for k,(d,g) in enumerate(((GR,1),(AG,.4),(ME,.7),(AG,.55)) if c%2==0 else ((ME,.9),(AG,.45),(GR,.75),(ME,.6))): s.pon(d,t+k*.125+abs(TO.h(p*9+k,.003)),g*(.5+.1*z),(-.35 if d is AG else .3 if d is ME else 0))
            for k in range(4): s.pon(mar,t+k*.125,.12*(1.5 if k==0 else 1),.45 if k%2 else -.45)
            if z>=2 and c==3:
                for k in range(8): s.pon((ME,AG)[k%2],t+k*.0625,.3+.05*k,(-.4,.4)[k%2])
            if z>=2 and c in(1,3): s.pon(SEC,t,.4)
            for k in range(4): s.nota(t+k*.125,0,[q[1],q[2],q[3],q[1]+12][OST[(p*4+k)%16]]+12,.24,66+z*9+(14 if k==0 else 0)); s.nota(t+k*.125,1,q[0]+(12 if k in(1,3) else 0),.2,72+z*10+(16 if k==0 else 0))
            s.nota(t,2,q[0]-12,.9,92+z*8)
            if c==0:
                m=min(4,P-p)
                for n in q[1:]: s.nota(t,3,n+(12 if z>1 else 0),m*.98,62+z*12)
                if z>=2:
                    for n in (q[0],q[0]+7): s.nota(t,5,n,min(1.6,m),88+z*8)
                for w,n,d in LL[(b0+p//4)%4]:
                    if w<m: s.nota(t+w/2,4,n,min(d,m-w)*.95,72+z*12); z>=3 and s.nota(t+w/2,6,n+12,min(d,m-w)*.95,96)
    def subida(s,a,b,g=.5):
        n=int((b-a)*SR); x=np.arange(n)/n; y=np.zeros((n,2)); ru=rg.normal(size=(n,2)); prev=np.zeros((n,2))
        for f0,c in ((400,.1),(1200,.4),(3500,.7),(8000,1.)):       # el ruido se va abriendo hacia los agudos
            X=np.fft.rfft(ru,axis=0); f=np.fft.rfftfreq(n,1/SR)[:,None]; w=np.fft.irfft(X/(1+(f/f0)**4),n,axis=0); w/=np.abs(w).max(); y+=w*np.exp(-((x-c)/.28)**2)[:,None]
        fr=110*2**(x*2.); ph=2*np.pi*np.cumsum(fr)/SR
        for k,(m,d) in enumerate(((1,-.004),(1,.004),(1.5,0),(2,.003))): y[:,k%2]+=.35*sum(np.sin(ph*m*(1+d)*j)/j for j in range(1,7)); y[:,1-k%2]+=.2*np.sin(ph*m*(1+d))
        y*=(x**1.8)[:,None]; s.pon(y/np.abs(y).max(),a,g)
    def tres(s,ts):
        for k,t in enumerate(ts):
            s.pon(EP,t,1.); s.pon(SEC,t,.9); s.pon(G1[:int(.42*SR)]*np.linspace(1,0,int(.42*SR))[:,None],t,.9)
            for n in (33,45,52,57,64) if k<2 else (31,43,50,55,62): s.nota(t,5,n,.45,118); s.nota(t,3,n+12,.4,112)
    def lenta(s,a,b,b2):
        """a medio tiempo de a hasta b; a fondo de b hasta b2; subida que no para"""
        s.subida(a,b2,.62)
        for k in range(int((b-a)*2)): s.pon(EP,a+k*.5,1. if k%2==0 else .34); s.pon(bajo,a+k*.5,.6 if k%2==0 else .3)
        for n in (33,45,52): s.nota(a,3,n+12,(b-a)*2,84); s.nota(a,5,n,2.6,104)
        m=int((b2-a)*8)
        for k in range(m): s.nota(a+k*.125,1,57+k*12//m,.22,58+k*60//m); s.nota(a+k*.125,4,69+k*12//m,.24,52+k*66//m)
    def tema(s,t):
        for w,n,d in TEMA: s.nota(t+w/2,0,n,d,104); s.nota(t+w/2,0,n+12,d,84); s.nota(t+w/2,6,n,d*.98,100); s.nota(t+w/2,3,n+12,d*.98,92)
        for w,d,a in AT:
            s.nota(t+w/2,2,a[0]-(12 if a[0]>40 else 0),d*.98,108)
            for n in a[1:]: s.nota(t+w/2,3,n,d,86); s.nota(t+w/2,5,n,d*.97,88)
            if w<9:
                for k in range(d*4): s.nota(t+w/2+k*.125,0,a[1+k%3]+12,.22,70)
        for p in range(9):
            q=t+p*.5; s.pon(EP,q,.85 if p%2==0 else .5)
            for k,(d,g) in enumerate(((GR,1),(AG,.45),(ME,.7),(AG,.6))): s.pon(d,q+k*.125,g*.6,(-.35 if d is AG else .3 if d is ME else 0))
            for k in range(4): s.pon(mar,q+k*.125,.14,.4 if k%2 else -.4)
    def sale(s,f,cortes,apaga,obj):
        x=TO.suena(s.e,f,120,{0:12,1:45,2:43,3:48,4:13,5:61,6:60},.6); x=x/np.percentile(np.abs(x),99.9)*.62; m=min(len(x),s.N); s.M[:m]=x[:m]; Y=s.M+s.X*.62
        Y=rub_eq(Y,'highpass=f=36,bass=g=-3:f=90,equalizer=f=1100:width_type=o:w=1.6:g=3.5,treble=g=8:f=2600,equalizer=f=250:width_type=o:w=1:g=-2')   # para que se sienta en el parlante de un celular
        for a,b,fu in cortes: n=int(fu*SR); a,b=int(a*SR),int(b*SR); Y[a:a+n]*=np.linspace(1,0,n)[:,None]; Y[a+n:b]=0
        for a,b in apaga: a,b=int(a*SR),int(b*SR); Y[a:b]*=np.linspace(1,0,b-a)[:,None]**1.4
        for t,n,g in s.sueltas: self_=TO.suena([(0,0,q+0,d,v) for q,d,v in n] if 0 else [(w*2,0,q,d,v) for w,q,d,v in n],f+"_s",120,{0:12},.6); self_=self_/np.abs(self_).max()*g; p=int(t*SR); k=min(len(self_),s.N-p); fin=min(k,int(s.hasta.get(t,99)*SR)); z=self_[:fin].copy(); c=min(int(.05*SR),fin); z[-c:]*=np.linspace(1,0,c)[:,None]; Y[p:p+fin]+=z
        Y[-int(.2*SR):]*=np.linspace(1,0,int(.2*SR))[:,None]
        Y=nivela(Y,obj,.87); escribir(Y,SAL/f"{f}.mp3",256); print(f,dur(SAL/f"{f}.mp3"),"s",round(lufs(Y),1),"LUFS"); return Y
MS=[(0,64,2,60),(.75,69,2,64),(1.25,71,1,60),(1.75,72,4,68),(2.75,71,2,56),(3.1,67,1,50)]
def m45():
    s=Pieza(45); s.pon(EP,0,.8); s.pon(EP,.5,.6); s.pon(EP,1,.8); [s.pon(GR,1+k*.0625,.25+.08*k) for k in range(6)]; [s.nota(0,c,33,2.6,110) for c in (2,5)]
    s.golpe(1.5,1.25); s.pon(rub(RES,"tempo=.92"),5.5,.9); s.golpe(6.5,1.2)
    for k in range(16): s.pon((GR,ME,AG,ME)[k%4],7.5+k*.125,.3+.035*k,(0,.3,-.3,.3)[k%4]); k%4==0 and s.pon(EP,7.5+k*.125,.45+.03*k)
    s.subida(7.5,9.5,.3); [s.nota(7.5+k*.125,1,45,.2,60+k*3) for k in range(16)]
    s.escalon(9.5,16,1); s.escalon(16,22,2); s.escalon(22,26,3); s.pon(G1,9.5,.5); s.pon(G1,16,.7); s.pon(G2,22,.6)
    s.tres((26,26.5,27)); s.lenta(27.5,29.5,31); s.escalon(29.5,31,3); s.pon(G1,29.5,.8)
    s.tema(35); s.pon(G1,35,.7); s.golpe(39.5,1.1,False)
    s.sueltas=[(2.0,MS,.16),(31.5,[(0,64,2,60),(.75,69,2,64),(1.25,71,1,60),(1.75,72,2,66),(2.5,71,1,58),(3,67,1,56)],.15),(44.6,[(0,76,1.5,60)],.12)]; s.hasta={2.0:3.5,31.5:3.45}
    return s.sale("tr_musica45",[(1.4,1.5,.02),(1.95,5.5,.05),(6.42,6.5,.02),(25.94,26,.02),(26.42,26.5,.04),(26.92,27,.04),(27.44,27.5,.04),(31,35,.012),(43,45,.1)],[(40.2,43)],-13)
MSL=[(0,64,2,60),(.75,69,2,64),(1.25,71,1,60),(1.75,72,4,68),(2.75,71,2,56),(3.25,69,2,58),(3.75,64,2,54),(4.25,67,2,50)]
def m46():
    """como m45, con el primer hueco de voz de 5 s (2,0 a 7,0): desde ahí todo va 1,5 s (3 pulsos) más tarde"""
    s=Pieza(46.5); O=1.5; s.pon(EP,0,.8); s.pon(EP,.5,.6); s.pon(EP,1,.8); [s.pon(GR,1+k*.0625,.25+.08*k) for k in range(6)]; [s.nota(0,c,33,2.6,110) for c in (2,5)]
    s.golpe(1.5,1.25); s.pon(rub(RES,"tempo=.92"),5.5+O,.9); s.golpe(6.5+O,1.2)
    for k in range(16): s.pon((GR,ME,AG,ME)[k%4],7.5+O+k*.125,.3+.035*k,(0,.3,-.3,.3)[k%4]); k%4==0 and s.pon(EP,7.5+O+k*.125,.45+.03*k)
    s.subida(7.5+O,9.5+O,.3); [s.nota(7.5+O+k*.125,1,45,.2,60+k*3) for k in range(16)]
    s.escalon(9.5+O,16+O,1); s.escalon(16+O,22+O,2); s.escalon(22+O,26+O,3); s.pon(G1,9.5+O,.5); s.pon(G1,16+O,.7); s.pon(G2,22+O,.6)
    s.tres((26+O,26.5+O,27+O)); s.lenta(27.5+O,29.5+O,31+O); s.escalon(29.5+O,31+O,3); s.pon(G1,29.5+O,.8)
    s.tema(35+O); s.pon(G1,35+O,.7); s.golpe(39.5+O,1.1,False)
    s.sueltas=[(2.0,MSL,.16),(31.5+O,[(0,64,2,60),(.75,69,2,64),(1.25,71,1,60),(1.75,72,2,66),(2.5,71,1,58),(3,67,1,56)],.15),(44.6+O,[(0,76,1.5,60)],.12)]; s.hasta={2.0:5.0,31.5+O:3.45}
    C=[(1.4,1.5,.02),(1.95,5.5+O,.05)]+[(a+O,b+O,f) for a,b,f in ((6.42,6.5,.02),(25.94,26,.02),(26.42,26.5,.04),(26.92,27,.04),(27.44,27.5,.04),(31,35,.012),(43,45,.1))]
    return s.sale("tr_musica46",C,[(40.2+O,43+O)],-13)
def m20():
    s=Pieza(20); s.pon(EP,0,.8); s.pon(EP,.5,.6); s.pon(EP,1,.8); [s.pon(GR,1+k*.0625,.25+.08*k) for k in range(6)]; [s.nota(0,c,33,2.6,110) for c in (2,5)]
    s.golpe(1.5,1.25); s.escalon(2,4,1); s.escalon(4,6,2,1); s.escalon(6,8,3,2); s.pon(G1,4,.5); s.pon(G1,6,.7); s.tres((8,8.5,9)); s.lenta(9.5,10.5,11.5); s.escalon(10.5,11.5,3)
    s.golpe(11.5,1.1,False); s.tema(11.5); s.golpe(16,1.15,False); s.sueltas=[]; s.hasta={}
    return s.sale("tr_musica20",[(1.4,1.5,.02),(7.94,8,.02),(8.42,8.5,.04),(8.92,9,.04),(9.44,9.5,.04),(11.42,11.5,.02),(15.95,16,.02)],[(16.8,19.9)],-13)
def perfil(Y,ts):
    m=Y.mean(1); e=lambda t,w:20*np.log10(np.sqrt((m[int(max(0,t)*SR):int((t+w)*SR)]**2).mean())+1e-9); return " ".join(f"{t}:{e(t-.06,.05):.0f}>{e(t+.005,.06):.0f}" for t in ts)
if __name__=="__main__" and sys.argv[1:]==["46"]:
    A=m46(); print(perfil(A,(1.5,8,11,17.5,23.5,27.5,28,28.5,29,31,32.5,36.5,41,46.1))); r=lambda a,b:round(20*np.log10(np.sqrt((A[int(a*SR):int(b*SR)]**2).mean())+1e-9),1)
    print({f"{a}-{b}":r(a,b) for a,b in ((2,7),(7,7.9),(8,9),(9,11),(11,17.5),(17.5,23.5),(23.5,27.5),(29,31),(31,32.5),(32.55,33),(33,36.4),(36.5,41),(41,44.5),(44.6,46),(46.1,46.5))},"pico",np.abs(leer(SAL/"tr_musica46.mp3",2)).max())
elif __name__=="__main__":
    x=recorta(SEC.mean(1),-60,.0,.0)[:int(.3*SR)]; b=EP.mean(1)[:len(x)]; y=x+.7*b[:len(x)]; y=y*np.exp(-np.arange(len(y))/SR*7); y=fundido(y/np.abs(y).max(),.0005,.05); y=np.pad(y,(0,max(0,int(.3*SR)-len(y)))); escribir(nivela(y,-15,.87),SAL/"tr_corte.mp3",192); print("tr_corte",dur(SAL/"tr_corte.mp3"))
    A=m45(); print(" golpes",perfil(A,(1.5,6.5,9.5,16,22,26,26.5,27,27.5,29.5,31,35,39.5,44.6))); r=lambda Y,a,b:f"{a}-{b}: {20*np.log10(np.sqrt((Y[int(a*SR):int(b*SR)]**2).mean())+1e-9):.1f}"
    print("  ".join(r(A,a,b) for a,b in ((0,1.5),(1.5,2),(2,5.5),(6.5,7.5),(7.5,9.5),(9.5,16),(16,22),(22,26),(26,27.5),(27.5,29.5),(29.5,31),(31.02,31.5),(31.5,35),(35,39.5),(39.5,43),(43.1,44.5),(44.6,45))))
    B=m20(); print(" golpes",perfil(B,(1.5,2,4,6,8,8.5,9,9.5,11.5,16))); print("  ".join(r(B,a,b) for a,b in ((0,1.5),(1.5,2),(2,4),(4,6),(6,8),(8,9.5),(9.5,10.5),(10.5,11.5),(11.5,16),(16,20))))
