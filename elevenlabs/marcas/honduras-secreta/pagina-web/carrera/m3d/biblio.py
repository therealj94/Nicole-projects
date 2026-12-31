"""Piezas gigantes con mosaico compartido: madera, frutas, canastos, sacos. Y arriba, frente +Z, origen en el piso al centro. Color de vértice = sombra propia y variación."""
import os; from taller import *; from sheets import *
rnd = np.random.default_rng(7); BAJO = [False]          # BAJO: versión liviana para lo que va dentro de los puestos
def CUBO(sz): return kit.box((0, 0, 0), sz)[0:3:2]
class Pieza:
    def __init__(s, A): s.A = A; s.v = []; s.n = []; s.uv = []; s.f = []; s.c = []; s.k = 0
    def add(s, v, f, uv, col=1., duro=None, n=None, borde=True):
        """uv por vértice o por esquina (F,3,2); col: número, color o por vértice"""
        v = np.asarray(v, float); f = np.asarray(f, int); uv = np.asarray(uv, float); col = np.asarray(col, float); col = col[:, None] if col.ndim == 1 and len(col) == len(v) and len(v) != 3 else col; c = np.broadcast_to(col if np.ndim(col) else np.full(3, float(col)), (len(v), 3))
        if n is None and duro is None: n = kit.normals(v, f)
        if uv.ndim == 3 or n is None:
            fn = nrm(np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]])); L = f.ravel(); 
            if n is None: nn = np.repeat(fn, 3, 0)
            else: nn = n[L]
            v, c = v[L], c[L]; uv = uv.reshape(-1, 2) if uv.ndim == 3 else uv[L]; n = nn; f = np.arange(len(L)).reshape(-1, 3)
        s.v.append(v); s.n.append(n); s.uv.append(uv); s.c.append(c); s.f.append(f+s.k); s.k += len(v); return s
    def junta(s): s.v, s.n, s.uv, s.c = [[np.concatenate(x)] for x in (s.v, s.n, s.uv, s.c)]; s.f = [np.concatenate(s.f)]; return s.v[0], s.n[0], s.uv[0], s.c[0], s.f[0]
    def mete(s, o, p=(0, 0, 0), R=np.eye(3), e=1., tono=1.):
        v, n, uv, c, f = o.junta(); s.v.append(v*e@R.T+V(*p)); s.n.append(n@R.T); s.uv.append(uv); s.c.append(c*tono); s.f.append(f+s.k); s.k += len(v); return s
    def limites(s): v = np.concatenate(s.v); return v.min(0), v.max(0)
    def ajusta(s, w, h, d, base='piso'):
        """escala a la medida pedida y apoya en el piso (o cuelga del origen)"""
        a, b = s.limites(); e = V(w, h, d)/(b-a); o = V((a[0]+b[0])/2, b[1] if base == 'techo' else a[1], (a[2]+b[2])/2); s.v = [(v-o)*e for v in s.v]; s.n = [nrm(n/e) for n in s.n]; return s
    # ---- madera ----
    def tabla(s, c, sz, R=np.eye(3), t='madera', b=None, tono=None, i=None):
        """tabla con chaflán: la veta corre por el lado más largo y cada una usa otra tabla de la foto"""
        sz = np.asarray(sz, float); v, f = CUBO(sz) if BAJO[0] and b is None else caja((0, 0, 0), sz, b=min(sz)*.16 if b is None else b); i = rnd.integers(4) if i is None else i; ax = int(sz.argmax()); ot = [k for k in range(3) if k != ax]; T_ = v[f]; fn = np.abs(np.cross(T_[:, 1]-T_[:, 0], T_[:, 2]-T_[:, 0])); m = np.argmax(fn*(np.arange(3) != ax), 1); u0, L = rnd.random()*.2, min(1., sz[ax]/max(sz[ot])/4.2); w = [ot[1] if q == ot[0] else ot[0] for q in m]
        U = np.stack([u0*(1-L)+L*(T_[..., ax]/sz[ax]+.5), np.stack([T_[k, :, w[k]]/sz[w[k]]+.5 for k in range(len(f))])*.88+.06], -1); U[..., 1] = (i+U[..., 1])/4; to = rnd.uniform(.78, 1.08) if tono is None else tono
        s.add(v@R.T+V(*c), f, s.A.uv(t, U[..., 0], U[..., 1]), to if np.ndim(to) else to*V(1, .985, .96), duro=1); return s
    def viga(s, a, b, g, h=None, t='madera', **k):
        a, b = V(*a), V(*b); d = nrm(b-a); x = nrm(np.cross((0, 1, 0) if abs(d[1]) < .95 else (0, 0, 1), d)); y = np.cross(d, x); return s.tabla((a+b)/2, (g, h or g, np.linalg.norm(b-a)), np.stack([x, y, d], 1), t, **k)
    def panel(s, x0, x1, y0, y1, z, t='madera', nx=1, ny=1, tono=.85, col=None, eje='z', dos=True):
        """pared de tablas en láminas planas (el relieve lo pone la foto). eje: hacia dónde mira"""
        P = [[V(x, y, z) if eje == 'z' else V(z, y, x) for x in np.linspace(x0, x1, nx+1)] for y in np.linspace(y1, y0, ny+1)]; return s.tela(P, t, ru=nx, rv=ny, col=tono*V(1, .98, .95) if col is None else col)
    # ---- revolución y tubos ----
    def giro(s, prof, t, k=20, ru=2., rv=None, c=(0, 0, 0), eje=(0, 1, 0), col=1., onda=None, ab=1., v0=0., v1=1.):
        ru = k/max(1, round(k/ru))                      # que el espejo caiga justo en un vértice: sin vetas estiradas
        v, f = torno(prof, (0, 0, 0), (0, 1, 0), k)[:2]; m = len(prof); th = np.tile(np.linspace(0, 1, k+1), m); y = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(prof), axis=0).T))]; y /= y[-1]; w = np.repeat(y, k+1); pr = np.array(prof)
        T_ = v[f]; nn = np.cross(T_[:, 1]-T_[:, 0], T_[:, 2]-T_[:, 0]); ra = np.einsum('ij,ij->', nn, T_.mean(1)*V(1, 0, 1))/max(pr[:, 0].max(), 1e-6); up = nn[:, 1].sum(); f = f[:, ::-1] if (ra if abs(ra) > .5*abs(up) else up)*ab < 0 else f
        if onda: v = onda(v)
        fn = kit.normals(v, f); uv = s.A.uv(t, pp(th*ru), v0+(v1-v0)*pp((1-w)*(rv or 1.))); e = nrm(V(*eje)); a = nrm(np.cross(e, (0, 0, 1) if abs(e[2]) < .9 else (0, -1, 0))) if e[1] < .999 else V(1, 0, 0); R = np.stack([a, e, np.cross(a, e)], 1); q = np.repeat(np.array(col, float), k+1, 0) if np.ndim(col) == 2 else col; return s.add(v@R.T+V(*c), f, uv, q, n=fn@R.T)
    def cuerda(s, P, r, k=6, n=0, t='mecate', rep=.6, col=1.):
        k = min(k, 4) if BAJO[0] else k; P = suaviza(P, min(n, 6) if BAJO[0] else n) if n else np.asarray(P, float); v, _, f = tube(P, r if np.ndim(r) else [r]*len(P), k); m = len(v)//(k+1); L = np.r_[0, 0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; L = np.r_[L, L[-1]]; rr = r if np.isscalar(r) else np.mean([np.mean(x) for x in r]); uv = s.A.uv(t, np.tile(np.linspace(0, .5, k+1), m), pp(np.repeat(L, k+1)/(rr*2*pi)*rep)); q = np.repeat(np.concatenate([col[:1], col, col[-1:]]), k+1, 0) if np.ndim(col) == 2 else col; return s.add(v, f, uv, q)
    # ---- frutas ----
    def fruta(s, c, r, t, eje=(0, 1, 0), k=12, m=8, lob=0., nl=5, hund=.0, polar='v', ru=2, col=1., gx=None, giro0=0., tallo=None, forma=None):
        """polos en el eje; polar 'v': los polos arriba y abajo de la foto; 'u': a izquierda y derecha"""
        k, m = (min(k, 7), min(m, 4)) if BAJO[0] else (k, m); r = np.broadcast_to(np.asarray(r, float), 3); P = []; U = []
        for i in range(m+1):
            a = pi*i/m
            for j in range(k+1):
                th = 2*pi*j/k+giro0; q = 1+lob*np.cos(nl*th)*np.sin(a); h = hund*np.exp(-(np.sin(a)/.35)**2); x = V(np.sin(a)*np.cos(th)*q, np.cos(a)*(1-h), np.sin(a)*np.sin(th)*q); x = forma(x) if forma else x; P.append(x*r); U.append((float(pp(ru*j/k)), i/m) if polar == 'v' else (i/m, float(pp(ru*j/k))))
        v = np.array(P); _, _, f = grid(v.reshape(m+1, k+1, 3)); U = np.array(U); T_ = v[f]; f = f if np.einsum('ij,ij->', np.cross(T_[:, 1]-T_[:, 0], T_[:, 2]-T_[:, 0]), T_.mean(1)) > 0 else f[:, ::-1]; e = nrm(V(*eje)); a = nrm(np.cross(e, (0, 0, 1) if abs(e[2]) < .9 else (0, 1, 0))); R = np.stack([a, e, np.cross(a, e)], 1); n = kit.normals(v, f); s.add(v@R.T+V(*c), f, s.A.uv(t, .03+.94*U[:, 0], .03+.94*U[:, 1]), col, n=n@R.T)
        if tallo: s.cuerda([V(*c)+R@(V(0, r[1]*(1-hund)*.96, 0)), V(*c)+R@V(r[0]*.05, r[1]*(1.05+tallo), r[0]*.03)], [r[0]*.09, r[0]*.055], 5, t='coco', col=.7)
        return s
    def mango(s, c, r, eje=(.9, .35, .1), k=14, m=9, col=None, tallo=.12, **q): return s.fruta(c, V(.80, 1.12, .74)*r, 'mango', eje, k, m, polar='u', ru=2, col=(rnd.uniform(.9, 1.06)*V(1, rnd.uniform(.88, 1.04), .95)) if col is None else col, tallo=tallo, forma=lambda x: V(x[0]+.16*(1-x[1]*x[1])*np.sign(1)*.6, x[1], x[2]), **q)
    def tomate(s, c, r, eje=(.1, 1, .15), k=12, m=7, caliz=True, **q):
        s.fruta(c, V(1., .84, 1.)*r, 'tomate', eje, k, m, lob=.035, hund=.16, col=rnd.uniform(.88, 1.08), **q)
        if caliz: s.caliz(V(*c)+nrm(V(*eje))*r*.71, eje, r*.62)
        return s
    def caliz(s, p, eje, r, n=6, col=(.75, .95, .6)):
        e = nrm(V(*eje)); a = nrm(np.cross(e, (.3, .1, 1))); b = np.cross(e, a)
        for i in range(n):
            t = 2*pi*i/n+.3; d = a*np.cos(t)+b*np.sin(t); w = np.cross(e, d); v = np.array([p, p+d*r*.45+w*r*.16+e*r*.10, p+d*r*.45-w*r*.16+e*r*.10, p+d*r+e*r*(.05+.2*(i % 2))]); f = np.array([(0, 1, 2), (1, 3, 2)]); f = np.concatenate([f, f[:, ::-1]]); s.add(v, f, s.A.uv('hoja', np.array([.5, .3, .7, .5]), np.array([0, .4, .4, 1.])), V(*col), n=np.tile(e, (4, 1)))
        return s.cuerda([p-e*r*.05, p+e*r*.22, p+e*r*.40+d*r*.1], [r*.08, r*.07, r*.09], 5, t='tusa', col=V(.5, .7, .3))
    def naranja(s, c, r, k=11, m=7, col=None): s.fruta(c, r, 'naranja', nrm(rnd.normal(size=3)), k, m, hund=.04, col=rnd.uniform(.9, 1.06)*V(1, rnd.uniform(.86, 1.04), .9) if col is None else col); return s
    def sandia(s, c, r, eje=(1, .15, .2), k=18, m=12, **q): return s.fruta(c, V(.93, 1.08, .93)*r, 'sandia', eje, k, m, ru=4, lob=.006, nl=8, tallo=.06, **q)
    def ajo(s, c, r, t='ajo', eje=(.1, 1, 0), k=11, m=7): return s.fruta(c, V(1, .92, 1)*r, t, eje, k, m, lob=.03, col=rnd.uniform(.9, 1.05), forma=lambda x: V(x[0]*(1-.35*max(x[1], 0)**3), x[1]*(1+.22*max(x[1], 0)**5), x[2]*(1-.35*max(x[1], 0)**3)))
    def guineo(s, P, r, k=6, n=8, verde=0., t='guineo'):
        """un guineo: sección de cinco aristas, punta oscura"""
        k, n = (4, 6) if BAJO[0] else (k, n); P = suaviza(P, n); w = np.linspace(0, 1, n); R = r*np.interp(w, [0, .06, .16, .45, .82, .95, 1], [.34, .30, .72, 1., .82, .40, .24]); T_ = nrm(np.gradient(P, axis=0)); a = nrm(np.cross(T_, nrm(P[n//2]-(P[0]+P[-1])/2)+1e-6)); b = np.cross(T_, a); G = np.array([[p+(x*np.cos(q)+y*np.sin(q))*g*(1+.07*np.cos(5*q)) for q in np.linspace(0, 2*pi, k+1)] for p, x, y, g in zip(P, a, b, R)]); G = np.concatenate([np.repeat(P[:1, None], k+1, 1), G, np.repeat(P[-1:, None], k+1, 1)]); v, _, f = grid(G); f = kit.orient(v, f, P); m = n+2; ww = np.r_[0, w, 1]; uv = s.A.uv(t, np.tile(.12+.76*pp(np.linspace(0, 2, k+1)), m), np.repeat(ww, k+1)); base = V(1, 1, .95)*(1-verde)+V(.62, .92, .50)*verde; c = np.array([base*V(*np.interp(q, [0, .10, .22, .90, .97, 1], [.62, .80, 1, 1, .42, .25])*np.ones(3))*(V(.86, 1., .7) if q < .16 else 1) for q in ww]); return s.add(v, f, uv, np.repeat(c, k+1, 0)*rnd.uniform(.92, 1.06))
    def mano(s, c, L, n=5, r=None, verde=0., abre=62, sube=.9, R=np.eye(3), k=6, seg=8, dos=False):
        """una mano de guineos: nacen de la misma corona y se abren en abanico"""
        r = r or L*.105; c = V(*c)
        for j in range(2 if dos else 1):
            for i in range(n):
                a = np.radians((i/(n-1)-.5)*abre) if n > 1 else 0; d = V(np.sin(a), 0, np.cos(a)); q = [V(0, 0, 0)+d*L*.04, d*L*.22+V(0, L*.03, 0), d*L*.58+V(0, L*.02*(1-j)-L*.10*sube, 0), d*L*.90+V(0, L*(.04-.0*j)+L*.22*(1-sube), 0), d*L*1.0+V(0, L*.14, 0)]; q = np.array(q)*V(1, 1, 1)+V(0, -j*r*1.7, j*L*.03); s.guineo(q@R.T+c, r*rnd.uniform(.92, 1.05), k, seg, verde)
        s.fruta(c, V(.15, .11, .13)*L*(1+.04*n), 'coco', R@V(0, 0, 1), 7, 4, col=V(.55, .5, .32)); return s
    def hoja(s, a, b, w, cae=.25, seg=5, col=(1, 1, 1), t='hoja', dos=True):
        a, b = V(*a), V(*b); d = b-a; L = np.linalg.norm(d); x = nrm(np.cross(d, (0, 1, 0))); q = np.linspace(0, 1, seg+1); P = np.array([[a+d*z-V(0, cae*L*z*z, 0)+x*u*w*np.sin(min(1, z*1.25+.08)*pi*.93)**.6+V(0, abs(u)*w*.18, 0) for u in (-1, 0, 1)] for z in q]); v, _, f = grid(P); uv = s.A.uv(t, np.tile([0, .5, 1], seg+1), np.repeat(1-q, 3)); n = kit.normals(v, f); n = n*np.sign(n[:, 1].sum() or 1); f2 = np.concatenate([f, f[:, ::-1]]) if dos else f; return s.add(v, f2, uv, V(*col), n=n)
    def tela(s, P, t, ru=1., rv=1., col=1., u0=0., v0=0.):
        """lona o tejido colgando, con dos caras"""
        P = np.asarray(P, float); m, k = P.shape[:2]; v, _, f = grid(P); uv = s.A.uv(t, np.tile(pp(u0+np.linspace(0, ru, k)), m), np.repeat(pp(v0+np.linspace(0, rv, m)), k)); n = kit.normals(v, f); s.add(v, f, uv, col, n=n); return s.add(v-n*.01, f[:, ::-1], uv, np.asarray(col)*.72, n=-n)
    def grano(s, c, r, eje, col=1.):
        e = nrm(V(*eje)); return s.fruta(c, V(.62, 1., .5)*r, 'cafe', e, 7, 4, col=V(.95, .85, .8)*col, ru=1)
    def poda(s, dist=60, ys=(1., 4., 9.), n=20, colg=False):
        """quita las caras que nadie puede ver desde la calle, desde ningún lado"""
        from mathutils.bvhtree import BVHTree
        v, nn, uv, c, f = s.junta(); a, b = s.limites(); m = (a+b)/2; t = BVHTree.FromPolygons(v.tolist(), f.tolist()); C = np.array([[m[0]+r*np.cos(q), a[1]+y, m[2]+r*np.sin(q)] for y in ys for r in (dist*.45, dist) for q in np.linspace(0, 2*pi, n, endpoint=False)]); T_ = v[f]; fn = nrm(np.cross(T_[:, 1]-T_[:, 0], T_[:, 2]-T_[:, 0])); ok = np.zeros(len(f), bool); W = np.array([[1/3]*3, [.86, .07, .07], [.07, .86, .07], [.07, .07, .86]])
        for i in range(len(f)):
            for w in W:
                p = w@T_[i]; d = C-p; L = np.linalg.norm(d, axis=1); d /= L[:, None]
                for q in np.where(d@fn[i] > .03)[0]:
                    if t.ray_cast(Vector(p+fn[i]*.004), Vector(d[q]), L[q])[0] is None: ok[i] = 1; break
                if ok[i]: break
        f = f[ok]; u, i = np.unique(f, return_inverse=True); s.v, s.n, s.uv, s.c, s.f, s.k = [v[u]], [nn[u]], [uv[u]], [c[u]], [i.reshape(-1, 3)], len(u); return s
    # ---- sombra propia ----
    def sombra(s, dist, rayos=48, fuerza=.75, piso=True, colg=False):
        from mathutils.bvhtree import BVHTree
        v, n, uv, c, f = s.junta(); a, b = s.limites(); vv, ff = v, f
        if piso: g = 3*(b-a).max(); y = a[1]-.002; vv = np.concatenate([v, [[-g, y, -g], [g, y, -g], [g, y, g], [-g, y, g]]]); k = len(v); ff = np.concatenate([f, [[k, k+2, k+1], [k, k+3, k+2]]])
        t = BVHTree.FromPolygons(vv.tolist(), ff.tolist()); i = np.arange(rayos)+.5; ph = np.arccos(1-2*i/rayos); th = pi*(1+5**.5)*i; S = np.stack([np.cos(th)*np.sin(ph), np.cos(ph), np.sin(th)*np.sin(ph)], 1); o = np.ones(len(v)); K, iv = np.unique(np.concatenate([v.round(3), n.round(1)], 1), axis=0, return_inverse=True); iv = iv.ravel(); oo = np.ones(len(K))
        for j in range(len(K)):
            p, m = K[j, :3], nrm(K[j, 3:]); q = S@m; R = S[q > .1]; w = q[q > .1]*(1.+.35*R[:, 1]).clip(.3); x = Vector(p+m*dist*.006); z = 0.
            for r_, w_ in zip(R, w):
                h = t.ray_cast(x, Vector(r_), dist)
                if h[0] is not None: z += w_*(1-h[3]/dist)**.6
            oo[j] = 1-z/w.sum()
        o = (1-fuerza*(1-oo[iv]))[:, None]; s.c = [c*(o+(1-o)*V(.20, .09, .03)*.55)]; return s
    def malla(s):
        v, n, uv, c, f = s.junta(); M = Mesh(); M.add(v, uv, f, 'x', n=n); M.c = np.clip(c, 0, 1.0); return M
