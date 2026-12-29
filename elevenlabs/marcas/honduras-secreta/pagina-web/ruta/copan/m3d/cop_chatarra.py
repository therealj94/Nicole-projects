"""La Chatarra con ruedas: el mismo cayuco de Oak Ridge (piezas de ../../m3d/chatarra.py) subido a dos ejes, con la olla amarrada adelante y un tanque de motor atrás.
Todo cuelga del nodo `cuerpo`; las ruedas quedan aparte para que el cuerpo brinque sobre ellas. Origen en el piso, frente a -Z."""
from base import *
import chatarra as ch
R_ = sheet(D+'/../cine/ref/chatarra_ruedas.jpg'); H_ = .36; A = Atlas(1024); A.a[:] = ch.atlas; A.UV.update(ch.UV); A.r[:] = .80
A.r[160:320, 512:704] = .38; A.r[480:608, 128:320] = .50; A.r[480:608, 320:512] = .72; A.r[0:128, 896:1024] = .2; A.h[480:736, 0:128] = 1.6
cr_ = lambda x0, y0, x1, y1: R_[y0:y1, x0:x1]
A.put('rueda', cr_(874, 523, 1044, 693), 0, 800, 192, 192, .75, 1.3); q = A.a[800:992, :192]; y, x = np.mgrid[0:192, 0:192]; g = np.hypot(x-95.5, y-95.5)/96; q[...] = np.where((g > .955)[..., None], V(40, 40, 40), q)
A.put('olla', seam(gaussian_filter(cr_(792, 384, 920, 474), (1, 6, 0))*.45+cr_(792, 384, 920, 474)*.55)*1.06, 192, 800, 256, 96, .36, 1.2); A.put('tanque', seam(cr_(1470, 420, 1574, 492)), 448, 800, 192, 128, .66, 1.2); A.put('hollin', plano(52, 50, 48)+ruido(64, 6, 3)[..., None]*8, 640, 800, 64, 64, .6)
parts = []; padres = {}; fuera = ('olla_motor',)
for n, m, mt, pv in ch.parts:
    if n.startswith('llanta') or n in fuera: continue
    o = V(0, H_, .10 if n == 'timon' else 0)                             # el timón, más cerca: ahora maneja con una mano
    if len(m.v): m.v = list(np.array(m.v)+o)
    parts.append((n, m, mt, pv+o)); padres[n] = 'cuerpo'
parts.insert(0, ('cuerpo', Mesh(), 0, V(0, H_, 0)))
def pieza(n, p, madre='cuerpo', mt=0): m = Mesh(); parts.append((n, m, mt, V(*p))); padres.update({n: madre} if madre else {}); return m
pc = A.UV['cuerda']; palo = A.UV['palo']; gun = lambda z: (float(np.interp(z, ch.zz, ch.w)), float(np.interp(z, ch.zz, ch.y1))+H_)
def soga(m, P, r=.011, k=5):
    P = np.array(P, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(4, int(L[-1]/.06)); s_ = np.linspace(0, L[-1], n); C = np.stack([np.interp(s_, L, P[:, i]) for i in range(3)], 1); tubo(m, C, r, pc, 'x', k)
# olla en el lugar de honor
zO = -1.10; yO = gun(zO)[1]-.02; OC = V(0, yO+.045, zO); m = pieza('tarima', (0, yO, zO))
for dz in (-.17, 0, .17): caja(m, (0, yO+.018, zO+dz), (2*gun(zO+dz)[0]+.06, .036, .155), A.sub('casco', .05+.3*(dz+.17), .02, .45+.3*(dz+.17), .20), 'x')
m = pieza('olla', OC); giro(m, [(0, 0), (.225, .0), (.245, .02), (.252, .16), (.256, .300), (.268, .308), (.268, .318), (.256, .322), (.246, .312)], OC, A.UV['olla'], 'x', k=22); giro(m, [(.246, .312), (.240, .16), (.234, .03), (0, .022)], OC, A.UV['hollin'], 'x', k=22)
for s in (1, -1): tubo(m, [OC+V(s*.25, .235, -.07), OC+V(s*.315, .245, -.065), OC+V(s*.325, .247, 0), OC+V(s*.315, .245, .065), OC+V(s*.25, .235, .07)], .011, A.sub('alu', 0, .5, .4, .7), 'x', 6)
for h, r in ((.150, .260), (.172, .261)): soga(m, [OC+V(r*np.cos(t), h+.004*np.sin(3*t), r*np.sin(t)) for t in np.linspace(0, 2*pi, 25)], .011)
m = pieza('amarre', OC)
for sx, sz in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
    z = zO+sz*.30; gx, gy = gun(z); a_ = OC+V(sx*.19, .16, sz*.18); soga(m, [a_, a_*.5+V(sx*gx, gy, z)*.5+V(0, -.01, 0), V(sx*(gx+.015), gy+.02, z), V(sx*(gx+.03), gy-.05, z)], .010); giro(m, [(0, -.02), (.02, -.008), (.02, .008), (0, .02)], a_, pc, 'x', k=7)
# tanque-motor atrás con escape
yT = gun(1.0)[1]; TC = V(0, yT+.10, 1.0); m = pieza('tanque', TC); giro(m, [(0, -.27), (.13, -.262), (.165, -.235), (.17, 0), (.165, .235), (.13, .262), (0, .27)], TC, A.UV['tanque'], 'x', (0, 0, 1), 18)
for dz in (-.16, .16): giro(m, [(.170, -.012), (.177, 0), (.170, .012)], TC+V(0, 0, dz), A.UV['oxido'], 'x', (0, 0, 1), 18); caja(m, TC+V(0, -.17, dz), (.34, .05, .05), A.sub('oxido', 0, 0, .8, .3), 'x')
giro(m, [(.034, 0), (.034, .05), (.044, .05), (.044, .075), (0, .08)], TC+V(0, .16, -.10), A.UV['oxido'], 'x', k=10); C_ = [TC+V(.14, .02, .10), TC+V(.25, .02, .14), TC+V(.31, .06, .17), TC+V(.33, .16, .19), TC+V(.37, .25, .22)]; tubo(m, C_, [.036, .036, .038, .042, .050], A.UV['oxido'], 'x', 9, cap=False); tubo(m, C_[-2:], [.03, .046], A.UV['negro'], 'x', 9, cap=False)
# ejes y ruedas
RR = .34; ZA = (-.92, 1.00); XR = .615
for i, z in enumerate(ZA):
    m = pieza('eje_%d' % (i+1), (0, RR, z), None); tubo(m, [(-XR, RR, z), (XR, RR, z)], .030, A.UV['oxido'], 'x', 7); 
    for s in (1, -1):
        tubo(m, [(s*.40, RR, z-.14), (s*.40, RR+.035, z), (s*.40, RR, z+.14)], [(.05, .012)]*3, A.UV['oxido'], 'x', 4)
        gx, gy = gun(z)
        for dz in (-.05, .05): soga(m, [V(s*(gx-.10), gy-.06, z+dz), V(s*(gx-.04), gy+.035, z+dz), V(s*(gx+.045), gy+.01, z+dz), V(s*(gx+.055), RR+.10, z+dz*.8), V(s*(gx+.02), RR-.03, z+dz*.5)], .014)
pf = [(0, .045), (.09, .045), (.10, .035), (.175, .030), (.195, .075), (.215, .090), (.270, .098), (.315, .086), (.334, .066), (.340, .030), (.340, -.030), (.334, -.066), (.315, -.086), (.270, -.098), (.215, -.090), (.195, -.075), (.175, -.030), (.10, -.035), (.09, -.045), (0, -.045)]; NK = 24
for i, (s, z) in enumerate(((1, ZA[0]), (-1, ZA[0]), (1, ZA[1]), (-1, ZA[1]))):
    c = V(s*XR, RR, z); mad = None
    if i < 2: pieza('dir_'+'rl'[i], c, None); mad = 'dir_'+'rl'[i]
    m = pieza('rueda_%d' % (i+1), c, mad); a = A.UV['rueda']; B_ = A.UV['banda']; P = np.array([[c+V(x, r*np.cos(t), r*np.sin(t)) for r, x in pf] for t in np.linspace(0, 2*pi, NK+1)]); v, _, f = grid(P); f = orient(v, f, np.array([c+V(0, .26*np.cos(t), .26*np.sin(t)) for t in np.linspace(0, 2*pi, 37)])); h_ = f % len(pf); bd = (h_.min(1) >= 8) & (h_.max(1) <= 11); fc = v[f].mean(1); nn = np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]]); dentro = (h_.max(1) <= 3) | (h_.min(1) >= 16); mal = dentro & (nn[:, 0]*np.sign(fc[:, 0]-c[0]) < 0); f[mal] = f[mal][:, ::-1]; vn = normals(v, f)
    us = np.array([((a[0]+a[2])/2+(a[2]-a[0])*.478*r/RR*np.sin(2*pi*q_/NK), (a[1]+a[3])/2-(a[3]-a[1])*.478*r/RR*np.cos(2*pi*q_/NK)) for q_ in range(NK+1) for r, x in pf]); ub = np.array([(B_[0]+(B_[2]-B_[0])*np.clip(.5+x/.145, 0, 1), B_[1]+(B_[3]-B_[1])*abs((q_/NK*6) % 2-1)) for q_ in range(NK+1) for r, x in pf])
    for s_, uu in ((bd, ub), (~bd, us)): g, iv = np.unique(f[s_], return_inverse=True); m.add(v[g], uu[g], iv.reshape(-1, 3), 'x', n=vn[g])
def base_(p, vueltas=1, giro_=0., rol=0., k=1.):
    P = {'ventilador': Rq((0, 0, 1), -360*3*p), 'hamaca': E(1.6*sn(p, .1), 0, 2.2*sn(p)-rol*.5), 'olla': (E(.7*k*sn(p, .1, 5), 0, 1.0*k*sn(p, 0, 4)), V(0, .004*k*abs(sn(p, .2, 5)), 0)), 'tanque': (V(0, 0, 0, 1), V(0, .003*sn(p, .2, 11), .002*sn(p, 0, 9))), 'timon': E(0, 0, 0)}
    for i in range(5): P['olla_%d' % (i+1)] = E(9*sn(p, i*.21), 0, (1 if i < 3 else -1)*(5+5*sn(p, i*.17+.3, 2))-rol)
    for i in range(4): P['rueda_%d' % (i+1)] = Rq(X_, -360*vueltas*p)
    for n in 'rl': P['dir_'+n] = Rq(Y_, giro_)
    P['cuerpo'] = (Q(Rq(X_, .9*k*sn(p, .2, 2)+.4*k*sn(p, 0, 5)), Rq(Z_, rol+1.1*k*sn(p, .45)+.5*k*sn(p, .1, 3))), V(0, k*(.014*sn(p, 0, 2)+.008*sn(p, .3, 5)), 0)); return P
def salto(p):
    P = base_(p, 2, k=.4); y = float(kf(p, (0, 0), (.10, -.05), (.24, .04), (.45, .05), (.70, .04), (.79, -.09), (.88, .025), (1, 0))); cb = float(kf(p, (0, 0), (.10, -3), (.25, 7), (.48, 3), (.70, -6), (.79, 3), (.9, -1), (1, 0))); q, t = P['cuerpo']; P['cuerpo'] = (Q(q, Rq(X_, cb)), t+V(0, y, 0)); br = float(kf(p, (0, 0), (.25, .02), (.5, .07), (.72, .05), (.79, 0), (.85, .03), (.9, 0), (1, 0))); P['olla'] = (E(br*60, 0, br*40), V(0, br*.6, 0)); 
    for i in range(5): P['olla_%d' % (i+1)] = E(9*sn(p, i*.21), 0, (1 if i < 3 else -1)*(8+br*700))
    return P
if __name__ == '__main__':
    mt = lambda n, **k: {'name': n, 'doubleSided': True, 'pbrMetallicRoughness': {'baseColorTexture': {'index': 0}, 'metallicRoughnessTexture': {'index': 2}, 'metallicFactor': 1, 'roughnessFactor': 1}, 'normalTexture': {'index': 1, 'scale': .9}, **k}
    ms = [p[1] for p in parts if len(p[1].v)]; 
    for m, o in zip(ms, mp_.sombra(ms, .3, 32, .7)): m.c = o[:, None]+(1-o[:, None])*V(.12, .08, .05)*.5
    tx = A.tex(1.6); o = np.array(tx[2]).astype(float); met = np.zeros((1024, 1024)); met[160:320, 512:704] = .75; met[800:896, 192:448] = .35; met[800:928, 448:640] = .2; o[..., 2] = np.array(Image.fromarray((met*255).astype(np.uint8)).resize((512, 512))); tx[2] = Image.fromarray(o.astype(np.uint8))
    print({**glb(OUT, parts, tx, None, [Clip('drive', 1.0, base_, 24), Clip('curva_izq', 1.0, lambda p: base_(p, 1, 18, -4), 24), Clip('curva_der', 1.0, lambda p: base_(p, 1, -18, 4), 24), Clip('salto', 1.2, salto, 30)], 86, [mt('chatarra'), mt('chatarra_luz', emissiveFactor=[.55, 1, .68], emissiveTexture={'index': 0})], padres), 'mojado': {'color': .78, 'roughness': .5, 'normal': .7},
        'nota': 'Frente a -Z, origen en el piso. Nodo asiento: ahi va cop_guazalo. Todo cuelga de cuerpo (brinca sobre las ruedas); rueda_1..4 giran en X (radio .34 m), dir_r/dir_l doblan en Y. drive, curva_izq y curva_der en bucle: 1 vuelta de rueda por ciclo = 2.14 m. salto 1.2 una vez. Cada pieza es un nodo con pivote; para soltarla usar scene.attach(pieza).'})
