"""oakridge_gris: lo que queda cuando el pueblo pierde el color. Mismo largo y compás que las otras capas; eco circular, así el bucle sigue exacto."""
from comun import *
P=SND/"mus/loops.json"; J=json.loads(P.read_text()); v=J["oakridge_1"]; a,b=round(v["loop_start"]*SR),round(v["loop_end"]*SR)
x=leer(SND/"mus/oakridge_1.mp3",2)[a:b]; n=len(x); f=np.fft.rfftfreq(n,1/SR)[:,None]; r=np.random.default_rng(7)
eco=np.zeros((n,2)); k=int(3.2*SR); eco[:k]=r.normal(size=(k,2))*np.exp(-np.arange(k)/SR*1.9)[:,None]; eco/=np.sqrt((eco**2).sum(0)); eco[0]+=.35
y=np.fft.irfft(np.fft.rfft(x,axis=0)*np.fft.rfft(eco,axis=0)/(1+(f/650)**4)*(f**4/(f**4+90**4)),n,axis=0)
escribir(con_margen(nivela(y,-27,.5)),SND/"mus/oakridge_gris.mp3",96); J["oakridge_gris"]=dict(v); P.write_text(json.dumps(dict(sorted(J.items())),indent=1)); print("gris",lufs(y),n/SR)
