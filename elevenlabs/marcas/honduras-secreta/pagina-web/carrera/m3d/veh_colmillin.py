"""Mototaxi de carreras de Colmillín: diseño propio. Caja roja con persianas, llantas de tacos, eje con resortes, toldo de colores y respaldo de tela lenca."""
from partes import *
limpia(); basicos(); M = Modelo()
rojo = pintura('rojo', (186, 14, 14)); mat('rojo_res', (214, 40, 26), rug=.4, mugre=.5, polvo=.4); piso = mat('piso', (52, 48, 45), rug=.8, polvo=.8, relieve=.3); cuero('vinilo', (70, 37, 26), gasto=.1, var=.1); cuero('ribete', (84, 48, 30), relieve=.3, gasto=0, var=.08)
COL = [(226, 58, 44), (240, 134, 34), (248, 200, 46), (66, 158, 74), (40, 116, 196), (118, 68, 160)]
def lona(N, co):
    s = N.n('ShaderNodeSeparateXYZ', {0: co}).outputs; x = N.ma('MULTIPLY_ADD', s[0], 1/1.24, .5); r = N.n('ShaderNodeValToRGB', {0: x}); cr_ = r.color_ramp; cr_.interpolation = 'CONSTANT'
    while len(cr_.elements) < 6: cr_.elements.new(.5)
    for i, e in enumerate(cr_.elements): e.position = i/6; e.color = (*[v*.86+.02 for v in lin(COL[i])], 1)
    t = N.n('ShaderNodeTexWave', {'Scale': 40., 'Vector': co}, wave_type='BANDS', bands_direction='X').outputs[1]; t2 = N.n('ShaderNodeTexWave', {'Scale': 40., 'Vector': co}, wave_type='BANDS', bands_direction='Y').outputs[1]
    cost = N.ma('ABSOLUTE', N.ma('SUBTRACT', N.ma('FRACT', N.ma('MULTIPLY', x, 6.)), .5)); c = N.mez(N.rampa(cost, .455, .49), r.outputs[0], (.05, .03, .02, 1)); return c, N.ma('ADD', N.ma('MULTIPLY', N.ma('ADD', t, t2), .25), N.ma('MULTIPLY', N.rampa(cost, .49, .44), .6))
mat('lona', rug=.82, var=.14, mugre=.5, polvo=.0, relieve=.25, fino=30., extra=lona, oc=.5); mat('lenca', img=D+'/ref/lenca.webp', rug=.92, polvo=.15, relieve=.5); mat('logo', img=D+'/ref/calcomania.webp', rug=.35, mugre=.35, polvo=.12, relieve=.0, var=.03)
PR, PD, NO = (.33, .24), (.33, .20), {}
EJ = .30; R_, RW, FR = .38, V(.655, EJ, .70), V(0, EJ, -.90)              # el piso queda en y=-.08; al final sube todo
C = 'cuerpo'; M.nodo(C); M.nodo('rueda_td', RW, C); M.nodo('rueda_ti', RW*V(-1, 1, 1), C); M.nodo('rueda_d', FR, C); M.nodo('piloto', (0, .86, -.12), C); M.nodo('cabeza', (0, 1.36, -.16), 'piloto')
# ---------- caja trasera: lámina en U con costillas prensadas ----------
YB, YT, HX, ZT, ZA = .49, 1.0, .525, 1.0, .20
def planta(t, off=0.):
    """recorrido en planta de la U: t 0..1 de adelante-izquierda, atrás, a adelante-derecha"""
    r = .13; hx, zt = HX+off, ZT+off; seg = [(-hx, ZA), (-hx, zt-r)]+[(-hx+r-r*np.cos(a), zt-r+r*np.sin(a)) for a in np.linspace(0, pi/2, 6)[1:-1]]+[(-hx+r, zt), (0, zt), (hx-r, zt)]+[(hx-r+r*np.sin(a), zt-r+r*np.cos(a)) for a in np.linspace(0, pi/2, 6)[1:-1]]+[(hx, zt-r), (hx, ZA)]; return seg
ys = [.49, .51, .56, .60, .605, .635, .64, .74, .84, .845, .875, .88, .95, .985, 1.0]; of = [-.02, -.004, 0, 0, .012, .012, 0, .006, .004, .016, .016, .004, 0, .012, .012]
M.add(C, concha([[V(x, y, z) for x, z in planta(0, o)] for y, o in zip(ys, of)][::-1], .022), rojo, peso=1.25, duro=50)
M.add(C, tubo([V(x, 1.005, z) for x, z in planta(0, .004)], .017, 6), rojo, peso=.8)
# puerta del motor con persianas, bisagras y pasador
def marco(w, h, y, z, g, r, m, x=0, b=.008, **k): M.add(C, placa(rect(w, h, r, 3), g, (x, y, z), (1, 0, 0), (0, 1, 0), b), m, **k)
ZP = ZT+.044; marco(.69, .36, .748, ZT+.022, .044, .035, rojo, peso=1.4)
for s in (-1, 1): persiana(M, C, (s*.15, .835, ZP), .26, .15, 4, (1, 0, 0), (0, 1, 0), (0, 0, 1), rojo)
for y in (.67, .84): M.add(C, tubo([(-.355, y-.028, ZP), (-.355, y+.028, ZP)], .012, 6), 'acero'); marco(.05, .035, y, ZP+.002, .006, .008, 'acero', x=-.322, b=0)
M.add(C, torno([(0, .03), (.017, .028), (.02, .0)], (.305, .70, ZP), (0, 0, 1), 10), 'cromo', cierra=False); M.add(C, caja((.305, .683, ZP+.03), (.014, .07, .012), b=.004), 'cromo')
tornillos(M, C, [(x, y, ZP) for x in (-.315, .315) for y in (.592, .905)], (0, 0, 1), .009)
# calcomanía de la marca
P = np.array([[V(x, y, ZP+.0015) for x in (-.145, .145)] for y in (.728, .590)]); M.add(C, (P.reshape(-1, 3), np.array([[0, 2, 1], [1, 2, 3]])), 'logo', uv=np.array([(0, 1), (1, 1), (0, 0), (1, 0)], float), peso=2.6, cierra=False, hacia=(0, 0, 1))
# luces traseras
for s in (-1, 1):
    x = s*.432; marco(.098, .235, .79, ZT+.018, .036, .022, 'negro', x=x, peso=1.); marco(.074, .078, .853, ZT+.040, .026, .014, 'ambar', x=x, peso=1.6, b=.009); marco(.074, .112, .748, ZT+.040, .026, .014, 'rojo_luz', x=x, peso=1.6, b=.009)
# defensa, faldón y ganchos
M.add(C, tubo([(-.60, .50, .80), (-.585, .495, .98), (-.52, .49, 1.055), (0, .485, 1.075), (.52, .49, 1.055), (.585, .495, .98), (.60, .50, .80)], .034, 8, 17), 'negro', peso=.9)
for s in (-1, 1): M.add(C, tubo([(s*.30, .50, 1.06), (s*.30, .53, .93)], .02, 6), 'hierro'); M.add(C, torno([(.036, -.022), (.036, .022)], (s*.30, .486, 1.076), (1, 0, 0), 10), 'rojo_res', cierra=False)
M.add(C, tubo([(-.05, .43, 1.09), (-.045, .395, 1.12), (0, .38, 1.13), (.045, .395, 1.12), (.05, .43, 1.09)], .012, 6), 'acero')
# ---------- salpicaderas sobre las llantas ----------
for s in (1,):
    an = np.radians(np.linspace(34, 152, 12)); sec = [(.425, -.15), (.440, -.09), (.446, -.045), (.458, -.035), (.460, .035), (.448, .045), (.442, .09), (.430, .130), (.40, .140)]
    G = [[V(s*(RW[0]+x), RW[1]+.02+r*np.sin(t)*1.02, RW[2]-r*np.cos(t)*1.04) for r, x in sec] for t in an]; M.espejo(C, concha(G, .014), rojo, peso=1.0, duro=50)
    M.espejo(C, tubo([V(RW[0]+.145, RW[1]+.02+.402*np.sin(t)*1.02, RW[2]-.402*np.cos(t)*1.04) for t in an], .011, 5), 'negro', peso=.6)
for a in np.radians((46, 140)): M.espejo(C, torno([(.013, 0), (.011, .007), (0, .009)], (RW[0]+.085, RW[1]+.02+.449*np.sin(a), RW[2]-.449*np.cos(a)), (0, np.sin(a), -np.cos(a)), 6), 'acero', cierra=False)
# ---------- piso, chasis y mecánica ----------
M.add(C, caja((0, .478, .12), (.99, .034, 1.62), b=.01), piso, peso=.5)
for x in np.linspace(-.42, .42, 8): M.add(C, caja((x, .498, -.32), (.022, .012, .52), b=.004), 'acero', peso=.4)
for s in (-1, 1): M.add(C, tubo([(s*.30, .43, -.62), (s*.32, .42, 0), (s*.31, .44, .98)], (.032), 6), 'negro', peso=.5)
M.add(C, tubo([(-.56, EJ, .70), (.56, EJ, .70)], .034, 10), 'hierro', peso=.9); M.add(C, torno([(0, -.10), (.05, -.095), (.105, -.05), (.118, 0), (.105, .05), (.05, .095), (0, .10)], (0, EJ, .70), (0, 0, 1), 14), 'hierro', peso=1.)
M.add(C, torno([(.128, -.012), (.128, .012)], (0, EJ, .70), (0, 0, 1), 14), 'acero', cierra=False); tornillos(M, C, [(.095*np.cos(a), EJ+.095*np.sin(a), .785) for a in np.arange(0, 2*pi, pi/4)], (0, 0, 1), .01)
for s in (-1, 1):
    resorte(M, C, (s*.36, EJ, .76), (s*.33, .55, .88), .046, 5, .011); M.add(C, tubo([(s*.40, EJ-.01, .68), (s*.30, .42, .12)], .018, 6), 'acero', peso=.6); M.add(C, torno([(.06, -.02), (.06, .02)], (s*.50, EJ, .70), (1, 0, 0), 12), 'acero', cierra=False)
M.add(C, tubo([(.20, .38, .30), (.21, .34, .70), (.20, .375, .92)], [.03, .06, .06], 9), 'acero', peso=.7); M.add(C, tubo([(.20, .375, .90), (.20, .375, 1.10), (.20, .388, 1.13)], .024, 8), 'cromo', peso=.8); M.add(C, torno([(.022, .0), (.0, -.03)], (.20, .388, 1.128), (0, .2, 1), 8), 'negro', cierra=False)
# ---------- asientos ----------
M.add(C, caja((0, .62, .62), (.98, .27, .44), b=.02), rojo, peso=.6)
for x in (-.33, 0, .33): M.add(C, cojin((x, .80, .61), (.345, .14, .47)), 'vinilo', peso=.9); M.add(C, cojin((x, .97, .875), (.345, .30, .13), rx(np.radians(10))), 'vinilo', peso=1.1)
g = [(.80, .795), (.87, .800), (.98, .815), (1.085, .843), (1.133, .872), (1.135, .905), (1.09, .945), (1.03, .955)]; xs = np.linspace(-.30, .30, 7); P = [[V(x, y+.004*np.cos(x*30), z+(.006*np.sin(x*21))) for x in xs] for y, z in g]; v, f, _ = concha(P, .010); a = np.linspace(0, 1, len(g)); uv = np.array([(i/6*1.0, .02+.96*j) for j in a for i in range(7)]*2); M.add(C, (v, f), 'lenca', uv=uv, peso=1.3, duro=60)
for j, (y, z) in ((0, g[0]), (7, g[-1])):                                   # flecos
    for x in np.linspace(-.29, .29, 12): M.add(C, tubo([(x, y, z), (x+.004, y-.045, z+(.006 if j else -.01))], [.010, .013], 4), 'rojo_res' if int(x*100) % 2 else 'ambar_t', peso=.35)
mat('ambar_t', (238, 180, 50), rug=.9, mugre=.4, polvo=.1)
M.add(C, caja((0, .655, -.12), (.36, .28, .30), b=.02), 'negro', peso=.5); M.add(C, cojin((0, .825, -.12), (.56, .10, .42)), 'vinilo', peso=.9); M.add(C, cojin((0, .935, .115), (.40, .12, .06), rx(np.radians(8))), 'vinilo', peso=.9)
for s in (-1, 1): M.add(C, tubo([(s*.14, .80, .06), (s*.14, .94, .12)], .014, 6), 'negro', peso=.5)
# ---------- trompa ----------
def trompa(y, t):
    """t -1..1 de lado a lado por el frente"""
    zf = float(np.interp(y, [.50, .56, .66, .80, .95, 1.08, 1.17, 1.22], [-.60, -.645, -.69, -.715, -.705, -.675, -.635, -.60])); hx = float(np.interp(y, [.50, .60, .75, 1.0, 1.22], [.43, .475, .50, .51, .49])); zb = -.34; a = t*pi/2; return V(hx*np.sign(t)*abs(np.sin(a))**.55, y, zb-(zb-zf)*max(np.cos(a), 0)**.55)
ts = np.linspace(-1, 1, 17); yy = [.50, .53, .60, .66, .665, .70, .705, .80, .90, .99, .995, 1.02, 1.025, 1.10, 1.17, 1.22]; sal = [0, 0, 0, 0, .012, .012, 0, 0, 0, 0, .010, .010, 0, 0, 0, 0]
cen = V(0, 0, -.40); G = []
for y, o in zip(yy, sal): G.append([(lambda p: p+nrm((p-cen)*V(1, 0, 1))*o)(trompa(y, t)) for t in ts])
M.add(C, concha(G[::-1], .024), rojo, peso=1., duro=50)
M.add(C, tubo([trompa(1.225, t) for t in ts], .017, 6), 'negro', peso=.6)
for s in (-1, 1): M.add(C, tubo([trompa(y, s) for y in (.50, .70, .95, 1.22)], .017, 6), 'negro', peso=.6); M.add(C, tubo([(s*.505, .50, -.34), (s*.52, .485, 0), (s*.525, .50, .22)], .024, 6), 'negro', peso=.7)
M.add(C, placa([(-.45, 0), (.45, 0), (.44, .17), (-.44, .17)], .02, (0, 1.10, -.56), (1, 0, 0), (0, .75, .65), .006), 'negro', peso=.6)   # tablero
for x, r in ((0, .065), (-.16, .038), (.16, .038)): M.add(C, torno([(r, 0), (r, .022), (r*.86, .026), (r*.84, .014), (0, .014)], (x, 1.175, -.515), (0, .5, .85), 14), 'cromo', peso=.8, cierra=False)
M.add(C, torno([(.0, .012), (.055, .012)], (0, 1.177, -.512), (0, .5, .85), 12), 'claro', cierra=False)
# faro, luces y parrilla de bambú (nada de marca)
fc = V(0, .86, -.72); M.add(C, torno([(0, -.02), (.085, -.02), (.112, .03), (.115, .075), (.098, .085), (.094, .066)], fc, (0, 0, -1), 20), 'cromo', peso=1., cierra=False); M.add(C, torno([(0, .092), (.05, .087), (.096, .066)], fc, (0, 0, -1), 20), 'claro', peso=1.3, cierra=False)
for s in (-1, 1): p = trompa(.86, s*.60); M.add(C, torno([(0, .035), (.030, .030), (.040, .008), (.040, -.02)], p, (s*.45, 0, -1), 12), 'ambar', peso=1.2, cierra=False)
# salpicadera delantera y horquilla
an = np.radians(np.linspace(38, 150, 12)); sec = [(.415, -.135), (.436, -.12), (.45, -.04), (.45, .04), (.436, .12), (.415, .135)]; G = [[V(x, FR[1]+r*np.sin(t), FR[2]-r*np.cos(t)) for r, x in sec] for t in an]; M.add(C, concha(G, .014), rojo, peso=1., duro=50)
for s in (-1, 1): M.add(C, tubo([(s*.135, EJ, -.90), (s*.135, .60, -.82), (s*.10, .74, -.74)], .022, 7), 'hierro', peso=.7); resorte(M, C, (s*.175, EJ+.03, -.88), (s*.165, .62, -.77), .034, 5, .009)
M.add(C, tubo([(-.17, EJ, -.90), (.17, EJ, -.90)], .016, 6), 'acero', peso=.5)
# ---------- jaula, parabrisas y barandas ----------
ARR = 1.78
for s in (-1, 1):
    M.add(C, tubo([(s*.49, 1.20, -.36), (s*.485, 1.5, -.33), (s*.47, 1.83, -.24)], .020, 7), rojo, peso=.8); M.add(C, tubo([(s*.40, 1.22, -.60), (s*.40, 1.5, -.52), (s*.41, 1.83, -.40)], .017, 6), 'negro', peso=.7)
    M.add(C, tubo([(s*.525, .97, .24), (s*.525, 1.4, .24), (s*.50, 1.84, .22)], .018, 7), rojo, peso=.8); M.add(C, tubo([(s*.505, .97, .93), (s*.505, 1.4, .95), (s*.50, 1.82, .97)], .021, 7), rojo, peso=1.); M.add(C, tubo([(s*.505, 1.45, .95), (s*.505, 1.60, .84), (s*.50, 1.835, .72)], .013, 6), rojo, peso=.8)
    M.add(C, tubo([(s*.525, 1.16, .24), (s*.527, 1.20, .5), (s*.51, 1.16, .94)], .013, 6), 'negro', peso=.7); M.add(C, tubo([(s*.50, 1.83, -.38), (s*.50, 1.85, .3), (s*.50, 1.825, .98)], .017, 6), 'negro', peso=.6)
    # espejos
    c = V(s*.70, 1.40, -.50); M.add(C, tubo([(s*.485, 1.30, -.36), (s*.60, 1.36, -.46), c], .010, 6, 6), 'negro', peso=.7); n = nrm(V(-s*.25, 0, 1)); P = [[c+n*h+R*np.cos(t)*np.cross(V(0, 1, 0), n)*.085+V(0, .11, 0)*R*np.sin(t) for t in np.linspace(0, 2*pi, 14, endpoint=False)] for R, h in ((.45, -.045), (.92, -.03), (1.05, .0), (1.0, .014))]; M.add(C, anillos(P), 'negro', peso=.9); q = [c+n*.0155+R_x*np.cross(V(0, 1, 0), n)*.076*np.cos(t)+V(0, .10, 0)*np.sin(t) for R_x in (1,) for t in np.linspace(0, 2*pi, 14, endpoint=False)]; M.add(C, (np.array(q+[c+n*.0155]), np.array([(i, (i+1) % 14, 14) for i in range(14)])), 'espejo', peso=1., cierra=False, hacia=n)
mat('espejo', (214, 226, 232), rug=.05, met=1., var=.03, mugre=.3, polvo=.08)
for z, y in ((-.40, 1.832), (.22, 1.85), (.97, 1.825)): M.add(C, tubo([(-.50, y, z), (-.3, y+.055, z), (0, y+.075, z), (.3, y+.055, z), (.50, y, z)], .015, 6), 'negro', peso=.5)
M.add(C, tubo([(-.02, 1.24, -.60), (.18, 1.55, -.50)], .007, 5), 'negro', peso=.5); M.add(C, caja((.20, 1.50, -.525), (.02, .32, .012), rz(-.55) @ rx(.33), b=0), 'negro', peso=.5)
# ---------- toldo de lona con ribete de cuero ----------
def toldo(u, w):
    """u -1..1 lado; w 0..1 de adelante a atrás"""
    z = -.56+w*1.62; arco = 1.86+.115*(1-abs(u)**2.6)-.035*(2*w-1)**2; panza = -.016*np.sin(w*3*pi)**2*(1-u*u); return V(u*.605, arco+panza, z)
us = np.r_[-1, -.94, np.linspace(-.8, .8, 9), .94, 1]; ws = np.linspace(0, 1, 13); G = [[toldo(u, w) for u in us] for w in ws]
M.add(C, concha(G, .016), 'lona', peso=1.35, duro=60)
def falda(ps, ns, h0=.075):
    """caída de cuero con ondas, colgando del borde"""
    P = []
    for j, (k, o) in enumerate(((0., 0.), (.45, .012), (1., .006))): P.append([p+n*(o+.010*np.sin(i*1.9)*k)-V(0, (h0+.018*np.cos(i*2.1))*k, 0) for i, (p, n) in enumerate(zip(ps, ns))])
    M.add(C, concha(P, .009), 'ribete', peso=1.2, duro=60)
b = [toldo(u, 1.)+V(0, .010, .002) for u in np.linspace(-1, 1, 17)]; falda(b, [V(0, 0, 1)]*17); b = [toldo(u, 0.)+V(0, .010, 0) for u in np.linspace(1, -1, 13)]; falda(b, [V(0, 0, -1)]*13, .055)
for s in (-1, 1): b = [toldo(s, w)+V(0, .010, 0) for w in (np.linspace(0, 1, 15) if s < 0 else np.linspace(1, 0, 15))]; falda(b, [V(s, 0, 0)]*15, .055)
M.add(C, tubo([toldo(u, 1)+V(0, .008, .004) for u in np.linspace(-1, 1, 15)], .012, 5), 'ribete', peso=.8)
for s in (-1, 1): M.add(C, tubo([toldo(s, w)+V(0, .008, 0) for w in np.linspace(0, 1, 11)], .012, 5), 'ribete', peso=.7)
# borlas del parabrisas
for i, x in enumerate(np.linspace(-.34, .34, 9)): M.add(C, tubo([(x, 1.86, -.40), (x, 1.80, -.40), (x, 1.765, -.40)], [.004, .013, .016], 5), ('rojo_res', 'ambar_t', 'azul')[i % 3], peso=.4)
mat('azul', (34, 92, 184), rug=.8, mugre=.4, polvo=.1)
# manubrio
mc = V(0, 1.10, -.51); g_ = [V(s*.40, 1.12, -.43) for s in (-1, 1)]; M.add(C, tubo([(0, .72, -.70), (0, 1.10, -.52)], .024, 8), 'hierro', peso=.6); M.add(C, tubo([g_[0], (-.22, 1.10, -.49), mc, (.22, 1.10, -.49), g_[1]], .015, 7, 11), 'cromo', peso=.8)
for s, p in zip((-1, 1), g_): o = nrm(V(s*.18, .02, .06)); M.add(C, tubo([p-o*.07, p-o*.06, p+o*.05, p+o*.06], [.023, .020, .020, .024], 8), 'hule', peso=.8); M.add(C, tubo([p-o*.06+V(0, 0, -.03), p+V(0, -.01, -.055), p+o*.06+V(0, -.006, -.05)], .007, 5), 'cromo', peso=.5)
# banderita de Honduras en la antena
M.add(C, tubo([(-.50, 1.0, .97), (-.515, 1.6, 1.0), (-.54, 2.12, 1.05)], [.010, .008, .005], 6), 'negro', peso=.8)
P = [[V(-.537-.0+.02*np.sin(a*5)*a, 2.10-b*.17-.03*a, 1.05+.27*a) for a in np.linspace(0, 1, 9)] for b in np.linspace(0, 1, 4)]; v, f, _ = concha(P, .004); uv = np.array([(i/8, 1-j/3) for j in range(4) for i in range(9)]*2); M.add(C, (v, f), 'bandera', uv=uv, peso=1.5, duro=60)
mat('bandera', img=D+'/ref/bandera.webp', rug=.8, mugre=.2, polvo=.0, relieve=.1, oc=.3)
# ---------- ruedas (una sola horneada aparte; la izquierda es su espejo) ----------
rueda(M, 'rueda_td', RW, R_, .245, 'rin', .55, 15, 22, 1, peso=1.15); rueda(M, 'rueda_d', FR, R_, .20, 'rin', .55, 15, 20, 0, peso=.95)
M.corr = {'rueda_td': V(4, 0, 0), 'rueda_d': V(7, 0, 0)}                # se hornean lejos del cuerpo: la sombra no queda pegada a un lado de la llanta
# ---------- Colmillín: malla de siempre, sentado y manejando ----------
CAB = ('head', 'jaw', 'hat', 'lid_r', 'lidb_r', 'eye_r', 'pupil_r', 'lid_l', 'lidb_l', 'eye_l', 'pupil_l', 'brow_r', 'brow_l'); u = 688/2048; v0 = 1360/2048; REG = {0: (0, v0, .5, 1), 1: (.5, v0, 1, 1)}
arg = dict(ruta=ruta_glb('cop_colmillin'), clip='manejar', t=0., O=(0, .872+.08, -.10), esc=.96, cabeza=CAB, region=REG, tex_i=(0, 1, 2, 3, 4, 5))
p0, T_ = conductor(razon=.46, **arg); p1, _ = conductor(razon=.13, **arg)
if __name__ == '__main__':
    publica('veh_colmillin', M, pil=(p0, p1), texs={(0, 1360, 1024, 688): T_[:3], (1024, 1360, 1024, 688): T_[3:]}, ruedas={'rueda_ti': ('rueda_td', True)}, sube=.08, pleno={'*': .42, 'rueda_td': .80, 'rueda_d': .68}, lod={'*': .155, 'rueda_td': .22, 'rueda_d': .20}, muestras=int(os.environ.get('MUESTRAS', 16)))
