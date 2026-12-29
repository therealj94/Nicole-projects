"""Mide si los clips de un personaje suenan a la misma persona: huella de voz (2 modelos de hablante), tono y velocidad."""
from comun import *; import sherpa_onnx as so
D=TMP/"spk"; _E=None
def _ext():
    global _E
    if _E is None: _E=[so.SpeakerEmbeddingExtractor(so.SpeakerEmbeddingExtractorConfig(model=str(D/m),num_threads=2)) for m in ("wespeaker_en_voxceleb_resnet34_LM.onnx","3dspeaker_speech_eres2net_sv_en_voxceleb_16k.onnx")]
    return _E
def huella(x):
    n=int(len(x)*16000/SR); X=np.fft.rfft(x); y=np.fft.irfft(X[:n//2+1],n)*n/len(x); y=np.tile(y,int(np.ceil(4*16000/len(y))))
    o=[]
    for e in _ext():
        s=e.create_stream(); s.accept_waveform(16000,y.astype(np.float32)); s.input_finished(); v=np.array(e.compute(s)); o.append(v/np.linalg.norm(v))
    return o
def pareja(a,b): return float(np.mean([p@q for p,q in zip(a,b)]))
def tono(x):
    """mediana del tono; baja hasta 45 Hz para voces muy roncas"""
    f0=[]; w=np.hanning(4096); W=np.fft.irfft(np.abs(np.fft.rfft(w,16384))**2); W=W[:1200]/W[0]; a,b=SR//450,SR//45
    for i in range(0,len(x)-4096,1024):
        s=x[i:i+4096]
        if np.sqrt((s**2).mean())<.02: continue
        S=np.fft.irfft(np.abs(np.fft.rfft(s*w,16384))**2); r=S[:1200]/S[0]/W; k=a+r[a:b].argmax()
        if r[k]>.35: f0.append(SR/k)
    return float(np.median(f0)) if len(f0)>4 else 0.
def silabas(t): return max(1,len(re.findall(r"[aeiouáéíóúüy]+",t.lower())))
def mide(clips):
    """clips: {nombre:(audio,texto)} -> tabla con parecido medio al resto"""
    H={k:huella(x) for k,(x,_) in clips.items()}; R={}
    for k,(x,t) in clips.items():
        o=[pareja(H[k],H[j]) for j in H if j!=k]; R[k]=(np.mean(o),min(o),tono(x),silabas(t)/(len(x)/SR))
    return R,H
def resumen(R): a=np.array(list(R.values())); f=a[:,2][a[:,2]>0]; return dict(parecido=round(a[:,0].mean(),3),peor=round(a[:,1].min(),3),tono=round(np.median(f)),tono_desv_semitonos=round(float(np.std(12*np.log2(f))),2),silabas_s=round(a[:,3].mean(),2),vel_desv=round(a[:,3].std(),2))
if __name__=="__main__":
    J=json.loads((SND/"voces.json").read_text()); base=Path(sys.argv[1]) if len(sys.argv)>1 else SND; HH={}
    for w in "GC":
        c={f"{i}_{l}":(leer(base/f"{i}_{l}.mp3"),v[l]) for i,v in J.items() if v["who"]==w for l in ("es","en")}; R,H=mide(c); HH[w]=H
        print("==",w,len(c),resumen(R))
        for k,r in sorted(R.items(),key=lambda q:q[1][0])[:16 if w=="G" else 12]: print("  %-12s parecido %.3f  peor %.3f  tono %3d Hz  %.1f síl/s"%(k,*r))
    print("entre personajes",round(np.mean([pareja(a,b) for a in HH["G"].values() for b in HH["C"].values()]),3))
