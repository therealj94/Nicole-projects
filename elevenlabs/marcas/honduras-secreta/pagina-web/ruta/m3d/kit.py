"""Mini taller 3D de Ruta Catracha: mallas en numpy, esqueletos y animaciones, y salida a GLB.
Metros, +Y arriba, mira hacia -Z (derecha del personaje = +X), origen en el suelo."""
import numpy as np, json, struct, io, os
from PIL import Image
pi = np.pi
def V(*a): return np.array(a, float)
def nrm(v): v = np.asarray(v, float); return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def rx(a): c, s = np.cos(a), np.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def ry(a): c, s = np.cos(a), np.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def rz(a): c, s = np.cos(a), np.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def cr(xs, ys, x):
    """interpolación suave monótona (pchip)"""
    from scipy.interpolate import PchipInterpolator
    return PchipInterpolator(xs, ys, axis=0)(np.clip(x, xs[0], xs[-1]))

# ---------- cuaterniones (x,y,z,w) ----------
def qa(axis, a):
    ax = nrm(axis); return np.append(ax * np.sin(a / 2), np.cos(a / 2))
def qm(a, b):
    x1, y1, z1, w1 = a; x2, y2, z2, w2 = b
    return np.array([w1*x2+x1*w2+y1*z2-z1*y2, w1*y2-x1*z2+y1*w2+z1*x2, w1*z2+x1*y2-y1*x2+z1*w2, w1*w2-x1*x2-y1*y2-z1*z2])
def E(x=0, y=0, z=0):
    """giro en grados: primero z, luego x, luego y (YXZ)"""
    r = np.radians; return qm(qm(qa((0, 1, 0), r(y)), qa((1, 0, 0), r(x))), qa((0, 0, 1), r(z)))
def q2m(q):
    x, y, z, w = q
    return np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])

# ---------- malla ----------
class Mesh:
    """vértices, uv, triángulos y pesos {hueso:peso} por vértice; las piezas se suman"""
    def __init__(s): s.v = []; s.uv = []; s.n = []; s.w = []; s.f = []; s.mat = []
    def add(s, v, uv, f, w, n=None, mat=0):
        """w: nombre de hueso | dict | lista de dicts por vértice. n=None calcula normales suaves de la pieza"""
        v = np.asarray(v, float); f = np.asarray(f, int).reshape(-1, 3); b = len(s.v)
        if n is None: n = normals(v, f)
        uv = np.asarray(uv, float)
        if uv.ndim == 1: uv = np.tile(uv, (len(v), 1))
        if isinstance(w, str): w = {w: 1.}
        if isinstance(w, dict): w = [w] * len(v)
        s.v += list(v); s.n += list(np.asarray(n, float)); s.uv += list(uv); s.w += list(w)
        s.f += [tuple(t + b) for t in f]; s.mat += [mat] * len(f); return range(b, b + len(v))
    @property
    def tris(s): return len(s.f)
def normals(v, f):
    """normales suaves; suelda vértices en el mismo sitio (costuras de uv)"""
    key = np.round(v, 5); _, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.ravel()
    fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); a = np.zeros((inv.max() + 1, 3))
    for k in range(3): np.add.at(a, inv[f[:, k]], fn)
    return nrm(a[inv])
def grid(P, uv0=(0, 0, 1, 1), flip=False):
    """P[i][j] -> malla de cuadros. uv0=(u0,v0,u1,v1), j->u, i->v"""
    P = np.asarray(P, float); m, k = P.shape[:2]
    u = np.linspace(uv0[0], uv0[2], k); v = np.linspace(uv0[1], uv0[3], m)
    uv = np.stack(np.meshgrid(u, v), -1).reshape(-1, 2); f = []; Q = P.reshape(-1, 3)
    for i in range(m - 1):
        for j in range(k - 1):
            a, b, c, d = i*k+j, i*k+j+1, (i+1)*k+j+1, (i+1)*k+j
            for t in ((a, b, c), (a, c, d)):
                p = Q[list(t)]
                if np.linalg.norm(np.cross(p[1]-p[0], p[2]-p[0])) > 1e-10: f.append(t[::-1] if flip else t)
    return Q, uv, np.array(f)
def tube(C, R, k=8, uv0=(0, 0, 1, 1), up=(0, 1, 0), cap=True):
    """tubo por centros C con radios R (número o (ancho,alto)). Normales hacia afuera"""
    C = np.asarray(C, float); T = nrm(np.gradient(C, axis=0)); P = []; side = None; R = list(R)
    if cap: C = np.concatenate([C[:1], C, C[-1:]]); T = np.concatenate([T[:1], T, T[-1:]]); R = [0.] + R + [0.]
    for c, t, r in zip(C, T, R):
        s = np.cross(t, up) if side is None else side - t * (side @ t)
        if np.linalg.norm(s) < 1e-3: s = np.cross(t, (0, .01, 1))
        side = nrm(s); u2 = np.cross(side, t); a, b = (r if np.ndim(r) else (r, r)); th = np.linspace(0, 2*pi, k + 1)
        P.append([c + side * a * np.cos(x) + u2 * b * np.sin(x) for x in th])
    v, uv, f = grid(P, uv0); return v, uv, orient(v, f, C)
def orient(v, f, C):
    """asegura que las caras miren hacia afuera del eje C"""
    fc = v[f].mean(1); n = np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]]); d = np.linalg.norm(fc[:, None]-C[None], axis=2).argmin(1)
    return f[:, ::-1] if (np.einsum('ij,ij->i', n, fc - C[d]) > 0).mean() < .5 else f
def ball(c, r, k=12, m=8, uv0=(0, 0, 1, 1), R=np.eye(3)):
    """esfera/elipsoide; polo en +Y de R"""
    r = np.broadcast_to(np.asarray(r, float), 3); P = []; c = np.asarray(c, float)
    for i in range(m + 1):
        a = pi * i / m; P.append([c + R @ (r * V(np.sin(a)*np.cos(t), np.cos(a), np.sin(a)*np.sin(t))) for t in np.linspace(0, 2*pi, k + 1)])
    v, uv, f = grid(P, uv0); n = np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]])
    if np.einsum('ij,ij->i', n, v[f].mean(1) - c).mean() < 0: f = f[:, ::-1]
    return v, uv, f
def lathe(prof, k=24, c=(0, 0, 0), uv0=(0, 0, 1, 1)):
    """perfil [(r,y)] girado en Y; de abajo hacia arriba por fuera"""
    P = [[V(c[0]+r*np.sin(t), c[1]+y, c[2]+r*np.cos(t)) for t in np.linspace(0, 2*pi, k + 1)] for r, y in prof]
    return grid(P, uv0)
def box(c, s, uv0=(0, 0, 1, 1), R=np.eye(3)):
    """caja con normales planas; uv igual en cada cara, con u a lo largo del lado mayor. Devuelve v,uv,f,n"""
    v = []; uv = []; f = []; h = np.asarray(s, float) / 2
    for ax in range(3):
        for sg in (-1, 1):
            a, b = (ax+1) % 3, (ax+2) % 3; b0 = len(v); w = h[a] >= h[b]
            for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                p = np.zeros(3); p[ax] = sg*h[ax]; p[a] = x*h[a]; p[b] = y*h[b]; v.append(np.asarray(c) + R @ p)
                x, y = (x+1)/2, (y+1)/2
                if not w: x, y = y, x
                uv.append((uv0[0]+(uv0[2]-uv0[0])*x, uv0[1]+(uv0[3]-uv0[1])*y))
            f += [(b0, b0+1, b0+2), (b0, b0+2, b0+3)] if sg > 0 else [(b0, b0+2, b0+1), (b0, b0+3, b0+2)]
    n = np.repeat(np.array([R[:, ax]*sg for ax in range(3) for sg in (-1, 1)]), 4, 0)
    return np.array(v), np.array(uv), np.array(f), n
def leaf(L, W, seg=4, bend=0., cup=0., tip=.5, base=.35, uv0=(0, 0, 1, 1), up=1):
    """pluma plana en XZ: nace en 0 y crece hacia +Z, eje central levantado (cup) y curva hacia abajo (bend)"""
    P = []; U = []
    for i in range(seg + 1):
        t = 1 - (1 - i/seg)**1.5; w = W * (base + (1-base) * np.sin(min(1, t/.55) * pi/2)) if t < .55 else W * np.sqrt(max(0, 1 - ((t-.55)/.45)**(2.2+2*tip)))
        if i == seg: w = W * .34
        z = L * t; y = -bend * L * t * t
        P.append([V(-w, y - cup*w, z), V(0, y, z), V(w, y - cup*w, z)])
        for x in (-w, 0, w): U.append((uv0[0] + (uv0[2]-uv0[0]) * (x/W*.5+.5), uv0[1] + (uv0[3]-uv0[1]) * t))
    v, _, f = grid(P); n = np.cross(v[f[0][1]]-v[f[0][0]], v[f[0][2]]-v[f[0][0]])
    if n[1] * up < 0: f = f[:, ::-1]
    return v, np.array(U), f

# ---------- esqueleto + GLB ----------
class Rig:
    def __init__(s): s.names = []; s.par = {}; s.pos = {}
    def bone(s, n, p, par=None): s.names.append(n); s.par[n] = par; s.pos[n] = np.asarray(p, float); return n
class Clip:
    """fn(p) con p de 0 a 1 devuelve {hueso: quat | (quat, desplazamiento[, escala])}"""
    def __init__(s, name, dur, fn, fps=30): s.name, s.dur, s.fn, s.fps = name, dur, fn, fps
def clean_w(w, idx):
    it = sorted(w.items(), key=lambda k: -k[1])[:4]; t = sum(x for _, x in it) or 1
    j = [idx[k] for k, _ in it]; x = [v / t for _, v in it]
    return j + [0]*(4-len(j)), x + [0.]*(4-len(x))
def glb(path, parts, tex=None, rig=None, clips=(), quality=88, mats=None, padres=None):
    """parts: (nombre, Mesh, material[, pivote]); con rig van en piel; sin rig, un nodo por pieza"""
    B = bytearray(); bv = []; acc = []
    def buf(a, tgt=None, ct=5126, ty='SCALAR', mm=False):
        while len(B) % 4: B.append(0)
        raw = a.tobytes(); bv.append({'buffer': 0, 'byteOffset': len(B), 'byteLength': len(raw), **({'target': tgt} if tgt else {})}); B.extend(raw)
        d = {'bufferView': len(bv)-1, 'componentType': ct, 'count': len(a), 'type': ty}
        if mm: d['min'] = np.atleast_1d(a.min(0)).tolist(); d['max'] = np.atleast_1d(a.max(0)).tolist()
        acc.append(d); return len(acc)-1
    g = {'asset': {'version': '2.0', 'generator': 'Ruta Catracha kit'}, 'scene': 0, 'scenes': [{'nodes': []}], 'nodes': [], 'meshes': [], 'buffers': [], 'bufferViews': bv, 'accessors': acc}
    if tex:
        g['images'] = []; g['textures'] = []; g['samplers'] = [{'magFilter': 9729, 'minFilter': 9987, 'wrapS': 10497, 'wrapT': 10497}]; g['extensionsUsed'] = ['EXT_texture_webp']; g['extensionsRequired'] = ['EXT_texture_webp']
        for t in tex:
            bio = io.BytesIO(); t.save(bio, 'WEBP', quality=getattr(t, 'q', quality), method=6)
            while len(B) % 4: B.append(0)
            raw = bio.getvalue(); bv.append({'buffer': 0, 'byteOffset': len(B), 'byteLength': len(raw)}); B.extend(raw)
            g['images'].append({'bufferView': len(bv)-1, 'mimeType': 'image/webp'}); g['textures'].append({'sampler': 0, 'extensions': {'EXT_texture_webp': {'source': len(g['images'])-1}}})
    ex = sorted({e for m in (mats or []) for e in m.get('extensions', {})})
    if ex: g['extensionsUsed'] = g.get('extensionsUsed', [])+ex
    g['materials'] = mats or [{'name': 'm', 'pbrMetallicRoughness': {'baseColorTexture': {'index': 0}, 'metallicFactor': 0, 'roughnessFactor': .8}}]
    idx = {}
    if rig:
        idx = {n: i for i, n in enumerate(rig.names)}
        for n in rig.names:
            p = rig.par[n]; g['nodes'].append({'name': n, 'translation': (rig.pos[n] - (rig.pos[p] if p else 0)).tolist()})
        for n in rig.names:
            ch = [idx[c] for c in rig.names if rig.par[c] == n]
            if ch: g['nodes'][idx[n]]['children'] = ch
        g['scenes'][0]['nodes'].append(0)
        ib = np.zeros((len(rig.names), 16), np.float32)
        for i, n in enumerate(rig.names): m = np.eye(4); m[:3, 3] = -rig.pos[n]; ib[i] = m.T.ravel()
        g['skins'] = [{'joints': list(range(len(rig.names))), 'skeleton': 0, 'inverseBindMatrices': buf(ib, ty='MAT4')}]
    tris = 0; lo = np.full(3, 9e9); hi = -lo
    for part in parts:
        name, M, mat = part[:3]; piv = np.asarray(part[3], float) if len(part) > 3 else np.zeros(3)
        if not len(M.v): g['nodes'].append({'name': name, 'translation': piv.tolist()}); g['scenes'][0]['nodes'].append(len(g['nodes'])-1); continue   # nodo vacío: punto de anclaje
        v = np.array(M.v, np.float32); lo = np.minimum(lo, v.min(0)); hi = np.maximum(hi, v.max(0)); pr = []; mt = np.array(M.mat)
        for sub in sorted(set(M.mat)):
            f = np.array(M.f, np.uint32)[mt == sub]; use, inv = np.unique(f, return_inverse=True); f = inv.reshape(-1, 3); tris += len(f)
            at = {'POSITION': buf((v[use] - piv).astype(np.float32), 34962, ty='VEC3', mm=True), 'NORMAL': buf(np.array(M.n, np.float32)[use], 34962, ty='VEC3'), 'TEXCOORD_0': buf(np.array(M.uv, np.float32)[use], 34962, ty='VEC2')}
            if getattr(M, 'c', None) is not None: at['COLOR_0'] = buf(np.concatenate([np.clip(np.array(M.c)[use][:, :4], 0, 1)*255, np.full((len(use), 4-min(4, np.shape(M.c)[1])), 255)], 1).round().astype(np.uint8), 34962, 5121, 'VEC4'); acc[-1]['normalized'] = True
            if rig:
                jw = [clean_w(M.w[i], idx) for i in use]
                at['JOINTS_0'] = buf(np.array([a for a, _ in jw], np.uint8), 34962, 5121, 'VEC4'); at['WEIGHTS_0'] = buf(np.array([b for _, b in jw], np.float32), 34962, ty='VEC4')
            pr.append({'attributes': at, 'indices': buf(f.astype(np.uint16).ravel(), 34963, 5123), 'material': mat + sub})
        g['meshes'].append({'name': name, 'primitives': pr}); nd = {'name': name + ('_malla' if name in idx else ''), 'mesh': len(g['meshes'])-1}
        if rig: nd['skin'] = 0
        elif piv.any(): nd['translation'] = piv.tolist()
        g['nodes'].append(nd); g['scenes'][0]['nodes'].append(len(g['nodes'])-1)
    if padres and not rig:                                                    # {pieza: pieza madre}: cuelga unas piezas de otras sin moverlas
        nm = {p[0]: (i, np.asarray(p[3], float) if len(p) > 3 else np.zeros(3)) for i, p in enumerate(parts)}; rs = {i: nm[n][1]-(nm[padres[n]][1] if n in padres else 0) for n, (i, _) in nm.items()}
        for h, m_ in padres.items(): i, k = nm[h][0], nm[m_][0]; g['nodes'][i]['translation'] = rs[i].tolist(); g['nodes'][k].setdefault('children', []).append(i); g['scenes'][0]['nodes'].remove(i)
    if clips:
        g['animations'] = []
        for c in clips:
            n = max(2, int(round(c.dur * c.fps)) + 1); ts = np.linspace(0, c.dur, n).astype(np.float32); fr = [c.fn(k / (n-1)) for k in range(n)]
            an = {'name': c.name, 'samplers': [], 'channels': []}; ti = buf(ts, mm=True)
            for bi, b in enumerate(rig.names if rig else [p[0] for p in parts]):
                rest = (rig.pos[b] - (rig.pos[rig.par[b]] if rig.par[b] else 0)) if rig else rs[bi] if padres else np.asarray(parts[bi][3] if len(parts[bi]) > 3 else (0, 0, 0), float)
                R = [f.get(b) for f in fr]
                Q = np.array([(r[0] if isinstance(r, tuple) else r) if r is not None else V(0, 0, 0, 1) for r in R], np.float32)
                Tn = np.array([rest + (r[1] if isinstance(r, tuple) and r[1] is not None else 0) for r in R], np.float32)
                S = np.array([np.broadcast_to(r[2] if isinstance(r, tuple) and len(r) > 2 else 1, 3) for r in R], np.float32)
                for i in range(1, n):
                    if Q[i] @ Q[i-1] < 0: Q[i] *= -1
                for A, ty, pth, triv in ((Q, 'VEC4', 'rotation', np.abs(Q - V(0, 0, 0, 1)).max() < 1e-4), (Tn, 'VEC3', 'translation', np.abs(Tn - rest).max() < 1e-5), (S, 'VEC3', 'scale', np.abs(S-1).max() < 1e-4)):
                    if triv: continue
                    an['samplers'].append({'input': ti, 'output': buf(A, ty=ty), 'interpolation': 'LINEAR'}); an['channels'].append({'sampler': len(an['samplers'])-1, 'target': {'node': bi, 'path': pth}})
            g['animations'].append(an)
    while len(B) % 4: B.append(0)
    g['buffers'] = [{'byteLength': len(B)}]; js = json.dumps(g, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4)
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    with open(path, 'wb') as fo:
        fo.write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(B))); fo.write(struct.pack('<II', len(js), 0x4E4F534A) + js); fo.write(struct.pack('<II', len(B), 0x004E4942) + bytes(B))
    return {'tris': tris, 'kb': os.path.getsize(path)//1024, 'size': (hi-lo).round(2).tolist(), 'anims': [c.name for c in clips]}

# ---------- curvas de animación ----------
def kf(p, *ks):
    """valor entre claves (t, v) con suavizado"""
    ks = sorted(ks, key=lambda k: k[0]); return cr(np.array([k[0] for k in ks], float), np.array([k[1] for k in ks], float), p)
def sn(p, ph=0, k=1): return np.sin(2 * pi * (p * k + ph))
def mix(A, B, t):
    """mezcla dos poses"""
    out = {}
    for b in set(A) | set(B):
        def g(P):
            r = P.get(b); 
            if r is None: return V(0, 0, 0, 1), np.zeros(3)
            return (r[0], np.zeros(3) if r[1] is None else np.asarray(r[1], float)) if isinstance(r, tuple) else (r, np.zeros(3))
        (q1, t1), (q2, t2) = g(A), g(B)
        if q1 @ q2 < 0: q2 = -q2
        q = q1*(1-t) + q2*t; q = q/np.linalg.norm(q); s1, s2 = (P[b][2] if isinstance(P.get(b), tuple) and len(P[b]) > 2 else None for P in (A, B))
        if s1 is not None or s2 is not None: out[b] = (q, t1*(1-t)+t2*t, (1 if s1 is None else s1)*(1-t)+(1 if s2 is None else s2)*t); continue
        out[b] = (q, t1*(1-t)+t2*t) if isinstance(A.get(b), tuple) or isinstance(B.get(b), tuple) else q
    return out

# ---------- texturas ----------
def sample(img, x, y):
    """muestreo bilineal en píxeles"""
    from scipy.ndimage import map_coordinates
    return np.stack([map_coordinates(img[..., c], [y, x], order=1, mode='nearest') for c in range(img.shape[-1])], -1)
def raster(size, uv, f, attrs):
    """rasteriza triángulos en el atlas -> (máscara, atributos interpolados)"""
    H = W = size; out = np.zeros((H, W, attrs.shape[1])); mk = np.zeros((H, W), bool); p = np.asarray(uv) * [W, H] - .5
    for t in f:
        t = list(t); a, b, c = p[t]; x0, y0 = np.floor(np.min(p[t], 0)).astype(int) - 1; x1, y1 = np.ceil(np.max(p[t], 0)).astype(int) + 1
        x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, W-1), min(y1, H-1)
        d = (b[1]-c[1])*(a[0]-c[0]) + (c[0]-b[0])*(a[1]-c[1])
        if abs(d) < 1e-9 or x1 < x0 or y1 < y0: continue
        X, Y = np.meshgrid(np.arange(x0, x1+1), np.arange(y0, y1+1)); l0 = ((b[1]-c[1])*(X-c[0]) + (c[0]-b[0])*(Y-c[1]))/d; l1 = ((c[1]-a[1])*(X-c[0]) + (a[0]-c[0])*(Y-c[1]))/d; l2 = 1-l0-l1
        e = 1e-3 + .7/max(1, np.sqrt(abs(d))); m = (l0 >= -e) & (l1 >= -e) & (l2 >= -e)
        out[Y[m], X[m]] = l0[m, None]*attrs[t[0]] + l1[m, None]*attrs[t[1]] + l2[m, None]*attrs[t[2]]; mk[Y[m], X[m]] = True
    return mk, out
def bleed(img, mk):
    """extiende los colores fuera de la máscara para que no haya costuras"""
    from scipy.ndimage import distance_transform_edt
    i = distance_transform_edt(~mk, return_distances=False, return_indices=True); return img[i[0], i[1]]
