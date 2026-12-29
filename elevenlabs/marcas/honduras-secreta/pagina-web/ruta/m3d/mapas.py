"""Relieve, rugosidad y sombra propia para que los materiales se lean de verdad (plumas, pico, ojo húmedo, tela, madera)."""
import numpy as np, subprocess, os, tempfile
from PIL import Image
from scipy.ndimage import gaussian_filter
def alto(rgb, s=7., fino=.6):
    """relieve fino sacado del color: lo claro sale, lo oscuro se hunde"""
    l = gaussian_filter(rgb.mean(-1), fino); d = l-gaussian_filter(l, s); return np.clip(d/26, -1, 1)
def normal(h, k=2.2, lado=0):
    """mapa normal (convención glTF, verde hacia arriba)"""
    gx = np.gradient(h, axis=1)*k; gy = np.gradient(h, axis=0)*k; n = np.stack([-gx, gy, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); r = Image.fromarray(np.clip((n*.5+.5)*255+.5, 0, 255).astype(np.uint8)); r = r.resize((lado, lado), Image.BOX) if lado else r; r.q = 76; return r
def orm(rug, som=None, lado=512):
    o = np.zeros((*rug.shape, 3)); o[..., 0] = 1 if som is None else som; o[..., 1] = rug; return Image.fromarray(np.clip(o*255, 0, 255).astype(np.uint8)).resize((lado, lado), Image.BOX)
def barbas(h, w, n=46, fz=1.):
    """relieve de una pluma: raquis al centro y barbas en diagonal hacia la punta (v crece hacia la punta)"""
    v, u = np.mgrid[0:h, 0:w]; v = v/h; u = np.abs(u/(w-1)*2-1); b = np.sin((v*n - u*n*.23)*2*np.pi); cr = np.sin(v*7.3+u*2.1)*np.sin(v*17+3); return (.30*b*np.clip(u/.12, 0, 1)*(1+.5*cr) + .95*np.exp(-(u/.055)**2) + .30*(1-u**2))*fz
def barniz(im, k=1.1, rug=.42, capa=.75, pulido=.12, s=3.):
    """tabla: veta con relieve y una capa de barniz encima (clearcoat). Devuelve las texturas y el material"""
    a = np.array(im).astype(float); h = alto(a, s, .5); l = gaussian_filter(a.mean(-1), 2); r = np.clip(rug+.10*np.clip((120-l)/90, -1, 1)-.05*h, .08, .95)
    return [im, normal(h, k), orm(r)], {'pbrMetallicRoughness': {'baseColorTexture': {'index': 0}, 'metallicRoughnessTexture': {'index': 2}, 'metallicFactor': 0, 'roughnessFactor': 1}, 'normalTexture': {'index': 1, 'scale': .8}, 'extensions': {'KHR_materials_clearcoat': {'clearcoatFactor': capa, 'clearcoatRoughnessFactor': pulido}}}
BPY = os.environ.get('BPY', '/tmp/claude-0/-home-user-Nicole-projects/dd5b2fc2-184e-5514-b789-f8432119b327/scratchpad/bl/bin/python')
def sombra(partes, dist=.16, rayos=40, fuerza=.62):
    """oclusión por vértice con el BVH de Blender; devuelve un arreglo por malla (1 = libre)"""
    V_ = [np.array(m.v, float) for m in partes]; N_ = [np.array(m.n, float) for m in partes]; F = []; b = 0
    for m, v in zip(partes, V_): F.append(np.array(m.f, int)+b); b += len(v)
    d = tempfile.mkdtemp(); np.savez(d+'/i.npz', v=np.concatenate(V_), n=np.concatenate(N_), f=np.concatenate(F), dist=dist, k=rayos)
    open(d+'/s.py', 'w').write('''import bpy, numpy as np, sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
z=np.load(sys.argv[1]+"/i.npz");v,n,f=z["v"],z["n"],z["f"];D=float(z["dist"]);K=int(z["k"]);t=BVHTree.FromPolygons(v.tolist(),f.tolist());i=np.arange(K)+.5;ph=np.arccos(1-2*i/K);th=np.pi*(1+5**.5)*i;S=np.stack([np.cos(th)*np.sin(ph),np.sin(th)*np.sin(ph),np.cos(ph)],1);o=np.ones(len(v))
for a in range(len(v)):
    c=S@n[a];R=S[c>.12];w=c[c>.12];p=Vector(v[a]+n[a]*.004);s=0.
    for r,q in zip(R,w):
        h=t.ray_cast(p,Vector(r),D)
        if h[0] is not None:s+=q*(1-h[3]/D)**.7
    o[a]=1-s/max(w.sum(),1e-6)
np.save(sys.argv[1]+"/o.npy",o)''')
    r = subprocess.run([BPY, d+'/s.py', d], capture_output=True, text=True); assert os.path.exists(d+'/o.npy'), r.stderr[-500:]
    o = np.load(d+'/o.npy'); o = 1-fuerza*(1-o); R = []; b = 0
    for v in V_: R.append(o[b:b+len(v)]); b += len(v)
    return R
