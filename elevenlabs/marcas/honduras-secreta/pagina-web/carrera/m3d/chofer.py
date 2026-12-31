"""Niños al volante: cabeza con su cara de la serie proyectada, casco, ropa, guantes y cinturón. Frente -Z. La cara sale de borrador/img/av_*.webp y de la hoja de Beto."""
from partes import *
from organico import Org
from PIL import ImageDraw, ImageFilter
PW = D+'/../..'; CARAS = dict(dulce=('/borrador/img/av_dulce.webp', .50, .42, .75, .655, .200), kevin=('/borrador/img/av_kevin.webp', .502, .455, .79, .68, .190), camila=('/borrador/img/av_camila.webp', .502, .41, .80, .65, .178), lucia=('/borrador/img/av_lucia.webp', .505, .49, .73, .745, .198), beto=('/ruta/copan/cine/ref/beto.jpg', .500, .70, .484, 1.07, .300))
def org(O, k, vox, tris, suave=1): v, f, _, _ = O.mesh(k, vox, tris, suave); q, i = np.unique(v.round(6), axis=0, return_inverse=True); return q, i.ravel()[f]
def cara(n):
    """material de la piel con la cara proyectada de frente -> (material, color de piel)"""
    r, cx, ey, esc, ch, hw = CARAS[n]; im = Image.open(PW+r).convert('RGB')
    if n == 'beto': w, h = im.size; im = im.crop((int(w*.69), 0, int(w*.90), int(h*.52)))
    W = im.width; a = np.array(im).astype(float); H_ = im.height; yy, xx = np.mgrid[0:H_, 0:W]/W; X = (xx-cx)*esc; Y = (ey-yy)*esc; bot = (ey-ch)*esc; hwm = hw*esc
    p = np.median(np.concatenate([a[(abs(X-s*.082) < .012) & (abs(Y+.052) < .010)] for s in (-1, 1)]), 0); t = np.clip((Y-bot)/(-.02-bot), 0, 1); an = hwm*np.sqrt(np.clip(1-(1-t)**2.3, 0, 1))*np.where(Y > .0, 1-.10*np.clip(Y/.08, 0, 1), 1); al = np.clip((an*.93-abs(X))/.016, 0, 1)*np.clip((Y-bot-.007)/.014, 0, 1)*np.clip((.098-Y)/.012, 0, 1); al = np.array(Image.fromarray((al*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))); lm = a.mean(-1); L = p.mean(); fd = np.clip((abs(X)-.085)/.05, 0, 1)[..., None]*.5; a = a*(1-fd)+(a*np.clip(L/np.maximum(np.array(Image.fromarray(np.clip(lm, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(26))).astype(float), 30), .8, 1.25)[..., None])*fd
    f = os.path.join(TMP, 'cara_'+n+'.png'); Image.fromarray(np.dstack([np.clip(a, 0, 255), al]).astype(np.uint8), 'RGBA').save(f); piel = lin(p)
    def ex(N, co):
        s = N.n('ShaderNodeSeparateXYZ', {0: N.n('ShaderNodeVectorMath', {0: co, 1: tuple(a2b(ORI[n]))}, operation='SUBTRACT').outputs[0]}).outputs; x = N.ma('MULTIPLY_ADD', s[0], -1/esc, cx); y = N.ma('SUBTRACT', 1., N.ma('MULTIPLY', N.ma('MULTIPLY_ADD', s[2], -1/esc, ey), W/H_)); t = N.n('ShaderNodeTexImage', {'Vector': N.n('ShaderNodeCombineXYZ', {0: x, 1: y}).outputs[0]}, extension='EXTEND'); t.image = bpy.data.images.load(f); m = N.ma('MULTIPLY', t.outputs[1], N.rampa(s[1], .035, .075)); return N.mez(m, (*piel, 1), t.outputs[0]), None
    return mat('piel_'+n, rug=.52, var=.03, mugre=.12, polvo=0, relieve=.05, fino=120, oc=.55, extra=ex), tuple(p)
ORI = {}
def marca(H_, dib, base, n):
    """dibujo del casco (atrás)"""
    im = Image.new('RGB', (384, 384), base); d = ImageDraw.Draw(im); dib(d); p = os.path.join(TMP, 'marca_'+n+'.png'); im.filter(ImageFilter.GaussianBlur(.8)).save(p); return p
def casco_(M, nodo, C, n, col, franja, dib=None, visera=False, mentonera=False, R=(.188, .188, .205)):
    """casco abierto: corte sobre las cejas y hasta las mejillas; forro, ribete, franja, respiraderos y barbiquejo"""
    pintura('casco_'+n, col, polvo=.10, mugre=.5, gasto=.12, rug=.22); pintura('franja_'+n, franja, polvo=.08, mugre=.45, gasto=0, rug=.26); cc = C+V(0, .045, .014); R = V(*R); k = 40; az = np.linspace(0, 2*pi, k+1)
    def S(a, ph, o=0.): return cc+(R+o)*V(np.sin(a)*np.sin(ph), np.cos(ph)*(1+.03*np.cos(a)), -np.cos(a)*np.sin(ph)*(1+.06*(np.cos(a) < 0)*abs(np.cos(a))))
    def borde(a): b = abs((a+pi) % (2*pi)-pi); q = np.clip((np.degrees(b)-40)/22, 0, 1); q = q*q*(3-2*q); return np.radians(73+q*52-9*np.clip((np.degrees(b)-120)/60, 0, 1))
    G = [[S(a, borde(a)*t, -.016) for a in az] for t in np.linspace(.0, 1, 12)]; M.add(nodo, concha(G[::-1], .016), 'casco_'+n, duro=60, peso=1.5); ed = np.array([S(a, borde(a), -.004) for a in az]); M.add(nodo, tubo(ed, .0125, 6), 'negro', peso=.8)
    ph = np.linspace(-68, 104, 22); q = [[S(0 if p < 0 else pi, abs(np.radians(p)), .002)+V(x, -abs(x)**2*1.9, 0) for x in (-.040, -.036, 0, .036, .040)] for p in ph]; v, f = concha([r[::-1] for r in q], .005)[:2]; M.add(nodo, (v, f), 'franja_'+n, duro=50, peso=1.4)
    if dib:
        p = marca(None, dib, col, n); mat('marca_'+n, img=p, rug=.26, mugre=.5, polvo=.1, var=.03)
        for s in (-1, 1):
            aa, pp_ = np.linspace(-.42, .42, 7), np.radians(np.linspace(50, 98, 7)); g = [[S(pi+s*1.02+a, t, .0025) for a in aa] for t in pp_]; v, f, _ = rejilla(g); M.add(nodo, (v, f), 'marca_'+n, uv=np.array([(i/6, 1-j/6) for j in range(7) for i in range(7)]), cierra=False, duro=80, peso=2.2, hacia=V(-s*np.sin(1.02), .2, np.cos(1.02)))
    for s in (-1, 1):
        for i in range(2): a, p = s*(.42+.0*i), np.radians(34+i*17); x = S(a, p, -.001); m = nrm(x-cc); u = nrm(np.cross(m, (0, 1, 0))); w = np.cross(u, m); t = np.linspace(0, 2*pi, 12, endpoint=False); M.add(nodo, anillos([[x+m*h+u*.024*g*np.cos(z)+w*.009*g*np.sin(z) for z in t] for g, h in ((1.25, -.004), (1.2, .005), (.85, .004), (.75, -.003))]), 'negro', peso=.8)
        a = s*1.25; x = S(a, borde(a)-.10, -.018); M.add(nodo, tubo([x, C+V(s*.125, -.105, -.045), C+V(s*.06, -.172, -.075), C+V(0, -.187, -.085)], [(.004, .011)]*4, 6, 8), 'negro', peso=.7); b = S(a, borde(a)-.22, .003); M.add(nodo, torno([(.017, -.004), (.016, .004), (0, .006)], b, nrm(b-cc), 10), 'acero', cierra=False)
    if visera:
        g = [[S(a, np.radians(62), .0)+V(0, -.004*r*6-.010*r*r, -1*r*.085*np.cos(a*1.15)) for a in np.linspace(-.85, .85, 13)] for r in (0, .35, .7, 1)]; M.add(nodo, concha(g, .010), 'franja_'+n if visera == 2 else 'casco_'+n, duro=50, peso=1.2)
    if mentonera:
        g = [[S(a, np.radians(f_), .012)+V(0, 0, -.045*np.cos(a)**2) for a in np.linspace(-1.12, 1.12, 17)] for f_ in (103, 109, 119, 127, 131)]; M.add(nodo, concha(g, .022), 'casco_'+n, duro=50, peso=1.3); 
        for s in (-1, 0, 1): x = S(s*.32, np.radians(116), .014)+V(0, 0, -.045*np.cos(s*.32)**2); M.add(nodo, caja(x, (.05, .012, .012), ry(-s*.32), .004), 'negro', peso=.7)
    return S, borde
def lentes_(M, nodo, C, P, z, r=.007):
    """armazón encima de los lentes pintados. P: [(x, y)...] de cada aro en metros"""
    for q in P: q = np.array(q+[q[0]]); M.add(nodo, tubo([C+V(x, y, z(x, y)-.010) for x, y in suaviza(np.c_[q, np.zeros(len(q))], 21)[:, :2]], r, 6), 'negro', peso=.9)
def mano_(M, nodo, p, eje, brazo, mt, e=1.):
    """guante cerrado sobre el volante: eje de la barra, brazo = de dónde llega"""
    a = nrm(V(*eje)); b = nrm(V(*brazo)-a*(V(*brazo)@a)); c = np.cross(a, b); r = .021*e; O = Org(); O.cap('m', p+b*.030*e+c*.004-a*.012*e, p+b*.030*e+c*.004+a*.012*e, .027*e, .027*e)
    for i in range(4):
        o = a*(-.027+.018*i)*e; q = [p+o+r*1.45*(b*np.cos(t)+c*np.sin(t)) for t in (.55, 1.6, 2.75, 3.7)]
        for x, y in zip(q, q[1:]): O.cap('m', x, y, .0115*e, .0105*e, .004)
    q = [p+a*.032*e+b*.022*e-c*.012*e, p+a*.030*e-c*.030*e-b*.004*e, p+a*.012*e-c*.026*e-b*.022*e]
    for x, y in zip(q, q[1:]): O.cap('m', x, y, .012*e, .010*e, .006)
    M.add(nodo, org(O, .008, .0052*e, 620), mt, duro=80, peso=1.1)
def ik2(a, b, l1, l2, polo):
    d = b-a; L = min(np.linalg.norm(d), (l1+l2)*.995); d = nrm(d); x = (l1*l1-l2*l2+L*L)/(2*L); h = math.sqrt(max(l1*l1-x*x, 0)); q = V(*polo); q = nrm(q-d*(q@d)); return a+d*x+q*h, a+d*L
def zapato(M, nodo, t, dir_, mt, suela='claro_s', e=1.):
    d = nrm(V(*dir_)); u = V(0, 1, 0)-d*d[1]; u = nrm(u); x = np.cross(u, d); R = np.stack([x, u, -d], 1); O = Org(); O.cap('z', t+u*(-.005), t+d*.085*e-u*.028*e, .040*e, .034*e).cap('z', t-u*.03*e-d*.012*e, t+d*.10*e-u*.036*e, .033*e, .034*e); M.add(nodo, org(O, .02, .008*e, 420), mt, duro=70); S = [[t+d*(y*e)+x*(w*e)-u*h*e for w, y in ((np.cos(z)*.041, .045+np.sin(z)*.098) for z in np.linspace(0, 2*pi, 18, endpoint=False))] for h in (.050, .072)]; M.add(nodo, anillos(S), suela, peso=.8)
def ninio(M, n, H, manos, pies, ropa, casco=None, e=1., incl=0., gira=0., polo_c=(1, -.6, .5), polo_r=(.35, 1, -.2), eje_m=((1, 0, 0), (1, 0, 0)), cuello=.0, tris=1500, cinto=True, asi=.0):
    """H: cadera. manos y pies: (izquierda, derecha) en metros (x negativa = izquierda). ropa: dict(camisa, manga 'corta'|'larga', pantalon, zapato, guante)"""
    H = V(*H); m_piel, piel = None, None; up = V(0, np.cos(incl), -np.sin(incl)); fr = V(0, -np.sin(incl), -np.cos(incl)); P = lambda x, y, z: H+V(x, 0, 0)*e+up*y*e-fr*z*e; C = P(0, .575, -.035)+V(0, cuello, 0); ORI[n] = C; m_piel, piel = cara(n); mat('piel2_'+n, piel, rug=.55, var=.05, mugre=.2, polvo=0, relieve=.06, fino=110, oc=.6)
    c = 'cam_'+n; mat(c, **{**dict(rug=.9, var=.10, mugre=.45, polvo=.05, relieve=.4, fino=140, oc=.7), **ropa['camisa']}); pa = 'pan_'+n; mat(pa, **{**dict(rug=.9, var=.16, mugre=.5, polvo=.12, relieve=.5, fino=160, oc=.7), **ropa['pantalon']}); mat('zap_'+n, ropa.get('zapato', (60, 58, 60)), rug=.6, var=.1, mugre=.5, polvo=.35, relieve=.2); mat('gua_'+n, ropa.get('guante', (60, 50, 44)), rug=.62, var=.1, mugre=.5, polvo=.1, relieve=.35, fino=90); mat('claro_s', (226, 220, 206), rug=.8, mugre=.7, polvo=.5)
    # torso
    O = Org(); O.cap('t', P(0, .05, 0), P(0, .17, .0), .115*e, .112*e).cap('t', P(-.075, .29, .005), P(.075, .29, .005), .072*e, .072*e).ell('t', P(0, .20, -.012), V(.118, .13, .098)*e).cap('t', P(0, .32, 0), P(0, .375, -.005), .062*e, .050*e, .02)
    for s in (-1, 1): O.cap('t', P(s*.085, .30, .004), P(s*.150, .275, .004), .060*e, .054*e, .03)
    vt, ft = org(O, .045, .0135*e, tris); M.add('piloto', (vt, ft), c, duro=80, peso=1.1); M.add('piloto', tubo([P(.062*np.cos(a), .385, -.004+.058*np.sin(a)) for a in np.linspace(0, 2*pi, 19)], .011*e, 6), c, peso=.8); M.add('piloto', tubo([P(0, .33, 0), P(0, .41, -.01), P(0, .47, -.02)], [.050*e, .046*e, .050*e], 12), 'piel2_'+n, peso=.8)
    # brazos
    for i, s in enumerate((-1, 1)):
        sh = P(s*.158, .275, .002); m = V(*manos[i]); el, wr = ik2(sh, m+nrm(sh-m)*.045*e, .165*e, .165*e, V(s*polo_c[0], polo_c[1], polo_c[2])); d1, d2 = nrm(el-sh), nrm(wr-el); larga = ropa.get('manga') == 'larga'
        if larga: M.add('piloto', tubo([sh-d1*.02*e, sh+d1*.03*e, sh+d1*.09*e, el-d1*.015*e, el+d2*.02*e, el+d2*.075*e, wr-d2*.02*e, wr-d2*.004*e], np.array([.050, .058, .050, .045, .045, .042, .037, .040])*e, 11, 15), c, peso=1., duro=80); M.add('piloto', tubo([wr-d2*.01*e, wr+d2*.012*e], .036*e, 10), c, peso=.6)
        else: M.add('piloto', tubo([sh-d1*.02*e, sh+d1*.03*e, sh+d1*.075*e, sh+d1*.105*e], np.array([.050, .060, .060, .064])*e, 12, 8), c, peso=1., duro=60); M.add('piloto', tubo([sh+d1*.06*e, sh+d1*.11*e, el-d1*.01*e, el+d2*.015*e, el+d2*.07*e, wr, wr+d2*.02*e], np.array([.040, .040, .036, .036, .037, .028, .026])*e, 10, 13), 'piel2_'+n, duro=80)
        mano_(M, 'piloto', m, eje_m[i], sh-m, 'gua_'+n if ropa.get('guante') else 'piel2_'+n, e); M.add('piloto', tubo([wr-d2*.012*e, wr+d2*.028*e], .033*e, 10), 'gua_'+n if ropa.get('guante') else 'piel2_'+n, peso=.7)
        hp = P(s*.070, .03, -.03); f_ = V(*pies[i]); kn, an = ik2(hp, f_, .235*e, .225*e, V(s*polo_r[0], polo_r[1], polo_r[2])); d1, d2 = nrm(kn-hp), nrm(an-kn); corto = ropa.get('pierna') == 'corta'
        if corto: M.add('piloto', tubo([hp-d1*.03*e, hp+d1*.05*e, hp+d1*.14*e, kn-d1*.03*e], np.array([.075, .080, .072, .070])*e, 13, 8), pa, duro=60); M.add('piloto', tubo([kn-d1*.09*e, kn-d1*.02*e, kn+d2*.02*e, kn+d2*.08*e, an], np.array([.046, .048, .046, .046, .032])*e, 10, 11), 'piel2_'+n, duro=80)
        else: M.add('piloto', tubo([hp-d1*.03*e, hp+d1*.05*e, hp+d1*.14*e, kn-d1*.02*e, kn+d2*.025*e, kn+d2*.10*e, an-d2*.02*e, an+d2*.005*e], np.array([.074, .078, .066, .057, .055, .051, .045, .048])*e, 12, 16), pa, duro=80)
        zapato(M, 'piloto', an+d2*.03*e, (s*.08, -.25, -1), 'zap_'+n, e=e)
        if ropa.get('bota'): M.add('piloto', tubo([an-d2*.08*e, an-d2*.02*e, an+d2*.04*e], [.047*e, .043*e, .040*e], 12), 'zap_'+n)
    # cabeza
    O = Org(); q = lambda x, y, z: C+V(x, y, z); O.ell('c', q(0, .045, .012), (.150, .150, .156)).ell('c', q(0, -.035, -.022), (.150, .118, .134)).ell('c', q(0, -.122, -.060), (.070, .052, .066), None, .06)
    for s in (-1, 1): O.ell('c', q(s*.076, -.062, -.098), (.054, .050, .046), None, .03).ell('c', q(s*.062, .002, -.124), (.040, .037, .034), None, .012).ell('c', q(s*.155, -.02, .015), (.018, .042, .030), None, .01)
    O.cap('c', q(0, -.012, -.150), q(0, -.044, -.166), .012, .021, .02); O.cap('c', q(-.040, -.112, -.128), q(.040, -.112, -.128), .016, .016, .02); M.add('cabeza', org(O, .035, .0095, 2600), m_piel, duro=85, peso=2.1); F = O
    def z(x, y):
        t = np.linspace(-.24, 0, 121); p = C+np.stack([np.full(121, x), np.full(121, y), t], 1); d = F.field(p, .035); i = np.argmax(d < 0); return t[i]
    M.piv['piloto'] = H; M.piv['cabeza'] = C+V(0, -.17, .02)
    # cinturón de seguridad
    if cinto:
        O2 = O_ = Org(); mat('cinta', (44, 46, 52), rug=.7, var=.08, mugre=.4, polvo=.1, relieve=.5, fino=200)
        from mathutils.bvhtree import BVHTree
        tr = BVHTree.FromPolygons(vt.tolist(), ft.tolist())
        def toca(o, d): h = tr.ray_cast(Vector(o), Vector(d)); return V(*h[0]) if h[0] is not None else None
        def cinta(P_, w=.020, m='cinta'):
            P_ = suaviza(P_, 16); g = []
            for i, p in enumerate(P_): t = nrm(P_[min(i+1, 15)]-P_[max(i-1, 0)]); c0 = H+up*np.clip((p-H)@up, .1, .30); nn = nrm(p-c0-t*((p-c0)@t)); x = np.cross(t, nn); g.append([p+x*w*k+nn*.007 for k in (-1, 0, 1)])
            v, f = concha(g, .006)[:2]; M.add('piloto', (v, f), m, duro=60, peso=.9)
        for s in (-1, 1):
            L = [P(s*.080, .24, .20+asi)]
            for a in (125, 90, 60, 30): r = np.radians(a); o = P(s*.082, .27, 0); d_ = up*np.sin(r)-fr*(-np.cos(r)); h = toca(o+d_*.4, -d_); L.append(h if h is not None else o+d_*.09)
            for y, x in ((.22, .072), (.13, .045), (.075, .018)): h = toca(P(s*x, y, -.5), -fr*-1); L.append(h if h is not None else P(s*x, y, -.11))
            cinta(L)
        L = []
        for a in np.linspace(-80, 80, 9): r = np.radians(a); d_ = V(np.sin(r), 0, 0)+fr*np.cos(r); o = P(0, .06, 0); h = toca(o+d_*.5, -d_); L.append(h if h is not None else o+d_*.12)
        cinta(L, .018); h = toca(P(0, .072, -.5), -fr*-1); h = P(0, .07, -.12) if h is None else h; M.add('piloto', caja(h+fr*.012, (.055, .045, .018), rx(-incl), .006), 'cromo'); M.add('piloto', caja(h+fr*.022, (.026, .018, .010), rx(-incl), .003), 'rojo_res')
    return C, z
