"""P(rioplatense) y demás clases por clip. uso: v/bin/python acento.py archivos... ; módulo: prob(x16k)"""
import torch,sys,json,subprocess,numpy as np,os
from transformers import Wav2Vec2Config,Wav2Vec2Model
D=os.path.dirname(os.path.abspath(__file__))+"/m/"; torch.set_num_threads(3); CL=["ES","MX","AND","CAR","RIO","CHI"]
c=json.load(open(D+"w2v.json")); M=Wav2Vec2Model(Wav2Vec2Config(**{k:v for k,v in c.items() if k not in("architectures",)}))
s=torch.load(D+"wav2vec2.ckpt",map_location="cpu",weights_only=True); s={k.replace("model.","",1) if k.startswith("model.") else k:v for k,v in s.items()}
s={k.replace("weight_g","parametrizations.weight.original0").replace("weight_v","parametrizations.weight.original1") if "pos_conv" in k else k:v for k,v in s.items()}
r=M.load_state_dict(s,strict=False); print("faltan",[k for k in r.missing_keys][:5],"sobran",r.unexpected_keys[:5],file=sys.stderr); M.eval(); M=M.to(torch.bfloat16); del s
m=torch.load(D+"model.ckpt",map_location="cpu",weights_only=True); FF=torch.nn.functional
def mlp(h):
    for k in ("0.linear.w","0.linear_0.w"): h=FF.leaky_relu(h@m[k+".weight"].T+m[k+".bias"])
    return h@m["1.w.weight"].T
def leer16(p): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",str(p),"-ac","1","-ar","16000","-f","f32le","-"],capture_output=True,check=True).stdout,np.float32).copy()
@torch.no_grad()
def prob(x):
    w=torch.tensor(x)[None].float(); w=torch.nn.functional.layer_norm(w,w.shape); o=M(w.to(torch.bfloat16)).last_hidden_state.float(); o=torch.nn.functional.layer_norm(o,o.shape); return torch.softmax(mlp(o.mean(1)),-1)[0].numpy()
if __name__=="__main__":
    for f in sys.argv[1:]: p=prob(leer16(f)); print(os.path.basename(f)," ".join(f"{a} {b:.2f}" for a,b in zip(CL,p)),flush=True)
