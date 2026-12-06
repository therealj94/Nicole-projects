import numpy as np, subprocess, sys
def load(p,ss=None,t=None):
    cmd=['ffmpeg','-v','error']+(['-ss',str(ss),'-t',str(t)] if ss is not None else [])+['-i',p,'-ac','1','-ar','22050','-f','s16le','-']
    return np.frombuffer(subprocess.run(cmd,capture_output=True).stdout,np.int16).astype(np.float32)/32768
def ltas(x):
    n=1024; h=256; w=np.hanning(n)
    fr=np.array([x[i:i+n]*w for i in range(0,len(x)-n,h)])
    P=np.abs(np.fft.rfft(fr,axis=1))**2; e=P.sum(1); P=P[e>np.percentile(e,40)]
    f=np.fft.rfftfreq(n,1/22050); edges=np.geomspace(150,7000,41)
    return 10*np.log10(np.array([P[:,(f>=edges[i])&(f<edges[i+1])].sum(1).mean() for i in range(40)])+1e-12)
ref=ltas(load(sys.argv[1])); sys.argv=sys.argv[1:]
for p in sys.argv[1:]: print(p, round(np.corrcoef(ref,ltas(load(p)))[0,1],4))
