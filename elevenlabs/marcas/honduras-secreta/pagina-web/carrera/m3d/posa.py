"""Lee un GLB con esqueleto, lo congela en un cuadro de una animación (con ajustes por hueso) y devuelve mallas simples."""
import json, struct, io, numpy as np
from PIL import Image
from kit import q2m, qm, V
CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
class Glb:
    def __init__(s, p):
        b = open(p, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; s.g = json.loads(b[20:20+n]); s.b = b[28+n:]
    def acc(s, i):
        a = s.g['accessors'][i]; v = s.g['bufferViews'][a['bufferView']]; t = CT[a['componentType']]; k = NC[a['type']]; o = v.get('byteOffset', 0)+a.get('byteOffset', 0); st = v.get('byteStride', 0) or k*np.dtype(t).itemsize
        r = np.lib.stride_tricks.as_strided(np.frombuffer(s.b, np.uint8, offset=o)[:], (a['count'], k*np.dtype(t).itemsize), (st, 1)).copy().view(t).reshape(a['count'], k)
        return r.astype(float)/np.iinfo(t).max if a.get('normalized') else r
    def imagen(s, tex): t = s.g['textures'][tex]; i = t.get('source', t.get('extensions', {}).get('EXT_texture_webp', {}).get('source')); v = s.g['bufferViews'][s.g['images'][i]['bufferView']]; o = v.get('byteOffset', 0); return Image.open(io.BytesIO(s.b[o:o+v['byteLength']])).convert('RGB')
    def posa(s, clip=None, t=0., ajuste={}):
        """ajuste: {hueso: quat que se suma al final | (quat, desplazamiento)}"""
        N = s.g['nodes']; TR = [np.array(n.get('translation', (0, 0, 0)), float) for n in N]; RO = [np.array(n.get('rotation', (0, 0, 0, 1)), float) for n in N]; SC = [np.array(n.get('scale', (1, 1, 1)), float) for n in N]
        for a in s.g.get('animations', []):
            if a['name'] != clip: continue
            for c in a['channels']:
                q = a['samplers'][c['sampler']]; x = s.acc(q['input'])[:, 0]; y = s.acc(q['output']).astype(float); tt = np.clip(t, x[0], x[-1]); j = min(np.searchsorted(x, tt, 'right'), len(x)-1); i = max(j-1, 0); w = (tt-x[i])/max(x[j]-x[i], 1e-9); A, B = y[i], y[j]
                if c['target']['path'] == 'rotation' and A @ B < 0: B = -B
                r = A*(1-w)+B*w; k = c['target']['node']; {'translation': TR, 'rotation': RO, 'scale': SC}[c['target']['path']][k] = r/np.linalg.norm(r) if c['target']['path'] == 'rotation' else r
        s.idx = {n.get('name', str(i)): i for i, n in enumerate(N)}
        for h, a in ajuste.items(): i = s.idx[h]; q, d = a if isinstance(a, tuple) else (a, None); RO[i] = qm(RO[i], q); TR[i] = TR[i]+(d if d is not None else 0)
        W = [None]*len(N); hijo = {c for n in N for c in n.get('children', [])}
        def baja(i, P):
            M = np.eye(4); M[:3, :3] = q2m(RO[i])*SC[i]; M[:3, 3] = TR[i]; W[i] = P @ M
            for c in N[i].get('children', []): baja(c, W[i])
        for i in range(len(N)):
            if i not in hijo: baja(i, np.eye(4))
        s.W = W; out = []
        for i, n in enumerate(N):
            if 'mesh' not in n: continue
            sk = s.g['skins'][n['skin']] if 'skin' in n else None
            if sk: ib = s.acc(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1); J = np.array([W[j] @ ib[k] for k, j in enumerate(sk['joints'])])
            for p in s.g['meshes'][n['mesh']]['primitives']:
                a = p['attributes']; v = s.acc(a['POSITION']).astype(float); nn = s.acc(a['NORMAL']).astype(float); f = s.acc(p['indices']).reshape(-1, 3).astype(int)
                if sk: jt = s.acc(a['JOINTS_0']).astype(int); w = s.acc(a['WEIGHTS_0']).astype(float); w /= w.sum(1, keepdims=True); M = np.einsum('ij,ijkl->ikl', w, J[jt]); dom = [N[sk['joints'][x]]['name'] for x in jt[np.arange(len(jt)), w.argmax(1)]]
                else: M = np.tile(W[i], (len(v), 1, 1)); dom = [n['name']]*len(v)
                v = np.einsum('ikl,il->ik', M[:, :3, :3], v)+M[:, :3, 3]; nn = np.einsum('ikl,il->ik', M[:, :3, :3], nn); nn /= np.linalg.norm(nn, axis=1, keepdims=True)+1e-12
                out.append(dict(v=v, n=nn, f=f, uv=s.acc(a['TEXCOORD_0']).astype(float), c=s.acc(a['COLOR_0'])[:, :3] if 'COLOR_0' in a else np.ones((len(v), 3)), mat=p.get('material', 0), hueso=np.array(dom)))
        return out
