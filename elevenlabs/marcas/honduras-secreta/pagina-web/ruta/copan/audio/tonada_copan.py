"""La tonada de la mamá de Doña Mina: canción de cuna original, 8 compases de 3/4 en fa mayor. No imita música maya ni ch'orti'.
Queda sin resolver, como el «mañana te digo»; solo el tema con marimba la termina. uso: tonada_copan.py  (necesita fluidsynth y pyworld)"""
import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"audio"))
from comun import *; import tonada as Q, pyworld as pw, concurrent.futures as cf
AQ=Path(__file__).resolve().parent; S=AQ/"mus"; S.mkdir(exist_ok=True); T=TMP/"tonada2"; T.mkdir(exist_ok=True); Q.T=T
VOZ="HRi5Prm2B3PevwpDmVLP"   # mamá de Doña Mina, solo tararea
A=[[(69,1),(67,.5),(65,.5),(69,1)],[(72,2),(69,1)],[(70,1),(69,.5),(67,.5),(70,1)],[(69,3)],[(65,1),(67,.5),(69,.5),(70,1)],[(74,2),(72,1)],[(69,1),(70,1),(67,1)],[(67,3)]]
FIN=[[(69,1),(67,1),(64,1)],[(65,3)]]
AC=[(41,57,60,65),(41,57,60,65),(43,58,62,65),(41,57,60,65),(46,58,62,65),(46,58,62,65),(41,57,60,65),(48,58,60,64)]
FA=[(48,58,60,64),(41,57,60,65)]
def pon(m,a): Q.MEL,Q.ACO=m,a
def mandolina(c,r):   # marimba: las notas largas con trémolo suave
    e=[]
    for t,n,d in Q.notas():
        if d<2: e.append((max(0,t+Q.h(t*9)),c,n,d,86))
        else:
            k=int(d*6); e+=[(t+i*d/k,c,n,.2,62+16*np.sin(np.pi*min(1,i/k+.1))) for i in range(k)]
    return [(t+r,*z) for t,*z in e]
def tema():
    e=[]; L=24
    for v,(m,a) in enumerate(((A,AC),(A[:6]+FIN,AC[:6]+FA))):
        pon(m,a); o=v*L; e+=mandolina(0,o)
        if v: e+=[(o+t,4,n,d*1.02,58) for t,n,d in Q.notas()]+[(o+t,5,n-12,d,66) for t,n,d in Q.notas()]
        for b,(r,x,y,z) in enumerate(a):
            t=o+b*3; e+=[(t,1,r,1.6,78),(t+2,1,r+7 if r<46 else r-5,.9,60)]
            e+=[(t+u+Q.h(b*5+u*3),2,n,.45,54) for u in (1,2) for n in (x,y,z)]+[(t+u,3,n-12,.4,50) for u,n in ((0,x),(.5,y),(1,z),(1.5,y),(2,z),(2.5,y))]
            e+=[(t+u,9,q,.2,g) for u,q,g in ((0,64,46),(1,70,30),(1.5,70,22),(2,63,34),(2.5,70,24))]
    return e+[(2*L,1,41,4,70)]+[(2*L+i*.12,0,n,3,70) for i,n in enumerate((65,69,72,77))]
def mmm(k):
    o=T/f"mm_{k}.mp3"
    if not o.exists(): el("tts","[humming softly with mouth closed, tender lullaby] Mmm-mmm-mmmm… mmm-mmm-mmmm… mmmmmmmm…","-o",o,"--voice",VOZ,"--stability",.5,"--model","eleven_v3")
    x=leer(o); f0,t=pw.harvest(x,SR,f0_floor=110,f0_ceil=500,frame_period=5); v=f0>0; s=[]; i=0
    while i<len(v):
        if v[i]:
            j=i+1
            while j<len(v) and v[j] and abs(np.log2(f0[j]/f0[j-1]))<.08: j+=1
            if j-i>=120: s.append((i*.005+.08,j*.005-.08,float(np.std(np.log2(f0[i:j]))),float(np.median(f0[i:j]))))
            i=j
        else: i+=1
    return o,sorted(s,key=lambda q:q[0]-q[1])[:4]
if __name__=="__main__":
    pon(A,AC); pul=lambda x,L,k,f=1.: escribir(nivela(fundido(recorta(x,-55,.01,.4),.004,f),L,.8),S/k,96)
    Q.midi([(t,0,n,d,80) for t,n,d in Q.notas()]+[(b*3,1,n,3,55) for b,a in enumerate(AC) for n in a],S/"tonada_mina.mid",76)
    (S/"tonada_mina.json").write_text(json.dumps({"compas":"3/4","bpm":76,"tono":"fa mayor; queda abierta sobre do","melodia":[{"t":t,"midi":n,"tiempos":d} for t,n,d in Q.notas()],"acordes":["F","F","Gm","F","Bb","Bb","F","C7"],"final_que_resuelve":FIN},ensure_ascii=False,indent=1))
    pul(Q.suena(mandolina(0,0)+[(b*3+u,1,n,1.2,40) for b,a in enumerate(AC) for u,n in ((0,a[0]+12),(1,a[1]),(2,a[2]))],"marimba",72,{0:12,1:12},rev=.6),-19,"tonada_mina_marimba.mp3")
    pul(Q.suena(tema(),"tema",116,{0:12,1:32,2:24,3:12,4:48,5:73},rev=.6),-17,"tema_copan_marimba.mp3",1.4)
    with cf.ThreadPoolExecutor(4) as e: R=list(e.map(mmm,range(4)))
    for o,s in R: print(o.name,[tuple(round(z,2) for z in q) for q in s])
    o,s=max(R,key=lambda r:sum(q[1]-q[0] for q in r[1][:3])); pon(A,AC)
    y=Q.tarareo(o,[q[:2] for q in s[:3]],bpm=60,tr=-5); print(o.name,"error semitonos",*Q.desafina(y,60,-5))
    y=nivela(fundido(recorta(y,-50,.02,.2),.01,.3),-20,.8); escribir(y,S/"tonada_mina_tarareo.mp3",64)
    X=np.fft.rfft(y); f=np.fft.rfftfreq(len(y),1/SR); z=np.fft.irfft(X*(f/260)**2/(1+(f/260)**2),len(y)); z=np.concatenate([z,np.zeros(SR)]); w=z.copy()   # desde el jade: más delgada y lejana
    for ms,k in ((70,.25),(150,.18),(260,.12),(410,.07)): n=int(ms/1000*SR); z[n:]+=w[:-n]*k
    escribir(nivela(fundido(z,.05,.6),-21,.8),S/"tonada_mina_jade.mp3",64)
    for p in sorted(S.glob("*.mp3")): print(p.name,dur(p),"LUFS",round(lufs(leer(p)),1))
