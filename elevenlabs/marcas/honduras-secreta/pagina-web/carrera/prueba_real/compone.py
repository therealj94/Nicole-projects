"""Método real, fuera del navegador: foto por posición proyectada sobre la geometría del plano + láminas de vehículos + sombra de contacto.
python3 compone.py prof/ fotos/ laminas/ rampa.glb salida/ i0 i1 [paso]
laminas/: v_<id>.png y .json (lamina.py). prof/: camaras.json + pNNNN.png (profundidad del recorrido, 0.5 m por cuadro). fotos/: fNNN.png 1536x1920. Nada de la escena se genera por cuadro."""
import sys, json, os, numpy as np, cv2
PR, FO, LA, RG, SAL = sys.argv[1:6]; I0, I1 = int(sys.argv[6]), int(sys.argv[7]); PASO = int(sys.argv[8]) if len(sys.argv) > 8 else 1
D = os.path.dirname(os.path.abspath(__file__)); T = json.load(open(D+'/tramo.json')); CAM = json.load(open(PR+'/camaras.json')); os.makedirs(SAL, exist_ok=True)
FV, W, H = 64., 720, 1280; F = H/2/np.tan(np.radians(FV/2)); FF = 608*1.5/np.tan(np.radians(40)); PW, PH = 1536, 1920; FP = 608/np.tan(np.radians(40))
def rot(q): x, y, z, w = q; return np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])
EJ = np.array(T['eje'], float); IZ = np.array(T['izq'], float); DE = np.array(T['der'], float)
def pista(s, x, h=0):                                                   # posición y ejes de la pista en s, a x metros del centro
    i = int(np.clip(s, 0, 197)); t = s-i; m = lambda a: a[i]*(1-t)+a[i+1]*t; c = m(EJ); lat = m(DE)-m(IZ); lat /= np.linalg.norm(lat); ad = EJ[i+1]-EJ[i]; ad /= np.linalg.norm(ad); up = np.cross(lat, ad); return c+lat*x+up*h, lat, ad, up
def rampa(s): return 2*((s-118)/8)**1.3 if 118 <= s < 126 else 0
_f = {}
def foto(n):
    if n not in _f:
        for k in [k for k in _f if abs(k-n) > 6]: del _f[k]
        q = FC[n]
        _f[n] = (cv2.imread(FO+'/f%03d.png' % n).astype(np.float32), np.array(q['pos']), rot(q['quat']))
    return _f[n]
FC = {round(e['s']/4): e for e in json.load(open(FO+'/../camaras.json'))}; IX = [round(e['s']/4) for e in json.load(open(FO+'/../camaras.json'))]
def lee(p):
    a = cv2.imread(p).astype(np.float64); z = (a[..., 2]+a[..., 1]/255+a[..., 0]/65025)/255*167; z[z > 166.9] = 1e4; return z
HAY = sorted(int(f[1:4]) for f in os.listdir(FO) if f.startswith('f'))
u, v = np.meshgrid(np.arange(W)+.5, np.arange(H)+.5)
def mira(i):
    """giro de la cámara del juego: sigue al jugador de costado (hasta 11 grados; la foto trae margen)"""
    c = CAM[i]; R = rot(c['quat']); o = np.array(c['pos']); sp = c['s']+6.2; q = (pista(sp, XC(sp), .9)[0]-o)@R; g = np.clip(.8*np.arctan2(q[0], -q[2]), -.19, .19); g_ = np.array([[np.cos(g), 0, -np.sin(g)], [0, 1, 0], [np.sin(g), 0, np.cos(g)]]); return R, R@g_, o
def fondo(i):
    """vista i: profundidad propia de la geometría y color sacado de las fotos cercanas"""
    c = CAM[i]; R0, R, o = mira(i); zi = lee(PR+'/p%04d.png' % i); di = np.stack([(u-W/2)/F, -(v-H/2)/F, -np.ones_like(u)], -1)@(R0.T@R).T; px = (di[..., 0]/-di[..., 2]*FP+512-.5).astype(np.float32); py = (-di[..., 1]/-di[..., 2]*FP+608-.5).astype(np.float32)
    z = cv2.remap(zi.astype(np.float32), px, py, cv2.INTER_NEAREST).astype(np.float64); z = np.where(z > 9e3, 1e4, z/-di[..., 2]); P = np.stack([(u-W/2)/F*z, -(v-H/2)/F*z, -z], -1)@R.T+o
    s = c['s']/4; ns = sorted(HAY, key=lambda n: (abs(n-s) if n <= s else abs(n-s)+.6))[:4]; A = np.zeros((H, W, 3), np.float32); S = np.zeros((H, W), np.float32)
    for n in ns:
        I, po, Rf = foto(n); q = (P-po)@Rf; zz = -q[..., 2]; k = np.where(zz > .05, zz, .05); x = (q[..., 0]/k*FF+PW/2-.5).astype(np.float32); y = (-q[..., 1]/k*FF+PH/2-.5).astype(np.float32)
        zf = Zf(n); zd = cv2.remap(zf, (x+.5)/1.5-.5, (y+.5)/1.5-.5, cv2.INTER_LINEAR, borderValue=0); b = np.minimum(np.minimum(x, PW-1-x), np.minimum(y, PH-1-y))/60
        ok = (zz > .05)*np.clip(b, 0, 1)*np.clip(1.5-np.abs(zd-zz)/(.03*zz+.05)*1., 0, 1); ok = np.where((z > 9e3), (zd > 5e3)*np.clip(b, 0, 1), ok)
        w = ok/(.15+abs(n-s))**2*(1 if n <= s else .35); w = cv2.GaussianBlur(w.astype(np.float32), (0, 0), 1.2)*(ok > 0); A += cv2.remap(I, x, y, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)*w[..., None]; S += w
    # donde ninguna foto llega se ve la textura del plano 3D, llevada al color de las fotos
    B = cv2.remap(cv2.imread(PR+'/%04d.jpg' % i).astype(np.float32), px, py, cv2.INTER_CUBIC); c_ = np.clip(S/.15, 0, 1); hueco = S < 1e-3; A /= np.maximum(S, 1e-4)[..., None]; A = np.clip(A, 0, 255)
    m = (c_ > .9) & (z < 30) & (v > H*.45); 
    if m.sum() > 999: B = np.clip((B-B[m].mean(0))*np.clip(A[m].std(0)/B[m].std(0), .7, 1.5)+A[m].mean(0), 0, 255)
    if hueco.any():                                                       # hueco: se extiende la foto vecina y se desenfoca; el modelo 3D nunca se ve
        lle = A.astype(np.float32)*(c_ > .5)[..., None]; pe_ = (c_ > .5).astype(np.float32); E = np.zeros_like(lle); fal = np.ones((H, W), np.float32)
        for sg in (3, 8, 20, 50): kk = cv2.GaussianBlur(pe_, (0, 0), sg); nn = cv2.GaussianBlur(lle, (0, 0), sg)/np.maximum(kk, 1e-4)[..., None]; w_ = fal*np.clip(kk*6, 0, 1); E += nn*w_[..., None]; fal -= w_
        g_ = cv2.GaussianBlur(B.astype(np.float32), (0, 0), 9); B = E+B*fal[..., None]+(B-g_)*.35*(1-fal)[..., None]                       # solo el grano fino del modelo
    c_ = cv2.GaussianBlur(cv2.erode(c_.astype(np.float32), np.ones((3, 3))), (0, 0), 1.5)[..., None]; A = A*c_+B*(1-c_)
    return A, z, P, R, o, hueco.mean()
_z = {}; MZ = cv2.imread(FO+'/../prof.png')
def Zf(n):
    if n not in _z:
        a = MZ; i = IX.index(n); a = a[(i//7)*640:(i//7+1)*640, (i % 7)*512:(i % 7+1)*512].astype(np.float64); z = (a[..., 2]+a[..., 1]/255+a[..., 0]/65025)/255*167; z[z > 166.9] = 1e4; _z[n] = cv2.resize(z.astype(np.float32), (1024, 1280), interpolation=cv2.INTER_NEAREST)
    return _z[n]
class Lam:
    def __init__(s, p): s.j = json.load(open(p+'.json')); s.i = cv2.imread(p+'.png', -1).astype(np.float32); s.c = s.j['cel'][0]
    def cel(s, k): c = s.c; r = s.i[k//s.j['cols']*c:(k//s.j['cols']+1)*c, k % s.j['cols']*c:(k % s.j['cols']+1)*c].copy(); r[..., :3] *= r[..., 3:]/255; return r
    def dame(s, yaw, volt=None):
        if volt is not None: a = np.array(s.j['volt']); k = int(np.argmin(np.abs((a-volt+180) % 360-180))); return s.cel(k+len(s.j['yaw'])), 0.
        a = np.array(s.j['yaw']); d = (a-yaw+180) % 360-180; k = int(np.argmin(np.abs(d))); return s.cel(k), -d[k]
LAM = {f[2:-5]: Lam(LA+'/'+f[:-5]) for f in sorted(os.listdir(LA)) if f.startswith('v_') and f.endswith('.json')}
def proy(P, R, o): q = (P-o)@R; return q[0]/-q[2]*F+W/2, -q[1]/-q[2]*F+H/2, -q[2]
def pinta(A, z, l, ce, esc, giro, x, y, zv, luz):
    c = l.c; M = cv2.getRotationMatrix2D((c/2, c/2), giro, esc); M[0, 2] += x-c/2; M[1, 2] += y-c/2; 
    if esc < .6: ce = cv2.GaussianBlur(ce, (0, 0), .35/esc)
    s = cv2.warpAffine(ce, M, (W, H), flags=cv2.INTER_LINEAR); a = s[..., 3:]/255*(z > zv-1.1)[..., None]; return A*(1-a)+s[..., :3]*luz*(z > zv-1.1)[..., None]
def sombra(P, ctr, lat, ad, up, w, l, h, ruedas):                      # cielo tapado: honda bajo cada llanta, suave bajo el chasis, apenas corrida hacia la cámara (luz de frente)
    d = P-ctr; a, b, n = d@lat, d@ad, d@up; suelo = np.exp(-(n/.14)**2); e = 1+h*.9; g = lambda x, s_: np.exp(-(x/s_)**2)
    R_ = sum(.80*g(a-x, .17*e)*g(b-y+.05, .27*e) for x, y in ruedas)*np.exp(-h*2.2); q = lambda x, m, s_: np.where(np.abs(x) < m, 1, g(np.abs(x)-m, s_)); C_ = .58*q(a, w*.72, .20*e)*q(b+.10, l*.70, .32*e)*np.exp(-h*.7); L_ = .20*g(a+.15, w*1.5*e)*g(b+.75, l*1.25*e)*np.exp(-h*.45)
    return np.clip(1-(1-np.clip(R_, 0, .9))*(1-C_)*(1-L_), 0, .93)*suelo
MO = .45                                                                # las fotos nuevas ya vienen húmedas
def moja(A, z, P, o, R, sc):
    """piedra mojada: más oscura y gris, y brillo del cielo que crece al ras; las juntas (oscuras) no brillan. Va igual en un shader"""
    dx = np.gradient(P, axis=1); dy = np.gradient(P, axis=0); N = np.cross(dy, dx); N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9); N = np.abs(N[..., 1]); vi = P-o; d = np.linalg.norm(vi, axis=2)
    pi = np.clip((N-.90)/.06, 0, 1)*(vi[..., 1] < -.9-0*z)*(z < 60); pi = cv2.GaussianBlur(pi.astype(np.float32), (0, 0), 2)[..., None]; g = A@np.array([.114, .587, .299], np.float32); fr = (1-np.clip(-vi[..., 1]/d, 0, 1))**4
    lo = cv2.GaussianBlur(A.astype(np.float32), (0, 0), 7); A = A+np.maximum(lo-A, 0)*.5*pi                                  # juntas menos negras
    t = cv2.GaussianBlur(g, (0, 0), 3); re = np.clip((t-55)/70, 0, 1); so = np.exp(-(((u-W*.42)/(W*.34))**2)); luz = (18+215*fr*(.45+.75*so))*re+np.clip(g-t, 0, 60)*.9*re
    M = (A*.42+g[..., None]*np.array([.21, .19, .18], np.float32))*.92+luz[..., None]*np.array([.80, .93, 1.0], np.float32)*.62; return A*(1-pi*MO)+M*pi*MO
def glb(p):
    b = open(p, 'rb').read(); n = int.from_bytes(b[12:16], 'little'); g = json.loads(b[20:20+n]); B = b[28+n:]; m = g['meshes'][0]['primitives'][0]
    def ac(k): a = g['accessors'][k]; v = g['bufferViews'][a['bufferView']]; t = {5126: '<f4', 5125: '<u4', 5123: '<u2'}[a['componentType']]; e = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3}[a['type']]; return np.frombuffer(B, t, a['count']*e, v.get('byteOffset', 0)+a.get('byteOffset', 0)).reshape(-1, e).astype(np.float64)
    v = g['bufferViews'][g['images'][0]['bufferView']]; return ac(m['attributes']['POSITION']), ac(m['attributes']['TEXCOORD_0']), ac(m['indices']).astype(int).reshape(-1, 3), cv2.imdecode(np.frombuffer(B[v.get('byteOffset', 0):v.get('byteOffset', 0)+v['byteLength']], np.uint8), 1).astype(np.float32)
RM = glb(RG)
def pon_rampa(A, z, P, R, o):
    """la rampa es un objeto aparte: piezas de madera con su luz horneada, y debajo el piso sin cielo"""
    G, lat, ad, up = pista(118, 0); q = P-G; a, b, n = q@lat, q@ad, q@up; so = np.exp(-(n/.16)**2)
    if (P[..., 0].size and np.linalg.norm(o-G) > 90) or (o-G)@ad > 9: return A, z, P
    al = 2*(np.clip(b, 0, 8)/8)**1.3; f = lambda x, m, e: np.clip((m+e-np.abs(x))/(2*e), 0, 1); e = .12+al*.35
    k = np.maximum(f(a, 2, e)*f(b-4, 4, e)*(.80-.12*al/2), f(a+al*.55, 1.95, .10+al*.16)*f(b-4+al*.25, 4, .1+al*.2)*.52); A = A*(1-(k*so)[..., None]*np.array([.93, .97, 1.], np.float32))                    # bajo la rampa: oscura cerca del borde bajo, más abierta donde está alta
    V, U, I, TX = RM; Q = (G+V[:, :1]*lat+V[:, 1:2]*up-V[:, 2:]*ad-o)@R; zv = -Q[:, 2]; S = 2; X = (Q[:, 0]/np.maximum(zv, .05)*F+W/2)*S; Y = (-Q[:, 1]/np.maximum(zv, .05)*F+H/2)*S; ZB = np.full((H*S, W*S), 1e9); CB = np.zeros((H*S, W*S, 3), np.float32); th, tw = TX.shape[:2]
    for t in I:
        if zv[t].min() < .15: continue
        x, y = X[t], Y[t]; x0, x1, y0, y1 = max(int(x.min()), 0), min(int(x.max())+2, W*S), max(int(y.min()), 0), min(int(y.max())+2, H*S)
        if x0 >= x1 or y0 >= y1: continue
        d = (y[1]-y[2])*(x[0]-x[2])+(x[2]-x[1])*(y[0]-y[2])
        if d >= -1e-6 and d <= 1e-6: continue
        gx, gy = np.meshgrid(np.arange(x0, x1)+.5, np.arange(y0, y1)+.5); w0 = ((y[1]-y[2])*(gx-x[2])+(x[2]-x[1])*(gy-y[2]))/d; w1 = ((y[2]-y[0])*(gx-x[2])+(x[0]-x[2])*(gy-y[2]))/d; w2 = 1-w0-w1; m = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6); iz = w0/zv[t[0]]+w1/zv[t[1]]+w2/zv[t[2]]
        zz = 1/np.maximum(iz, 1e-6); m &= zz < ZB[y0:y1, x0:x1]
        if not m.any(): continue
        uu = (w0*U[t[0], 0]/zv[t[0]]+w1*U[t[1], 0]/zv[t[1]]+w2*U[t[2], 0]/zv[t[2]])*zz; vv = (w0*U[t[0], 1]/zv[t[0]]+w1*U[t[1], 1]/zv[t[1]]+w2*U[t[2], 1]/zv[t[2]])*zz
        ZB[y0:y1, x0:x1][m] = zz[m]; CB[y0:y1, x0:x1][m] = cv2.remap(TX, (uu*tw-.5).astype(np.float32), (vv*th-.5).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)[m]
    zg = np.repeat(np.repeat(z, S, 0), S, 1); M = (ZB < zg-.01).astype(np.float32); al = cv2.resize(M, (W, H), interpolation=cv2.INTER_AREA); C = cv2.resize(CB*M[..., None], (W, H), interpolation=cv2.INTER_AREA)*np.array([.96, 1., 1.02], np.float32); A = A*(1-al[..., None])+C
    zr = ZB[::S, ::S]; h = (al > .5) & (zr < 1e8); z = np.where(h, zr, z); D3 = np.stack([(u-W/2)/F*z, -(v-H/2)/F*z, -z], -1)@R.T+o; return A, z, np.where(h[..., None], D3, P)
sm = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
XC = lambda s: 1.3-1.9*sm(40, 58, s)+2.0*sm(66, 86, s)-1.4*sm(98, 114, s)                       # Colmillín: esquiva, rebasa por fuera y se centra para la rampa
RIV = dict(                                                                # rivales: s según el avance del jugador, x en la calle, medio ancho y largo, huellas (x), llantas (x, adelante)
    kev=(lambda p: p+4.6-9.5*sm(44, 84, p), lambda s: -1.75+.35*np.sin(s/9.)-.5*sm(60, 76, s), (.20, .85), (0.,), ((0, .62), (0, -.62))),
    beto=(lambda p: p+8.4-1.5*sm(60, 110, p), lambda s: 1.35-1.9*sm(58, 80, s)+.3*np.sin(s/11.), (.60, 1.1), (-.52, .52), ((-.52, .75), (.52, .75), (-.55, -.72), (.55, -.72))),
    cam=(lambda p: p+14.5+2*np.sin(p/40.), lambda s: -.5+1.3*np.sin(s/17.+1), (.60, 1.1), (-.52, .52), ((-.52, .75), (.52, .75), (-.55, -.72), (.55, -.72))))
COL = ((0, .95), (-.56, -.55), (.56, -.55))
SAL_S, VUE = 126., 13.
def alto(s): d = s-SAL_S; return rampa(s) if d < 0 else max(0., 2.05+.55*d-.0544*d*d) if d < VUE else 0.
def marcas(A, z, R, o, sc, sp, X, tro):
    M = np.zeros((H, W), np.uint8)
    for t in tro:
        for s in np.arange(max(sc+.9, 20), sp-.2, .3):
            if alto(s+.3) > .02 and s+.3 > 118: continue
            q = []
            for ss, e in ((s, -.085), (s, .085), (s+.32, .085), (s+.32, -.085)):
                x, y, zz = proy(pista(ss, X(ss)+t+e, .01)[0], R, o); q.append((x, y)) if zz > .4 else None
            if len(q) == 4: cv2.fillConvexPoly(M, np.round(np.array(q)*8).astype(np.int32), 255, cv2.LINE_AA, 3)
    m = cv2.GaussianBlur(M.astype(np.float32)/255, (0, 0), 2.2)[..., None]; g = A.mean(2, keepdims=True); return A*(1-m*.55)+(A*.45+g*.08)*m*.55
def agua(A, R, o, s0, X, tro, sem):                                       # salpicaduras: cada gota nace en la llanta y sigue su parábola en el mundo
    C = np.zeros((H, W, 3), np.float32); al = np.zeros((H, W), np.float32)
    for e in range(9):                                                   # emitidas en los últimos 9 cuadros
        s = s0-e*.5; r = np.random.default_rng(int(round(s*2))*7+sem); 
        if alto(s) > .05 or 118 < s0 < SAL_S+VUE: continue
        for _ in range(130):
            t = tro[r.integers(len(tro))]; vs, vx, vy = r.uniform(.15, .75), r.normal(0, .35)+np.sign(t)*r.uniform(.1, 1.3), r.uniform(.5, 2.4); ed = e/24+r.uniform(0, .04)
            js = r.uniform(0, .5); p = [(s-.3-js+vs*12*q*.35, X(s)+t+vx*q+np.sign(t)*.1, .03+vy*q-4.9*q*q) for q in (ed, max(ed-.03, 0))]
            if p[0][2] < 0: continue
            a, b = (proy(pista(*k)[0], R, o) for k in p)
            if a[2] < .8: continue
            cv2.line(al, tuple(int(k*8) for k in a[:2]), tuple(int(k*8) for k in b[:2]), float(r.uniform(.12, .5)*(1-e/10)), max(1, int(r.uniform(.004, .017)*F/a[2])), cv2.LINE_AA, 3)
        for t in tro:
            x, y, zz = proy(pista(s-.5-e*.18, X(s)+t*1.12, .10+.05*e)[0], R, o)
            if zz > 1: rr = (.13+.05*e)*F/zz; al = np.maximum(al, .34*(1-e/9)*np.exp(-(((u-x)/rr)**2+((v-y)/(rr*.8))**2)).astype(np.float32)*(.75+.25*r.uniform()))
    al = cv2.GaussianBlur(al, (0, 0), .8)[..., None]; return A*(1-al)+np.array([205, 226, 244], np.float32)*al
AZ, EL = np.radians(30.), np.radians(13.); SOL = np.array([np.sin(AZ)*np.cos(EL), np.sin(EL), -np.cos(AZ)*np.cos(EL)])   # sol bajo, siempre en el mismo lugar del mundo
_rn = np.random.default_rng(5); FA = [(k, _rn.uniform(0, 6.28), _rn.uniform(.5, 1)) for k in (7, 11, 17, 23, 31)]
def soles(R):
    d = SOL@R; zc = max(-d[2], .12); x, y = d[0]/zc*F+W/2, -d[1]/zc*F+H/2; a = np.arctan2(v-y, u-x); r_ = np.hypot(u-x, v-y)/H; ra = sum(w*np.sin(a*k+f) for k, f, w in FA)/sum(w for *_, w in FA)
    return np.exp(-(r_/.20)**2), np.clip(.45+1.1*ra, 0, 1)**1.5*np.exp(-r_/.55)*np.clip(r_/.12, 0, 1)
def corre(i):
    c = CAM[i]; sc = c['s']; sp = sc+6.2; A, z, P, R, o, hu = fondo(i); A = moja(A, z, P, o, R, sc); A, z, P = pon_rampa(A, z, P, R, o); V = []
    for id_, s, X, dim, tro, ru in [('col', sp, XC, (.58, 1.0), (-.55, .55), COL)]+[(k, r[0](sp), *r[1:]) for k, r in RIV.items() if k in LAM]:
        h = alto(s); x = X(s); G, lat, ad, up = pista(s, x); dx = (X(s+.4)-X(s-.4))/.8; dire = ad+lat*dx*1.7; dire /= np.linalg.norm(dire); vo = None
        if id_ == 'col' and s >= 120.3 and s < SAL_S+VUE: vo = 22.5 if s < SAL_S else 22.5+337.5*sm(.3, VUE-1.2, s-SAL_S)
        elif id_ != 'col' and 120.3 < s < SAL_S+3: vo = 22.5
        pe = np.radians(22.5) if vo and s < SAL_S else np.radians(22.5)*(1-sm(0, 6, s-SAL_S)) if vo else 0          # en la rampa gira sobre las llantas; en el aire, sobre su centro
        ce = G+up*(h+.06+.8*np.cos(pe))-ad*.8*np.sin(pe); X2, Y2, zv = proy(ce, R, o)
        if zv < 1.2: continue
        vi = ce-o; yaw = np.degrees(np.arctan2(np.cross(vi, dire)@np.array([0, -1, 0]), vi[[0, 2]]@dire[[0, 2]]))
        l = LAM[id_]; cel, _r = l.dame(yaw, vo); giro = np.degrees(np.arctan2(lat@R[:, 1], lat@R[:, 0]))-(np.degrees(np.arctan(dx))*.35 if id_ == 'kev' else np.degrees(np.arctan(dx))*-.10); esc = F/zv/l.j['ppm']
        V.append(dict(id=id_, zv=zv, x=X2, y=Y2, esc=esc, giro=giro, cel=cel, l=l, h=h, G=G, lat=lat, ad=ad, up=up, dim=dim, ruedas=ru, s=s, X=X, tro=tro, yaw=yaw))
    for q in V: A = marcas(A, z, R, o, sc, q['s'], q['X'], q['tro']) if q['h'] < .01 or q['s'] < 127 else A
    # desenfoque por velocidad (obturador de medio cuadro) y por distancia, solo al fondo
    _, Rn, on = mira(min(i+1, len(CAM)-1)); q = (P-on)@Rn; zz = np.maximum(-q[..., 2], .3); fx = np.clip(q[..., 0]/zz*F+W/2-u, -200, 200)*.5; fy = np.clip(-q[..., 1]/zz*F+H/2-v, -200, 200)*.5; fx[z > 5e3] = 0; fy[z > 5e3] = 0; fx = cv2.GaussianBlur(fx.astype(np.float32), (0, 0), 4); fy = cv2.GaussianBlur(fy.astype(np.float32), (0, 0), 4)
    A = A.astype(np.float32); B = sum(cv2.remap(A, (u-.5+fx*t).astype(np.float32), (v-.5+fy*t).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) for t in np.linspace(-.5, .5, 31))/31
    ce_ = (np.clip((7.8-z)/3.2, 0, 1)*(v > H*.5)*.8).astype(np.float32); ce_ = cv2.GaussianBlur(ce_, (0, 0), 6)[..., None]; BL = sum(cv2.remap(B, (u-.5+np.clip(fx*t, -150, 150)).astype(np.float32), (v-.5+np.clip(fy*t, -150, 150)).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101) for t in np.linspace(-3.2, 3.2, 41))/41; BL = cv2.GaussianBlur(BL, (0, 0), 4); cp = ((P-pista(sp, 0)[0])@pista(sp, 0)[3]); pq = np.exp(-(cp/.12)**2)*(z < 45); K_ = np.array([.114, .587, .299], np.float32); mt = (pq > .5) & (z > 6.5) & (z < 11)
    if mt.sum() > 500: lo = cv2.GaussianBlur((BL@K_).astype(np.float32), (0, 0), 28); tono = np.median((B@K_)[mt])*.86; BL = BL*(1+(np.clip(tono/np.maximum(lo, 8), .55, 1.7)-1)*cv2.GaussianBlur(pq.astype(np.float32), (0, 0), 5))[..., None]
    B = B*(1-ce_)+BL*ce_
    n_ = ((P-pista(sp, 0)[0])@pista(sp, 0)[3]); pm = np.exp(-(n_/.12)**2)*(z < 45)*(1-(ce_[..., 0] > 2)); lx = np.exp(-(((u-W*.55)/(W*.30))**2)); br2 = lx*np.clip((z-4)/6, 0, 1)*np.exp(-np.maximum(z-16, 0)/14); g_ = B@np.array([.114, .587, .299], np.float32)
    br2 = cv2.GaussianBlur((br2*pm).astype(np.float32), (0, 0), 2)*np.clip((g_-35)/60, .25, 1.3); B = B+br2[..., None]*np.array([54, 68, 80], np.float32)                                                       # brillo del cielo en el agua, por encima del barrido                   # las juntas de cerca no dejan rayas
    A = B                                                                  # sombra y reflejo van con el vehículo: no se barren
    for q in V:
        hr = rampa(q['s']); pe = np.arctan((rampa(q['s']+.3)-rampa(q['s']-.3))/.6) if 118.3 < q['s'] < 125.7 else 0; adr = q['ad']*np.cos(pe)+q['up']*np.sin(pe); upr = q['up']*np.cos(pe)-q['ad']*np.sin(pe); so = sombra(P, q['G']+q['up']*hr, q['lat'], adr, upr, *q['dim'], q['h']-hr, q['ruedas']); so = cv2.GaussianBlur(so.astype(np.float32), (0, 0), 1.5); A = A*(1-so[..., None]*np.array([.975, .975, .955], np.float32))
        if q['h'] < .02:                                                 # reflejo en la piedra mojada
            pi = proy(q['G'], R, o); c = q['l'].c; M = np.array([[q['esc'], 0, pi[0]-c/2*q['esc']], [0, -q['esc']*.8, pi[1]+(q['l'].j['pie'][1]+c*.02)*q['esc']*.8]]); s = cv2.GaussianBlur(cv2.warpAffine(q['cel'], M, (W, H)), (0, 0), 9); k = .10*(z > q['zv']-.2)[..., None]; A = A*(1-s[..., 3:]/255*k)+s[..., :3]*k
    B = A.astype(np.float32)
    le = np.clip((z-16)/60, 0, 1)**.7*.9; ce = np.clip((4.3-z)/1.5, 0, 1); k = cv2.GaussianBlur(np.maximum(le, ce).astype(np.float32), (0, 0), 3)[..., None]; B = B*(1-k)+cv2.GaussianBlur(B, (0, 0), 3.2)*k
    br_ = lambda zz: (1-np.exp(-np.maximum(zz-9, 0)/125))[..., None]*.9; BR = np.array([206, 218, 229], np.float32); s0_, ray = soles(R); s_ = np.exp(-(((u-W*.60)/(W*.42))**2+((v-H*.16)/(H*.26))**2))[..., None]*.45+s0_[..., None]*.55; k = np.clip(br_(np.minimum(z, 260))*(.62+.38*s_), 0, .75); k[z > 9e3] = .12+.30*s_[z > 9e3]; g = B@np.array([.114, .587, .299], np.float32); B = np.clip(g[..., None]+(B-g[..., None])*1.08, 0, 255); B = B*np.where((z > 60)[..., None], np.array([1.0, .99, .985], np.float32), np.array([.985, 1.0, 1.065], np.float32)); B = B+(B-118)*.10*np.clip(B/60, 0, 1); B = B*(1-k)+(BR+s_*np.array([4, 9, 12], np.float32))*k
    B = B+(ray*np.clip((z-5)/14, .10, 1)*np.clip((H*.80-v)/(H*.3), 0, 1))[..., None]*np.array([34, 58, 78], np.float32)+(s0_*(z > 25))[..., None]*np.array([16, 26, 34], np.float32)                                # rayos de sol en la bruma
    for q in sorted(V, key=lambda q: -q['zv']):
        bq = float(br_(np.array(q['zv'])).ravel()[0])*.7; q['cel'] = q['cel'].copy(); q['cel'][..., :3] = q['cel'][..., :3]*(1-bq)+BR*(q['cel'][..., 3:]/255)*bq
        if q['zv'] > 9: q['cel'] = cv2.GaussianBlur(q['cel'], (0, 0), max(.3, (q['zv']-9)*.11/q['esc']))
        B = pinta(B, z, q['l'], q['cel'], q['esc'], q['giro'], q['x'], q['y'], q['zv'], np.array([.88, .98, 1.13], np.float32)); B = agua(B, R, o, q['s'], q['X'], q['tro'], 3 if q['id'] == 'col' else 11)
    br = cv2.GaussianBlur(np.clip(B-205, 0, 50), (0, 0), 22); B = B+br*.8; r = np.hypot((u/W-.5)*1.0, (v/H-.5)*.9); B *= (1-.32*np.clip(r-.25, 0, 1))[..., None]; return np.clip(B, 0, 255).astype(np.uint8), hu, V
if __name__ == '__main__':
    for i in range(I0, I1, PASO):
        B, hu, V = corre(i); cv2.imwrite(SAL+'/%04d.jpg' % i, B, [cv2.IMWRITE_JPEG_QUALITY, 95]); print(i, CAM[i]['s'], 'hueco %.1f%%' % (hu*100), [(q['id'], round(q['yaw'], 1), round(q['zv'], 1)) for q in V], flush=True)
