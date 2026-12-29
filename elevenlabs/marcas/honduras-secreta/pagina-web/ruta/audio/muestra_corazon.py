"""Muestra para la usuaria: 3 opciones de mamá y la escena «La voz» con sus silencios."""
from comun import *
D=TMP/"num"; D.mkdir(exist_ok=True); OUT=AQUI/"muestra_corazon.mp3"; N=int(59*SR); m=np.zeros((N,2)); 
def pon(x,t,g=0,pan=0):
    x=x if x.ndim==2 else np.stack([x*(1-max(0,pan)),x*(1+min(0,pan))],1); i=int(t*SR); x=x[:N-i]; m[i:i+len(x)]+=x*10**(g/20); return t+len(x)/SR
v=lambda i: leer(SND/f"{i}_es.mp3"); fx=lambda i: leer(SND/"fx"/f"{i}.mp3")
t=.3
for n,w in enumerate(("Opción uno.","Opción dos.","Opción tres."),1):
    o=D/f"op{n}.mp3"
    if not o.exists(): el("tts",w,"-o",o,"--voice","WuNBPlzQuFUTrVyyG1G3","--lang","es")
    t=pon(nivela(recorta(leer(o)),-20,.8),t)+.35; t=pon(v(f"cor_mama_{n}"),t)+.7
ini=t+.6; q=ini
# escena: solo agua mansa; nada de música sobre la voz
J=json.loads((SND/"fx.json").read_text())["olas_loop"]; a=fx("olas_loop"); a=a[int(J["loop_start"]*SR):int(J["loop_end"]*SR)]; L=int(30*SR); amb=np.tile(a,L//len(a)+1)[:L]*10**(-15/20)
q+=1.6; tj=q; j=fx("jade"); pon(j,q,-9); q+=len(j)/SR*.75+.9
q=pon(v("cor_mama_1"),q,1); fin=q; q+=2.6
q=pon(v("cor_guaz_voz_1"),q,2)+1.5; q=pon(v("cor_guaz_voz_2"),q,2)+2.6
g=leer(AQUI/"tonada/tonada_caja.mp3",2); k=int((60/66)*6*SR); g=g[:k+int(1.2*SR)].copy(); g[-int(2*SR):]*=np.linspace(1,0,int(2*SR))[:,None]**1.5; q=pon(g,q,-5)
w=int((min(q,58.7)-ini)*SR); e=np.ones(w); n=int(1.2*SR); e[:n]=np.linspace(0,1,n); e[-2*n:]=np.linspace(1,0,2*n)
ve=np.interp(np.arange(w)/SR+ini,[tj+.5,tj+1.6,fin+1.8,fin+2.6],[1,.3,.3,.75]); pon(amb[:w]*e*ve,ini)
m=m[:int((min(q,58.7)+.2)*SR)]; m*=min(1,.84/np.abs(m).max()); escribir(m,OUT,160)
print("escena desde %.1f, voz %.1f-%.1f, total %.1f"%(ini,fin-4.5,fin,dur(OUT)),"LUFS",lufs(m))
