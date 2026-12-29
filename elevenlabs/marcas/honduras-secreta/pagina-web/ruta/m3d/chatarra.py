"""La Chatarra: cayuco de tablas con llantas, hamaca de toldo, olla-motor y ventilador. Piezas sueltas con pivote para romperse.
Origen en la línea del agua; proa hacia -Z."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from organico import *
H = os.path.dirname(os.path.abspath(__file__)); OUT = sys.argv[1]; AT = 1024
tx = sheet(H+'/ref/materiales.webp'); ref = sheet(H+'/../ref/chatarra.png'); k = ref.shape[1]/2576
atlas = np.zeros((AT, AT, 3))+100; UV = {}
def put(n, im, x, y, w, h): atlas[y:y+h, x:x+w] = cv2.resize(np.clip(im, 0, 255).astype(np.uint8), (w, h), interpolation=cv2.INTER_AREA); UV[n] = ((x+3)/AT, (y+3)/AT, (x+w-3)/AT, (y+h-3)/AT)
tl = lambda c, r: tx[r*378+4:(r+1)*378-4, c*336+4:(c+1)*336-4]
def seam(im):                                           # espejo: casa en los dos bordes
    return np.concatenate([im, im[:, ::-1]], 1)
put('casco', seam(tl(0, 0)), 0, 0, 512, 320); put('dentro', seam(tl(0, 0)[60:260])*.62, 0, 320, 512, 160)
put('zinc', tl(1, 0), 512, 0, 192, 160); st = tl(2, 0); put('hamaca', st*V(1.12, 1.08, 1.0), 704, 0, 192, 256); put('alu', (tl(3, 0)-150)*1.25*V(.82, .82, .84)+88, 512, 160, 192, 160)
put('banda', tl(0, 1), 0, 480, 128, 256); put('caoba', tl(1, 1), 128, 480, 192, 128); put('oxido', seam(tl(2, 1)[:, 60:270]), 320, 480, 192, 128); r_ = tl(3, 1); put('cuerda', cv2.warpAffine(r_.astype(np.uint8), cv2.getRotationMatrix2D((164, 185), -31, 2.0), (328, 370))[120:250, 20:300], 512, 320, 192, 64)
def crop(x0, y0, x1, y1): return ref[int(y0*k):int(y1*k), int(x0*k):int(x1*k)]
put('llanta', crop(942, 563, 1116, 743), 128, 608, 192, 192); put('palo', crop(1062, 330, 1069, 400).transpose(1, 0, 2) if 0 else tl(0, 0)[122:180]*V(.62, .60, .58), 320, 608, 192, 32); put('faro', crop(318, 452, 382, 520), 896, 0, 128, 128)
y, x = np.mgrid[0:128, 0:128]; g = np.hypot(x-63.5, y-63.5)/64; q = V(176, 255, 196)*(1.02-.35*g**3)[..., None]*(1-.10*(np.sin(x*.55) > .5))[..., None]; put('luz', np.where((g > .86)[..., None], V(66, 104, 78), q), 896, 0, 128, 128); put('verde', np.zeros((8, 8, 3))+V(78, 122, 92), 896, 128, 128, 32); put('negro', np.zeros((8, 8, 3))+V(34, 32, 31), 896, 160, 64, 32); put('beige', np.zeros((8, 8, 3))+V(176, 152, 112), 960, 160, 64, 32)
for i, c in enumerate(((186, 52, 58), (214, 164, 62), (52, 132, 132))): put('fl%d' % i, np.zeros((8, 8, 3))+V(*c)*np.linspace(.8, 1.1, 8)[:, None, None], 896+i*40, 192, 40, 60)
def sub(n, u0=0, v0=0, u1=1, v1=1): a = UV[n]; return (a[0]+(a[2]-a[0])*u0, a[1]+(a[3]-a[1])*v0, a[0]+(a[2]-a[0])*u1, a[1]+(a[3]-a[1])*v1)
parts = []; piv = {}
def piece(n, p=(0, 0, 0)): m = Mesh(); parts.append((n, m, 0, V(*p))); return m
def rod(m, A, B, r, uv, k=6, r2=None, mid=None):
    C = [A, B] if mid is None else [A, *mid, B]; v, u, f = tube([V(*c) for c in C], list(np.linspace(r, r2 or r, len(C))), k, uv, cap=r > .012); u = np.array(u); a = uv; un = (u-[a[0], a[1]])/[a[2]-a[0], a[3]-a[1]]; m.add(v, np.stack([a[0]+un[:, 1]*(a[2]-a[0]), a[1]+un[:, 0]*(a[3]-a[1])], 1), f, 'x')
def knot(m, c, ax, r, n=2, w=.014):
    """vueltas de cuerda alrededor de un palo"""
    ax = nrm(V(*ax)); s = nrm(np.cross(ax, (.3, .1, 1))); t = np.cross(ax, s); C = [V(*c)+ax*((i/6-n/2)*w*1.7)+(s*np.cos(2*pi*i/6)+t*np.sin(2*pi*i/6))*r for i in range(0, 6*n+1)]; v, u, f = tube(C, [w]*len(C), 3, sub('cuerda', 0, 0, 1, 1)); m.add(v, u[:, ::-1]*0+np.stack([UV['cuerda'][0]+(u[:, 1]-UV['cuerda'][1])/(UV['cuerda'][3]-UV['cuerda'][1])*(UV['cuerda'][2]-UV['cuerda'][0]), UV['cuerda'][1]+(u[:, 0]-UV['cuerda'][0])/(UV['cuerda'][2]-UV['cuerda'][0])*(UV['cuerda'][3]-UV['cuerda'][1])], 1), f, 'x')
# ---------- casco ----------
Z = [-2.0, -1.9, -1.75, -1.5, -1.1, -.6, 0, .6, 1.1, 1.5, 1.8, 1.95]; Y1 = [.52, .49, .455, .41, .36, .33, .31, .33, .36, .40, .44, .47]; Y0 = [.46, .30, .14, 0, -.09, -.135, -.15, -.14, -.12, -.06, .06, .22]; W = [.02, .10, .20, .32, .425, .475, .485, .47, .42, .33, .22, .15]
zz = np.linspace(-2.0, 1.95, 21); y1, y0, w = [cr(Z, a, zz) for a in (Y1, Y0, W)]
def ring(i, off=0, lift=0):
    P = []
    for t in np.linspace(-1, 1, 11): a = abs(t); P.append(V(np.sign(t)*max(w[i]-off, .004)*np.sin(a*pi/2)**.72*(1 if a else 0), y0[i]+lift+(y1[i]-y0[i]-lift)*(a**1.75), zz[i]))
    return P
m = piece('casco'); G = np.array([ring(i) for i in range(21)]); v, _, f = grid(G); f = orient(v, f, np.array([(0, .25, z) for z in zz])); a = UV['casco']; un = np.array([(i/20*1.0, 1-abs(t)) for i in range(21) for t in np.linspace(-1, 1, 11)]); m.add(v, np.stack([a[0]+un[:, 0]*(a[2]-a[0]), a[1]+un[:, 1]*(a[3]-a[1])], 1), f, 'x')
FL = .07
def ring2(i): return [V(p[0], max(p[1], FL), p[2]) for p in ring(i, .035, .05)]
G = np.array([ring2(i) for i in range(1, 21)]); v, _, f = grid(G); f = orient(v, f, np.array([(0, .25, z) for z in zz]))[:, ::-1]; a = UV['dentro']; un = np.array([((i-1)/19, 1-abs(t)) for i in range(1, 21) for t in np.linspace(-1, 1, 11)]); m.add(v, np.stack([a[0]+un[:, 0]*(a[2]-a[0]), a[1]+un[:, 1]*(a[3]-a[1])], 1), f, 'x')
P = np.array(ring(20)); v = np.concatenate([P, P*V(.86, 1, 1)+V(0, .012, -.05)]); f = [(i, i+1, 10-i) for i in range(5)]+[(i+1, 9-i, 10-i) for i in range(5)]; f = np.array([t for t in f if len(set(t)) == 3]+[tuple(x+11 for x in t) for t in f if len(set(t)) == 3]); a = UV['casco']; m.add(v, np.stack([a[0]+(v[:, 0]+.2)*.3, a[1]+(.5-v[:, 1])*.5], 1), f, 'x')
for s in (1, -1):
    e = np.array([V(s*(w[i]-.012), y1[i]+.008, zz[i]) for i in range(21)]); v, u, f = tube(e, [(.036, .026)]*21, 5, (0, 0, 1, 1)); a = sub('casco', 0, .22, 1, .36); m.add(v, np.stack([a[0]+u[:, 1]*(a[2]-a[0]), a[1]+u[:, 0]*(a[3]-a[1])], 1), f, 'x')
    e = np.array([V(s*(w[i]*np.sin(.72*pi/2)**.72+.006), y0[i]+(y1[i]-y0[i])*.72**1.75, zz[i]) for i in range(1, 21)]); v, u, f = tube(e, [(.014, .02)]*20, 3, (0, 0, 1, 1)); m.add(v, np.stack([a[0]+u[:, 1]*(a[2]-a[0]), a[1]+u[:, 0]*(a[3]-a[1])], 1), f, 'x')
rod(m, (0, .56, -2.03), (0, -.10, -1.42), .036, sub('casco', 0, .4, .3, .52), 6, mid=[(0, .34, -1.95), (0, .10, -1.74)]); rod(m, (0, .54, 1.98), (0, -.10, 1.52), .045, sub('casco', 0, .4, .3, .52), 6, mid=[(0, .22, 1.96), (0, .02, 1.78)])
for z in (-1.12, -.62, .62, 1.28): i = int(np.argmin(abs(zz-z))); v, u, f, n = box((0, y1[i]-.10, z), (2*w[i]-.07, .032, .2), sub('casco', 0, .02, .5, .20)); m.add(v, u, f, 'x', n)
v, u, f, n = box((0, y1[0]-.02, -1.80), (.24, .03, .30), sub('casco', .5, .02, 1, .2)); m.add(v, u, f, 'x', n)
for z in (-.28, .2, .9): 
    i = int(np.argmin(abs(zz-z)))
    for s in (1, -1): rod(m, (s*(w[i]-.05), y1[i]-.03, z), (s*(w[i]*.82), FL+.02, z), .018, sub('dentro', 0, .1, .3, .3), 4)
# ---------- láminas de zinc clavadas ----------
def onhull(s, z, a, o=.012): W_, A, B = np.interp(z, zz, w), np.interp(z, zz, y0), np.interp(z, zz, y1); return V(s*(W_*np.sin(a*pi/2)**.72+o), A+(B-A)*a**1.75, z)
for j, (s, z0, z1, a0, a1) in enumerate(((1, -1.46, -1.02, .50, .93), (1, -.32, .10, .48, .84), (-1, -1.40, -1.0, .52, .92), (-1, .25, .72, .5, .9))):
    m = piece('lamina_%d' % (j+1), onhull(s, (z0+z1)/2, .7)); nx = 13; G = np.array([[onhull(s, z+.004*np.sin(i*2.1+j), a, .016+.009*(q % 2)) for q, z in enumerate(np.linspace(z0, z1, nx))] for i, a in enumerate(np.linspace(a1, a0, 4))]); v, u, f = grid(G, sub('zinc', 0, 0, 1, .8)); f = orient(v, f, np.array([(0, .2, z) for z in zz])); m.add(v, u, f, 'x')
# ---------- llantas ----------
R0 = .285; pf = [(.150, .055), (.160, .085), (.205, .098), (.252, .094), (.278, .072), (.285, .035), (.286, 0), (.285, -.035), (.278, -.072), (.252, -.094), (.205, -.098), (.160, -.085), (.150, -.055), (.150, .055)]; NK = 14
for j, (s, z) in enumerate(((1, -.86), (1, 1.02), (-1, -.86), (-1, 1.02))):
    i = int(np.argmin(abs(zz-z))); c = V(s*(w[i]+.115), .02, z); m = piece('llanta_%d' % (j+1), c); P = []; U = []
    for q in range(NK+1):
        th = 2*pi*q/NK
        for h, (r, xx) in enumerate(pf): P.append(c+V(xx, r*np.cos(th), r*np.sin(th))); U.append((q, h))
    P = np.array(P).reshape(NK+1, len(pf), 3); v, _, f = grid(P); f = orient(v, f, np.array([c+V(0, .218*np.cos(t), .218*np.sin(t)) for t in np.linspace(0, 2*pi, 25)])); vn = normals(v, f)
    B = UV['banda']; L = UV['llanta']; fs = []; fb = []
    for t in f: (fb if np.mean([pf[U[x][1]][0] for x in t]) > .27 or np.mean([pf[U[x][1]][0] for x in t]) < .157 else fs).append(t)
    ub = np.array([(B[0]+(B[2]-B[0])*(.5+pf[h][1]/.16), B[1]+(B[3]-B[1])*(abs((q/NK*4) % 2-1))) for q, h in U]); us = np.array([(L[0]+(L[2]-L[0])*(.5+.485*pf[h][0]/R0*np.sin(2*pi*q/NK)), L[1]+(L[3]-L[1])*(.5-.485*pf[h][0]/R0*np.cos(2*pi*q/NK))) for q, h in U])
    ub[:, 0] = np.clip(ub[:, 0], B[0], B[2])
    for ff, uu in ((fb, ub), (fs, us)): ff = np.array(ff); q, inv_ = np.unique(ff, return_inverse=True); m.add(v[q], uu[q], inv_.reshape(-1, 3), 'x', n=vn[q])
    for dz in (-.05, .045): 
        C = [c+V(-s*.17, y1[i]-c[1]-.05, dz), c+V(-s*.115, y1[i]-c[1]+.045, dz), c+V(-s*.03, .30, dz*1.1), c+V(s*.09, .265, dz*1.2), c+V(s*.115, .20, dz*1.2), c+V(s*.05, .13, dz*1.1), c+V(-s*.05, .13, dz)]; v, u, f = tube(C, [.017]*7, 4, (0, 0, 1, 1)); a = UV['cuerda']; m.add(v, np.stack([a[0]+u[:, 1]*(a[2]-a[0]), a[1]+u[:, 0]*(a[3]-a[1])], 1), f, 'x')
# ---------- postes, toldo de hamaca ----------
TOP = 1.98; PF = {1: V(.44, .30, -.80), -1: V(-.44, .30, -.80)}; TF = {1: V(.56, TOP-.18, -1.02), -1: V(-.56, TOP-.18, -1.02)}; m = piece('postes', (0, .3, -.8)); pu = UV['palo']
for s in (1, -1): rod(m, PF[s]-V(0, .18, 0), TF[s]+V(.01*s, .10, -.02), .030, pu, 6, .023, [PF[s]*.62+TF[s]*.38+V(.02*s, 0, .02), PF[s]*.3+TF[s]*.7-V(.012*s, 0, .01)]); knot(m, PF[s]+V(0, .04, 0), (0, 1, 0), .040, 3); knot(m, TF[s]-V(0, .02, 0), (0, 1, 0), .034, 3); knot(m, PF[s]*.5+TF[s]*.5, (0, 1, 0), .036, 2)
rod(m, TF[-1]-V(.08, 0, 0), TF[1]+V(.08, 0, 0), .022, pu, 6); PB = V(0, .30, 1.36); TB = V(0, TOP+.16, 1.46); mb = piece('poste_popa', PB); rod(mb, PB-V(0, .3, 0), TB+V(0, .08, 0), .034, pu, 6, .026, [PB*.5+TB*.5+V(.02, 0, .03)]); knot(mb, TB-V(0, .04, 0), (0, 1, 0), .038, 3)
hz0, hz1 = -.82, 1.02; m = piece('hamaca', (0, TOP-.22, .1)); ns, nw = 10, 7
def hp(a, b): z = hz0+(hz1-hz0)*a; sag = .20*(1-(2*a-1)**2); return V(b*(.50-.05*(1-(2*a-1)**2)), TOP-.17-sag+.045*a+.07*(b*b)*(1-(2*a-1)**2)+.008*np.sin(a*9+b*4), z)
G = np.array([[hp(a, b) for b in np.linspace(-1, 1, nw)] for a in np.linspace(0, 1, ns)]); v, u, f = grid(G, UV['hamaca']); up = np.cross(v[f[0][1]]-v[f[0][0]], v[f[0][2]]-v[f[0][0]])[1] > 0; f = f if up else f[:, ::-1]; m.add(v, u, f, 'x'); m.add(v-V(0, .006, 0), u, f[:, ::-1], 'x')
for a, s in ((0, -1), (1, 1)):
    A, B = hp(a, -1)+V(-.06, .01, .02*s), hp(a, 1)+V(.06, .01, .02*s); rod(m, A, B, .02, UV['caoba'], 6)
    for b in np.linspace(-1, 1, 7): tg = TB+V(0, -.03, -.04) if s > 0 else TF[1 if b > 0 else -1]+V(0, .0, .02); rod(m, hp(a, b)+V(0, .01, .02*s), tg, .0055, UV['beige'], 3)
for s in (1, -1):
    for i, a in enumerate(np.linspace(.03, .97, 14)): p = hp(a, s); q = p-V(-.004*s, .075+.012*(i % 2), 0); rod(m, p, q, .004, UV['beige'], 3); v, u, f = tube([q, q-V(0, .02, 0), q-V(0, .075, 0)], [.010, .014, .021], 3, UV['fl%d' % (i % 3)]); m.add(v, u, f, 'x')
# ---------- olla-motor, tubos, ventilador ----------
OC = V(0, .29, 1.0); m = piece('olla_motor', OC)
def lat(m, prof, c, n, uv, k_=14, R=None, sq=None):
    v, u, f = lathe(prof, k_, (0, 0, 0), uv); v = v if R is None else v @ R.T; v = v+V(*c); nn = np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]]); m.add(v, u, f[:, ::-1] if flip_(v, f, c, R) else f, 'x')
def flip_(v, f, c, R): ax = V(0, 1, 0) if R is None else R @ V(0, 1, 0); fc = v[f].mean(1)-V(*c); r = fc-np.outer(fc @ ax, ax); nn = np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]]); return np.einsum('ij,ij->', nn, r) < 0
lat(m, [(.0, 0), (.225, 0), (.24, .03), (.243, .25), (.255, .262), (.255, .275), (.24, .278)], OC, 0, UV['alu']); lat(m, [(.25, .276), (.24, .292), (.15, .315), (0, .325)], OC, 0, sub('alu', 0, 0, 1, .5))
rod(m, OC+V(-.05, .32, 0), OC+V(.05, .32, 0), .011, sub('alu', 0, .5, .4, .7), 5, mid=[OC+V(-.045, .365, 0), OC+V(.045, .365, 0)])
for s in (1, -1): rod(m, OC+V(s*.24, .2, -.06), OC+V(s*.24, .2, .06), .011, sub('alu', 0, .5, .4, .7), 5, mid=[OC+V(s*.30, .205, -.055), OC+V(s*.30, .205, .055)])
C = [OC+V(.20, .06, .06), OC+V(.33, .06, .10), OC+V(.39, .09, .12), OC+V(.40, .17, .13), OC+V(.44, .24, .14)]; v, u, f = tube(C, [.036, .036, .036, .04, .048], 8, UV['oxido'], cap=False); m.add(v, u, f, 'x'); v, u, f = tube([OC+V(.435, .235, .139), OC+V(.40, .17, .13)], [.044, .034], 8, UV['negro'], cap=False); m.add(v, u, f[:, ::-1], 'x')
VC = V(0, 1.14, 1.60); m = piece('tubos', (0, .35, 1.55)); ox = UV['oxido']
rod(m, (-.30, .22, 1.58), (.30, .22, 1.58), .026, ox, 7, mid=[(-.30, 1.02, 1.58), (-.28, 1.10, 1.58), (-.24, 1.13, 1.58), (.24, 1.13, 1.58), (.28, 1.10, 1.58), (.30, 1.02, 1.58)])
for s in (1, -1): knot(m, (.30*s, .44, 1.58), (0, 1, 0), .036, 3); lat(m, [(.034, 0), (.034, .07)], (.30*s, .96, 1.58), 0, ox, 8)
Rz = np.stack([V(1, 0, 0), V(0, 0, 1), V(0, -1, 0)], 1); lat(m, [(0, 0), (.09, 0), (.105, .02), (.105, .12), (.085, .14), (0, .14)], VC-V(0, 0, .07), 0, ox, 14, Rz); rod(m, OC+V(0, .30, .1), VC-V(0, .1, 0), .010, UV['negro'], 5, mid=[OC+V(.05, .38, .24), OC+V(-.02, .52, .42)])
FC = VC+V(0, 0, .14); m = piece('ventilador', FC); lat(m, [(0, -.04), (.055, -.04), (.075, -.02), (.075, .02), (.05, .04), (0, .055)], FC, 0, sub('oxido', 0, 0, 1, .6), 12, Rz)
for i in range(4):
    a = pi/4+i*pi/2; R = rz(a) ; t = ry(0) @ rx(np.radians(20)); prof = [(.07, .026), (.13, .03), (.17, .052), (.40, .072), (.52, .070), (.55, .045)]
    for sd in (1, -1): G = np.array([[FC+R @ (V(0, 0, 0)+np.array([r, 0, 0])+(rx(np.radians(22)) @ V(0, h*q, .006*sd))) for q in (-1, 1)] for r, h in prof]); v, u, f = grid(G); uu = np.array([(ax[0], ax[1]) for ax in [(sub('caoba')[0]+(sub('caoba')[2]-sub('caoba')[0])*(r-.07)/.5, sub('caoba')[1]+(sub('caoba')[3]-sub('caoba')[1])*(.5+q*.3)) for r, h in prof for q in (-1, 1)]]); nn = np.cross(v[f[0][1]]-v[f[0][0]], v[f[0][2]]-v[f[0][0]])[2]; m.add(v, uu, f if nn*sd > 0 else f[:, ::-1], 'x')
    rod(m, FC+R @ V(.05, 0, .008), FC+R @ V(.19, 0, .010), .016, ox, 4)
# ---------- silla (asiento en y=.40, z=.10) ----------
SY = .40; SZ = .12; m = piece('silla', (0, SY, SZ)); cu = UV['caoba']
def bx(c, s, n='caoba', R=np.eye(3)): v, u, f, nn = box(c, s, UV[n], R); m.add(v, u, f, 'x', nn)
bx((0, SY-.018, SZ), (.40, .036, .40))
for sx in (1, -1): bx((.17*sx, (SY+FL)/2-.02, SZ-.16), (.036, SY-FL-.02, .036)); bx((.17*sx, (SY+FL)/2-.02, SZ+.17), (.036, SY-FL-.02, .036)); rod(m, (.175*sx, SY-.02, SZ+.18), (.185*sx, SY+.52, SZ+.27), .02, cu, 5)
bx((0, SY+.47, SZ+.262), (.38, .10, .026), R=rx(np.radians(9)))
for x_ in (-.09, 0, .09): rod(m, (x_, SY, SZ+.185), (x_, SY+.44, SZ+.255), .011, cu, 4)
bx((0, SY-.22, SZ-.16), (.32, .026, .02))
# timón de manubrio delante de la silla, para la pose drive
m = piece('timon', (0, FL, -.36)); rod(m, (0, FL, -.36), (0, SY+.32, -.21), .02, ox, 6); th = np.linspace(0, 2*pi, 13); Rt = rx(np.radians(-62)); C = [V(0, SY+.34, -.20)+Rt @ V(  .14*np.cos(t), 0,   .14*np.sin(t)) for t in th]; v, u, f = tube(C, [.014]*13, 5, cu, cap=False); m.add(v, u, f, 'x')
for t in (0, 2.09, 4.19): rod(m, V(0, SY+.33, -.205), V(0, SY+.34, -.20)+Rt @ V(  .14*np.cos(t), 0,   .14*np.sin(t)), .009, ox, 4)
# ---------- faro ----------
LC = V(0, .74, -1.80); m = piece('faro', LC-V(0, .17, 0)); Rf = np.stack([V(1, 0, 0), V(0, .06, 1), V(0, 1, -.06)], 1); lat(m, [(0, .15), (.05, .145), (.095, .10), (.112, .03), (.115, -.03), (.108, -.04)], LC, 0, UV['verde'], 16, Rf)
v = np.array([LC+V(0, 0, -.045)]+[LC+V(.108*np.cos(t), .108*np.sin(t), -.038) for t in np.linspace(0, 2*pi, 17)]); f = np.array([(0, i, i+1) for i in range(1, 17)]); f = f if np.cross(v[1]-v[0], v[2]-v[0])[2] < 0 else f[:, ::-1]; a = UV['luz']; mL = Mesh(); mL.add(v, [((a[0]+a[2])/2, (a[1]+a[3])/2)]+[((a[0]+a[2])/2+(a[2]-a[0])*.5*np.cos(t), (a[1]+a[3])/2+(a[3]-a[1])*.5*np.sin(t)) for t in np.linspace(0, 2*pi, 17)], f, 'x', mat=0); parts.append(('faro_luz', mL, 1, LC-V(0, .17, 0)))
rod(m, LC-V(0, .21, 0), LC-V(0, .10, 0), .022, UV['verde'], 6); lat(m, [(.07, 0), (.066, .02), (0, .024)], LC-V(0, .225, 0), 0, UV['verde'], 10)
# ---------- ollas y sartenes colgando ----------
def rope(m, A, B, sag, r=.007): C = [V(*A)*(1-t)+V(*B)*t-V(0, sag*4*t*(1-t), 0) for t in np.linspace(0, 1, 7)]; v, u, f = tube(C, [r]*7, 3, UV['beige']); m.add(v, u, f, 'x')
jn = 0
for s in (1, -1):
    xo = np.interp(0, zz, w)+.03; hung = ((-.36, .115, .09), (.22, .07, .05), (.50, .135, .05)) if s > 0 else ((-.2, .13, .06), (.32, .09, .08)); m = piece('mecate_'+('r' if s > 0 else 'l'), (s*xo, .3, .08)); rope(m, (s*xo, .32, -.72), (s*xo, .32, .86), .07)
    for z, r, d in hung:
        jn += 1; yt = .32-.07*4*((z+.72)/1.58)*(1-(z+.72)/1.58); L = .06; c = V(s*(xo+.012), yt-L-r, z); m = piece('olla_%d' % jn, (s*xo, yt, z)); Rp = np.stack([V(0, 0, 1), V(s, 0, 0), V(0, s, 0)], 1); lat(m, [(r*.88, d), (r, .0), (r*1.07, -.006), (r*.96, 0)], c, 0, sub('alu', 0, 0, 1, .35), 11, Rp); lat(m, [(0, d*1.04), (r*.80, d*1.03), (r*.89, d*.97)], c, 0, sub('alu', .1, .3, .9, .9), 11, Rp); rod(m, c+V(0, r, 0), c+V(0, r+L+.015, 0), .010, sub('alu', 0, .5, .3, .7), 4)
piece('asiento', (0, .37, .14))
from colmillin_anim import Q, Rq
def drive(p):
    P = {'ventilador': Rq((0, 0, 1), -360*3*p), 'hamaca': E(1.6*sn(p, .1), 0, 2.2*sn(p)), 'olla_motor': (E(0, 0, .8*sn(p, 0, 9)), V(0, .004*sn(p, .2, 11), 0)), 'timon': E(0, 0, 0)}
    for i in range(5): P['olla_%d' % (i+1)] = E(9*sn(p, i*.21), 0, (1 if i < 3 else -1)*(4+4*sn(p, i*.17+.3, 2)))
    return P
if __name__ == '__main__':
    im = Image.fromarray(np.clip(atlas, 0, 255).astype(np.uint8)); im.save(OUT.replace('.glb', '_atlas.png')); mt = {'baseColorTexture': {'index': 0}, 'metallicFactor': 0}
    print({**glb(OUT, parts, [im], None, [Clip('drive', 1.6, drive)], 84, [{'name': 'chatarra', 'doubleSided': True, 'pbrMetallicRoughness': {**mt, 'roughnessFactor': .78}}, {'name': 'chatarra_luz', 'emissiveFactor': [.55, 1, .68], 'emissiveTexture': {'index': 0}, 'pbrMetallicRoughness': {**mt, 'roughnessFactor': .4}}]), 'piezas': [p[0] for p in parts],
        'nota': 'Origen en la línea del agua, proa -Z. Cada pieza es un nodo con pivote propio para romperse. drive: gira el ventilador y se mecen las ollas. Nodo asiento: ahí va Guazalo. faro_luz es emisivo.'})
