"""Prueba de 3 voces para Don Guazalo."""
from comun import *; import concurrent.futures as cf
V={"quirk":"pmbvTcigLSLJPZPWD6QD","teodoro":"qiGfuDGw5IfZ7sLZHB6k","rogelio":"gAbH1UmAjr4woIHKYwgX"}
L={"es":"[grandiose, theatrical] ¡Todo fríamente calculado! [pause] [sheepish] Ups. [mischievous laugh] ¡Alcanzame si podés, plumero con sombrero! [panicked] ¡La olla de mi mamá no!",
"en":"[grandiose, theatrical] Everything is going exactly as planned! [pause] [sheepish] Oops. [mischievous laugh] Catch me if you can, you feather duster in a hat! [panicked] Not my mama's cooking pot!"}
def f(a):
    n,l=a; o=TMP/f"cast/{n}_{l}.mp3"; el("tts",L[l],"-o",o,"--voice",V[n],"--lang",l); el("stt",o,"-o",str(o)+".txt","--lang",l)
    x=recorta(leer(o)); 
    # tono por autocorrelación
    f0=[]
    for i in range(0,len(x)-2048,1024):
        s=x[i:i+2048]*np.hanning(2048)
        if np.sqrt((s**2).mean())<.02: continue
        S=np.fft.irfft(np.abs(np.fft.rfft(s,4096))**2); a_,b_=SR//500,SR//70; k=a_+S[a_:b_].argmax()
        if S[k]>.5*S[0]: f0.append(SR/k)
    f0=np.array(f0); st=12*np.log2(f0/np.median(f0))
    return n,l,round(len(x)/SR,1),round(np.median(f0)),"rango st %.1f"%(np.percentile(st,95)-np.percentile(st,5)),open(str(o)+".txt").read().strip()
with cf.ThreadPoolExecutor(4) as e:
    for r in e.map(f,[(n,l) for n in V for l in L]): print(*r,sep=" | ")
