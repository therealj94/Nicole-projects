"""Don Guazalo de siempre (malla de ../../m3d/guazalo.py, sin tocarla) con las animaciones de Copán: maneja con una mano y con la otra cuida el jade."""
from base import *
import runpy, io, contextlib, ast, guazalo_anim as GA
orig = GA.clips
def nuevas(rig):
    V0 = orig(rig); viejo = {c.name: c for c in V0}; h = {}
    def saca(f, prof=0):
        for n, c in zip(f.__code__.co_freevars, f.__closure__ or ()):
            v = c.cell_contents
            if n not in h or n == 'f': h[n] = v
            if callable(v) and hasattr(v, '__code__') and prof < 5 and n != 'f': saca(v, prof+1)
            elif n == 'f' and callable(v) and prof < 5: saca(v, prof+1)
    for n in ('point', 'scare', 'villain', 'drive', 'idle'): saca(viejo[n].fn)
    sit, tramo, dedos, base, arm, tl, lid, ears, gesto = (h[k] for k in ('sit', 'tramo', 'dedos', 'base', 'arm', 'tl', 'lid', 'ears', 'gesto')); blink = GA.blink; C = []
    rig.bone('jade', rig.pos['arm_l_hand']+V(-.045, -.062, -.004), 'arm_l_hand')
    add = lambda n, d, f, fps=30: C.append(Clip(n, d, f, fps))
    from manejo_anim import fk, base_
    from colmillin_anim import m2q, inv, qm
    def brazo(P, s, T, codo=(.75, -.65, .1), palma=(0, 1, 0), rumbo=(-.2, .1, -1), k=1.22):
        """lleva la muñeca a T (marco del pecho en reposo, para que siga al cuerpo). palma: lado de arriba de la mano; rumbo: hacia dónde apuntan los dedos"""
        n = 'arm_'+'rl'[s < 0]; m = V(s, 1, 1); cq, x0 = fk(rig, P, 'chest'); CM = q2m(cq); S0 = x0+CM @ (rig.pos[n]-rig.pos['chest']); a, b_, c, e = (rig.pos[n+x] for x in ('', '_2', '_hand', '_dedos')); L1, L2 = np.linalg.norm(b_-a)*k, np.linalg.norm(c-b_)*k; d = V(*T)*m-S0; L = np.linalg.norm(d); u = d/L; L = min(L, (L1+L2)*.995); pl = V(*codo)*m; pl = nrm(pl-u*(pl @ u)); al = np.arccos(np.clip((L1**2+L*L-L2**2)/(2*L1*L), -1, 1)); E_ = S0+(u*np.cos(al)+pl*np.sin(al))*L1; W_ = S0+u*L; y = V(0, 1, 0)
        def q_(d1, r1, d0): return m2q(base_(d1, r1) @ base_(d0, y).T)
        q1, q2, q3 = q_(E_-S0, V(0, .3, 1)+pl*.0+V(0, .7, 0), b_-a), q_(W_-E_, V(0, 1, .2), c-b_), q_(V(*rumbo)*m, V(*palma)*m, e-c); P[n] = (qm(inv(cq), q1), None, k); P[n+'_2'] = qm(inv(q1), q2); P[n+'_hand'] = qm(inv(q2), q3); return P
    RUEDA = V(.125, .43, -.245)
    def va(p, ver=0., apuro=0., b=0., **k):
        """ver 0 camino .. 1 jade; apuro: se echa adelante"""
        t = sn(p, 0, 2); d = dict(chest=(-4-10*apuro+1.5*t, 6*ver, 2*ver), neck=(-6*ver, 10*ver, 0), head=(-3*ver+2*sn(p, -.1, 2), 20*ver, 6*ver), jaw=4+5*apuro+2*t, hat=-2*sn(p, -.2, 2), up=.006*t, R_=(36+5*sn(p), 62, 30-4*sn(p), 0, (0, 0, -8)), L_=(34+2*t, 66, 74+10*ver, -18, (0, 0, 0)), tail=(26+20*apuro, 60, 10), lids=(.12+.2*ver+b, .12+.2*ver+b), ear=-8-10*apuro+6*ver, ang=(-10*ver-4*(1-ver)+8*apuro, -10*ver-4*(1-ver)+8*apuro), br=4+3*ver, tor=0, son=0, di=.01); jm = k.pop('jade', V(.055, .425+.045*ver, -.295)); rm = k.pop('mano', RUEDA+V(.0, .012*sn(p), 0)); pj = k.pop('palma', (.1, -1, -.25)); rj = k.pop('rumbo', (-.75, .15, -.45)); d.update(k); P = sit(p, **d); brazo(P, -1, jm, palma=pj, rumbo=rj); brazo(P, 1, rm, palma=(.2, .7, .5), rumbo=(-.35, -.25, -.9)); dedos(P, -1, .30); dedos(P, 1, .55); return P
    # maneja y a cada rato baja la vista al jade
    add('jade_mira', 3.6, lambda p: va(p, float(kf(p, (0, 0), (.12, 0), (.19, 1), (.36, 1), (.42, 0), (.60, 0), (.65, 1), (.76, 1), (.82, 0), (1, 0))), .25, .8*blink(p, .40, .02)+.8*blink(p, .80, .02)))
    add('jade_apura', 1.2, lambda p: va(p, 0, 1, ear=-26, br=2))
    ini = va(0, 0, .25)
    def protege(p):                                       # brinco del camino: lo abraza contra el pecho
        ab = va(p, .8, 0, chest=(-20, 10, 4), neck=(-10, 14, 0), head=(-14, 26, 8), hat=8, up=-.02, jade=V(.03, .56, -.225), mano=V(.02, .50, -.27), lids=.95, ang=-18, br=2, ear=-26, jaw=2); alza = va(p, .3, 0, chest=(10, 0, 0), head=(10, 10, 0), up=.07, hat=16, jaw=24, jade=V(.07, .66, -.27), lids=-.1, ang=-20, br=14, ear=-20); mira_ = va(p, 1, 0, ang=-14, br=8, jaw=6); return tramo(p, [(0, ini), (.14, alza), (.30, ab), (.52, ab), (.68, mira_), (.84, mira_), (1, ini)])
    add('jade_protege', 1.9, protege)
    def grita(p):                                         # "¡Quitate, que no hay tiempo!": voltea atrás, angustiado, y vuelve a ver adelante
        s_ = sn(p, 0, 7) if .2 < p < .66 else 0; at = va(p, 0, 0, chest=(0, -40, 0), neck=(-2, -48, 0), head=(6+4*s_, -58, -4), jaw=20+12*s_, hat=-3*s_, mano=V(.36, .60+.03*s_, .16), ang=(4, -6), br=(4, 9), lids=.02, ear=-20, di=.4, up=.005*s_); return tramo(p, [(0, ini), (.16, at), (.66, at), (.80, va(p, 1, .2)), (.90, va(p, 1, .2)), (1, ini)])
    add('grita', 2.6, grita)
    # sentado en el suelo del vehículo, sin aire, con el jade en el regazo
    def aire(p): a = sn(p); return va(p, .9+.1*sn(p, .2), 0, chest=(-16+7*a, 6, 0), head=(-4-5*a, 16, 6), jaw=16+7*a, up=-.012+.010*a, jade=V(.04, .40, -.27), mano=V(.19, .33, -.16), lids=.45, ang=-18, br=5-2*a, ear=-26, tail=(8, 60, 4))
    add('sin_aire', 1.6, aire)
    def muestra(p):                                       # le tiende el jade a Colmillín: "No es para mí"
        of = va(p, .3, 0, chest=(-6, -18, 0), neck=(0, -20, 0), head=(0, -28, 6), jaw=8+4*sn(p, 0, 4), jade=V(.12, .56, -.36), mano=V(.19, .33, -.16), lids=.10, ang=-20, br=9, ear=-22, tail=(8, 60, 4)); return tramo(p, [(0, aire(0)), (.35, of), (1, of)])
    add('muestra', 2.2, muestra)
    for n in ('drive', 'idle', 'run', 'look_back', 'scare', 'trip', 'laugh'): C.append(viejo[n])
    return C
GA.clips = nuevas; b = io.StringIO()
with contextlib.redirect_stdout(b): runpy.run_path(K+'/guazalo.py', run_name='__main__')
d = ast.literal_eval(b.getvalue().strip().splitlines()[-1])
d['nota'] = 'Poner en el nodo asiento de cop_chatarra. Hueso jade (mano izquierda): colgar ahi cop_jade.glb en (0,0,0). En bucle: jade_mira 3.6 (la normal: maneja y baja la vista al jade dos veces), jade_apura 1.2, sin_aire 1.6. Una vez: jade_protege 1.9 (bache), grita 2.6 (Quitate, que no hay tiempo), muestra 2.2 (queda tendiendo el jade; empieza en sin_aire). Los demas son los de siempre.'
print(d)
