"""Colmillín al volante del mototaxi. Origen = hueso `asiento`. Las garras van en los pedales del cajoncito y las plumas de la punta de las alas descansan sobre los puños:
todo se resuelve con cinemática inversa, así que nada se despega cuando el cuerpo se mueve."""
from base import *
import colmillin_anim as A
from colmillin_anim import Body, m2q, inv, tail, face, wing, mirq, N, blink
ESC = .85; SEAT = V(0, .76, -.13); mm = lambda x, y, z: (V(x, y, z)-SEAT)/ESC                     # metros del mototaxi -> unidades del modelo
MC = mm(0, .98, -.52); GRIP = mm(.40, 1.02, -.44); PED = mm(.105, .716, -.42)
def base_(d, t): y = nrm(d); z = nrm(t-y*(t @ y)); return np.stack([np.cross(y, z), y, z], 1)
def fk(rig, P, b):
    ch = [b]
    while rig.par[ch[0]]: ch.insert(0, rig.par[ch[0]])
    q, x, last = V(0, 0, 0, 1), V(0, 0, 0), None
    for n in ch: r = P.get(n, V(0, 0, 0, 1)); rq, rt = (r[0], V(0, 0, 0) if r[1] is None else r[1]) if isinstance(r, tuple) else (r, V(0, 0, 0)); x = x+q2m(q) @ (rig.pos[n]-(rig.pos[last] if last else 0)+rt); q = A.qm(q, rq); last = n
    return q, x
def clips_moto(rig):
    B = Body(rig); FN = A.clips(rig); A.FACE_N.update(rig.brow); viejo = {c.name: c for c in FN}; qm = A.qm; C = []
    def ala(P, s, T, codo=(.5, -.55, .55), mano=(-.2, -.45, -.85), cae=(.55, -.75, .30), k=.52, abre=0., vib=0., p=0., ph=0.):
        """lleva la muñeca a T (mundo). codo: hacia dónde sale el codo; mano: rumbo de las plumas de la punta; cae: hacia dónde cuelgan las plumas"""
        n = 'wing_'+N[s]; m = V(s, 1, 1); cq, S0 = fk(rig, P, 'chest'); S0 = S0+q2m(cq) @ (rig.pos[n]-rig.pos['chest']); a, b_, c = rig.pos[n], rig.pos[n+'_2'], rig.pos[n+'_3']; L1, L2 = np.linalg.norm(b_-a), np.linalg.norm(c-b_); d = np.asarray(T, float)-S0; L = np.linalg.norm(d); u = d/L; L = min(L, (L1+L2)*.995)
        pl = V(*codo)*m; pl = nrm(pl-u*(pl @ u)); al = np.arccos(np.clip((L1**2+L*L-L2**2)/(2*L1*L), -1, 1)); E_ = S0+(u*np.cos(al)+pl*np.sin(al))*L1; W_ = S0+u*L; ca = nrm(V(*cae)*m); z = V(0, 0, 1); up = V(0, 1, 0)
        def Rw(d1, d0): return base_(d1, ca) @ base_(d0, z).T
        q1, q2, q3 = m2q(Rw(E_-S0, b_-a)), m2q(Rw(W_-E_, c-b_)), m2q(Rw(V(*mano)*m, rig.pos[n+'_p4']-c)); P[n] = qm(inv(cq), q1); P[n+'_2'] = qm(inv(q1), q2); P[n+'_3'] = (qm(inv(q2), q3), None, k)
        f = lambda i, g=1.: vib*g*(np.sin(2*pi*(p*7+ph+i*.17))+.5*np.sin(2*pi*(p*11+ph*2+i*.31)))
        for i, a_ in enumerate((26, 17, 9, 0)): P[n+'_p%d' % (i+1)] = (lambda q: q if s > 0 else mirq(q))(Q(Rq(Z_, 10+f(i, .6)), Rq(Y_, a_*(1-abre)-abre*(3-i)*6), Rq(X_, f(i+1))))
        for i, nn in enumerate(('_s1', '_s2', '_t')): P[n+nn] = ((lambda q: q if s > 0 else mirq(q))(Q(Rq(X_, f(4+i, 1.3)), Rq(Y_, (-20, -26, 16)[i]*(1-abre)))), None, (.60, .60, .72)[i])
        return P
    def puno(s, giro):
        """muñeca detrás y encima del puño, girando con el manubrio"""
        R = ry(np.radians(giro)); g = GRIP*V(s, 1, 1); return MC+R @ (g+V(s*.065, .115, .135)-MC), R
    def man(p, giro=0., lean=0., inc=0., cab=(0, 0, 0), y=0., x=0., vib=1., mira=0., cuello=0., fc=None, alas=True, colaj=0., hat=0., z=0., jaw=0, pecho=(0, 0, 0), cola=0., libre=()):
        b2 = sn(p, .1, 2); P = {}; hq = Q(Rq(Z_, lean), Rq(X_, -6-inc)); hp = V(x, .118+y+.006*vib*b2, -.02+z); P['root'] = V(0, 0, 0, 1); P['hips'] = (hq, hp-rig.pos['hips'])
        P['chest'] = E(-5-inc*.4+1.2*vib*sn(p, .2, 2)+pecho[0], mira*.18+pecho[1], -lean*.25+pecho[2]); P['neck'] = E(4+inc*.5+cuello, mira*.36, -lean*.35); P['head'] = E(5+inc*.5-1.2*vib*sn(p, .3, 2)+cab[0], mira*.46+cab[1], -lean*.45+cab[2]); P['jaw'] = Rq(X_, jaw); P['hat'] = (E(hat, 0, 0), V(0, .0022*abs(hat), 0))
        feet = {s: (PED*V(s, 1, 1)+V(0, .030, .012), Q(Rq(Y_, 6*s), Rq(X_, 8)), -16) for s in (1, -1) if s not in libre}
        B.legs(P, feet, hq, hp-rig.pos['hips'])
        for s in (1, -1):
            if alas is True or s in (alas or ()): T, R = puno(s, giro); ala(P, s, T, mano=R @ (V(-.30*s, -.50, -.80))*V(s, 1, 1), p=p, ph=.3*s, vib=2.2*vib)
        # la cola cuelga por detrás del asiento y se mece con el viento
        tail(P, up=-34+colaj+3*sn(p, .2, 2), side=-lean*.8+cola, fan=3, wag=5*vib, p=p, k=2); face(P, **(fc or dict(br=6+b2, ang=-14, up=-.16, lo=.22, gaze=(mira*.12, 0)))); return P
    def ez(t): t = float(np.clip(t, 0, 1)); return t*t*(3-2*t)
    def sec(p, K):
        for (a, A_), (b_, B_) in zip(K, K[1:]):
            if p <= b_: return mix(A_, B_, ez((p-a)/(b_-a)))
        return K[-1][1]
    def viento(P, p, n=5, k=1.): q, t = P['hat']; P['hat'] = (qm(q, Rq(X_, k*1.4*sn(p, 0, n))), t+V(0, .003*k*abs(sn(p, 0, n)), 0)); return P
    def add(n, d, f, fps=30): C.append(Clip(n, d, f, fps))
    # ---------- manejar ----------
    def manejar(p):
        m = float(kf(p, (0, 0), (.16, 0), (.24, -16), (.36, -16), (.44, 0), (.66, 0), (.74, 14), (.84, 14), (.92, 0), (1, 0))); bl = blink(p, .55, .022); return viento(man(p, mira=m, lean=1.2*sn(p, .1), fc=dict(br=6-4*bl+sn(p, .1, 2), ang=-14, up=max(-.16, bl), lo=.22, gaze=(m*.5, 0))), p, 9)
    add('manejar', 3.0, manejar)
    def curva(p, k): return viento(man(p, giro=20*k, lean=15*k, inc=7, x=-.035*k, mira=26*k, cola=-10*k, fc=dict(br=3, ang=2, up=.02, lo=.30, gaze=(12*k, 0))), p, 4)
    add('curva_izq', 1.0, lambda p: curva(p, 1)); add('curva_der', 1.0, lambda p: curva(p, -1))
    def derrape(p, k):                                    # contravolante, cuerpo colgado hacia adentro
        P = man(p, giro=k*(-26+4*sn(p, 0, 2)), lean=20*k+3*sn(p, .2, 3), inc=12, x=-.05*k, mira=34*k, y=-.01, vib=1.8, jaw=9, cola=-22*k, fc=dict(br=(1, 7), ang=(10, 0), up=.05, lo=.40, gaze=(14*k, 0))); return viento(P, p, 6, 1.6)
    add('derrape_izq', 1.0, lambda p: derrape(p, 1)); add('derrape_der', 1.0, lambda p: derrape(p, -1))
    ini = manejar(0)
    # ---------- espejo: mira atrás por el retrovisor derecho y levanta una ceja ----------
    def espejo(p):
        a = man(p, lean=-5, mira=-50, cab=(-6, -6, 10), fc=dict(br=(13, 2), ang=(-8, 8), up=(-.12, .16), lo=.25, gaze=(-16, 8))); c = man(p, lean=-5, mira=-50, cab=(-3, -6, 6), fc=dict(br=(4, 0), ang=(12, 14), up=.22, lo=.35, gaze=(-18, 8))); return viento(sec(p, [(0, ini), (.18, a), (.48, a), (.56, c), (.78, c), (1, ini)]), p, 7)
    add('espejo', 2.2, espejo)
    # ---------- bocina: la punta del ala izquierda aprieta la perilla ----------
    def bocina(p):
        def toca(k, fcx): P = man(p, mira=8, lean=2, alas=(1,), inc=4, jaw=6*k, fc=fcx); H_ = mm(-.30, 1.03, -.40); return ala(P, -1, H_+V(-.06, .10, .135), mano=(-.30, -.52-.25*k, -.78), p=p, k=.52)
        sq = max(0, np.sin(p*4*np.pi))**.5 if p < .5 else 0; w = float(kf(p, (0, 0), (.05, 1), (.52, 1), (.72, 0), (1, 0))); return mix(man(p, 0), toca(sq, dict(br=8, ang=-6, up=-.1+.25*sq, lo=.5, gaze=(0, 0))), np.clip(w, 0, 1))
    add('bocina', 1.0, bocina)
    # ---------- festejo: un ala al aire, con aletazo ----------
    def festeja(p):
        def alto_(f, j): 
            P = man(p, lean=-5, inc=-7, y=.02, jaw=j, mira=0, cab=(8, 0, -8), alas=(-1,), hat=-3, fc=dict(br=10, ang=-8, up=.05, lo=.78, pup=1.15), colaj=16); wing(P, 1, roll=12+f*.8, sweep=30, fold=.0, pitch=52, tip=26+f*.8, fan=6); return P
        baja = man(p, inc=12, y=-.02, fc=dict(br=2, ang=-6, up=.3, lo=.5)); g = 16*np.sin(2*pi*(p*5)); return sec(p, [(0, ini), (.12, baja), (.26, alto_(g, 30)), (.74, alto_(g, 26)), (1, ini)])
    add('festeja', 1.8, festeja)
    # ---------- susto ----------
    def susto(p):
        t = np.sin(p*2*pi*15)*(1 if .2 < p < .6 else 0); a = man(p, inc=-14, y=.045, cab=(-6+t, 2*t, 0), jaw=32, hat=16, colaj=24, vib=.3, fc=dict(br=13, ang=-20, up=-.24, lo=0, pup=.5)); c = man(p, inc=15, y=-.03, cuello=8, cab=(t, 3*t, 0), jaw=8, hat=2, fc=dict(br=9, ang=-20, up=-.18, lo=.1, pup=.62)); return sec(p, [(0, ini), (.10, a), (.22, a), (.36, c), (.62, c), (1, ini)])
    add('susto', 1.5, susto)
    # ---------- choque: latigazo y mareo ----------
    def choque(p):
        g = float(kf(p, (0, 0), (.1, 18), (.35, -12), (.6, 5), (1, 0))); w = np.exp(-p*3)*np.sin(p*14); f = man(p, giro=g, inc=26, y=.02, cuello=-20, cab=(-16, 0, 6), jaw=22, hat=-16, z=-.03, vib=.4, fc=dict(br=-6, ang=14, up=.95, lo=.6)); r = man(p, giro=g, inc=-20, cuello=20, cab=(16, 6, -8), jaw=14, hat=20, colaj=20, fc=dict(br=12, ang=-18, up=-.2, pup=.6)); m = man(p, giro=g, lean=8*w, cab=(4, 14*sn(p, 0, 3), 12*sn(p, .25, 3)), jaw=6, hat=6, fc=dict(br=(8, 0), ang=(-14, -4), up=(.1, .45), lo=.2, gaze=(14*sn(p, 0, 4), 10*sn(p, .25, 4)), pup=.8)); return sec(p, [(0, ini), (.10, f), (.26, r), (.44, m), (.76, m), (1, ini)])
    add('choque', 1.1, choque)
    # ---------- salto (mismo tiempo que salto del mototaxi) ----------
    def salto(p):
        a = man(p, inc=16, y=-.045, cuello=6, vib=.3, fc=dict(br=0, ang=8, up=.18, lo=.35)); c = man(p, inc=-4, y=.085, cab=(8, 0, 0), jaw=26, hat=14, colaj=34, vib=.3, fc=dict(br=12, ang=-14, up=-.2, lo=.5, pup=1.1)); d = man(p, inc=6, y=.06, cab=(10, 0, 0), jaw=10, hat=8, colaj=26, vib=.3, fc=dict(br=8, ang=-14, up=-.18, lo=.2, pup=.8)); e = man(p, inc=22, y=-.06, cuello=10, cab=(6, 0, 0), hat=-6, colaj=-10, vib=.3, fc=dict(br=-4, ang=10, up=.85, lo=.6)); f = man(p, inc=-3, y=.02, vib=.5, fc=dict(br=9, ang=-10, up=-.1, lo=.6)); return sec(p, [(0, ini), (.10, a), (.28, c), (.52, c), (.70, d), (.80, e), (.90, f), (1, ini)])
    add('salto', 1.2, salto)
    # ---------- sombrero: el viento se lo arranca y lo atrapa con la punta del ala ----------
    def sombrero(p):
        ojos = dict(br=13, ang=-16, up=-.24, pup=.6, gaze=(0, 24)); nor = man(p, inc=4); ve = man(p, inc=-6, cab=(20, 0, 0), jaw=20, fc=ojos)
        def agarra(k, y_, z_, fcx=ojos):
            P = man(p, inc=-4, lean=3, cab=(12*k, 0, 0), jaw=12*k, alas=(-1,), fc=fcx); hq, hx = fk(rig, P, 'head'); return ala(P, 1, hx+q2m(hq) @ V(.30, .20+y_, .02+z_), codo=(.9, -.1, .3), mano=(-.55, .62, .05), cae=(.4, -.2, .9), k=.55)
        P = sec(p, [(0, ini), (.16, nor), (.26, ve), (.42, agarra(1, .06, .14)), (.60, agarra(.4, .0, 0)), (.76, agarra(0, 0, 0, dict(br=8, ang=-8, up=.7, lo=.7))), (1, ini)])
        dy = float(kf(p, (0, 0), (.12, .0), (.22, .07), (.33, .13), (.42, .12), (.60, .02), (.66, 0), (1, 0))); dz = float(kf(p, (0, 0), (.14, .0), (.24, .06), (.34, .14), (.42, .13), (.60, 0), (1, 0))); an = float(kf(p, (0, 0), (.13, 8), (.24, 26), (.34, 38), (.46, 24), (.60, 2), (.64, 0), (1, 0))); P['hat'] = (Q(Rq(X_, an), Rq(Z_, .5*an*np.sin(p*22))), V(0, max(dy, 0), max(dz, 0))); return P
    add('sombrero', 2.0, sombrero)
    # ---------- despega: deja el mototaxi y sale volando por el lado izquierdo abierto; termina donde empieza fly ----------
    FLY = viejo['fly'].fn; DES = V(-1.55, 1.15, -.55)
    def corre(P, d, k=1.): q, t = P['hips']; P['hips'] = (q, t+np.asarray(d, float)); return P
    def despega(p):
        mira_ = man(p, mira=46, lean=6, inc=4, cab=(6, 0, 0), fc=dict(br=9, ang=-6, up=-.1, gaze=(10, 10))); enc = man(p, mira=40, lean=12, inc=20, y=-.045, fc=dict(br=0, ang=10, up=.25, lo=.4))
        def fuera(pos, ro, pt, f_, lean): 
            hq = Q(Rq(Y_, 18*(1-f_)), Rq(Z_, lean), Rq(X_, pt)); P = {'root': V(0, 0, 0, 1), 'hips': (hq, V(*pos)), 'chest': E(-8, 0, 0), 'neck': E(12, 0, 0), 'head': E(20, 0, 0), 'jaw': Rq(X_, 10)}; hp = rig.pos['hips']+V(*pos); HM = q2m(hq); B.legs(P, {s: (hp+HM @ V(.09*s, -.15, .12), Q(hq, Rq(X_, 40)), 26) for s in (1, -1)}, hq, V(*pos))
            for s in (1, -1): wing(P, s, roll=ro, sweep=6, fold=.0 if f_ > .3 else .45, pitch=24, tip=-ro*.35, fan=10)
            tail(P, up=-4, fan=8); return face(P, br=8, ang=-4, up=-.12, lo=.35)
        a = fuera((-.42, .22, -.02), 26, -30, .1, 24); b_ = fuera((-.98, .52, -.18), 66, -18, .6, 10); c = fuera((-1.25, .82, -.34), -48, -26, 1, 2)
        if p < .72: return sec(p, [(0, ini), (.17, mira_), (.30, enc), (.42, a), (.56, b_), (.70, c), (.72, c)])
        q = (p-.72)/.28; f = FLY((.50+.50*q) % 1); f = corre(f, DES+V(0, -.10*(1-ez(q)), 0)); f['board'] = V(0, 0, 0, 1); return mix(c, f, ez(q/.7))
    add('despega', 1.9, despega)
    for n in ('fly', 'glide', 'bank_left', 'bank_right', 'dive', 'idle', 'win', 'look_back'): C.append(viejo[n])
    return C
DESPEGA = tuple(float(x) for x in np.round(V(-1.55, 1.15, -.55)*ESC, 3))
