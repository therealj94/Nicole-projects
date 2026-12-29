"""Tres risas de Don Guazalo: corta, larga y a lo lejos (iguales en los dos idiomas)."""
from comun import *; import huella as hu; from guazalo import G; import shutil
ref=hu.huella(leer(TMP/"opc/dis1.mp3")); D=TMP/"risa"; D.mkdir(exist_ok=True)
def mejor(k,txt,a,b):
    R=[]
    for n in range(6):
        o=D/f"{k}_{n}.mp3"
        if not o.exists(): el("tts",txt,"-o",o,"--voice",G,"--lang","es","--stability",.5); 
        v=D/f"{k}_{n}_vc.mp3"
        if not v.exists(): el("vc",o,"-o",v,"--voice",G,"--stability",.75,"--similarity",1,"--style",0,"--no-isolate")
        x=recorta(leer(v),-32); d=len(x)/SR; R.append((hu.pareja(hu.huella(x),ref)-.4*max(0,a-d,d-b),d,n,x))
    m=max(R,key=lambda r:r[0]); print(k,"toma",m[2],"%.1fs nota %.2f"%(m[1],m[0])); return m[3]
p_=leer(TMP/"opc/dis1.mp3"); c=recorta(p_[int(.12*SR):int(1.86*SR)],-30)   # la risa que oyó y eligió la usuaria
g=mejor("larga2","[deep, hoarse, long theatrical villain laugh, building up] ¡Jaaa, ja, ja, ja, ja, ja, ja, ja, jaaaa! [hoarse chuckle] Je, je, je…",2.4,4.6)
y=np.concatenate([g,np.zeros(int(1.2*SR))]); X=np.fft.rfft(y); f=np.fft.rfftfreq(len(y),1/SR); X*=1/(1+(f/1800)**4)/(1+(150/np.maximum(f,1))**4); z=np.fft.irfft(X,len(y)); s=z.copy()
for k,(t,a) in enumerate([(.11,.4),(.23,.33),(.37,.25),(.55,.18),(.78,.11)]): n=int(t*SR); s[n:]+=z[:-n]*a
for n,x,L_ in ((1,c,-16),(2,g,-16),(3,s,-19)):
    escribir(nivela(fundido(recorta(x,-40),.004,.15),L_,.82),SND/f"oak_risa_{n}_es.mp3",64); shutil.copy(SND/f"oak_risa_{n}_es.mp3",SND/f"oak_risa_{n}_en.mp3")
