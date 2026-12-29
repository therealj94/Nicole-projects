"""Lo común de los modelos de Copán: rutas, atlas, piezas y texturas de lodo, gotas y agua."""
import sys, os
D = os.path.dirname(os.path.abspath(__file__)); K = D+'/../../m3d'; sys.path.insert(0, K)
from organico import *
import mapas as mp_
from colmillin_anim import Q, Rq
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/x.glb'
X_, Y_, Z_ = (1, 0, 0), (0, 1, 0), (0, 0, 1)
MAT = sheet(D+'/ref/materiales.webp'); MA2 = sheet(K+'/ref/materiales.webp')
tl = lambda c, r, m=5: MAT[r*765+m:(r+1)*765-m, c*680+m:(c+1)*680-m]                # toldo naranja tabla lodo / corteza corte lona asiento
t2 = lambda c, r: MA2[r*378+4:(r+1)*378-4, c*336+4:(c+1)*336-4]                        # tabla zinc hamaca aluminio / llanta caoba oxido cuerda
def seam(im): return np.concatenate([im, im[:, ::-1]], 1)
class Atlas:
    def __init__(s, n): s.n = n; s.a = np.zeros((n, n, 3))+90; s.UV = {}; s.r = np.zeros((n, n))+.7; s.h = np.ones((n, n))
    def put(s, n, im, x, y, w, h, rug=.7, rel=1.):
        s.a[y:y+h, x:x+w] = cv2.resize(np.clip(im, 0, 255).astype(np.uint8), (w, h), interpolation=cv2.INTER_AREA); s.UV[n] = ((x+2.5)/s.n, (y+2.5)/s.n, (x+w-2.5)/s.n, (y+h-2.5)/s.n); s.r[y:y+h, x:x+w] = rug; s.h[y:y+h, x:x+w] = rel
    def sub(s, n, u0=0, v0=0, u1=1, v1=1): a = s.UV[n]; return (a[0]+(a[2]-a[0])*u0, a[1]+(a[3]-a[1])*v0, a[0]+(a[2]-a[0])*u1, a[1]+(a[3]-a[1])*v1)
    def tex(s, k=1.4, orml=512, nl=0, seed=5):
        im = Image.fromarray(np.clip(s.a, 0, 255).astype(np.uint8)); h = mp_.alto(s.a, 5., .5)*s.h; g = gaussian_filter(np.random.default_rng(seed).normal(size=(s.n, s.n)), 7); g /= g.std(); l = s.a.mean(-1); d = np.clip((gaussian_filter(l, 6)-l)/40, -1, 1)
        return [im, mp_.normal(h, k, nl), mp_.orm(np.clip(s.r+(.05*g+.12*d)*np.clip(s.r*2, .2, 1), .04, 1), None, orml)]
def plano(*n): return np.zeros((1, 1, 3))+V(*n)
def caja(m, c, s, uv, w, R=np.eye(3), mat=0): v, u, f, n = box(c, s, uv, R); m.add(v, u, f, w, n, mat)
def tubo(m, C, r, uv, w, k=6, mat=0, r2=None, cap=True, largo=True):
    """tubo con la veta a lo largo; uv del atlas"""
    C = [V(*c) for c in C]; R = r if isinstance(r, list) else list(np.linspace(r, r if r2 is None else r2, len(C))); v, u, f = tube(C, R, k, (0, 0, 1, 1), cap=cap); u = np.array(u); u = u[:, ::-1] if largo else u; m.add(v, np.stack([uv[0]+u[:, 0]*(uv[2]-uv[0]), uv[1]+u[:, 1]*(uv[3]-uv[1])], 1), f, w, mat=mat)
def giro(m, prof, c, uv, w, ax=(0, 1, 0), k=14, mat=0, disco=False):
    """perfil [(r,y)] girado sobre ax, de abajo hacia arriba por fuera. disco: uv radial, para caras de rueda"""
    ax = nrm(V(*ax)); s = nrm(np.cross(ax, (.13, .2, 1) if abs(ax[2]) < .9 else (0, 1, 0))); t = np.cross(ax, s); P = np.array([[V(*c)+ax*y+(s*np.cos(a)+t*np.sin(a))*r for a in np.linspace(0, 2*pi, k+1)] for r, y in prof]); v, u, f = grid(P, uv)
    if disco: R = max(r for r, _ in prof); u = np.array([((uv[0]+uv[2])/2+(uv[2]-uv[0])*.5*r/R*np.cos(a), (uv[1]+uv[3])/2+(uv[3]-uv[1])*.5*r/R*np.sin(a)) for r, _ in prof for a in np.linspace(0, 2*pi, k+1)])
    n = np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]]); fc = v[f].mean(1); dy = np.array([b[1]-a[1] for a, b in zip(prof, prof[1:])]); dr = np.array([b[0]-a[0] for a, b in zip(prof, prof[1:])]); row = np.min(f, 1)//(k+1)
    rad = fc-V(*c); rad = nrm(rad-np.outer(rad @ ax, ax)); des = rad*dy[row][:, None]-np.outer(dr[row], ax); f = np.where((np.einsum('ij,ij->i', n, des) < 0)[:, None], f[:, ::-1], f); m.add(v, u, f, w, mat=mat)
def orejas(P):
    """triangula un polígono 2D simple (recorte de orejas)"""
    P = np.asarray(P, float); ar = lambda a, b, c: (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]); A = sum(P[i][0]*P[(i+1) % len(P)][1]-P[(i+1) % len(P)][0]*P[i][1] for i in range(len(P))); I = list(range(len(P))) if A > 0 else list(range(len(P)))[::-1]; F = []
    while len(I) > 3:
        ok = None; mejor = -9
        for k in range(len(I)):
            a, b, c = I[k-1], I[k], I[(k+1) % len(I)]; q = ar(P[a], P[b], P[c])
            if q <= 1e-12: continue
            if any(ar(P[a], P[b], P[j]) >= 0 and ar(P[b], P[c], P[j]) >= 0 and ar(P[c], P[a], P[j]) >= 0 for j in I if j not in (a, b, c)): continue
            L = max(np.sum((P[x]-P[y])**2) for x, y in ((a, b), (b, c), (c, a))); g = q/L
            if g > mejor: mejor, ok = g, k
        if ok is None: break
        F.append((I[ok-1], I[ok], I[(ok+1) % len(I)])); I.pop(ok)
    F.append(tuple(I[:3])); return np.array(F)
# ---------- texturas de estado ----------
def ruido(n, s, seed):
    a = gaussian_filter(np.random.default_rng(seed).normal(size=(n, n)), s, mode='wrap'); return (a-a.mean())/a.std()
def tex_lodo(n=512):
    """lodo con alfa: manchas gruesas y salpique fino; se disuelve moviendo alphaTest"""
    im = np.array(Image.fromarray(np.clip(tl(3, 0), 0, 255).astype(np.uint8)).resize((n, n), Image.LANCZOS)).astype(float)*V(.70, .64, .57)
    a = .48+.17*ruido(n, 16, 1)+.12*ruido(n, 5, 2)+.07*ruido(n, 2, 3); rg = np.random.default_rng(4); y, x = np.mgrid[0:n, 0:n]
    for _ in range(420):
        cx, cy = rg.uniform(0, n, 2); r = rg.uniform(1.5, 7)*(1 if rg.random() < .9 else 1.8); e = rg.uniform(1, 2.4); X0, X1, Y0, Y1 = int(max(cx-24, 0)), int(cx+24), int(max(cy-40, 0)), int(cy+40); d = np.hypot((x[Y0:Y1, X0:X1]-cx), (y[Y0:Y1, X0:X1]-cy)/e)/r; a[Y0:Y1, X0:X1] = np.maximum(a[Y0:Y1, X0:X1], rg.uniform(.62, .95)*(d < 1)*(1.08-.25*d**2))
    a = np.clip(a, 0, 1); h = mp_.alto(im, 6., .6)+np.clip((a-.5)*2, -1, 1)*1.2; r = Image.fromarray(np.concatenate([im, a[..., None]*255], -1).clip(0, 255).astype(np.uint8), 'RGBA'); r.q = 78; return r, mp_.normal(h, 2.2, 256)
def tex_gotas(n=256):
    """gotas de lluvia: alfa y relieve"""
    rg = np.random.default_rng(8); h = np.zeros((n, n)); y, x = np.mgrid[0:n, 0:n]
    for _ in range(330):
        cx, cy = rg.uniform(0, n, 2); r = rg.choice([1.6, 2.2, 3, 4.4, 6], p=[.34, .28, .2, .12, .06]); dx = (x-cx+n/2) % n-n/2; dy = (y-cy+n/2) % n-n/2; an = rg.uniform(0, 3); d = np.hypot(dx*np.cos(an)+dy*np.sin(an), (dy*np.cos(an)-dx*np.sin(an))*rg.uniform(.75, 1))/r; h = np.maximum(h, np.sqrt(np.clip(1-d*d, 0, 1))*r)
    m = np.clip(h/1.2, 0, 1); gy = np.gradient(gaussian_filter(h, .6), axis=0); c = 128-gy*110; a = m*(46+np.clip(np.abs(gy), 0, 1)*130); r_ = Image.fromarray(np.stack([c, c*1.01, c*1.02, a], -1).clip(0, 255).astype(np.uint8), 'RGBA'); r_.q = 80; return r_, mp_.normal(h, .9)
def tex_agua(n=256):
    """abanico de agua: hilos que se abren desde abajo, corona rota y gotas sueltas"""
    rg = np.random.default_rng(11); a = np.zeros((n, n)); y, x = np.mgrid[0:n, 0:n]; v = 1-y/n; u = x/n*2-1
    for _ in range(150):
        u0 = rg.uniform(-.55, .55); k = rg.uniform(.25, .75)*np.sign(u0)*abs(u0)**.6; L = rg.uniform(.35, .92)*(1-.45*abs(u0)); w = rg.uniform(.004, .014); c = u0+k*v**1.4+.02*np.sin(v*rg.uniform(8, 20)+rg.uniform(0, 6)); t = v/L; a = np.maximum(a, np.exp(-((u-c)/(w*(1+1.6*t)))**2)*np.clip(1.05-t, 0, 1)**.7*rg.uniform(.35, .95)*(t < 1.05))
    a = np.maximum(a, .55*np.exp(-(v/.13)**2)*np.clip(1-(np.abs(u)/.72)**4, 0, 1)*(1+.5*ruido(n, 4, 3)))
    for _ in range(260):
        cx = rg.normal(0, .5); cy = rg.uniform(.15, .97); r = rg.uniform(.004, .017); d = np.hypot(u-cx, (v-cy)*2/rg.uniform(1, 1.8))/r; a = np.maximum(a, np.clip(1.4-d, 0, 1)*rg.uniform(.5, 1))
    a *= np.clip((1-np.abs(u))/.08, 0, 1)*np.clip((1-v)/.04, 0, 1); h = gaussian_filter(a, 1); c = 196+np.gradient(h, axis=1)*160; r = Image.fromarray(np.stack([c, c*1.01, c*1.02, np.clip(a, 0, 1)*225], -1).clip(0, 255).astype(np.uint8), 'RGBA'); r.q = 82; return r
def pbr(n, i, met=0., k=.9, **q): return {'name': n, 'pbrMetallicRoughness': {'baseColorTexture': {'index': i}, 'metallicRoughnessTexture': {'index': i+2}, 'metallicFactor': met, 'roughnessFactor': 1}, 'normalTexture': {'index': i+1, 'scale': k}, 'doubleSided': True, **q}

def envuelve(path, nombre, esc, pos=(0, 0, 0)):
    """mete toda la escena en un nodo con escala, sin tocar mallas ni animación"""
    import struct, json; B = open(path, 'rb').read(); n = struct.unpack('<I', B[12:16])[0]; j = json.loads(B[20:20+n]); r = B[20+n:]
    j['nodes'].append({'name': nombre, 'scale': [esc]*3, 'translation': list(pos), 'children': j['scenes'][0]['nodes']}); j['scenes'][0]['nodes'] = [len(j['nodes'])-1]; q = json.dumps(j, separators=(',', ':')).encode(); q += b' '*(-len(q) % 4); open(path, 'wb').write(struct.pack('<III', 0x46546C67, 2, 20+len(q)+len(r))+struct.pack('<II', len(q), 0x4E4F534A)+q+r)
