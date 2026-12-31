"""Método real, fuera del navegador: foto por posición proyectada sobre la geometría del plano + láminas de vehículos + sombra de contacto.
python3 compone.py prof/ fotos/ lam_col lam_kev salida/ i0 i1 [paso]
prof/: camaras.json + pNNNN.png (profundidad del recorrido, 0.5 m por cuadro). fotos/: fNNN.png 1536x1920. Nada de la escena se genera por cuadro."""
import sys, json, os, numpy as np, cv2
PR, FO, LC, LK, SAL = sys.argv[1:6]; I0, I1 = int(sys.argv[6]), int(sys.argv[7]); PASO = int(sys.argv[8]) if len(sys.argv) > 8 else 1
D = os.path.dirname(os.path.abspath(__file__)); T = json.load(open(D+'/tramo.json')); CAM = json.load(open(PR+'/camaras.json')); os.makedirs(SAL, exist_ok=True)
FV, W, H = 64., 720, 1280; F = H/2/np.tan(np.radians(FV/2)); FF = 608*1.5/np.tan(np.radians(40)); PW, PH = 1536, 1920; FP = 608/np.tan(np.radians(40))
def rot(q): x, y, z, w = q; return np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])
EJ = np.array(T['eje'], float); IZ = np.array(T['izq'], float); DE = np.array(T['der'], float)
def pista(s, x, h=0):                                                   # posición y ejes de la pista en s, a x metros del centro
    i = min(int(s), 318); t = s-i; m = lambda a: a[i]*(1-t)+a[i+1]*t; c = m(EJ); lat = m(DE)-m(IZ); lat /= np.linalg.norm(lat); ad = EJ[i+1]-EJ[i]; ad /= np.linalg.norm(ad); up = np.cross(lat, ad); return c+lat*x+up*h, lat, ad, up
def rampa(s): return 2*((s-118)/8)**1.3 if 118 <= s < 126 else 0
_f = {}
def foto(n):
    if n not in _f:
        for k in [k for k in _f if abs(k-n) > 6]: del _f[k]
        c = T['camaras'][n]; q = next(e for e in json.load(open(FO+'/../camaras.json')) if abs(e['s']-4*n) < .1); z = lee(FO+'/../z%03d.png' % n) if os.path.exists(FO+'/../z%03d.png' % n) else None
        _f[n] = (cv2.imread(FO+'/f%03d.png' % n).astype(np.float32), np.array(q['pos']), rot(q['quat']))
    return _f[n]
def lee(p):
    a = cv2.imread(p).astype(np.float64); z = (a[..., 2]+a[..., 1]/255+a[..., 0]/65025)/255*167; z[z > 166.9] = 1e4; return z
HAY = sorted(int(f[1:4]) for f in os.listdir(FO) if f.startswith('f'))
u, v = np.meshgrid(np.arange(W)+.5, np.arange(H)+.5)
def fondo(i):
    """vista i: profundidad propia de la geometría y color sacado de las fotos cercanas"""
    c = CAM[i]; R = rot(c['quat']); o = np.array(c['pos']); zi = lee(PR+'/p%04d.png' % i); px = ((u-W/2)/F*FP+512-.5).astype(np.float32); py = ((v-H/2)/F*FP+608-.5).astype(np.float32)
    z = cv2.remap(zi.astype(np.float32), px, py, cv2.INTER_NEAREST).astype(np.float64); P = np.stack([(u-W/2)/F*z, -(v-H/2)/F*z, -z], -1)@R.T+o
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
    c_ = cv2.GaussianBlur(cv2.erode(c_.astype(np.float32), np.ones((3, 3))), (0, 0), 1.5)[..., None]; A = A*c_+B*(1-c_)
    return A, z, P, R, o, hueco.mean()
_z = {}
def Zf(n):
    if n not in _z:
        a = cv2.imread(FO+'/../prof.png').astype(np.float64); i = [6+2*k for k in range(15)].index(n); a = a[(i//5)*640:(i//5+1)*640, (i % 5)*512:(i % 5+1)*512]; z = (a[..., 2]+a[..., 1]/255+a[..., 0]/65025)/255*167; z[z > 166.9] = 1e4; _z[n] = cv2.resize(z.astype(np.float32), (1024, 1280), interpolation=cv2.INTER_NEAREST)
    return _z[n]
class Lam:
    def __init__(s, p): s.j = json.load(open(p+'.json')); s.i = cv2.imread(p+'.png', -1).astype(np.float32); s.c = s.j['cel'][0]
    def cel(s, k): c = s.c; r = s.i[k//s.j['cols']*c:(k//s.j['cols']+1)*c, k % s.j['cols']*c:(k % s.j['cols']+1)*c].copy(); r[..., :3] *= r[..., 3:]/255; return r
    def dame(s, yaw, volt=None):
        if volt is not None: a = np.array(s.j['volt']); k = int(np.argmin(np.abs((a-volt+180) % 360-180))); return s.cel(k+len(s.j['yaw'])), 0.
        a = np.array(s.j['yaw']); d = (a-yaw+180) % 360-180; k = int(np.argmin(np.abs(d))); return s.cel(k), -d[k]
LAM = dict(col=Lam(LC), kev=Lam(LK))
def proy(P, R, o): q = (P-o)@R; return q[0]/-q[2]*F+W/2, -q[1]/-q[2]*F+H/2, -q[2]
def pinta(A, z, l, ce, esc, giro, x, y, zv, luz):
    c = l.c; M = cv2.getRotationMatrix2D((c/2, c/2), giro, esc); M[0, 2] += x-c/2; M[1, 2] += y-c/2; 
    if esc < .6: ce = cv2.GaussianBlur(ce, (0, 0), .35/esc)
    s = cv2.warpAffine(ce, M, (W, H), flags=cv2.INTER_LINEAR); a = s[..., 3:]/255*(z > zv-1.1)[..., None]; return A*(1-a)+s[..., :3]*luz*(z > zv-1.1)[..., None]
def sombra(P, ctr, lat, ad, up, w, l, h, sol):                          # contacto (bajo el chasis) + arrojada, según el sol de frente
    d = P-ctr; a, b, n = d@lat, d@ad, d@up; suelo = np.exp(-(n/.12)**2); q = np.maximum(np.abs(a)/w, np.abs(b)/l); k = .95*np.clip(1.22-q, 0, .40)/.40*np.exp(-h*1.6)
    a2, b2 = a-sol[0]*.7-h*sol[0], b-sol[1]*.9-h*sol[1]; q2 = np.sqrt((a2/(w*1.15))**2+(b2/(l*1.35))**2); return np.clip(np.maximum(k, .62*np.clip((1.25-q2)/(.45+h*.4), 0, 1)*np.exp(-h*.35)), 0, .9)*suelo
def moja(A, z, P, o, R, sc):
    """piedra mojada: más oscura y gris, y brillo del cielo que crece al ras; las juntas (oscuras) no brillan. Va igual en un shader"""
    dx = np.gradient(P, axis=1); dy = np.gradient(P, axis=0); N = np.cross(dy, dx); N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9); N = np.abs(N[..., 1]); vi = P-o; d = np.linalg.norm(vi, axis=2)
    pi = np.clip((N-.90)/.06, 0, 1)*(vi[..., 1] < -.9-0*z)*(z < 60); pi = cv2.GaussianBlur(pi.astype(np.float32), (0, 0), 2)[..., None]; g = A@np.array([.114, .587, .299], np.float32); fr = (1-np.clip(-vi[..., 1]/d, 0, 1))**4
    t = cv2.GaussianBlur(g, (0, 0), 3); re = np.clip((t-55)/70, 0, 1); so = np.exp(-(((u-W*.42)/(W*.34))**2)); luz = (18+215*fr*(.45+.75*so))*re+np.clip(g-t, 0, 60)*.9*re
    M = (A*.42+g[..., None]*np.array([.21, .19, .18], np.float32))*.92+luz[..., None]*np.array([.80, .93, 1.0], np.float32)*.62; return A*(1-pi*.85)+M*pi*.85
sm = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
XC = lambda s: 1.2-2.6*sm(38, 52, s)+2.8*sm(62, 84, s)-1.4*sm(98, 114, s)                       # Colmillín: esquiva, rebasa por fuera y se centra para la rampa
SK = lambda sp: sp+11-15.5*sm(40, 104, sp)                                                        # Kevin: empieza 11 m adelante y queda atrás
XK = lambda s: -.4+1.5*np.sin(s/13.)-2.0*sm(66, 84, s)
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
    m = cv2.GaussianBlur(M.astype(np.float32)/255, (0, 0), 2.2)[..., None]; g = A.mean(2, keepdims=True); return A*(1-m*.8)+(A*.50+g*.08)*m*.8
def agua(A, R, o, s0, X, tro, sem):                                       # salpicaduras: cada gota nace en la llanta y sigue su parábola en el mundo
    C = np.zeros((H, W, 3), np.float32); al = np.zeros((H, W), np.float32)
    for e in range(9):                                                   # emitidas en los últimos 9 cuadros
        s = s0-e*.5; r = np.random.default_rng(int(round(s*2))*7+sem); 
        if alto(s) > .05: continue
        for _ in range(34):
            t = tro[r.integers(len(tro))]; vs, vx, vy = r.uniform(.15, .75), r.normal(0, .55), r.uniform(.6, 2.6); ed = e/24+r.uniform(0, .04)
            p = [(s-.3+vs*12*q*.35, X(s)+t+vx*q+np.sign(t)*.1, .03+vy*q-4.9*q*q) for q in (ed, max(ed-.03, 0))]
            if p[0][2] < 0: continue
            a, b = (proy(pista(*k)[0], R, o) for k in p)
            if a[2] < .8: continue
            cv2.line(al, tuple(int(k*8) for k in a[:2]), tuple(int(k*8) for k in b[:2]), float(r.uniform(.12, .5)*(1-e/10)), max(1, int(r.uniform(.003, .012)*F/a[2])), cv2.LINE_AA, 3)
        for t in tro:
            x, y, zz = proy(pista(s-.5-e*.18, X(s)+t*1.12, .10+.05*e)[0], R, o)
            if zz > 1: rr = (.10+.045*e)*F/zz; al = np.maximum(al, .30*(1-e/9)*np.exp(-(((u-x)/rr)**2+((v-y)/(rr*.8))**2)).astype(np.float32)*(.75+.25*r.uniform()))
    al = cv2.GaussianBlur(al, (0, 0), .8)[..., None]; return A*(1-al)+np.array([205, 226, 244], np.float32)*al
def corre(i):
    c = CAM[i]; sc = c['s']; sp = sc+6.2; A, z, P, R, o, hu = fondo(i); A = moja(A, z, P, o, R, sc); sk = SK(sp); V = []
    for id_, s, X, dim, tro in (('col', sp, XC, (.62, 1.05), (-.55, .55)), ('kev', sk, XK, (.20, .85), (0.,))):
        h = alto(s); x = X(s); G, lat, ad, up = pista(s, x); dx = (X(s+.4)-X(s-.4))/.8; dire = ad+lat*dx*1.7; dire /= np.linalg.norm(dire); ce = G+up*(h+.86); X2, Y2, zv = proy(ce, R, o)
        if zv < 1.2: continue
        vi = ce-o; yaw = np.degrees(np.arctan2(np.cross(vi, dire)@np.array([0, -1, 0]), vi[[0, 2]]@dire[[0, 2]])); vo = None
        if id_ == 'col' and 121 < s < SAL_S+VUE: vo = 22.5*sm(120, 124, s) if s < SAL_S else 22.5+337.5*sm(.3, VUE-1.2, s-SAL_S)
        l = LAM[id_]; cel, _r = l.dame(yaw, vo); giro = np.degrees(np.arctan2(lat@R[:, 1], lat@R[:, 0]))-(np.degrees(np.arctan(dx))*.35 if id_ == 'kev' else np.degrees(np.arctan(dx))*-.10); esc = F/zv/l.j['ppm']
        V.append(dict(id=id_, zv=zv, x=X2, y=Y2, esc=esc, giro=giro, cel=cel, l=l, h=h, G=G, lat=lat, ad=ad, up=up, dim=dim, s=s, X=X, tro=tro, yaw=yaw))
    for q in V: A = marcas(A, z, R, o, sc, q['s'], q['X'], q['tro']) if q['h'] < .01 or q['s'] < 127 else A
    for q in V:
        hr = rampa(q['s']); so = sombra(P, q['G']+q['up']*hr, q['lat'], q['ad'], q['up'], *q['dim'], q['h']-hr, (.25, -1.)); A = A*(1-so[..., None]*np.array([.92, .97, 1.0], np.float32))
        if q['h'] < .02:                                                 # reflejo en la piedra mojada
            pi = proy(q['G'], R, o); c = q['l'].c; M = np.array([[q['esc'], 0, pi[0]-c/2*q['esc']], [0, -q['esc']*.8, pi[1]+(q['l'].j['pie'][1]+c*.02)*q['esc']*.8]]); s = cv2.GaussianBlur(cv2.warpAffine(q['cel'], M, (W, H)), (0, 0), 9); k = .10*(z > q['zv']-3)[..., None]; A = A*(1-s[..., 3:]/255*k)+s[..., :3]*k
    # desenfoque por velocidad (obturador de medio cuadro) y por distancia, solo al fondo
    n = CAM[min(i+1, len(CAM)-1)]; Rn = rot(n['quat']); q = (P-np.array(n['pos']))@Rn; zz = np.maximum(-q[..., 2], .3); fx = np.clip(q[..., 0]/zz*F+W/2-u, -120, 120)*.5; fy = np.clip(-q[..., 1]/zz*F+H/2-v, -120, 120)*.5; fx[z > 5e3] = 0; fy[z > 5e3] = 0; fx = cv2.GaussianBlur(fx.astype(np.float32), (0, 0), 4); fy = cv2.GaussianBlur(fy.astype(np.float32), (0, 0), 4)
    A = A.astype(np.float32); B = sum(cv2.remap(A, (u-.5+fx*t).astype(np.float32), (v-.5+fy*t).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) for t in np.linspace(-.5, .5, 21))/21
    le = np.clip((z-16)/60, 0, 1)**.7*.9; ce = np.clip((4.3-z)/1.5, 0, 1); k = cv2.GaussianBlur(np.maximum(le, ce).astype(np.float32), (0, 0), 3)[..., None]; B = B*(1-k)+cv2.GaussianBlur(B, (0, 0), 3.2)*k
    for q in sorted(V, key=lambda q: -q['zv']):
        B = pinta(B, z, q['l'], q['cel'], q['esc'], q['giro'], q['x'], q['y'], q['zv'], np.array([.84, .93, 1.02], np.float32)); B = agua(B, R, o, q['s'], q['X'], q['tro'], 3 if q['id'] == 'col' else 11)
    br = cv2.GaussianBlur(np.clip(B-205, 0, 50), (0, 0), 22); B = B+br*.8; r = np.hypot((u/W-.5)*1.0, (v/H-.5)*.9); B *= (1-.32*np.clip(r-.25, 0, 1))[..., None]; return np.clip(B, 0, 255).astype(np.uint8), hu, V
if __name__ == '__main__':
    for i in range(I0, I1, PASO):
        B, hu, V = corre(i); cv2.imwrite(SAL+'/%04d.jpg' % i, B, [cv2.IMWRITE_JPEG_QUALITY, 95]); print(i, CAM[i]['s'], 'hueco %.1f%%' % (hu*100), [(q['id'], round(q['yaw'], 1), round(q['zv'], 1)) for q in V], flush=True)
