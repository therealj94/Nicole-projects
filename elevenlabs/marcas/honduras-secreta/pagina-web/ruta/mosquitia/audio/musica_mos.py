"""Tema de La Mosquitia: la melodía escondida (4 notas) con acordes que cambian debajo. Guitarra, cuerdas, contrabajo, silbido, vara en madera y agua. Nada de instrumentos «indígenas» de catálogo.
uso: musica_mos.py  -> mus/mos_melodia (unos 36 s, no es bucle) y mus/mos_cama (bucle de 40 s); partitura en mosquitia/audio/mos_melodia.mid"""
import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"audio"))
from comun import *; import tonada as TO, silbidos as SI
BPM=60; h=TO.h
ACO=[(45,57,61,64),(42,57,61,66),(38,57,62,66),(40,56,59,64),(49,57,61,64),(38,57,62,66),(47,59,62,66),(45,57,61,64)]   # A F#m D E A/C# D Bm(E) A
MOT=[(0,76,.25),(.25,73,.25),(.5,73,.25),(.75,78,.25),(1,81,.42),(1.5,69,1.6)]
RESP={1:[(0,73,.5),(.5,76,.5),(1,78,1.5),(2.5,76,.5),(3,73,1)],3:[(0,71,.5),(.5,73,.5),(1,76,2.6)],5:[(0,78,.75),(.75,81,.25),(1,83,1),(2,81,1),(3,78,1)],6:[(0,74,1),(1,78,1),(2,76,1),(3,71,1)]}
def arp(b,a,c,v,t0=0,ev=None):
    r,x,y,z=a; e=[(t0+b*4,c,r,3.9,v+12)]
    for k,n in enumerate((x,y,z,y,x,y,z,y)): e.append((t0+b*4+k*.5+h(b*9+k,.012)+.02,c,n,1.4,v+h(b*5+k,4)))
    return e
def vara(n,seg):
    """dos toques de vara en madera"""
    y=np.zeros(int(seg*SR))
    for b in range(n):
        for d,g,f in ((0,1,620),(2.5,.6,540)):
            t=np.arange(int(.12*SR))/SR; z=g*np.exp(-t*55)*(np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*2.7*t)); p=int((b*4+d+.02+abs(h(b*3+d,.01)))*SR)
            if p+len(z)<len(y): y[p:p+len(z)]+=z
    return SI.sala(y,1.,.35,cola=0)[:len(y)]
def pon(X,y,t,g,pan=0.):
    p=int(t*SR); m=min(len(y),len(X)-p); y=y[:m,None]*np.array([1-max(0,pan),1+min(0,pan)]) if y.ndim==1 else y[:m]; X[p:p+m]+=g*y
def agua(L):
    a=leer(SND/"fx/mos_laguna_loop.mp3")[int(.1*SR):-int(.1*SR)]; return np.tile(a,int(np.ceil(L*SR/len(a))))[:int(L*SR)]
def melodia():
    e=[];
    for b,a in enumerate(ACO):
        e+=arp(b,a,0,48+(6 if b>=4 else 0))
        if b in RESP: e+=[(b*4+t,1,n,d*1.05,66) for t,n,d in RESP[b]]
        if b in (2,4,7): e+=[(b*4+t+.02,1,n,d*1.1,70) for t,n,d in MOT]
        if b>=2: e+=[(b*4,2,n,4.1,30+b*3) for n in a[1:]]
        if b>=4: e+=[(b*4,3,a[0],3.8,62)]+[(b*4,2,n+12,4.1,34+b*2) for n in a[2:]]
        if b in (4,5): e+=[(b*4+t,4,n+12,d*1.1,50) for t,n,d in (MOT if b==4 else RESP[5])]
    e+=[(32+i*.09,0,n,4,50) for i,n in enumerate((45,57,64,69,73))]
    x=TO.suena(e,"mos_melodia",BPM,{0:24,1:24,2:48,3:32,4:12},.7); TO.midi([(b*4+t,0,n,d,80) for b in range(0,8,2) for t,n,d in MOT]+[(b*4+t,0,n,d,75) for b,r in RESP.items() for t,n,d in r]+[(b*4,1,n,4,50) for b,a in enumerate(ACO) for n in a],Path(__file__).with_name("mos_melodia.mid"),BPM)
    L=37; X=np.zeros((L*SR,2)); x=x/np.abs(x).max(); pon(X,x,.0,1.)
    pa=leer(SND/"fx/mos_silbo_papa.mp3"); ne=leer(SND/"fx/mos_silbo_nely.mp3"); ap=leer(SND/"fx/mos_silbo_apawsa.mp3")
    for t,s,g,p in ((0,pa,.75,-.25),(16,pa,.5,-.3),(16.02,ne,.32,.35),(28,pa,.5,-.3),(28.0,ne,.35,.35),(28.03,ap,.2,.1),(32.6,SI.leer(SND/"fx/mos_silbo_papa_lejos.mp3"),.35,0)): pon(X,s,t,g,p)
    pon(X,vara(8,33),0,.05,.2); pon(X,agua(L),0,.35); X=fundido(X,.05,2.2)
    escribir(nivela(X,-18,.8),SND/"mus/mos_melodia.mp3",96)
def cama():
    C=[ACO[i] for i in (0,2,1,3,0,5,1,6,2,3)]; e=[]
    for r in range(3):
        for b,a in enumerate(C):
            t=r*40+b*4; e+=[(t,0,a[0],3.9,46)]+[(t+k*1.+.02+h(b*7+k,.012),0,n,2.2,38+h(b*3+k,3)) for k,n in enumerate((a[1],a[3],a[2],a[3]))]+[(t,2,n,4.2,24) for n in a[1:]]
    x=TO.suena(e,"mos_cama",BPM,{0:24,2:48},.7); x=x[40*SR:80*SR]; x=x/np.abs(x).max()+.0; x=nivela(x,-26,.6); escribir(con_margen(x),SND/"mus/mos_cama.mp3",96)
if __name__=="__main__":
    melodia(); cama(); p=SND/"mus/loops.json"; J=json.loads(p.read_text()); J["mos_cama"]={"bpm":60,"loop_start":.1,"loop_end":40.1,"dur":40.0}; J["mos_melodia"]={"bpm":60,"loop":False,"dur":dur(SND/"mus/mos_melodia.mp3")}; p.write_text(json.dumps(dict(sorted(J.items())),indent=1))
    x=leer(SND/"mus/mos_cama.mp3"); m=4000; a,b=int(.1*SR),int(40.1*SR); print("empalme",max(np.corrcoef(x[a-m:a+m],x[b-m+o:b+m+o])[0,1] for o in (-1,0,1)))
    for k in ("mos_melodia","mos_cama"): print(k,dur(SND/f"mus/{k}.mp3"),lufs(leer(SND/f"mus/{k}.mp3",2)))
