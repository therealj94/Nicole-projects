"""Kit del mercado: puestos, canastos, sacos, frutas gigantes, rampa y portal. Un atlas compartido; cada nodo es una sola malla."""
from biblio import *
SRC = os.environ.get('SRC', os.environ.get('TMP3D', '/tmp')+'/src'); TMP = os.environ.get('TMP3D', '/tmp'); limpia()
H = Hojas(A=SRC+'/matA.jpg', B=SRC+'/matB.jpg'); A = Atlas(2048); c = lambda i: (i % 4*512, i//4*512, 512, 512)
A.pon('madera', H('A', 0, 0)*V(1.02, .96, .88), *c(0), rug=.86, rel=1.2); A.pon('pino', H('A', 1, 0)*V(.93, .86, .76), *c(1), rug=.82); A.pon('yute', H('A', 2, 0), *c(2), rug=.95, rel=1.3, gr=5); A.pon('mimbre', H('A', 3, 0), *c(3), rug=.62, rel=1.5)
A.pon('barro', parejo(H('A', 0, 1), 40)*V(.98, .90, .86), *c(4), rug=.74, rel=.7); A.pon('zinc', H('A', 1, 1)*V(1, .97, .93), *c(5), rug=.52, rel=1.1, gr=8); A.pon('lona', H('A', 2, 1), *c(6), rug=.92, rel=.8); A.pon('turquesa', H('A', 3, 1)*.95, *c(7), rug=.72, rel=1.2)
mg = parejo(H('A', 0, 2), 60, 'x'); A.pon('mango', mg*V(1.04, .98, .86), *c(8), rug=.40, rel=.35); A.pon('guineo', parejo(H('A', 1, 2, m=60), 80), *c(9), rug=.52, rel=.45); A.pon('sandia', parejo(H('A', 2, 2, m=110), 90), *c(10), rug=.34, rel=.25); A.pon('cafe', H('A', 1, 3)*V(1.15, 1.05, .98), *c(11), rug=.48, rel=1.4)
def q(i, j, nom, im, **k): x, y = c(i)[:2]; A.pon(nom, im, x+(j % 2)*256, y+(j//2)*256, 256, 256, **k)
tm = parejo(H('A', 0, 3, m=150), 50); q(12, 0, 'tomate', tm*V(.95, .78, .72), rug=.26, rel=.2); q(12, 1, 'naranja', parejo(H('A', 3, 2, m=120), 60)*V(1, .95, .85), rug=.44, rel=.7); q(12, 2, 'ajo', parejo(H('B', 1, 0, m=90), 90)*V(.98, .95, .9), rug=.62, rel=.6); q(12, 3, 'cebolla', parejo(H('B', 0, 0, m=140), 60), rug=.38, rel=.5)
q(13, 0, 'maiz', H('B', 2, 0, m=40), rug=.36, rel=1.2); q(13, 1, 'tusa', parejo(H('B', 3, 0), 90), rug=.85); q(13, 2, 'cilantro', H('B', 1, 2)*.92, rug=.7, rel=1.2); q(13, 3, 'hoja', H('A', 3, 3)*V(.95, 1, .85), rug=.48, rel=.8)
q(14, 0, 'mecate', H('B', 2, 1), rug=.92, rel=1.3); q(14, 1, 'coco', H('B', 3, 1), rug=.95, rel=1.2); q(14, 2, 'repollo', parejo(H('B', 0, 2), 90), rug=.6); q(14, 3, 'bolsa', H('B', 0, 1), rug=.45, rel=1.)
x, y = c(15)[:2]; A.pon('lenca', H('B', 1, 1, alto=256), x, y, 512, 256, rug=.93, rel=.9, gr=5); A.pon('adobe', parejo(H('B', 2, 3), 120), x, y+256, 256, 256, rug=.93); A.pon('chile', parejo(H('B', 3, 2), 50)*V(1, .85, .8), x+256, y+256, 128, 256, rug=.24, rel=.2)
g = np.zeros((64, 256, 3))+V(236, 214, 176); 
for i in range(256):                                                  # greca de alfarería lenca: negro y crema
    for j in range(64):
        t = i % 64; a = abs(t-32)
        if j < 6 or j > 57 or (abs(j-10-a*1.0) < 5 and j < 54) or (abs(j-26-a*1.0) < 4 and j < 54): g[j, i] = V(58, 34, 26)
g[:, :, :] = g*(1+.08*rnd.normal(size=(64, 256, 1))); A.pon('greca', g, x+384, y+256, 128, 64, rug=.7, rel=.3, pad=3); A.pon('vidrio', np.zeros((8, 8, 3))+V(255, 226, 150), x+384, y+320, 64, 64, rug=.12, rel=0); A.pon('fierro', H('B', 1, 3)*.8, x+448, y+320, 64, 64, rug=.45); A.pon('sombra_', np.zeros((8, 8, 3))+V(30, 22, 16), x+384, y+384, 128, 128, rug=.95, rel=0)
N = {}
def P(): return Pieza(A)
R3 = lambda x=0, y=0, z=0: ry(np.radians(y)) @ rx(np.radians(x)) @ rz(np.radians(z))
# ---------- frutas sueltas ----------
o = P(); o.mango((0, 0, 0), 1.6, (.62, .22, .55), 22, 14, col=V(1.03, .98, .95), tallo=.07); N['mango'] = o.ajusta(3, 3, 4).sombra(1.6)
o = P(); o.sandia((0, 0, 0), 2, (1, .20, .12), 24, 15); o.ajusta(4, 4.08, 4); o.v = [v-V(0, .06, 0) for v in o.v]; N['sandia'] = o.sombra(2.)
o = P(); o.tomate((0, 0, 0), 1, (.18, 1, .22), 24, 14); N['tomate'] = o.ajusta(2, 2, 2).sombra(1.)
o = P(); o.mano((0, 1.7, -2.0), 4.3, 5, .50, abre=74, sube=1.7, k=6, seg=10); o.mano((0, 1.05, -2.0), 3.9, 4, .47, abre=52, sube=1.1, k=7, seg=10); N['racimo_guineo'] = o.ajusta(5, 3, 5).sombra(1.8)
# ---------- cajones ----------
def cajon(o, w, h, d, n, t='pino', g=.16, p=(0, 0, 0), hueco=.16, vol=(0, 0, 0), abajo=True):
    x0, y0, z0 = p; e = h/n
    for i in range(n):
        y = y0+e*(i+.5)
        for s in (-1, 1): o.tabla((x0+vol[0]*0+rnd.uniform(-.02, .02)*w*.3, y, z0+s*(d/2-g/2)), (w*rnd.uniform(.985, 1.), e*(1-hueco), g), R3(0, rnd.uniform(-.6, .6), rnd.uniform(-.7, .7)), t); o.tabla((x0+s*(w/2-g*1.5), y, z0), (g, e*(1-hueco), d-2*g), R3(rnd.uniform(-.6, .6)), t)
    for sx in (-1, 1):
        for sz in (-1, 1): o.tabla((x0+sx*(w/2-g*2.6), y0+h/2, z0+sz*(d/2-g*1.6)), (g*2.2, h*1.02, g*1.2), t=t, tono=.8)
    if abajo: o.tabla((x0, y0+g*.6, z0), (w-g*3, g, d-g*3), t='madera', tono=.55)
def monton(o, w, d, y, r, hace, filas=(3, 4), alto=.55, p=(0, 0, 0)):
    """fruta apilada: dos capas; la de arriba descansa en los huecos"""
    nz, nx = filas
    for i in range(nz):
        for j in range(nx): x = ((j+.5)/nx-.5)*(w-r*.6); z = ((i+.5)/nz-.5)*(d-r*.6); hace(V(p[0]+x+rnd.uniform(-.1, .1)*r, y+p[1]+rnd.uniform(-.08, .12)*r, p[2]+z), r*rnd.uniform(.93, 1.06))
    for i in range(nz-1):
        for j in range(nx-1): x = ((j+1)/nx-.5)*(w-r*.6); z = ((i+1)/nz-.5)*(d-r*.6); hace(V(p[0]+x+rnd.uniform(-.1, .1)*r, y+p[1]+r*1.12, p[2]+z), r*rnd.uniform(.93, 1.06))
o = P(); cajon(o, 8, 4.4, 5, 3, g=.24); monton(o, 7.4, 4.4, 4.05, 1.05, lambda q_, r: o.mango(q_, r, (rnd.uniform(-1, 1), rnd.uniform(-.2, .5), rnd.uniform(-1, 1)), 9, 5, tallo=0), (2, 4)); N['cajon_fruta'] = o.ajusta(8, 6, 5).sombra(2.2).poda(40, (3, 9, 16), 14)
o = P(); cajon(o, 3, 2, 2, 3, g=.10); o.tabla((.3, .16, .1), (1.9, .06, .5), R3(4, 18, 0), 'madera'); N['cajon_vacio'] = o.ajusta(3, 2, 2).sombra(1.)
# ---------- canastos ----------
def canasto(o, r, h, k=18, asas=True, fondo=True, rep=6, p=(0, 0, 0), t='mimbre'):
    pf = [(r*.70, 0), (r*.80, h*.06), (r*.90, h*.25), (r*.965, h*.5), (r*.985, h*.75), (r*1.0, h*.95)]; onda = lambda v: v*np.stack([1+.012*np.cos(np.arctan2(v[:, 2], v[:, 0])*k/2)]*1+[np.ones(len(v))]+[1+.012*np.cos(np.arctan2(v[:, 2], v[:, 0])*k/2)], 1)
    o.giro(pf, t, k, ru=rep, rv=h/r*1.6, c=p, onda=onda); o.giro([(r*.94, h*.97), (r*.92, h*.6), (r*.80, h*.25)], t, k, ru=rep, rv=1., c=p, col=.55, ab=-1)
    a = np.linspace(0, 2*pi, k+1); 
    for q_, rr in ((0, .0), (1, .5)): o.cuerda([V(*p)+V(r*1.0*np.cos(x), h*.965+r*.022*np.sin(x*k*1.0+pi*q_), r*1.0*np.sin(x)) for x in a], r*.052, 5, t='mecate', rep=.5, col=V(.95, .78, .5))
    o.cuerda([V(*p)+V(r*.74*np.cos(x), h*.03, r*.74*np.sin(x)) for x in np.linspace(0, 2*pi, k//2*1+1)], r*.045, 5, t='mecate', col=V(.8, .62, .4))
    if asas:
        for s in (-1, 1): o.cuerda([V(*p)+V(s*r*(.99+.06*np.sin(b)), h*.93+r*.42*np.sin(b), r*.36*np.cos(b)) for b in np.linspace(0, pi, 9)], r*.055, 6, t='mecate', rep=.7, col=V(.95, .78, .5))
o = P(); canasto(o, 3.4, 5.0)
for i in range(8): a = 2*pi*i/8; o.naranja(V(2.25*np.cos(a), 4.75, 2.25*np.sin(a)), .98, 9, 5)
for i in range(4): a = 2*pi*i/4+.4; o.naranja(V(1.05*np.cos(a), 5.45, 1.05*np.sin(a)), 1.0, 10, 6)
N['canasto'] = o.ajusta(7, 6.6, 7).sombra(2.2).poda(40, (3, 9, 16), 14)
o = P(); q_ = P(); canasto(q_, 2.75, 5.6, asas=True); q_.giro([(0, .1), (2.0, .12)], 'mimbre', 16, col=.5); o.mete(q_, (-.6, 2.62, -2.9), R3(84, 20, 0))
for x, y, z, r in ((.9, .95, 2.4, .95), (-1.4, .9, 3.0, .9), (.2, .92, .9, .92), (-.9, 1.0, .4, .95), (3.1, .85, 3.0, .85)): o.naranja((x, y, z), r, 12, 8)
N['canasto_tumbado'] = o.ajusta(8, 5, 7).sombra(2.2)
o = P(); canasto(o, 1.4, 1.75, 14, rep=4)
a = np.linspace(0, 2*pi, 17); rr = [(1.62, 1.18), (1.55, 1.74), (1.36, 1.80), (1.05, 1.60), (.0, 1.62)]; o.tela([[V(r*np.cos(x)*(1+.03*np.cos(8*x)*(i < 2)), y-(.16*abs(np.sin(2*x)) if i == 0 else 0), r*np.sin(x)*(1+.03*np.cos(8*x)*(i < 2))) for x in a[::-1]] for i, (r, y) in enumerate(rr)], 'lenca', ru=4, rv=1.4)
for i in range(6): b = 2*pi*i/6; o.tomate(V(.72*np.cos(b), 1.86, .72*np.sin(b)), .42, (rnd.uniform(-.4, .4), 1, rnd.uniform(-.4, .4)), 8, 5, caliz=i % 2 == 0)
o.tomate((0, 2.12, 0), .44, k=10, m=6); N['canastilla'] = o.ajusta(3, 2.5, 3).sombra(1.).poda(40, (3, 9, 16), 14)
# ---------- saco de café ----------
def saco(o, w, h, t='yute', k=20, p=(0, 0, 0), grano=16, seed=1):
    r = np.random.default_rng(seed); ph = r.uniform(0, 6, 4); R_ = []; ys = [0, .02, .07, .2, .38, .56, .72, .82, .87, .90, .865, .82, .815, .86]; an = [.80, .93, 1.0, 1.05, 1.06, 1.02, .95, .90, .93, 1.0, 1.07, 1.05, .94, .84]; th = np.linspace(0, 2*pi, k+1)
    for i, (y, a) in enumerate(zip(ys, an)):
        P_ = []
        for x in th: c_, s_ = np.cos(x), np.sin(x); q_ = (abs(c_)**3.2+abs(s_)**3.2)**(-1/3.2); f = 1+(.030*np.sin(3*x+ph[0]+y*5)+.022*np.sin(7*x+ph[1]-y*9)*(y > .3)+.018*np.sin(11*x+ph[2]))*np.sin(min(1, y*2.2)*pi*.5); P_.append(V(p[0]+w/2*a*c_*q_*f*.92, p[1]+h*(y+.012*np.sin(2*x+ph[3])*(y > .5)), p[2]+w/2*a*s_*q_*f*.92))
        R_.append(P_)
    v, _, f = grid(R_); n = kit.normals(v, f); T_ = v[f]; 
    if np.einsum('ij,ij->', np.cross(T_[:, 1]-T_[:, 0], T_[:, 2]-T_[:, 0]), (T_.mean(1)-V(*p))*V(1, 0, 1)) < 0: f = f[:, ::-1]; n = -n
    m = len(ys); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.array(R_), axis=0), axis=2).mean(1))]; o.add(v, f, A.uv(t, np.tile(pp(np.linspace(0, 4, k+1)), m), np.repeat(pp(L/w*1.3), k+1)), np.repeat(np.array([.80, .86, .95, 1, 1, 1, 1, .92, .88, 1, 1.02, .95, .8, .6]), k+1), n=n)
    pf = [(0, .97), (.28, .955), (.55, .915), (.80, .86), (.90, .835)]; o.giro([(w/2*.92*a, h*y) for a, y in pf], 'cafe', 20, ru=2, rv=.95, c=p)
    for i in range(grano): a = r.uniform(0, 2*pi); q_ = r.uniform(.05, .75)**.6; y = np.interp(q_, [x for x, _ in pf], [y for _, y in pf]); o.grano(V(p[0]+w*.46*q_*np.cos(a), p[1]+h*y+w*.012, p[2]+w*.46*q_*np.sin(a)), w*.048, r.normal(size=3)*V(1, .3, 1))
o = P(); saco(o, 6, 7, grano=13)
for i in range(6): a = rnd.uniform(.2, 2.9); o.grano((3.0*np.cos(a)*1.02, .12, 2.7*np.sin(a)+.25), .27, rnd.normal(size=3)*V(1, .1, 1))
N['saco_cafe'] = o.ajusta(6, 7, 6).sombra(2.4).poda(40, (3, 9, 16), 14)
# ---------- tinaja lenca ----------
def tinaja(o, r, h, k=26, p=(0, 0, 0), greca=True):
    a = [(0, 0), (.42, 0), (.50, .02), (.72, .12), (.92, .28), (1.0, .45), (.965, .58)]; b = [(.965, .58), (.86, .70)]; d = [(.86, .70), (.66, .80), (.52, .86), (.50, .90), (.60, .965), (.66, .985), (.645, 1.0), (.58, .985), (.46, .90), (.44, .80), (.0, .70)]
    f = lambda l: [(x*r, y*h) for x, y in l]; o.giro(f(a), 'barro', k, ru=4, c=p); o.giro(f(b), 'greca' if greca else 'barro', k, ru=8 if greca else 4, c=p); o.giro(f(d), 'barro', k, ru=4, c=p, col=[(1, 1, 1)]*6+[(.95,)*3, (.8,)*3, (.5,)*3, (.3,)*3, (.15,)*3])
    for s in (-1, 1): o.cuerda([V(*p)+V(s*r*x, h*y, 0) for x, y in ((.56, .90), (.80, .93), (1.0, .86), (1.02, .74), (.90, .66))], r*.075, 7, 9, t='barro', rep=.3)
o = P(); tinaja(o, 2.4, 6); N['tinaja'] = o.ajusta(5, 6, 4.8).sombra(2.)
# ---------- colgantes ----------
o = P(); 
for x, z, y, r in ((-.95, .2, -4.3, 1.12), (.95, -.1, -3.3, 1.08), (.25, .55, -5.1, 1.0)): o.mango((x, y, z), r, (.15*x, 1, .1), 12, 8, tallo=0, giro0=rnd.uniform(0, 6)); o.cuerda([(0, -.1, 0), (x*.6, y*.45, z*.6), (x*1.03, y+r*1.1, z)], .055, 5, 5)
for i in range(5): a = 2*pi*i/5; o.hoja((0, -1.3, 0), (1.5*np.cos(a), -1.9, 1.5*np.sin(a)), .32, .3, 4, col=(.85, .9, .7))
o.cuerda([(0, 0, 0), (0, -1.4, 0)], .075, 5); N['colgante_mango'] = o.ajusta(4, 6, 4, 'techo').sombra(1.6, piso=False)
o = P(); o.cuerda([(0, 0, 0), (.02, -1.0, 0), (0, -5.0, 0), (.05, -5.6, 0)], [.10, .20, .24, .12], 6, t='tusa', col=V(.62, .70, .36))
for j, (y, L, n, vv) in enumerate(((-1.6, 2.3, 6, .1), (-2.7, 2.35, 6, .25), (-3.8, 2.1, 5, .5))):
    for i in range(n): a = 2*pi*i/n+j*.5; d = V(np.cos(a), 0, np.sin(a)); o.guineo([V(0, y, 0)+d*.12, V(0, y-.12, 0)+d*.62, V(0, y+.18, 0)+d*1.22, V(0, y+.95, 0)+d*1.55, V(0, y+1.32, 0)+d*1.52], .29, 6, 7, vv)
N['colgante_guineo'] = o.ajusta(4, 6, 4, 'techo').sombra(1.4, piso=False)
o = P(); o.cuerda([(0, 0, 0), (.03, -5.6, 0)], .09, 5)
for i in range(18): a = i*2.4; y = -.95-i*.27; o.ajo((.55*np.cos(a), y, .55*np.sin(a)), .56*rnd.uniform(.9, 1.08), 'ajo' if i % 3 else 'cebolla', (np.cos(a)*.6, 1, np.sin(a)*.6), 8, 5)
N['colgante_ajo'] = o.ajusta(2.4, 6, 2.4, 'techo').sombra(1., piso=False)
# ---------- rampa normalizada ----------
o = P(); e = V(6, 2.4, 9); ang = np.arctan2(2.4, 9); R = rx(ang); nT = 6
for i in range(nT): o.tabla((((i+.5)/nT-.5)*6, 1.2-.13+rnd.uniform(-.015, .015), rnd.uniform(-.05, .05)), (6/nT*.955, .22, np.hypot(9, 2.4)*rnd.uniform(.985, .998)), R)
for z in (-3.9, 0., 3.0): o.tabla((0, 1.2-z*2.4/9-.36, z), (5.7, .2, .34), R, tono=.7)
for x in (-2.6, 2.6): o.viga((x, 0, -4.15), (x, 2.0, -4.15), .32); o.viga((x, 0, -.6), (x, 1.05, -.6), .30); o.viga((x, .12, -4.1), (x, .9, -.6), .2, tono=.7)
o.viga((-2.6, .3, -4.2), (2.6, 1.7, -4.2), .2, tono=.8); o.v = [v/e for v in o.v]; o.n = [nrm(n*e) for n in o.n]; o.v = [np.stack([v[:, 0], np.clip(v[:, 1], 0, None), v[:, 2]], 1) for v in o.v]; q_ = Pieza(A); q_.v = [v*e for v in o.v]; q_.n = [nrm(n/e) for n in o.n]; q_.uv, q_.c, q_.f, q_.k = o.uv, o.c, o.f, o.k; q_.sombra(1.4); q_.v = [v/e for v in q_.v]; q_.n = [nrm(n*e) for n in q_.n]; N['rampa'] = q_
# ---------- puestos ----------
BAJO[0] = True
# versiones livianas de los colgantes para los puestos
L_ = {}
o = P(); o.cuerda([(0, 0, 0), (0, -2.6, 0), (.05, -5.4, 0)], [.10, .22, .12], 4, t='tusa', col=V(.62, .70, .36))
for j, (y, n, vv) in enumerate(((-1.5, 5, .1), (-2.9, 5, .25), (-4.0, 4, .5))):
    for i in range(n): a = 2*pi*i/n+j*.6; d = V(np.cos(a), 0, np.sin(a)); o.guineo([V(0, y, 0)+d*.12, V(0, y-.12, 0)+d*.62, V(0, y+.18, 0)+d*1.22, V(0, y+.95, 0)+d*1.55, V(0, y+1.32, 0)+d*1.52], .34, verde=vv)
L_['colgante_guineo'] = o
o = P()
for x, z, y, r in ((-.95, .2, -4.3, 1.12), (.95, -.1, -3.3, 1.08), (.25, .55, -5.1, 1.0)): o.mango((x, y, z), r, (.15*x, 1, .1), 9, 5, tallo=0); o.cuerda([(0, -.1, 0), (x*1.03, y+r*1.1, z)], .07, 3)
L_['colgante_mango'] = o
o = P(); o.cuerda([(0, 0, 0), (.03, -5.4, 0)], .1, 3)
for i in range(11): a = i*2.4; o.ajo((.5*np.cos(a), -.95-i*.42, .5*np.sin(a)), .72*rnd.uniform(.9, 1.08), 'ajo' if i % 3 else 'cebolla', (np.cos(a)*.6, 1, np.sin(a)*.6), 6, 4)
L_['colgante_ajo'] = o
def techo(o, y0, y1, z0, z1, w, t='zinc', n=26, h=.16):
    """lámina ondulada en dos paños: y0 atrás, y1 adelante"""
    for k, (a, b) in enumerate(((0, .53), (.47, 1.))):
        xs = np.linspace(-w/2, w/2, n+1); o.tela([[V(x, y0+(y1-y0)*q_+(h if i % 2 else 0)+(.10 if k == 0 else 0)+.10*np.sin(x*.5+k), z0+(z1-z0)*q_+.14*np.sin(x*1.7+k*2)*(q_ == b)) for i, x in enumerate(xs)] for q_ in (a, b)], t, ru=6, rv=.95, col=.95)
def armazon(o, w, d, h1, h0, vuelo, t='madera'):
    for x in (-w/2+.6, w/2-.6): o.viga((x, 0, d/2-.5), (x, h1, d/2-.5), .8, t=t); o.viga((x, 0, -d/2+.5), (x, h0, -d/2+.5), .7, t=t, tono=.75); o.viga((x, h0-.35, -d/2-.2), (x, h1-.1, d/2+vuelo-.3), .42, .5, t=t); o.viga((x, h1-4.2, d/2-.5), (x, h1-.6, d/2+2.0), .34, t=t)
    for z, y in ((d/2-.5, h1-.5), (d/2+vuelo-.6, h1-.15)): o.viga((-w/2+.1, y, z), (0, y, z), .45, t=t); o.viga((0, y, z), (w/2-.1, y, z), .45, t=t)
def mostrador(o, w, y, z, d, t='madera', x=0, bajo='pino'):
    o.tabla((x-w/4, y, z), (w/2, .32, d), t=t); o.tabla((x+w/4, y, z), (w/2, .32, d), t=t); o.panel(x-w/2+.2, x+w/2-.2, .1, y-.1, z+d/2-.25, bajo, 4, 1, .82)
    for q_ in (-w/2+.3, 0, w/2-.3): o.viga((x+q_, 0, z+d/2-.1), (x+q_, y-.1, z+d/2-.1), .45, t=t, tono=.8)
def bandeja(o, x, y, z, w, d, hace, filas, r, inc=16, t='pino'):
    """caja inclinada hacia el cliente con fruta apilada"""
    q_ = P(); g = .18; h = r*1.1
    q_.tabla((0, h/2, d/2), (w, h, g), t=t); q_.panel(-w/2, w/2, 0, h*1.1, -d/2, t, 1, 1, .7)
    for s in (-1, 1): q_.tabla((s*(w/2-g/2), h/2, 0), (g, h, d-g), t=t)
    monton(q_, w-.3, d-.3, r*.85, r, lambda c_, r_: hace(q_, c_, r_), filas); o.mete(q_, (x, y, z), R3(inc))
F_ = {'mango': lambda q_, c_, r: q_.mango(c_, r*.98, (rnd.uniform(-1, 1), .3, rnd.uniform(-1, 1)), tallo=0), 'tomate': lambda q_, c_, r: q_.tomate(c_, r, (rnd.uniform(-.5, .5), 1, rnd.uniform(-.3, .5)), caliz=False), 'naranja': lambda q_, c_, r: q_.naranja(c_, r*.97), 'cebolla': lambda q_, c_, r: q_.ajo(c_, r, 'cebolla', (.2, 1, .3)), 'sandia': lambda q_, c_, r: q_.sandia(c_, r*.95, (1, .1, rnd.uniform(-.4, .4)))}
def cenefa(o, w, y, z, t='lona', caida=1.6, k=25, ru=5):
    x = np.linspace(-w/2, w/2, k); o.tela([[V(a, y-q_*(caida+.32*np.cos(i*pi))-.10*np.sin(a*.6), z+.25*np.sin(i*1.3+.5)*q_) for i, a in enumerate(x)] for q_ in (0, 1)], t, ru=ru, rv=.42, v0=.3)
def foco(o, x, y, z): o.cuerda([(x, y+1.4, z), (x, y+.3, z)], .05, 3, t='fierro', col=.3); o.fruta((x, y-.25, z), V(.34, .44, .34), 'vidrio', k=7, m=4); o.giro([(.17, 0), (.17, .35), (0, .38)], 'fierro', 6, c=(x, y+.1, z), col=.6)
def copia(n, D): v, nn, uv, c_, f = D[n].junta(); q_ = P(); q_.v, q_.n, q_.uv, q_.c, q_.f, q_.k = [v], [nn], [uv], [c_], [f], len(v); return q_
def cuelga(o, nom, x, y, z, e=1., g=0): o.mete(copia(nom, L_), (x, y, z), R3(0, g), e)
def cuarto(o, t, alto, tono=.7, lados=True):
    """paredes del fondo y de los lados, con repisa"""
    o.panel(-11.6, 11.6, 0, alto, -4.1, t, 4, 2 if alto > 8 else 1, tono)
    if lados:
        for s in (-1, 1): o.panel(-4.1, 3.4, 0, alto*.62, s*11.5, t, 2, 1, tono*.95, eje='x')
    o.tabla((0, 9.0, -3.3), (22.6, .3, 1.7), t='madera', tono=.8)
o = P(); armazon(o, 24, 9, 14.2, 17.2, 3.2); techo(o, 17.6, 14.35, -5.2, 7.8, 25); cuarto(o, 'turquesa', 15.5, .8); mostrador(o, 23, 5.2, 1.9, 4.6, bajo='turquesa')
for x, f, r in ((-7.8, 'mango', 1.02), (-.1, 'tomate', 1.0), (7.7, 'naranja', 1.0)): bandeja(o, x, 5.5, 2.2, 7.4, 4.3, F_[f], (2, 4), r)
for x, t_, r in ((-8, 'sandia', 1.15), (-5.2, 'sandia', 1.05), (5.6, 'sandia', 1.1)): F_[t_](o, V(x, 10.2, -3.2), r)
for x in (-1.5, 1.2): o.giro([(.0, 0), (.62, .05), (.80, .9), (.62, 1.75), (.36, 2.0), (.42, 2.2)], 'barro', 9, ru=2, c=(x, 9.15, -3.2))
cuelga(o, 'colgante_guineo', -8.2, 13.7, 6.0, .92); cuelga(o, 'colgante_mango', 8.2, 13.7, 6.1, .85, 40); cuelga(o, 'colgante_ajo', 3.4, 13.7, 6.0, .8); cuelga(o, 'colgante_guineo', -3.4, 13.7, 5.6, .7, 40); foco(o, .2, 11.5, 5.6)
N['puesto_a'] = o.ajusta(25, 18, 12).sombra(4.5, 40, .68).poda()
o = P(); armazon(o, 24, 9, 14.6, 16.6, 3.2, 'madera'); cuarto(o, 'madera', 15.0, .72)
k = 19; xs = np.linspace(-12.5, 12.5, k); o.tela([[V(x, 17.0-2.3*q_-.55*np.sin(q_*pi)*(.6+.4*np.cos(x*.75))+.12*np.sin(x*1.1), -5.0+12.8*q_) for x in xs] for q_ in np.linspace(0, 1, 5)], 'lona', ru=5, rv=2); cenefa(o, 25, 14.75, 7.8, 'lona', 1.5, 31, 5); mostrador(o, 23, 4.6, 2.0, 4.6)
o.tela([[V(x, y+.06*np.sin(x*2.1)-.10*abs(np.sin(x*.9))*(i > 1), z+.10*np.sin(x*1.6)*(i > 1)) for x in np.linspace(-11.4, -1.2, 13)] for i, (y, z) in enumerate(((4.80, .2), (4.80, 4.25), (4.55, 4.50), (1.7, 4.70)))][::-1], 'lenca', ru=4, rv=2)
for x, e in ((-9.4, .66), (-5.8, .76), (-2.6, .58)): q_ = P(); tinaja(q_, 2.4, 6, 9); o.mete(q_, (x, 4.8, 1.9), R3(0, rnd.uniform(-20, 20)), e)
bandeja(o, 3.4, 4.9, 2.3, 6.6, 4.2, F_['cebolla'], (2, 4), .92)
q_ = P(); canasto(q_, 2.1, 2.4, 10, rep=4); q_.fruta((0, 2.35, 0), V(1.95, 1.1, 1.95), 'cilantro', ru=4); o.mete(q_, (9.2, 4.8, 2.0))
for x in (-8.5, -5.5, 4.5, 7.5): o.giro([(.0, 0), (.62, .05), (.80, .9), (.62, 1.75), (.36, 2.0), (.42, 2.2)], 'barro', 9, ru=2, c=(x, 9.15, -3.2))
for i in range(5): o.ajo((-1.8+i*1.1, 9.85, -3.2), .72, 'cebolla' if i % 2 else 'ajo')
cuelga(o, 'colgante_ajo', -7.5, 14.0, 6.0, .85); cuelga(o, 'colgante_guineo', 1.2, 14.0, 6.0, .85, 30); cuelga(o, 'colgante_ajo', 7.8, 14.0, 6.0, .85, 70); foco(o, 4.6, 11.8, 5.8); N['puesto_b'] = o.ajusta(25, 18, 12).sombra(4.5, 40, .68).poda()
o = P(); armazon(o, 24, 9, 14.2, 17.2, 3.2); techo(o, 17.6, 14.35, -5.2, 7.8, 25); cuarto(o, 'adobe', 15.5, .92)
mostrador(o, 14.8, 4.6, 2.0, 4.6, x=-4.2, bajo='madera')
bandeja(o, -7.9, 4.9, 2.2, 7.0, 4.3, F_['sandia'], (2, 3), 1.22, 10); bandeja(o, -.4, 4.9, 2.2, 7.2, 4.3, F_['mango'], (2, 4), .98)
saco(o, 4.4, 5.2, p=(9.2, 0, 2.6), k=16, grano=4, seed=4); saco(o, 3.9, 4.6, p=(5.6, 0, .2), k=12, grano=0, seed=9)
for x, g_ in ((-9.2, 8), (-4.6, -10)):                                 # bolsas tejidas de mercado
    q_ = P()
    for z, fl in ((.75, 0), (-.75, 1)): q_.tela([[V(x_*(1.5+.25*t_), -4.4+2.7*t_, z*(1+.25*np.cos(x_*1.5)*np.sin(t_*pi))) for x_ in np.linspace(-1, 1, 4)] for t_ in np.linspace(0, 1, 3)], 'bolsa', ru=1, rv=.9)
    for s in (-1, 1): q_.tela([[V(s*(1.5+.25*t_), -4.4+2.7*t_, zz) for zz in (-.75, .75)] for t_ in (0, 1)], 'bolsa', ru=.4, rv=.9)
    for z in (.75, -.75): q_.cuerda([(-.9, -1.75, z), (-.6, -.6, z*.5), (0, 0, 0), (.6, -.6, z*.5), (.9, -1.75, z)], .10, 4, 6, t='bolsa', rep=.2)
    o.mete(q_, (x, 13.6, 6.0), R3(0, g_), .95)
for x in (-7.5, -4.6, 2.2): q_ = P(); canasto(q_, 1.05, 1.3, 9, asas=False, rep=3); q_.fruta((0, 1.3, 0), V(.95, .5, .95), 'maiz' if x > 0 else 'cafe', ru=2); o.mete(q_, (x, 9.15, -3.2))
cuelga(o, 'colgante_guineo', .6, 13.8, 6.0, .95, 15); cuelga(o, 'colgante_mango', 6.4, 13.8, 6.0, .8, 80); foco(o, 9.6, 11.3, 5.6); N['puesto_c'] = o.ajusta(25, 18, 12).sombra(4.5, 40, .68).poda()
# ---------- portal ----------
o = P()
for s in (-1, 1):
    for x, z in ((8.35, .5), (8.35, -.5), (7.55, .5), (7.55, -.5)): o.viga((s*x, 0, z), (s*x, 9.0, z), .62, tono=.95)
    for y in (1.6, 4.4, 7.4): o.cuerda([(s*7.95+.86*np.cos(a), y+.12*b, .86*np.sin(a)) for b in range(2) for a in np.linspace(0, 2*pi, 9)[:-1]], .13, 5)
    q_ = P(); canasto(q_, 1.0, 1.0, 9, asas=False, rep=3); q_.fruta((0, 1., 0), V(.92, .5, .92), 'cilantro', k=10, m=5, ru=3); o.mete(q_, (s*7.95, 9.2, 0))
    o.viga((s*7.6, 6.4, 0), (s*5.2, 9.0, 0), .42)
for i, (y, t) in enumerate(((9.05, 'madera'), (10.35, 'madera'))): 
    for s in (-1, 1): o.tabla((s*4.4, y, 0), (8.8, .5, .8), t=t)
for i in range(3): o.tabla((0, 9.38+i*.33-.02, .42), (9.4, .34, .16), R3(0, 0, rnd.uniform(-.4, .4)), 'turquesa')
k = 33; xs = np.linspace(-7.3, 7.3, k); o.tela([[V(x, 8.85-.55*(1-(x/7.3)**2)*0-.65*np.sin(pi*((x/7.3+1)*2 % 1))-q_*(1.1+.16*np.cos(i*pi)), .30+.12*np.sin(i*1.1)*q_) for i, x in enumerate(xs)] for q_ in (0, .5, 1)], 'lenca', ru=8, rv=1)
for x in (-5.4, 5.4): cuelga(o, 'colgante_guineo', x, 8.9, 0, .5)
for x in (-3.6, 0, 3.6): cuelga(o, 'colgante_ajo', x, 8.9, 0, .42)
N['portal'] = o.ajusta(18, 11, 2.4).sombra(2.4).poda()
BAJO[0] = False
# ---------- extras ----------
o = P(); xs = np.linspace(-9, 9, 19); f_ = lambda x: -2.2*(1-(x/9)**2); o.cuerda([(x, f_(x), 0) for x in xs], .055, 4, t='fierro', col=.25)
for x in np.linspace(-7.5, 7.5, 7): y = f_(x); o.fruta((x, y-.62, 0), V(.27, .36, .27), 'vidrio', k=8, m=5); o.giro([(.15, 0), (.16, .32), (0, .36)], 'fierro', 6, c=(x, y-.32, 0), col=.45)
N['tendido_focos'] = o.sombra(.6, 24, piso=False)
o = P()
for i in range(24): a, r = rnd.uniform(0, 2*pi), 2.2*rnd.random()**.6; o.grano((r*np.cos(a), .14+max(0, .28-.22*r)*rnd.random(), r*np.sin(a)*.8), .27, rnd.normal(size=3)*V(1, .15, 1))
N['granos_cafe'] = o.sombra(.6, 24)
# ---------- salida ----------
if __name__ == '__main__':
    parts = []; X = {}
    for n, o in N.items(): m = o.malla(); parts.append((n, m, 0)); a, b = o.limites(); X[n] = (len(m.f), (b-a).round(2).tolist())
    S = Mesh(); q_ = V(.5, 0, .5); S.add([(-.5, .02, -.5), (.5, .02, -.5), (.5, .02, .5), (-.5, .02, .5)], [(0, 0), (1, 0), (1, 1), (0, 1)], [(0, 2, 1), (0, 3, 2)], 'x', n=[(0, 1, 0)]*4); parts.append(('sombra', S, 1))
    im = np.array(Image.open(SRC+'/fondo.jpg').resize((2300, 986), Image.LANCZOS)).astype(float); im = im[526:986]; l = gf(im.mean(-1), 1.5); lin_ = np.zeros(2300, int)
    from scipy.ndimage import median_filter
    F = np.array(Image.open(SRC+'/fondo.jpg').resize((2300, 986), Image.LANCZOS)).astype(float); L = gf(F.mean(-1), 2); g_ = np.gradient(L, axis=0); y0 = np.array([next((y for y in range(330, 700) if L[y, x] < L[250:330, x].mean()-14), 600) for x in range(2300)]); y0 = np.minimum(median_filter(y0, 25), 640); y = np.arange(986)[:, None]; al = np.clip((y-y0[None]+2)/5, 0, 1)*255
    top = 986-460+0; F = F[986-440:986]; al = al[986-440:986]; k = np.linspace(0, 1, 252)[None, :, None]; mz = lambda q_: np.concatenate([q_[:, 2048:]*(1-k)+q_[:, :252]*k, q_[:, 252:2048]], 1); D_ = mz(np.concatenate([F, al[..., None]], -1)); fo = Image.fromarray(np.clip(D_, 0, 255).astype(np.uint8), 'RGBA').resize((2048, 410), Image.LANCZOS); fo.q = 80
    yy, xx = np.mgrid[0:128, 0:128]/63.5-1; r = np.clip(1-np.maximum(np.hypot(xx, yy), 0), 0, 1); so = np.zeros((128, 128, 4)); so[..., :3] = V(26, 16, 10); so[..., 3] = 255*.72*(r*r*(3-2*r)); so = Image.fromarray(so.astype(np.uint8), 'RGBA'); so.q = 80
    B = Mesh(); B.add([(-100, 0, 0), (100, 0, 0), (100, 40, 0), (-100, 40, 0)], [(0, 1), (1, 1), (1, 0), (0, 0)], [(0, 1, 2), (0, 2, 3)], 'x', n=[(0, 0, 1)]*4); parts.append(('fondo', B, 2))
    mt = [material('mercado', 1.), {'name': 'sombra', 'alphaMode': 'BLEND', 'pbrMetallicRoughness': {'baseColorTexture': {'index': 3}, 'metallicFactor': 0, 'roughnessFactor': 1}}, {'name': 'fondo', 'alphaMode': 'BLEND', 'extensions': {'KHR_materials_unlit': {}}, 'pbrMetallicRoughness': {'baseColorTexture': {'index': 4}, 'metallicFactor': 0, 'roughnessFactor': 1}}]; mt[0]['pbrMetallicRoughness']['metallicFactor'] = 0; mt[0].pop('occlusionTexture')
    print(glb(TMP+'/kit_mercado.glb', parts, A.tex()+[so, fo], mats=mt)); [print(n, *x) for n, x in X.items()]
