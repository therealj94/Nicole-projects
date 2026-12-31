"""Partes que comparten los vehículos: llantas, resortes, faros, rines, tornillos, conductor ya posado."""
from taller import *
from posa import Glb
TMP = os.environ.get('TMP3D', '/tmp')
def pintura(n, c, **k): return mat(n, c, **{**dict(rug=.30, var=.07, mugre=.75, polvo=.50, gasto=.5, relieve=.03, fino=90., cgasto=(104, 84, 74)), **k})
def basicos():
    """materiales de siempre"""
    mat('hule', (34, 33, 33), rug=.82, var=.16, mugre=.35, polvo=.34, relieve=.35, fino=70., oc=.7); mat('acero', (128, 126, 122), rug=.42, met=.9, var=.2, mugre=.8, polvo=.35, gasto=.4, cgasto=(120, 74, 44), relieve=.15); mat('hierro', (50, 47, 45), rug=.55, met=.55, var=.2, mugre=.7, polvo=.5, gasto=.6, cgasto=(116, 70, 42), relieve=.25)
    mat('cromo', (205, 203, 198), rug=.16, met=1., var=.05, mugre=.6, polvo=.2); mat('negro', (30, 29, 30), rug=.5, var=.12, mugre=.5, polvo=.4, gasto=.35, cgasto=(110, 106, 100), relieve=.1); mat('rin', (150, 148, 143), rug=.36, met=.85, var=.12, mugre=.9, polvo=.45, gasto=.35, cgasto=(95, 80, 66))
    mat('rojo_luz', (214, 22, 14), rug=.14, var=.03, mugre=.3, polvo=.05, oc=.2, extra=lentes((226, 26, 14))); mat('ambar', (255, 128, 10), rug=.14, var=.03, mugre=.3, polvo=.05, oc=.2, extra=lentes((255, 132, 14))); mat('claro', (255, 246, 222), rug=.08, var=.02, mugre=.25, polvo=.05, oc=.2, extra=lentes((255, 246, 224)))
def lentes(c):
    def f(N, co):
        w = N.n('ShaderNodeTexWave', {'Scale': 26., 'Vector': co}, wave_type='BANDS', bands_direction='X').outputs[1]; z = N.n('ShaderNodeTexWave', {'Scale': 26., 'Vector': co}, wave_type='BANDS', bands_direction='Z').outputs[1]; h = N.ma('MULTIPLY', N.ma('ADD', w, z), .5); return N.mez(h, (*[x*.62 for x in lin(c)], 1), (*lin(c), 1)), h
    return f
def cuero(n, c, **k):
    """vinilo con grano y brillo de uso"""
    return mat(n, c, **{**dict(rug=.48, var=.16, mugre=.7, polvo=.22, gasto=.25, cgasto=tuple(min(255, x*1.9+26) for x in c), relieve=.45, fino=130., bisel=.02), **k})
def rueda(M, nodo, c, r=.33, w=.24, rin='rin', rr=.56, tacos=15, k=22, lado=1, radios=5, hule='hule', peso=1.):
    """llanta de tacos con rin; el eje es X. lado: hacia dónde mira la cara (0: moto, las dos)"""
    c = V(*c); R = r; q = w/2; ri = R*rr
    pf = [(ri-.012, -q*.70), (ri+.012, -q*.86), (R*.76, -q*1.02), (R*.90, -q*.94), (R*.945, -q*.66), (R*.955, 0), (R*.945, q*.66), (R*.90, q*.94), (R*.76, q*1.02), (ri+.012, q*.86), (ri-.012, q*.70)]
    M.add(nodo, torno(pf, c, (1, 0, 0), k), hule, peso=peso, duro=60)
    P = []; F = []                                                       # tacos en dos hileras cruzadas que doblan al costado
    for i in range(tacos):
        for s in (-1, 1):
            a = 2*pi*(i+(.5 if s > 0 else 0))/tacos; e = 2*pi/tacos*.30; b = len(P)
            for rd, x0, x1, g in ((R*.93, -.10, 1.02, 1.12), (R*1.0, -.04, .84, .86)):
                for x, t in ((x0, -e*g), (x1, -e*g*.8), (x1, e*g*.8), (x0, e*g)): t2 = a+t+.10*x*s; rr_ = rd*(1-.075*max(0, x-.4)); P.append(c+V(s*x*q, rr_*np.cos(t2), rr_*np.sin(t2)))
            P += [c+V(s*q*1.07, R*.78*np.cos(a+.1*s-e*.5), R*.78*np.sin(a+.1*s-e*.5)), c+V(s*q*1.07, R*.78*np.cos(a+.1*s+e*.5), R*.78*np.sin(a+.1*s+e*.5))]
            for t in ((4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7), (5, 8, 9), (5, 9, 6), (1, 8, 5), (2, 6, 9)): F.append([b+x for x in (t if s > 0 else t[::-1])])
    P = np.array(P); F = np.array(F); fc = P[F].mean(1)-c; n = np.cross(P[F[:, 1]]-P[F[:, 0]], P[F[:, 2]]-P[F[:, 0]]); rad = fc*V(0, 1, 1); 
    if np.einsum('ij,ij->', n[::12], rad[::12]) < 0: F = F[:, ::-1]
    M.add(nodo, (P, F), hule, peso=peso, duro=25, cierra=False)
    for s in ((lado,) if lado else (1, -1)):
        x = V(s, 0, 0); M.add(nodo, torno([(0, q*.52), (ri*.22, q*.52), (ri*.27, q*.44), (ri*.36, q*.40), (ri*.80, q*.10), (ri*.90, q*.16), (ri*.93, q*.70), (ri*1.03, q*.86), (ri*1.03, q*.74)], c, x, k), rin, peso=peso*1.1, cierra=False)
        for i in range(radios): a = 2*pi*i/radios; d = V(0, np.cos(a), np.sin(a)); M.add(nodo, torno([(.0, q*.56), (.012, q*.55), (.014, q*.38)], c+d*ri*.29, x, 6), 'cromo', peso=.8, cierra=False); M.add(nodo, tubo([c+x*q*.46+d*ri*.36, c+x*q*.24+d*ri*.86], [(.030, .016), (.040, .016)], 6), rin, peso=.8)
        M.add(nodo, torno([(0, q*.66), (.03, q*.64), (.036, q*.50)], c, x, 10), 'negro', cierra=False)
    if lado: M.add(nodo, torno([(0, q*.2), (ri*.9, q*.2), (ri*.96, q*.8), (ri*1.03, q*.8)], c, (-lado, 0, 0), k), 'hierro', peso=.6, cierra=False)
def resorte(M, nodo, a, b, r=.045, vueltas=5, g=.010, m='rojo_res'):
    a, b = V(*a), V(*b); e = nrm(b-a); u = nrm(np.cross(e, (1, .1, 0))); w = np.cross(e, u); n = vueltas*7+1; t = np.linspace(0, 1, n); M.add(nodo, tubo([a+(b-a)*(.12+.76*x)+r*(u*np.cos(2*pi*vueltas*x)+w*np.sin(2*pi*vueltas*x)) for x in t], g, 4), m, peso=.6); M.add(nodo, tubo([a, a+(b-a)*.55], .016, 6), 'acero', peso=.6); M.add(nodo, tubo([a+(b-a)*.5, b], .024, 6), 'negro', peso=.6)
    for p, s in ((a+(b-a)*.12, 1), (a+(b-a)*.88, -1)): M.add(nodo, torno([(0, -.008), (r*1.25, -.008), (r*1.25, .008), (0, .008)], p, e, 10), 'negro', peso=.6)
def tornillos(M, nodo, ps, eje, r=.012, m='acero'):
    for p in ps: M.add(nodo, torno([(r, 0), (r*.9, r*.55), (0, r*.65)], p, eje, 6), m, peso=.7, cierra=False)
def persiana(M, nodo, c, w, h, n, U, W, N, m):
    """rejillas prensadas: escalones en cuña"""
    c, U, W, N = V(*c), V(*U), V(*W), V(*N)
    for i in range(n):
        y = (i-(n-1)/2)*h/n; p = []; s = h/n*.36
        for x, k in ((-w/2, .0), (-w/2+.02, 1.), (w/2-.02, 1.), (w/2, .0)): p.append([c+U*x+W*(y+s), c+U*x+W*(y-s*.2)+N*.020*k, c+U*x+W*(y-s)+N*.017*k, c+U*x+W*(y-s)])
        M.add(nodo, rejilla(p), m, peso=1.2, cierra=False, duro=30, hacia=N)
def conductor(ruta, clip, t, O, esc, cabeza, region, tex_i, ajuste={}, fuera=(), razon=.5):
    """malla del personaje ya sentado, reducida, con sus UV metidos en la región que toque del atlas -> {'piloto': Mesh, 'cabeza': Mesh}. region: {material: (u0,v0,u1,v1)}"""
    G = Glb(ruta); O = V(*O); R = {}
    for parte in ('piloto', 'cabeza'):
        M = Mesh(); M.c = []
        for o in G.posa(clip, t, ajuste):
            en = np.isin(o['hueso'], cabeza); fm = en[o['f']].sum(1) >= 2; s = fm if parte == 'cabeza' else ~fm; f = o['f'][s]; ff = np.isin(o['hueso'][f], fuera).any(1) if len(fuera) else np.zeros(len(f), bool); f = f[~ff]
            if not len(f): continue
            u, i = np.unique(f, return_inverse=True); a = region[o['mat']]; uv = np.array([a[0], a[1]])+o['uv'][u]*[a[2]-a[0], a[3]-a[1]]; v, uv, c, f2, n = menos(o['v'][u], uv, o['c'][u], i.reshape(-1, 3), o['n'][u], razon); M.add(v*esc+O, uv, f2, parte, n=n); M.c += list(c)
        R[parte] = M
    return R, [G.imagen(i) for i in tex_i]
def menos(v, uv, c, f, n, razon):
    """reduce triángulos cuidando uv y color"""
    if razon >= .99 or len(f) < 60: return v, uv, c, f, n
    k, iv = np.unique(np.concatenate([v.round(5), n.round(1)], 1), axis=0, return_inverse=True); iv = iv.ravel(); fi = np.zeros(len(k), int); fi[iv] = np.arange(len(v)); f2 = iv[f]; ok = (f2[:, 0] != f2[:, 1]) & (f2[:, 1] != f2[:, 2]) & (f2[:, 0] != f2[:, 2]); f, f2 = f[ok], f2[ok]
    me = bpy.data.meshes.new('p'); me.from_pydata(v[fi].tolist(), [], f2.tolist()); L = me.uv_layers.new(name='u'); C = me.color_attributes.new('c', 'FLOAT_COLOR', 'CORNER'); lo = f.ravel()
    L.data.foreach_set('uv', uv[lo].ravel()); C.data.foreach_set('color', np.concatenate([c[lo], np.ones((len(lo), 1))], 1).ravel()); me.validate(clean_customdata=False)
    for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new('p', me); bpy.context.scene.collection.objects.link(ob); m = ob.modifiers.new('d', 'DECIMATE'); m.ratio = razon; m.use_collapse_triangulate = True; dg = bpy.context.evaluated_depsgraph_get(); e = ob.evaluated_get(dg).to_mesh(); nl = len(e.loops); vi = np.empty(nl, int); e.loops.foreach_get('vertex_index', vi); co = np.empty(len(e.vertices)*3); e.vertices.foreach_get('co', co); co = co.reshape(-1, 3); nn = np.empty(nl*3); e.corner_normals.foreach_get('vector', nn); u = np.empty(nl*2); e.uv_layers['u'].data.foreach_get('uv', u); cc = np.empty(nl*4); e.color_attributes['c'].data.foreach_get('color', cc)
    X = np.concatenate([co[vi], nn.reshape(-1, 3).round(2), u.reshape(-1, 2).round(6), cc.reshape(-1, 4)[:, :3].round(3)], 1); q, iv = np.unique(X, axis=0, return_inverse=True); bpy.data.objects.remove(ob); return q[:, :3], q[:, 6:8], q[:, 8:11], iv.reshape(-1, 3), nrm(q[:, 3:6])
def ruta_glb(n): return os.path.join(TMP, n+'.plano.glb')
def remap(m, uvf): m.uv = list(uvf(np.array(m.uv))); return m
def publica(nom, M, mats=None, pil=None, extras=(), W=2048, H=1360, texs=None, lod=None, pleno=None, sube=0., calidad=(74, 58, 70), sinlod=(), muestras=16, orden=None, ruedas={}, nota=''):
    """hornea, arma el atlas (abajo van las texturas del conductor) y escribe nivel completo y _lod1. ruedas: {nodo nuevo: (nodo modelo, espejo)} con el pivote en M.piv"""
    import json
    cor = getattr(M, 'corr', {})
    for q in M.p: q['v'] = q['v']+cor.get(q['n'], 0)+V(0, sube, 0)
    M.piv = {k: v+V(0, sube, 0) for k, v in M.piv.items()}
    M.arma(); M.uv(); R = M.hornea(W, H, muestras); A = {k: np.zeros((W, W, 3), np.uint8)+np.array(c, np.uint8) for k, c in (('color', (128,)*3), ('normal', (128, 128, 255)), ('orm', (255, 200, 0)))}
    for k in A: A[k][:H] = R[k]
    for (x, y, w, h), ims in (texs or {}).items():
        for k, im in zip(('color', 'normal', 'orm'), ims): A[k][y:y+h, x:x+w] = np.array(im.convert('RGB').resize((w, h), Image.LANCZOS))
    np.savez_compressed(os.path.join(TMP, nom+'_atlas.npz'), **A); sc = H/W; uvf = lambda u: u*[1, sc]; res = {}
    for niv, mall, lados in ((nom, {k: remap(m, uvf) for k, m in M.reduce(pleno).items()} if pleno else M.saca(uvf=uvf), (W, W//2, W//4)), (nom+'_lod1', {k: remap(m, uvf) for k, m in M.reduce(lod or .3).items()}, (W//2, W//4, W//4))):
        es1 = niv.endswith('_lod1'); parts = []; pad = dict(M.pad)
        for n, d in cor.items(): mall[n].v = list(np.array(mall[n].v)-d)
        if es1 and 'piloto' in mall and not pil:                       # rival: cuerpo y piloto en una sola malla
            a, b = mall['cuerpo'], mall.pop('piloto'); q = Mesh()
            for m in (a, b): q.add(np.array(m.v), np.array(m.uv), np.array(m.f), 'cuerpo', n=np.array(m.n))
            mall['cuerpo'] = q
        for n in (orden or list(mall)):
            if n in mall: m = mall[n]; parts.append((n, m, 0, M.piv.get(n, V(0, 0, 0))))
        for n, (b, esp) in ruedas.items(): m = mall[b]; q = Mesh(); s = V(-1, 1, 1) if esp else V(1, 1, 1); d = M.piv[n]-M.piv[b]*s; q.add(np.array(m.v)*s+d, m.uv, np.array(m.f)[:, ::-1] if esp else m.f, n, n=np.array(m.n)*s); parts.append((n, q, 0, M.piv[n]))
        for n, m in ((pil[1] if es1 else pil[0]) if pil else {}).items(): parts.append((n, m, 0, M.piv.get(n, V(0, 0, 0))))
        for e in extras:
            if not es1 or e[0] not in sinlod: parts.append(e)
        ims = [img(A['color'], calidad[0], (lados[0],)*2), img(A['normal'], calidad[1], (lados[1],)*2), img(A['orm'], calidad[2], (lados[2],)*2)]; ns_ = [p[0] for p in parts]; pad = {k: v if v in ns_ else 'cuerpo' for k, v in pad.items() if k in ns_}
        res[niv] = glb(os.path.join(TMP, niv+'.glb'), parts, ims, mats=mats or [material(nom)], padres=pad or None); res[niv]['nodos'] = {p[0]: len(p[1].f) for p in parts}; print(niv, res[niv])
    json.dump(res, open(os.path.join(TMP, nom+'.json'), 'w')); return res
