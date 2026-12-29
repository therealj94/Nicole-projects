"""Objetos de Copán: carreta de naranjas, naranja suelta, rampa de tabla, tronco del río, toldo de mercado y jade."""
from base import *
ID = os.path.basename(OUT).split('.')[0]; rg = np.random.default_rng(12); A = Atlas(512); RIG = None; CL = []; PAD = None; NOTA = ''; EXT = {}; parts = []
def pieza(n, p=(0, 0, 0), mt=0): m = Mesh(); parts.append((n, m, mt, V(*p))); return m
def tabla(m, c, s, R=np.eye(3), uv='tabla', j=0, w='x'):
    """tabla con cantos gastados: caja con uv de una de las cuatro tablas de la foto"""
    k = (j % 4); u0 = .5*((j*7) % 3)/3; caja(m, c, s, A.sub(uv, u0, k*.25+.015, min(u0+.6, 1), k*.25+.225), w, R)
if ID == 'cop_carreta':
    A.put('tabla', tl(2, 0)*V(.92, .80, .66), 0, 0, 256, 256, .82, 1.2); A.put('naranja', seam((lambda t: (t-gaussian_filter(t, (40, 40, 0)))*1.1+V(238, 138, 26))(tl(1, 0)[180:600, 120:540])), 256, 0, 256, 128, .42, 1.6); A.put('goma', plano(26, 26, 27)+ruido(64, 1, 1)[..., None]*4, 256, 128, 64, 64, .85); A.put('fierro', t2(2, 1)*V(.5, .5, .5)+14, 320, 128, 96, 64, .6); A.put('verde', plano(48, 86, 38)+ruido(64, 3, 2)[..., None]*12, 416, 128, 64, 64, .6)
    CB = V(0, .30, .32); parts.append(('cuerpo', Mesh(), 0, CB)); m = pieza('carreta', (0, .3, 0)); L, W_, Y0 = 1.30, .86, .74
    for j in range(5): tabla(m, (-W_/2+.086+.172*j, Y0, 0), (.166, .026, L), j=j)
    for s in (1, -1):
        for h in (0, 1): tabla(m, (s*(W_/2+.012), Y0+.055+.095*h, 0), (.024, .090, L+.05), np.eye(3), j=2+h+s); tabla(m, (0, Y0+.055+.095*h, s*(L/2+.012)), (W_+.05, .090, .024), j=h+1)
        tabla(m, (s*.34, Y0-.055, 0), (.05, .08, L-.05), j=3); tubo(m, [(s*.36, Y0-.06, .52), (s*.36, Y0+.02, .80), (s*.34, Y0+.07, 1.08)], .021, A.sub('tabla', 0, .05, .8, .2), 'x', 7)
        for z in (-.52, .50): tabla(m, (s*.36, .41, z), (.055, .62, .055), j=1) if z < 0 else tabla(m, (s*.36, .38, z), (.055, .66, .055), j=2)
    tubo(m, [(-.35, Y0+.07, 1.07), (.35, Y0+.07, 1.07)], .019, A.sub('tabla', 0, .3, .8, .45), 'x', 7); tubo(m, [(-.60, .33, -.05), (.60, .33, -.05)], .018, A.UV['fierro'], 'x', 6)
    for s in (1, -1): tabla(m, (s*.36, .47, -.05), (.05, .46, .07), j=0)
    for s, n in ((1, 'r'), (-1, 'l')):                    # ruedas de rayos
        c = V(s*.535, .33, -.05); m = pieza('rueda_'+n, c); th = np.linspace(0, 2*pi, 25); tubo(m, [c+V(0, .305*np.cos(t), .305*np.sin(t)) for t in th], .025, A.UV['goma'], 'x', 7, cap=False); tubo(m, [c+V(0, .282*np.cos(t), .282*np.sin(t)) for t in th], .012, A.UV['fierro'], 'x', 5, cap=False); giro(m, [(0, -.045), (.028, -.04), (.028, .04), (0, .045)], c, A.UV['fierro'], 'x', X_, 8)
        for i in range(12): a = 2*pi*i/12; tubo(m, [c+V(.03*(-1)**i, .02*np.cos(a+.5*(-1)**i), .02*np.sin(a+.5*(-1)**i)), c+V(0, .28*np.cos(a), .28*np.sin(a))], .0045, A.UV['fierro'], 'x', 3)
    R_ = .047; pila = []                                   # montón: capas que se van cerrando
    for h in range(6):
        nx, nz = 8-h*1.45, 12-h*2.1
        for i in range(int(nx)):
            for k in range(int(nz)):
                x, z = (i-(int(nx)-1)/2)*.098, (k-(int(nz)-1)/2)*.102
                if h == 0 and 0 < i < int(nx)-1 and 0 < k < int(nz)-1: continue
                if h and 0 < i < int(nx)-1 and 0 < k < int(nz)-1 and h < 3: continue
                pila.append(V(x, Y0+.030+R_+h*.066, z)+V(*rg.normal(0, .007, 3)))
    def naranja(m, c, r=R_):
        q = rg.uniform(0, 360, 2); R = rx(np.radians(q[0])) @ ry(np.radians(q[1])); v, u, f = ball(c, r*rg.uniform(.94, 1.10), 7, 5, (A.UV['naranja'][0], A.UV['naranja'][1], A.UV['naranja'][2], A.UV['naranja'][3]), R); m.add(v, u, f, 'x', n=nrm(v-c))
    alt = sorted(range(len(pila)), key=lambda i: -pila[i][1]-.05*rg.random()); suel = alt[:16]; m = pieza('naranjas', (0, Y0, 0)); G = np.array([[V(np.cos(a)*.37*q, Y0+.03+.36*(1-q**1.5), np.sin(a)*.60*q) for a in np.linspace(0, 2*pi, 17)] for q in (.02, .25, .5, .75, 1)]); v, u, f = grid(G, A.UV['naranja']); f = f if np.cross(v[f[0][1]]-v[f[0][0]], v[f[0][2]]-v[f[0][0]])[1] > 0 else f[:, ::-1]; m.add(v, u, f, 'x')
    for i, c in enumerate(pila):
        if i not in suel: naranja(m, c)
    for j in range(5): c = pila[alt[18+j*3]]; d = nrm(V(*rg.normal(size=3))+V(0, 1.2, 0)); v, u, f = leaf(.09, .022, 4, .1, .15, .8, .3, A.UV['verde']); Rm = np.stack([nrm(np.cross(d, (.3, .2, 1))), np.cross(nrm(np.cross(d, (.3, .2, 1))), d)*-1, d], 1); m.add(v @ Rm.T+c+d*.04, u, f, 'x')
    for j, i in enumerate(suel): naranja(pieza('naranja_%d' % (j+1), pila[i]), pila[i])
    nn = [p[0] for p in parts if p[0] != 'cuerpo']; PAD = {n: 'cuerpo' for n in nn if not n.startswith('naranja_')}
    vel = [V(rg.uniform(-1.6, 1.6), rg.uniform(1.8, 3.6), rg.uniform(-3.4, -1.2)) for _ in suel]
    def vuelca(p):                                         # golpe desde atrás (+Z): salta, cae de lado y riega
        t = p*1.6; P = {'cuerpo': (Q(Rq(Z_, float(kf(p, (0, 0), (.12, -9), (.34, -52), (.50, -84), (.58, -78), (.66, -84), (1, -84)))), Rq(X_, float(kf(p, (0, 0), (.14, 14), (.34, 4), (1, 0))))), V(float(kf(p, (0, 0), (.5, .28), (1, .34))), float(kf(p, (0, 0), (.16, .16), (.34, .18), (.5, .22), (.58, .27), (.66, .22), (1, .22))), float(kf(p, (0, 0), (.4, -.75), (1, -1.0)))))}
        P['naranjas'] = (V(0, 0, 0, 1), V(0, float(kf(p, (0, 0), (.2, 0), (.5, .42), (1, .42))), 0), float(kf(p, (0, 1), (.24, 1), (.46, .02), (1, .02))))
        for n in 'rl': P['rueda_'+n] = Rq(X_, -900*(1-(1-p)**2))
        for j, i in enumerate(suel):
            c = pila[i]; x = vel[j]*V(1, 1, 1); y = c[1]+x[1]*t-4.9*t*t; T0 = (x[1]+np.sqrt(x[1]**2+19.6*(c[1]-R_)))/9.8
            if t > T0: tt = t-T0; y = R_+abs(np.sin(min(tt*9, pi*2)))*.14*np.exp(-tt*4)
            k_ = 1 if t < T0 else (T0+(1-np.exp(-(t-T0)*1.5))/1.5*.7)/t; P['naranja_%d' % (j+1)] = (Q(Rq(X_, -500*t*k_), Rq(Z_, 200*t*x[0]/2)), V(x[0]*t*k_, y-c[1], x[2]*t*k_))
        return P
    CL = [Clip('vuelca', 1.6, vuelca, 30), Clip('tiembla', .6, lambda p: {'cuerpo': (E(1.5*sn(p, 0, 3)*(1-p), 0, 2.5*sn(p, .1, 4)*(1-p)), V(0, 0, 0))}, 30)]; NOTA = 'Agarraderas hacia +Z. vuelca (una vez, 1.6 s): al chocarla, se va de lado y riega 16 naranjas (naranja_1..16); ocultar al terminar o dejarla volcada. tiembla: cuando pasa cerca. Mas naranjas rodando: cop_naranja instanciada.'
elif ID == 'cop_naranja':
    A = Atlas(256); A.put('naranja', seam((lambda t: (t-gaussian_filter(t, (40, 40, 0)))*1.1+V(238, 138, 26))(tl(1, 0)[180:600, 120:540])), 0, 0, 256, 224, .42, 1.6); A.put('cabo', plano(70, 92, 40), 0, 224, 32, 32); m = pieza('naranja'); v, u, f = ball((0, .047, 0), .047, 14, 9, A.UV['naranja']); m.add(v, u, f, 'x', n=nrm(v-V(0, .047, 0))); giro(m, [(.007, 0), (.005, .003), (0, .003)], (0, .0935, 0), A.UV['cabo'], 'x', k=6); NOTA = 'Radio .047 m, origen abajo. Pensada para InstancedMesh.'
elif ID == 'cop_rampa':
    A.put('tabla', tl(2, 0)*V(.92, .88, .82), 0, 0, 512, 400, .80, 1.3); A.put('clavo', plano(70, 48, 38), 0, 400, 32, 32, .5); Lz, Hy = 2.5, .62; an = np.arctan2(Hy, Lz); LL = np.hypot(Lz, Hy); R = rx(an)
    for j in range(5):
        x = -.62+.31*j; dl = rg.uniform(-.05, .05); c = V(x, Hy/2+.012, -Lz/2+dl*.5); m = pieza('tabla_%d' % (j+1), (x, .02, 0)); n = 7; pr = [(-.146, -.018), (-.146, .014), (-.138, .020), (.138, .020), (.146, .014), (.146, -.018), (-.146, -.018)]; k = j % 4; bow = rg.uniform(-.012, .012)
        G = np.array([[c+R @ V(px*(1+.012*np.sin(i*2+j)), py+bow*(1-(2*i/n-1)**2)+.004*np.sin(i*3+j*2), (i/n-.5)*(LL+dl)) for px, py in pr] for i in range(n+1)]); a = A.sub('tabla', 0, k*.25+.02, 1, k*.25+.22); v, _, f = grid(G); f = orient(v, f, G.mean(1)); u = np.array([(a[0]+(a[2]-a[0])*i/n, a[1]+(a[3]-a[1])*q) for i in range(n+1) for q in (0, .06, .1, .9, .94, 1, .5)]); vv = v[f.ravel()]; M_ = normals(v, f); fn = nrm(np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]])); m.add(vv, u[f.ravel()], np.arange(len(vv)).reshape(-1, 3), 'x', n=np.repeat(fn, 3, 0)*.6+M_[f.ravel()]*.4)
        for zc in (-1, 1): e = G[0 if zc < 0 else -1][:6]; f = np.array([(0, i, i+1) for i in range(1, 5)]); nn = np.cross(e[1]-e[0], e[2]-e[0]); f = f if nn[2]*zc > 0 else f[:, ::-1]; m.add(e, [A.sub('tabla', .02, k*.25+.05)[:2]]*6, f, 'x')
        for zz_ in (.10, .52, .93): giro(m, [(.009, 0), (.007, .004), (0, .005)], c+R @ V(rg.uniform(-.06, .06), .021, (.5-zz_)*LL), A.UV['clavo'], 'x', tuple(R @ V(0, 1, 0)), 6)
    m = pieza('burro', (0, 0, -2.1))
    for z, h in ((-2.28, Hy*2.28/Lz-.035), (-1.25, Hy*1.25/Lz-.035)):
        tabla(m, (0, h-.03, z), (1.56, .07, .09), j=1)
        for s in (1, -1): tabla(m, (s*.60, (h-.05)/2, z), (.09, h-.04, .09), j=2)
        if h > .4: tabla(m, (0, .24, z+.05), (1.35, .085, .025), rz(np.radians(9)), j=3)
    def pisa(p): b_ = np.exp(-p*4); return {'tabla_%d' % (j+1): (Rq(X_, 1.6*b_*np.sin(p*22-j*.5)*min(p/.05, 1)), V(0, -.010*b_*abs(np.sin(p*22-j*.5)), 0)) for j in range(5)}
    CL = [Clip('pisa', .8, pisa, 30)]; NOTA = 'Se entra por +Z (y=0 en z=0) y se sale por -Z: altura .62 m a 2.5 m. altura(z) = .248*(-z). Ancho util 1.5 m. pisa: tablas que vibran al pasar.'
elif ID == 'cop_tronco':
    A.put('corteza', np.concatenate([tl(0, 1)[60:-40], tl(0, 1)[60:-40][::-1]], 0)*V(.80, .76, .72), 0, 0, 512, 320, .55, 2.); A.put('corte', tl(1, 1)*V(.78, .72, .66), 0, 320, 160, 160, .6, 1.4); A.put('hoja', plano(70, 96, 40)+ruido(64, 4, 1)[..., None]*12, 160, 320, 64, 64, .6)
    N1, N2 = 17, 14; xs = np.linspace(-1.6, 1.6, N1); nz = gaussian_filter(rg.normal(size=(N1, N2)), (1.2, 1.4), mode=('nearest', 'wrap')); nz /= abs(nz).max(); ry_ = lambda x: .25-.035*(x+1.6)/3.2+.02*np.sin(x*2.3); cy = lambda x: .035*np.sin(x*1.4+.6); m = pieza('tronco')
    G = np.array([[V(x, cy(x)+(ry_(x)+.032*nz[i, j % N2])*np.cos(2*pi*j/N2), .02*np.sin(x*2)+(ry_(x)+.032*nz[i, j % N2])*np.sin(2*pi*j/N2)) for j in range(N2+1)] for i, x in enumerate(xs)]); v, _, f = grid(G); f = orient(v, f, np.array([(x, cy(x), 0) for x in xs])); a = A.UV['corteza']; m.add(v, [(a[0]+(a[2]-a[0])*i/(N1-1), a[1]+(a[3]-a[1])*j/N2) for i in range(N1) for j in range(N2+1)], f, 'x')
    for i, s in ((0, -1), (N1-1, 1)):
        r = G[i][:-1]; c = r.mean(0); r2 = np.array([c+(q-c)*.92+V(s*.012, 0, 0) for q in r]); a = A.UV['corte']; k = len(r); v = np.concatenate([[c+V(s*.006, 0, 0)], r2, r]); u = [((a[0]+a[2])/2, (a[1]+a[3])/2)]+[((a[0]+a[2])/2+(a[2]-a[0])*e*np.sin(2*pi*j/k), (a[1]+a[3])/2-(a[3]-a[1])*e*np.cos(2*pi*j/k)) for e in (.44, .485) for j in range(k)]; f = [(0, 1+j, 1+(j+1) % k) for j in range(k)]+[t for j in range(k) for t in ((1+j, 1+k+j, 1+k+(j+1) % k), (1+j, 1+k+(j+1) % k, 1+(j+1) % k))]; f = np.array(f); n = np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]])[:, 0]*s; f = np.where((n < 0)[:, None], f[:, ::-1], f); m.add(v, u, f, 'x')
    for x, an, L, r in ((-.75, 40, .34, .055), (.35, -65, .22, .045), (1.05, 15, .50, .05), (-.15, 120, .16, .05)):
        d = nrm(V(.35*np.sign(x), np.cos(np.radians(an)), np.sin(np.radians(an)))); b0 = V(x, cy(x), 0)+V(0, d[1], d[2])*.16; tubo(m, [b0, b0+d*L*.4, b0+d*L*.75+V(.02, .01, 0), b0+d*L], [r*1.25, r, r*.85, r*.75], A.sub('corteza', 0, .1, .4, .4), 'x', 7, cap=False); c = b0+d*L; giro(m, [(r*.75, -.002), (r*.6, .004), (0, .004)], c, A.UV['corte'], 'x', tuple(d), 8, disco=True)
        for q in range(3 if L > .3 else 0): e = nrm(d+V(*rg.normal(0, .8, 3))); v, u, f = leaf(.13, .032, 4, .15, .15, .8, .3, A.UV['hoja']); X1 = nrm(np.cross(e, (.2, .3, 1))); m.add(v @ np.stack([X1, np.cross(e, X1), e], 1).T+c-d*.05, u, f, 'x')
    def flota(p): return {'tronco': (Q(Rq(Z_, 2.6*sn(p)), Rq(X_, 9*sn(p, .2)), Rq(Y_, 3*sn(p, .4))), V(0, .035*sn(p, .1, 2)-.0, 0))}
    CL = [Clip('flota', 3.0, flota, 20), Clip('rueda', 2.0, lambda p: {'tronco': (Rq(X_, -360*p), V(0, .02*abs(sn(p, 0, 2)), 0))}, 24)]; NOTA = 'Atravesado en X, 3.2 m, radio .24, origen en el centro: en el agua ponerlo con y = nivel -.06; en el suelo y = .24. flota en bucle; rueda gira hacia -Z (1.5 m por vuelta).'
elif ID == 'cop_toldo':
    A.put('lona', tl(2, 1)*V(.96, .95, .92), 0, 0, 384, 384, .85, .8); A.put('palo', seam(t2(0, 0)[70:180]), 0, 384, 256, 48, .8); A.put('cuerda', plano(150, 126, 88), 0, 432, 32, 32, .9)
    RIG = Rig(); RIG.bone('raiz', (0, 0, 0)); RIG.bone('lona', (0, 2.0, 0), 'raiz'); RIG.bone('falda_f', (0, 1.78, .82), 'raiz'); RIG.bone('falda_t', (0, 2.24, -.82), 'raiz'); m = pieza('toldo'); W_, Dz = 1.25, .82; NX, NZ = 11, 8
    def pt(a, b): return V(a*W_, 2.01-.23*b-.075*(1-a*a)*(1-b*b)+.012*np.sin(a*7+b*3), b*Dz)
    for sd in (0, 1):
        G = np.array([[pt(a, b)-V(0, .006*sd, 0) for a in np.linspace(-1, 1, NX)] for b in np.linspace(-1, 1, NZ)]); v, u, f = grid(G, A.sub('lona', 0, 0, 1, .8)); n = np.cross(v[f[0][1]]-v[f[0][0]], v[f[0][2]]-v[f[0][0]])[1]; f = f if (n > 0) == (sd == 0) else f[:, ::-1]; w = [(lambda k: {'lona': k, 'raiz': 1-k})((1-(p[0]/W_)**2)**.7*(1-(p[2]/Dz)**2)**.7 if abs(p[0]) < W_ and abs(p[2]) < Dz else 0) for p in v]; m.add(v, u, f, w)
    for b, h in ((1, 'falda_f'), (-1, 'falda_t')):
        G = np.array([[pt(a, b)+V(0, -t*(.15+.05*abs(np.cos((i/22)*pi*5))), .012*t*np.sin(i*1.3)+.01*b*t) for i, a in enumerate(np.linspace(-1, 1, 23))] for t in (0, .5, 1)]); v, u, f = grid(G, A.sub('lona', 0, .82, 1, 1)); m.add(v, u, f, [{'raiz': 1.} if i < 23 else {h: 1.} for i in range(69)])
    for s in (1, -1):
        for b in (1, -1): t = pt(s, b); tubo(m, [(t[0]*.985, 0, t[2]), (t[0]*.985+.01*s, t[1]*.5, t[2]+.012), (t[0]*.985, t[1]+.05, t[2])], [.030, .027, .023], A.UV['palo'], 'raiz', 7); tubo(m, [t+V(0, -.03, 0)+V(.03*np.cos(q), .008*q/3, .03*np.sin(q)) for q in np.linspace(0, 9, 13)], .006, A.UV['cuerda'], 'raiz', 3)
        tubo(m, [pt(s, -1)-V(0, .02, 0), pt(s, 1)-V(0, .02, 0)], .018, A.UV['palo'], 'raiz', 6)
    for b in (1, -1): tubo(m, [pt(-1, b)-V(.06, .015, 0), pt(1, b)+V(.06, -.015, 0)], .018, A.UV['palo'], 'raiz', 6)
    def viento(p): return {'lona': (E(.6*sn(p, .1), 0, .8*sn(p, .3)), V(0, .022*sn(p)+.012*sn(p, .2, 3), 0)), 'falda_f': Rq(X_, 9*sn(p, .1, 2)+5*sn(p, .3, 3)), 'falda_t': Rq(X_, 7*sn(p, .4, 2))}
    def rebota(p): y = float(kf(p, (0, 0), (.16, -.34), (.34, .20), (.50, -.10), (.66, .06), (.82, -.02), (1, 0))); return {'lona': (V(0, 0, 0, 1), V(0, y, 0)), 'falda_f': Rq(X_, -70*y), 'falda_t': Rq(X_, 70*y)}
    CL = [Clip('viento', 2.4, viento, 20), Clip('rebota', .9, rebota, 30)]; NOTA = 'Puesto de 2.5 x 1.64 m; la lona baja hacia +Z (2.24 atras, 1.78 adelante). viento en bucle; rebota una vez: se hunde a los .14 s y lanza a los .30 s.'
elif ID == 'cop_jade':
    A = Atlas(256); n = 192; h = ruido(n, 22, 1)+.6*ruido(n, 7, 2); ve = np.exp(-(np.abs(ruido(n, 13, 4))/.10)**2); c = V(34, 104, 74)[None, None]*(1+.16*h[..., None])+ve[..., None]*V(80, 90, 70)*.7; A.put('jade', c, 0, 0, 192, 192, .16, .25); A.put('roto', V(88, 138, 108)*(1+.18*ruido(64, 2, 5)[..., None]), 192, 0, 64, 64, .7, 1.5)
    m = pieza('jade'); o = Org(); o.ell('x', (0, 0, 0), (.062, .078, .030)).ell('x', (.018, .030, .004), (.046, .046, .028)).ell('x', (-.022, -.034, 0), (.036, .042, .026)); v, f = o.mesh(.02, .008, 620)[:2]; pl = nrm(V(.55, .75, .25)); d = v @ pl-.052; v = np.where((d > 0)[:, None], v-np.outer(d, pl)+pl*(.004*np.sin(v[:, :1]*260)*np.cos(v[:, 2:]*330)), v); corte = d > -.001; a, b = A.UV['jade'], A.UV['roto']; vn = normals(v, f); s_ = corte[f].all(1)
    for k, uv in ((~s_, a), (s_, b)): q, i_ = np.unique(f[k], return_inverse=True); m.add(v[q], [(uv[0]+(uv[2]-uv[0])*(.5+p[0]*5.8+p[2]*1.4), uv[1]+(uv[3]-uv[1])*(.5-p[1]*5.2)) for p in v[q]], i_.reshape(-1, 3), 'x', n=vn[q] if uv is a else None)
    m.v = list(np.array(m.v)*1.05)
    CL = [Clip('late', 1.6, lambda p: {'jade': (V(0, 0, 0, 1), None, 1+.035*max(0, sn(p, 0, 1))**4+.02*max(0, sn(p, -.18, 1))**4)}, 24)]; EXT = {'emissiveTexture': {'index': 0}, 'emissiveFactor': [.05, .26, .14], 'extensions': {'KHR_materials_clearcoat': {'clearcoatFactor': .8, 'clearcoatRoughnessFactor': .08}}}; NOTA = 'Pedazo de jade pulido con un lado quebrado, sin glifos (no se inventan). Late con el clip late; la luz es emissiveIntensity del material: 1 vivo, .35 apagandose, 0 apagado; acompanarlo con una PointLight verde pequena.'
ms = [p[1] for p in parts if len(p[1].v)]
for m, o in zip(ms, mp_.sombra(ms, .06 if ID in ('cop_jade', 'cop_naranja') else .25, 32, .7 if ID != 'cop_jade' else .3)): m.c = o[:, None]+(1-o[:, None])*V(.14, .08, .04)*.5
print({**glb(OUT, parts, A.tex(1.6, 256), RIG, CL, 86, [pbr(ID, 0, **EXT)], PAD), 'mojado': {'color': .74, 'roughness': .45, 'normal': .7}, 'nota': NOTA})
