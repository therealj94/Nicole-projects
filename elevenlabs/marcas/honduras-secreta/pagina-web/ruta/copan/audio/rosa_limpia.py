# Publica la voz real de Rosa: solo limpieza y nivel. Nada generado, clonado ni completado.
import sys,json,shutil; sys.path.insert(0,"/home/user/Nicole-projects/elevenlabs/marcas/honduras-secreta/pagina-web/ruta/audio")
from comun import *
import scipy.signal as ss, wave
x=leer("c_mezcla.wav"); o=leer("c_orig.wav"); print("largo",len(x)/SR,"orig",len(leer("r2.wav"))/SR)
# brillo leve: el microfono quedo opaco (sube de 2 a 5 kHz, 3 dB) y baja lo metido abajo de 180 Hz
X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); G=10**((3*np.exp(-(np.log2(np.maximum(f,1)/3200)/.9)**2))/20); x=np.fft.irfft(X*G,len(x))
# compresor lento y suave: 2:1 sobre -14 dB del promedio, para que se entienda en telefono
e=np.sqrt(np.convolve(x**2,np.hanning(int(.08*SR))/np.hanning(int(.08*SR)).sum(),"same"))+1e-6; u=np.percentile(e,70); k=np.clip((e/u)**-.35,.6,1.45); k=np.where(e<u*.16,np.minimum(k,1),k); k=np.convolve(k,np.ones(2205)/2205,"same"); x=x*k
y=nivela(x,-16,.82); print("LUFS",round(lufs(y),1),"pico",np.abs(y).max()); y[:int(.02*SR)]*=np.linspace(0,1,int(.02*SR))
def wav(p,a):
    with wave.open(p,"wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(a,-1,1)*32767).astype("<i2").tobytes())
wav("../rosa_limpia_alineada.wav",y)
w=int(.05*SR); L=np.array([20*np.log10(np.sqrt((y[i:i+w]**2).mean())+1e-6) for i in range(0,len(y)-w,w)]); print(" ".join("%d"%v for v in L))
np.save("rosa_y.npy",y)
