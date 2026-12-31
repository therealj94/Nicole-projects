"""Objetos de la carrera: caja sorpresa, llanta que rueda, cáscara de plátano, lodo, cohete, jícara y bocina. 1.6 m de alto; la llanta tiene el origen en su centro y el eje en X."""
from partes import *
from sheets import Hojas, parejo, pp
from PIL import ImageDraw, ImageFont, ImageFilter
SRC = os.path.join(TMP, 'src'); H = Hojas(A=SRC+'/matA.jpg', B=SRC+'/matB.jpg'); sel = os.environ.get('SOLO', '').split(',') if os.environ.get('SOLO') else None
def g(n, a): p = os.path.join(TMP, 'ob_'+n+'.png'); (a if isinstance(a, Image.Image) else Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))).save(p); return p
def gir(prof, c=(0, 0, 0), eje=(0, 1, 0), k=24, ru=1.):
    """torno con uv 0..1: u alrededor, v de arriba (0) a abajo (1)"""
    v, f, _ = torno(prof, c, eje, k); m = len(prof); y = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(prof), axis=0).T))]; return (v, f), np.stack([np.tile(np.linspace(0, ru, k+1), m), np.repeat(y/y[-1], k+1)], 1)
def caja_():
    M = Modelo(); M.nodo('obj_caja'); n = 'obj_caja'; a = H('A', 3, 1, w=700); im = Image.fromarray(np.clip(a*V(1.05, 1.12, 1.1), 0, 255).astype(np.uint8)); m = Image.new('L', (700, 700), 0); d = ImageDraw.Draw(m); fo = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 560); d.text((350, 340), '?', 255, font=fo, anchor='mm'); r = np.random.default_rng(3); q = np.array(m.filter(ImageFilter.GaussianBlur(3))).astype(float)/255; l = a.mean(-1); gr = np.clip((l-np.percentile(l, 12))/30, 0, 1); q *= .25+.75*gr; s = np.array(m.filter(ImageFilter.GaussianBlur(14)))/255.; b = np.array(im).astype(float)*(1-.45*s[..., None]); b = b*(1-q[..., None])+V(255, 206, 62)*q[..., None]*(.75+.25*l[..., None]/l.mean())
    mat('panel', img=g('panel', b), rug=.55, relieve=.5, var=.04, mugre=.8, polvo=.1); mat('tabla', img=g('tabla', H('A', 1, 0)*V(1.0, .86, .70)), rug=.7, relieve=.6, var=.12, mugre=.8, polvo=.1, gasto=.3, cgasto=(222, 186, 138)); mat('cinta', img=g('cinta', H('B', 1, 1)*V(1.15, 1, 1)), rug=.8, relieve=.5, polvo=0); L = .74; C = V(0, .74, 0)
    for ej in (0, 1, 2):
        for s in (-1, 1):
            N = np.eye(3)[ej]*s; U = V(0, 0, -s) if ej == 0 else V(s, 0, 0) if ej == 2 else V(1, 0, 0); W = V(0, 1, 0) if ej != 1 else V(0, 0, -s); k = L-.055; P = np.array([[C+N*k+U*x*L*.96+W*y*L*.96 for x in (-1, 0, 1)] for y in (1, 0, -1)]); v, f, _ = rejilla(P); M.add(n, (v, f), 'panel', uv=np.array([(x, y) for y in (0, .5, 1) for x in (0, .5, 1)]), cierra=False, hacia=N, peso=1.3)
            for q_, (A, B) in enumerate(((U, W), (W, U))):
                for t in (-1, 1):
                    le = L*2 if q_ == 0 else L*2-.36; c = C+N*(L-.03)+B*t*(L-.095); sz = np.abs(A)*le+np.abs(B)*.19+np.abs(N)*.07; v, f = caja(c, sz, b=.016); T_ = v; u = (T_-c)@A/le+.5; w = (T_-c)@B/.19+.5; M.add(n, (v, f), 'tabla', uv=np.stack([.05+.9*u, .02+.21*np.clip(w, 0, 1)+.25*(ej+q_ & 3)], 1), duro=30); 
                    if q_ == 0: tornillos(M, n, [c+N*.036+A*e for e in (-L+.095, L-.095)], N, .024)
    lazo = [[C+V(x, y+L, z) for z in (-.13, 0, .13)] for x, y in ((-.77, -.02), (-.74, .035), (0, .05), (.74, .035), (.77, -.02))]; v, f = concha(lazo, .02)[:2]; M.add(n, (v, f), 'cinta', uv=np.stack([v[:, 2]*3+.5, v[:, 0]*.9], 1), hacia=(0, 1, 0), cierra=False)
    for s in (-1, 1):                                                   # moño
        for (dx, dz) in ((1, .35), (.35, 1)):
            P = suaviza([C+V(0, L+.05, 0), C+V(s*dx*.24, L+.26, s*dz*.24), C+V(s*dx*.46, L+.22, s*dz*.46), C+V(s*dx*.40, L+.07, s*dz*.40), C+V(0, L+.05, 0)], 13); w = nrm(V(-dz, 0, dx)); W_ = np.array([[p+w*q*(.05+.075*np.sin(pi*i/12)) for q in (-1, 0, 1)] for i, p in enumerate(P)]); v, f = concha(W_, .012)[:2]; M.add(n, (v, f), 'cinta', uv=np.stack([(v-P.mean(0))@w*3+.5, np.repeat(np.linspace(0, .7, 13), 3).tolist()*(len(v)//39)], 1) if len(v) % 39 == 0 else np.stack([(v@w)*3+.5, v[:, 1]*2], 1))
    M.add(n, torno([(0, .09), (.05, .085), (.075, .045), (.05, .0), (0, 0)], C+V(0, L+.03, 0), (0, 1, 0), 10), 'cinta', uv=None); return M, n
def llanta_():
    M = Modelo(); n = 'obj_llanta'; M.nodo(n); rueda(M, n, (0, 0, 0), r=.8, w=.60, rr=.56, tacos=15, k=26, lado=0, radios=6); return M, n
def platano_():
    M = Modelo(); n = 'obj_platano'; M.nodo(n); a = parejo(H('A', 1, 2, m=60), 80); mat('cascara', img=g('casc', a*V(1.06, 1.04, .9)), rug=.5, relieve=.35, var=.1, mugre=.5, polvo=.25); mat('pulpa', (246, 226, 164), rug=.7, relieve=.5, fino=30, var=.14, mugre=.5, polvo=.2); mat('tallo', (92, 70, 30), rug=.8, relieve=.5, var=.3)
    for i in range(5):
        a_ = 2*pi*i/5+.35; d = V(np.cos(a_), 0, np.sin(a_)); w = V(-d[2], 0, d[0]); q = 1+.12*np.sin(i*2.3); P = suaviza([(0, 1.02, .0), (.17, 1.0, 0), (.42, .70, 0), (.62, .28, 0), (.85, .07, 0), (1.12*q, .10+.06*(i % 2), 0), (1.36*q, .07+.20*(i % 2), 0)], 12); G = []
        for j, p in enumerate(P):
            t = j/11; an = [.10, .17, .25, .30, .31, .30, .28, .25, .21, .16, .10, .035][j]; T_ = nrm(P[min(j+1, 11)]-P[max(j-1, 0)]); up = V(-T_[1], T_[0], 0); up = up if up[1] > 0 or j < 4 else -up; G.append([d*(p[0]+up[0]*cu)+V(0, max(p[1]+up[1]*cu, .018), 0)+w*an*x for x, cu in ((-1, .06*(j > 2)), (-.55, .015), (0, 0), (.55, .015), (1, .06*(j > 2)))])
        G = np.array(G); v, f, _ = rejilla(G); uv = np.stack([np.tile(np.linspace(0, 1, 5), 12), np.repeat(np.linspace(.05, .98, 12), 5)], 1); nn = kit.normals(v, f); ar = 1 if (nn@V(0, 1, 0)).sum() > 0 else -1; v2 = v-nn*ar*.022; v2[:, 1] = np.maximum(v2[:, 1], .004); M.add(n, (v, f), 'cascara', uv=uv, cierra=False, hacia=(d+V(0, 1.2, 0)), duro=70); M.add(n, (v2, f[:, ::-1]), 'pulpa', cierra=False, duro=70, peso=.6)
    M.add(n, tubo([(0, .92, 0), (0, 1.15, .0), (.03, 1.38, .02), (.10, 1.60, .05)], [.16, .125, .085, .075], 8, 6), 'cascara', uv=None); M.add(n, torno([(.085, -.03), (.09, .02), (.05, .04), (0, .035)], (.10, 1.58, .05), (.35, 1, .1), 8), 'tallo', cierra=False); return M, n
def lodo_():
    M = Modelo(); n = 'obj_lodo'; M.nodo(n); r = np.random.default_rng(5); mat('lodo', (74, 45, 25), rug=.16, relieve=.5, fino=9., var=.22, mugre=.5, polvo=.0, oc=.5); mat('lodo_seco', (112, 74, 44), rug=.55, relieve=.7, fino=16, var=.25, mugre=.4, polvo=0); k = 64; th = np.linspace(0, 2*pi, k+1); lo = 1+.10*np.sin(3*th+.4)+.09*np.sin(5*th+1.9)+.045*np.sin(8*th)+.02*np.sin(13*th+.7); G = [[V(R*lo[j]*np.cos(t)*(1 if R > 1.2 else .9+.1*R), y+min(R, 1)*(.012*np.sin(5*t+R*7)+.012*np.sin(3*t-R*4))*(R < 1.6), R*lo[j]*np.sin(t)) for j, t in enumerate(th)] for R, y in ((0, .10), (.45, .115), (.9, .085), (1.3, .10), (1.6, .155), (1.78, .15), (1.92, .07), (2.0, .004))]
    M.add(n, rejilla(G[:5]), 'lodo', cierra=False, hacia=(0, 1, 0), duro=80); M.add(n, rejilla(G[4:]), 'lodo', cierra=False, hacia=(0, 1, 0), duro=80, peso=1.1)
    for i in range(9): a, R = r.uniform(0, 2*pi), r.uniform(.2, 1.25); q = r.uniform(.06, .17); M.add(n, torno([(q*1.25, -.01), (q, q*.28), (q*.68, q*.62), (0, q*.78)], (R*np.cos(a), .10, R*np.sin(a)), (0, 1, 0), 10), 'lodo', cierra=False, duro=80)
    for i in range(12): a, R = r.uniform(0, 2*pi), r.uniform(2.2, 2.65); q = r.uniform(.05, .15); M.add(n, torno([(q*1.4, 0), (q, q*.4), (0, q*.6)], (R*np.cos(a), .0, R*np.sin(a)), (0, 1, 0), 8), 'lodo', cierra=False, duro=80)
    return M, n
def cohete_():
    M = Modelo(); n = 'obj_cohete'; M.nodo(n); im = Image.new('RGB', (1024, 512), (206, 30, 26)); d = ImageDraw.Draw(im)
    for y, h, c in ((0, 46, (246, 196, 44)), (466, 46, (246, 196, 44)), (60, 12, (250, 240, 214)), (440, 12, (250, 240, 214))): d.rectangle([0, y, 1024, y+h], fill=c)
    for i in range(16): x = i*64+32; c = [(246, 196, 44), (36, 130, 190), (250, 240, 214), (60, 160, 84)][i % 4]; d.polygon([(x, 110), (x+26, 256), (x, 402), (x-26, 256)], fill=c); d.polygon([(x, 170), (x+12, 256), (x, 342), (x-12, 256)], fill=(206, 30, 26))
    for i in range(32): d.polygon([(i*32, 46), (i*32+32, 46), (i*32+16, 60)], fill=(36, 130, 190)); d.polygon([(i*32, 466), (i*32+32, 466), (i*32+16, 452)], fill=(36, 130, 190))
    mat('papel', img=g('papel', im), rug=.55, relieve=.35, fino=50, var=.10, mugre=.55, polvo=.12, gasto=.35, cgasto=(232, 214, 184)); mat('punta', (246, 186, 34), rug=.45, relieve=.3, var=.1, polvo=.05, gasto=.4, cgasto=(240, 226, 196)); mat('azul', (26, 104, 172), rug=.5, relieve=.2, var=.1, polvo=.1, gasto=.5, cgasto=(220, 210, 190)); mat('mecate', img=g('mec', H('B', 2, 1)), rug=.9, relieve=.8, polvo=0); mat('palo', img=g('palo', H('A', 1, 0)*V(1, .9, .75)), rug=.8, relieve=.4, polvo=.1)
    vf, uv = gir([(.235, 1.10), (.25, 1.06), (.25, .36), (.235, .32)], k=24, ru=1.); M.add(n, vf, 'papel', uv=uv, cierra=False, hacia=None, peso=1.3); vf, uv = gir([(.0, 1.62), (.05, 1.56), (.15, 1.36), (.25, 1.16), (.31, 1.09), (.30, 1.06), (.235, 1.07)], k=24); M.add(n, vf, 'punta', uv=uv, cierra=False)
    for y in (1.02, .42): M.add(n, tubo([V(.258*np.cos(a), y+.0, .258*np.sin(a)) for a in np.linspace(0, 2*pi, 21)], .022, 6), 'mecate', cierra=False)
    for i in range(4): a = pi/4+i*pi/2; d_ = V(np.cos(a), 0, np.sin(a)); M.add(n, placa([(.22, .74), (.44, .36), (.50, .04), (.36, .0), (.235, .30)], .035, (0, 0, 0), d_, (0, 1, 0), .008), 'azul')
    M.add(n, torno([(.235, .33), (.19, .30), (.12, .30), (.15, .17), (.20, .10), (.17, .11), (.09, .30), (0, .30)], (0, 0, 0), (0, 1, 0), 18), 'hierro', cierra=False); M.add(n, tubo([(0, .3, 0), (.02, .16, .03), (-.03, .07, .10), (.02, .03, .20)], .018, 5, 9), 'mecate'); return M, n
def jicara_():
    M = Modelo(); n = 'obj_jicara'; M.nodo(n); im = Image.new('L', (2048, 1024), 0); d = ImageDraw.Draw(im)
    for y in (150, 178, 846, 874): d.rectangle([0, y, 2048, y+10], fill=255)
    for i in range(32): x = i*64; d.polygon([(x, 250), (x+32, 192), (x+64, 250), (x+64, 268), (x+32, 212), (x, 268)], fill=255); d.polygon([(x+20, 258), (x+32, 234), (x+44, 258)], fill=255); d.polygon([(x, 780), (x+32, 836), (x+64, 780), (x+64, 762), (x+32, 818), (x, 762)], fill=255)
    for i in range(8):
        x, y = i*256+128, 515
        if i % 2:                                                      # flor tallada
            for a in np.linspace(0, 2*pi, 9)[:-1]:
                p = [(x+r*np.cos(a+o)*1., y+r*np.sin(a+o)*1.25) for r, o in ((26, 0), (64, -.26), (102, 0), (64, .26))]; d.polygon(p, fill=255); p = [(x+r*np.cos(a+o), y+r*np.sin(a+o)*1.25) for r, o in ((48, 0), (64, -.11), (84, 0), (64, .11))]; d.polygon(p, fill=0)
            d.ellipse([x-17, y-21, x+17, y+21], fill=255)
        else:                                                          # guacamaya posada, de perfil
            e = 4; b = Image.new('L', (220*e, 420*e), 0); q = ImageDraw.Draw(b); S = lambda P: [(int(a*e), int(c*e)) for a, c in P]; q.ellipse(S([(56, 18), (142, 104)]), fill=255); q.polygon(S([(70, 40), (34, 48), (20, 78), (32, 104), (46, 84), (72, 92)]), fill=255); q.polygon(S([(64, 80), (140, 70), (168, 130), (172, 200), (150, 256), (104, 262), (72, 200), (60, 130)]), fill=255); q.polygon(S([(112, 250), (152, 246), (176, 400), (156, 412)]), fill=255); q.polygon(S([(96, 252), (118, 256), (146, 398), (128, 392)]), fill=255); q.ellipse(S([(76, 42), (100, 66)]), fill=0); q.ellipse(S([(84, 49), (94, 59)]), fill=255); q.line(S([(48, 80), (70, 76)]), fill=0, width=5*e)
            for z in range(3): q.arc(S([(92-z*2, 104+z*34), (170, 190+z*34)]), 100, 250, fill=0, width=6*e)
            q.line(S([(40, 268), (190, 268)]), fill=255, width=12*e); b = b.resize((176, 336), Image.LANCZOS); im.paste(255, (x-88, y-172), b)
    t = np.array(im.filter(ImageFilter.GaussianBlur(1.6))).astype(float)/255; r = np.random.default_rng(1); no = cv2_ruido(r, 1024, 2048); b = V(92, 44, 18)*(1+.35*no[..., None]); b[:140] *= .86; c = V(226, 182, 120)*(1+.18*no[..., None]); t = np.clip(t*(1+.12*no), 0, 1); a = b*(1-t[..., None])+c*t[..., None]
    mat('jicara', img=g('jic', a), rug=.32, relieve=.0, var=.08, mugre=.4, polvo=.06, gasto=.0); mat('jic_in', (214, 168, 108), rug=.75, relieve=.5, fino=25, var=.16, mugre=.8, polvo=0); mat('mecate', img=g('mec', H('B', 2, 1)), rug=.9, relieve=.8, polvo=0)
    ov = [(.50, 1.52), (.60, 1.44), (.70, 1.30), (.775, 1.10), (.80, .88), (.775, .64), (.69, .42), (.55, .24), (.36, .12), (.14, .07), (0, .065)]; vf, uv = gir(ov, k=36, ru=1.); M.add(n, vf, 'jicara', uv=uv, cierra=False, peso=1.6, duro=80); M.add(n, torno([(.0, .14), (.36, .20), (.62, .44), (.72, .84), (.66, 1.26), (.46, 1.50), (.50, 1.525)], (0, 0, 0), (0, 1, 0), 30), 'jic_in', cierra=False, peso=.5, duro=80)
    v = np.array(M.p[-1]['v']); M.p[-1]['f'] = M.p[-1]['f'] if (np.cross(v[M.p[-1]['f'][:, 1]]-v[M.p[-1]['f'][:, 0]], v[M.p[-1]['f'][:, 2]]-v[M.p[-1]['f'][:, 0]])*(v[M.p[-1]['f']].mean(1)*V(1, 0, 1))).sum() < 0 else M.p[-1]['f'][:, ::-1]; M.p[-1]['u'] = None
    M.add(n, tubo([V(.485*np.cos(a), 1.53, .485*np.sin(a)) for a in np.linspace(0, 2*pi, 29)], .035, 7), 'mecate', cierra=False); M.add(n, tubo([V(.33*np.cos(a), .05, .33*np.sin(a)) for a in np.linspace(0, 2*pi, 25)], .05, 7), 'mecate', cierra=False); return M, n
def cv2_ruido(r, h, w):
    import cv2; o = np.zeros((h, w))
    for k, a in ((6, .5), (18, .35), (70, .3), (260, .25)): o += a*cv2.resize(r.normal(size=(max(2, k//2), k)), (w, h), interpolation=cv2.INTER_CUBIC)*.6
    return o.clip(-1, 1)
def bocina_():
    M = Modelo(); n = 'obj_bocina'; M.nodo(n); mat('laton', (232, 170, 58), rug=.22, met=.75, var=.10, mugre=.9, polvo=.12, gasto=.35, cgasto=(255, 220, 130), relieve=.04); mat('goma', (178, 28, 24), rug=.42, var=.08, mugre=.7, polvo=.2, relieve=.15); y = 1.02
    M.add(n, torno([(.055, .42), (.062, .20), (.085, -.02), (.14, -.24), (.24, -.44), (.38, -.60), (.52, -.70), (.56, -.715), (.565, -.70), (.54, -.675), (.40, -.57), (.255, -.40), (.15, -.18), (.09, .04), (0, .12)], (0, y, 0), (0, 0, 1), 30), 'laton', cierra=False, duro=70, peso=1.2)
    M.add(n, tubo([V(.553*np.cos(a), y+.553*np.sin(a), -.705) for a in np.linspace(0, 2*pi, 31)], .026, 7), 'laton', cierra=False)
    P = suaviza([(0, y, .38), (0, y, .62), (0, y-.10, .80), (0, y-.32, .84), (0, y-.50, .70), (0, y-.52, .46), (0, y-.44, .28), (0, y-.30, .20)], 22); M.add(n, tubo(P, .055, 9), 'laton')
    M.add(n, torno([(0, 0), (.07, .01), (.085, .06), (.17, .12), (.25, .25), (.265, .38), (.21, .52), (.10, .60), (0, .62)], (0, y-.30, .20), (0, .62, 1), 20), 'goma', cierra=False, duro=80); M.add(n, torno([(.075, -.02), (.095, .0), (.095, .06), (.075, .08)], (0, y-.30, .20), (0, .62, 1), 14), 'laton', cierra=False)
    for z in (.30, .10): M.add(n, torno([(.06, -.025), (.10, -.02), (.10, .02), (.06, .025)], (0, y, z), (0, 0, 1), 14), 'laton', cierra=False)
    for s in (-1, 1): M.add(n, tubo([(0, y-.05, .05), (s*.10, .5, .04), (s*.22, .10, .02), (s*.34, .035, -.02)], [.045, .035, .032, .045], 7, 8), 'hierro')
    M.add(n, tubo([(0, y-.05, .05), (0, .55, .0), (0, .12, -.30), (0, .035, -.42)], [.045, .035, .032, .045], 7, 8), 'hierro'); return M, n
LADO = dict(caja=768, jicara=768)
for nom, fn in dict(caja=caja_, llanta=llanta_, platano=platano_, lodo=lodo_, cohete=cohete_, jicara=jicara_, bocina=bocina_).items():
    if sel and nom not in sel: continue
    limpia(); basicos(); M, n = fn()
    for p in M.p: p['uv'] = np.asarray(p['uv'], float)*V(1, -1)+V(0, 1) if p['uv'] is not None else None
    M.arma(); M.uv(margen=.008); W = 1024; R = M.hornea(W, W, int(os.environ.get('MUESTRAS', 12))); ml = M.saca()[n]; L = LADO.get(nom, 512); print(nom, glb(os.path.join(TMP, 'obj_'+nom+'.glb'), [(n, ml, 0)], [img(R['color'], 80, (L, L)), img(R['normal'], 66, (L*2//3,)*2), img(R['orm'], 66, (256, 256))], mats=[material(nom)]))
