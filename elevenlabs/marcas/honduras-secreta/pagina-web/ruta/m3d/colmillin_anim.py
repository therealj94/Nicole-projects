"""Animaciones de Colmillín: surf en tabla y vuelo con sus alas. La tabla va colgada del hueso `board`."""
from kit import *
rad = np.radians
def Rq(ax, d): return qa(ax, rad(d))
X_, Y_, Z_ = (1, 0, 0), (0, 1, 0), (0, 0, 1)
def Q(*qs):
    o = V(0, 0, 0, 1)
    for q in qs: o = qm(o, q)
    return o
def inv(q): return q*V(-1, -1, -1, 1)
def m2q(m):
    w = np.sqrt(max(0, 1+m[0, 0]+m[1, 1]+m[2, 2]))/2
    if w > .05: return V((m[2, 1]-m[1, 2])/(4*w), (m[0, 2]-m[2, 0])/(4*w), (m[1, 0]-m[0, 1])/(4*w), w)
    i = int(np.argmax(np.diag(m))); j, k = (i+1) % 3, (i+2) % 3; s = 2*np.sqrt(1+m[i, i]-m[j, j]-m[k, k]); q = np.zeros(4); q[i] = s/4; q[j] = (m[j, i]+m[i, j])/s; q[k] = (m[k, i]+m[i, k])/s; q[3] = (m[k, j]-m[j, k])/s; return q
def mirq(q): return V(q[0], -q[1], -q[2], q[3])
N = {1: 'r', -1: 'l'}

def wing(P, s, roll=0, sweep=0, fold=0, pitch=0, tip=0, fan=0, flut=0, ph=0., p=0., lag=None, k=6):
    """roll: sube el ala · sweep: hacia adelante · fold 0..1 · pitch: baja el borde de atrás · tip: arquea la punta · fan: abre (+) o cierra las primarias
    flut: grados de vibración de las plumas con el viento, k ciclos enteros por animación"""
    w = 'wing_'+N[s]; f = fold; l = roll if lag is None else lag; d = l - roll; o = {}
    o[w] = Q(Rq(X_, pitch), Rq(Z_, roll), Rq(Y_, sweep - 72*f))
    o[w+'_2'] = Q(Rq(Z_, d*.45 + tip*.3), Rq(Y_, 142*f + sweep*.15)); o[w+'_3'] = Q(Rq(Z_, d*.55 + tip*.5), Rq(Y_, -150*f - sweep*.3))
    fl = lambda i: flut*np.sin(2*pi*(p*k + ph + i*.17)) + flut*.5*np.sin(2*pi*(p*(k*2-1) + ph*2 + i*.31))
    for i, a in enumerate((70, 48, 24, 2)): o[w+'_p%d' % (i+1)] = Q(Rq(Z_, tip*.28*(i+1)/2 + d*.12*(i+1) + fl(i)), Rq(Y_, a*f - fan*(3-i)*.33 + fl(i+2)*.4), Rq(X_, fl(i+1)*.8))
    o[w+'_s1'] = Q(Rq(X_, fl(5)*.8 - d*.15), Rq(Y_, -62*f)); o[w+'_s2'] = Q(Rq(X_, fl(6)*.8 - d*.2), Rq(Y_, -66*f)); o[w+'_t'] = Q(Rq(X_, fl(7)*.6), Rq(Y_, 58*f))
    P.update(o if s > 0 else {n: mirq(q) for n, q in o.items()})
def tail(P, up=0, side=0, fan=0, wag=0, p=0., ph=0., k=1):
    P['tail'] = Q(Rq(Y_, side*.5), Rq(X_, -up*.5)); P['tail_2'] = Q(Rq(Y_, side*.35 + wag*sn(p, ph-.12, k)*.5), Rq(X_, -up*.3 + wag*sn(p, ph-.1, k))); P['tail_3'] = Q(Rq(Y_, side*.35 + wag*sn(p, ph-.27, k)), Rq(X_, -up*.25 + wag*1.4*sn(p, ph-.24, k)))
    for s in (1, -1): P['tail_f'+N[s]] = Q(Rq(X_, -up*.5), Rq(Y_, fan*s + side*.4))
def lids(P, c, d=None):
    """0 abierto, 1 cerrado"""
    for s, v in ((1, c), (-1, c if d is None else d)): P['lid_'+N[s]] = Rq(X_, -125*v)
PX = 1.25/640
def face(P, br=0, ang=0, up=0, lo=0, gaze=(0, 0), pup=1., n=None):
    """br: ceja arriba (px) · ang: + enojo, - pena · up/lo: párpado de arriba/abajo 0..1 · gaze: (izquierda+, arriba+) · pup: tamaño de pupila. Un par (derecha, izquierda) hace gestos de un solo lado"""
    two = lambda v, i: v[i] if isinstance(v, (tuple, list)) else v
    for i, s in enumerate((1, -1)):
        k = N[s]; P['brow_'+k] = (Rq(FACE_N[s], -two(ang, i)*s), V(0, (two(br, i)-1.1*max(0, two(ang, i)-9))*PX, -.006)); P['lid_'+k] = Rq(X_, -125*two(up, i)); P['lidb_'+k] = Rq(X_, 74*two(lo, i)); P['eye_'+k] = Q(Rq(Y_, gaze[0]), Rq(X_, gaze[1])); P['pupil_'+k] = (V(0, 0, 0, 1), None, two(pup, i))
    return P
FACE_N = {1: V(.4, 0, -.9), -1: V(-.4, 0, -.9)}
def blink(p, at, w=.035): return float(np.exp(-((p-at)/w)**4))

class Body:
    """cuerpo + patas con IK sobre la tabla"""
    def __init__(s, rig): s.r = rig; s.L1 = np.linalg.norm(rig.pos['leg_r_2']-rig.pos['leg_r']); s.L2 = np.linalg.norm(rig.pos['leg_r_foot']-rig.pos['leg_r_2'])
    def legs(s, P, feet, hq, ht):
        """feet: {lado: (tobillo en mundo, quat del pie, encoger dedos)}"""
        r = s.r; hp = r.pos['hips'] + ht; HM = q2m(hq)
        for sd, (tg, fq, curl) in feet.items():
            n = 'leg_'+N[sd]; p0 = hp + HM @ (r.pos[n]-r.pos['hips']); d = tg - p0; L = np.linalg.norm(d); Lm = (s.L1+s.L2)*.998; u = d/L; L = min(L, Lm)
            pole = q2m(fq) @ V(.15*sd, 0, 1); pole = nrm(pole - u*(pole @ u)); a = np.arccos(np.clip((s.L1**2+L*L-s.L2**2)/(2*s.L1*L), -1, 1)); kn = p0 + (u*np.cos(a) + pole*np.sin(a))*s.L1; ft = p0 + u*L
            def basis(d, pl): y = nrm(d); z = nrm(pl - y*(pl @ y)); return np.stack([np.cross(y, z), y, z], 1)
            R0, R1 = r.pos[n+'_2']-r.pos[n], r.pos[n+'_foot']-r.pos[n+'_2']; zz = V(0, 0, 1)
            W1 = basis(kn-p0, pole) @ basis(R0, zz).T; W2 = basis(ft-kn, pole) @ basis(R1, zz).T; q1, q2 = m2q(W1), m2q(W2)
            P[n] = qm(inv(hq), q1); P[n+'_2'] = qm(inv(q1), q2); P[n+'_foot'] = qm(inv(q2), fq); P[n+'_toes'] = Rq(X_, curl)
    def pose(s, p, bq=None, bt=(0, 0, 0), h=0., hx=0., hz=0., yaw=0., lean=0., pitch=0., chest=(0, 0, 0), neck=(0, 0, 0), head=(0, 0, 0), stance=1., air=None, jaw=0, hat=0, grip=0):
        """bq/bt: giro y desplazamiento de la tabla (pivote en su superficie). stance 0: parado normal, 1: surfeando de lado.
        air: si viene, (posición relativa de tobillos, giro) y la tabla no manda"""
        P = {}; r = s.r; bq = V(0, 0, 0, 1) if bq is None else bq; bt = np.asarray(bt, float); BM = q2m(bq)
        dk = V(0, -.07, 0); P['board'] = (bq, bt + (BM @ V(0, -.07, 0)) - dk)      # gira alrededor de la cubierta
        hq = Q(Rq(Z_, lean), Rq(Y_, yaw), Rq(X_, pitch)); ht = BM @ V(hx, 0, hz) + bt + V(0, h, 0); P['hips'] = (hq, ht)
        P['chest'] = E(*chest); P['neck'] = E(*neck); P['head'] = E(*head); P['jaw'] = Rq(X_, jaw); P['hat'] = (E(hat, 0, 0), V(0, .0022*abs(hat), 0)); feet = {}
        for sd in (1, -1):
            a0 = r.pos['leg_'+N[sd]+'_foot']; st = V(.05*sd - .01, a0[1], .185*sd - .02); y0 = 34 if sd < 0 else 62; pf = a0*(1-stance) + st*stance
            if air is not None: q = Q(hq, Rq(X_, air[2])); feet[sd] = (r.pos['hips']+ht + q2m(hq) @ (V((.07+air[3])*sd, air[0], air[1])), q, air[4])
            else: feet[sd] = (BM @ pf + bt, Q(bq, Rq(Y_, (y0 if sd < 0 else y0)*stance)), grip)
        s.legs(P, feet, hq, ht); return P

def clips(rig):
    B = Body(rig); C = []; FACE_N.update(rig.brow)
    def add(n, d, f): C.append(Clip(n, d, f))
    # ---------- surf ----------
    def surf(p, k=0., cr_=0., amp=1.):
        """k: -1 gira a la izquierda .. 1 a la derecha; cr_: 0..1 agachado"""
        b, b2 = sn(p), sn(p, .2, 2); H_ = -.078 - .026*abs(k) - .045*cr_ + .012*b*amp
        P = B.pose(p, Q(Rq(Y_, -7*k), Rq(Z_, -17*k + 1.6*sn(p, .3)*amp), Rq(X_, 1.5*sn(p, .1)*amp + 2)), (0, .012*b*amp, 0), h=H_, hx=.03*k, hz=.0 + .01*cr_, yaw=36 - 10*k, lean=-13*k + 1.6*sn(p, .1)*amp, pitch=-13 - 20*cr_ - 5*abs(k) + 1.6*b2*amp,
                   chest=(-5 - 14*cr_ + 1.5*sn(p, .35)*amp, -9 - 7*k, 2*sn(p, .15)*amp), neck=(6 + 13*cr_ + 1.2*sn(p, .5), -9 - 4*k, 4*k), head=(12 + 18*cr_ - 1.5*sn(p, .42, 2)*amp + 3*abs(k), -14 - 14*k, 9*k + 1.5*sn(p, .6)), hat=1.2*sn(p, .3, 2), grip=-6)
        o = 1 - cr_
        for s in (1, -1):
            e = k*s; al = sn(p, .05 + (.0 if s > 0 else .42)); a2 = sn(p, .30 if s > 0 else .06, 2)                       # e>0: ala de adentro de la curva; cada ala busca el equilibrio por su cuenta
            wing(P, s, roll=(4 + 13*al*amp + 4*a2*amp + (5 if s > 0 else -3))*o - 6*e*o + 22*max(0, -e)*o - 78*cr_, lag=(4 + 13*sn(p, .05 + (.0 if s > 0 else .42) - .10)*amp + (5 if s > 0 else -3))*o + 22*max(0, -e)*o - 6*e*o - 78*cr_, sweep=-4 + 8*a2*amp - 6*max(0, e), fold=(.40 + .11*sn(p, .2 + .37*s)*amp + .07*a2*amp + .10*max(0, e) - .30*max(0, -e))*o + .92*cr_, pitch=40 + 9*al*amp + 5*k*s + 4*cr_, tip=10 + 9*sn(p, .55+.2*s)*amp + 5*abs(k), fan=6*abs(k), flut=2.6*(1-.6*cr_), ph=.3*s, p=p, k=9)
        tail(P, up=30 + 6*b2*amp + 6*abs(k) - 2*cr_, side=15*k - 8, fan=2 + 5*abs(k), wag=4, p=p, k=2); face(P, br=8-2*abs(k)-4*cr_+1.2*b2*amp*(1-cr_), ang=-18+3*abs(k)+6*cr_, up=-.20+.04*abs(k)+.14*cr_, lo=.24+.06*abs(k)+.12*cr_, gaze=(-15*k, 0)); return P
    def sid(p):
        P = surf(p); bl = blink(p, .62); g = kf(p, (0, 0), (.2, 0), (.27, 16), (.42, 16), (.48, 0), (.70, 0), (.76, -14), (.88, -14), (.95, 0), (1, 0)); face(P, br=8-4*bl+1.2*sn(p, .2, 2), ang=-18, up=max(-.20, bl), lo=.24, gaze=(g, 0)); return P
    add('surf_idle', 3.0, sid); add('surf_left', 2.0, lambda p: surf(p, -1)); add('surf_right', 2.0, lambda p: surf(p, 1)); add('crouch', 1.2, lambda p: surf(p, 0, 1, .7))
    # ---------- salto y aterrizaje ----------
    def ease(a, b, t): t = np.clip(t, 0, 1); t = t*t*(3-2*t); return mix(a, b, t)
    def hang(p):                          # en el aire con la tabla en las patas
        P = B.pose(p, Q(Rq(X_, 9+3*sn(p)), Rq(Z_, 3*sn(p, .2)), Rq(Y_, 6)), (0, .035, 0), h=-.03, yaw=30, pitch=-24, lean=0, chest=(-6, -8, 0), neck=(8, -8, 0), head=(18, -12, 0), grip=16, hat=-5)
        for s in (1, -1): wing(P, s, roll=22+5*sn(p, .1*s), sweep=4, fold=.03, pitch=44, tip=12, fan=8, flut=2.6, ph=.3*s, p=p, k=6)
        tail(P, up=4, fan=9, wag=4, p=p); return face(P, br=8, ang=-4, up=-.08, lo=.45, pup=1.1)
    def jump(p):
        if p < .24: P = ease(surf(0), surf(0, 0, 1), p/.2)
        elif p < .5:
            up = surf(0); 
            for s in (1, -1): wing(up, s, roll=-38, sweep=2, fold=.0, pitch=8, tip=-14, fan=10)
            up['hips'] = (up['hips'][0], up['hips'][1] + V(0, .055, 0)); tail(up, up=-12); face(up, br=10, ang=-8, up=-.18); P = ease(surf(0, 0, 1), up, (p-.24)/.14)
            if p > .38: P = ease(up, hang(0), (p-.38)/.12)
        else: P = hang((p-.5)/.5)
        return P
    add('jump', 1.0, jump)
    def land(p):
        deep = surf(.0, 0, .75)
        for s in (1, -1): wing(deep, s, roll=34, sweep=6, fold=.05, pitch=44, tip=20, fan=10)
        deep['hips'] = (deep['hips'][0], deep['hips'][1] - V(0, .012, 0)); face(deep, br=-6, ang=10, up=.9, lo=.6); tail(deep, up=30, fan=12)
        if p < .28: P = ease(hang(0), deep, p/.28)
        else:
            q = (p-.28)/.72; P = ease(deep, surf(p), q*1.15); b = np.exp(-q*4)*np.sin(q*13); P['head'] = qm(P['head'], Rq(X_, -9*b)); P['hips'] = (P['hips'][0], P['hips'][1] + V(0, .012*b, 0)); P['hat'] = Rq(X_, 10*b)
        return P
    add('land', .8, land)
    # ---------- vuelo ----------
    def fly_base(p, pt=-40, look=30, h=.06, lean=0., yw=0., gr=12, bz=0., bob=0.):
        """cuerpo inclinado, patas atrás agarrando la tabla"""
        P = B.pose(p, None, (0, 0, 0), h=h+bob, hz=.0, yaw=yw, lean=lean, pitch=pt, stance=0, chest=(-6, 0, 0), neck=(12, 0, 0), head=(look, 0, 0), air=(*(q2m(Rq(X_, -pt)) @ V(0, -.185, .03))[1:], -pt - 4, -.01, gr))
        hq, ht = P['hips']; r = rig; bq = Q(Rq(Z_, lean), Rq(Y_, yw), Rq(X_, -4 + bz)); c = r.pos['hips'] + ht + q2m(Q(Rq(Z_, lean), Rq(Y_, yw))) @ V(0, -.185 - r.pos['leg_r_foot'][1] - .07, .0); P['board'] = (bq, c - r.pos['board']); return P
    def fly(p):
        """dos tiempos: baja con fuerza, sube plegando"""
        a = 2*pi*p; ro = 15 + 44*np.cos(a) + 5*np.cos(2*a+.6); lag = 15 + 44*np.cos(a-.85) + 5*np.cos(2*a-.4); dn = np.sin(a)                  # dn>0 bajando
        P = fly_base(p, pt=-38 + 4*np.sin(a+.5), look=28 - 5*np.sin(a+.2), bob=-.055*np.cos(a-.5)*-1*.9, bz=5*np.sin(a-.6)); P['chest'] = E(-6 + 5*np.sin(a), 0, 0)
        for s in (1, -1): wing(P, s, roll=ro, lag=lag, sweep=8*dn, fold=.20*max(0, -dn)**1.3, pitch=58 - 14*dn, tip=9 + 12*dn, fan=9*dn, flut=1.2, ph=.2*s, p=p, k=4)
        tail(P, up=-16 + 9*np.sin(a-.9), fan=4 + 4*dn, wag=2, p=p); P['hat'] = Rq(X_, -3*np.sin(a-.3)); return face(P, br=8+2*dn, ang=-16+2*dn, up=-.18, lo=.28)
    add('fly', .84, fly)
    def glide(p, k=0., dive=0.):
        b = sn(p); P = fly_base(p, pt=-42 - 20*dive + 1.5*b, look=28 + 14*dive, lean=-27*k + 1.2*sn(p, .3), yw=-4*k, bob=.012*b, bz=3*sn(p, .2)); P['neck'] = E(12, -8*k, 5*k); P['head'] = E(28 + 14*dive, -12*k, 13*k)
        for s in (1, -1):
            e = k*s; wing(P, s, roll=6 + 5*sn(p, .1) + 1.5*sn(p, .3*s, 2) - 9*e - 5*dive, sweep=2 - 7*max(0, e) - 16*dive, fold=.0 + .07*max(0, e) + .20*dive, pitch=68 + 14*dive + 3*e + 1.5*sn(p, .2, 2), tip=21 + 7*sn(p, .15) + 4*abs(k) - 8*dive, fan=8 + 3*sn(p, .4) + 4*max(0, -e) - 9*dive, flut=1.9 + 1.4*dive, ph=.37*s, p=p, k=13 if not dive else 9)
        tail(P, up=-3 - 14*dive + 3*sn(p, .1), side=13*k, fan=9 + 5*abs(k) - 9*dive, wag=2.2, p=p, k=3); return face(P, br=8-7*dive, ang=-16+12*dive+2*abs(k), up=-.18+.22*dive+.06*abs(k), lo=.42, gaze=(-12*k, 0), pup=1.08-.15*dive)
    def gl(p):
        P = glide(p); bl = blink(p, .5, .02); face(P, br=8-4*bl, ang=-16, up=max(-.18, bl), lo=.42, gaze=(float(kf(p, (0, 0), (.1, 0), (.16, 18), (.34, 18), (.42, 0), (.62, 0), (.68, -18), (.86, -18), (.93, 0), (1, 0))), -4), pup=1.08); return P
    add('glide', 4.0, gl); add('bank_left', 3.0, lambda p: glide(p, -1)); add('bank_right', 3.0, lambda p: glide(p, 1)); add('dive', 1.6, lambda p: glide(p, 0, 1))
    # ---------- actuación: poses clave con retraso por partes ----------
    def lagof(b):
        for k, v in (('tail_3', .075), ('tail_2', .05), ('tail', .03), ('hat', .03), ('neck', .008), ('head', .014)):
            if b.startswith(k): return v
        if b.startswith('wing'): return .045 if '_p' in b else .03 if b.endswith('_3') or '_s' in b else .014 if b.endswith('_2') or '_t' in b else 0
        return 0
    def ez(t, m):
        t = float(np.clip(t, 0, 1))
        return {'io': t*t*(3-2*t), 'in': t**2.4, 'out': 1-(1-t)**2.6, 'back': 1+2.4*(t-1)**3+1.4*(t-1)**2, 'lin': t}[m]
    def seq(p, K):
        """K: [(tiempo, pose, cómo se llega)]; cada parte llega con su propio retraso"""
        out = {}; memo = {}
        def at(t):
            if t not in memo:
                i = max(0, min(len(K)-2, sum(k[0] <= t for k in K)-1)); a, b = K[i], K[i+1]; memo[t] = mix(a[1], b[1], ez((t-a[0])/max(b[0]-a[0], 1e-6), b[2]))
            return memo[t]
        nm_ = set().union(*[k[1] for k in K])
        for b in nm_:
            q = at(max(p-lagof(b), 0)).get(b)
            if q is not None: out[b] = q
        return out
    def K_(wr=(6, -4, .3, 40, 10, 0), wl=None, tl=(30, -8, 2), fc=None, **k):
        """pose clave sobre la tabla (o en el aire con air=)"""
        d = dict(bq=Rq(X_, 2), h=-.078, yaw=36, pitch=-13, chest=(-5, -9, 0), neck=(6, -9, 0), head=(12, -14, 0), grip=-6); d.update(k); P = B.pose(0, **d); wl = wr if wl is None else wl
        for s, w in ((1, wr), (-1, wl)): wing(P, s, roll=w[0], sweep=w[1], fold=w[2], pitch=w[3], tip=w[4], fan=w[5])
        tail(P, up=tl[0], side=tl[1], fan=tl[2]); return face(P, **(fc or {}))
    def fk(P, b):
        """giro y lugar de un hueso en el mundo"""
        ch = [b]
        while rig.par[ch[0]]: ch.insert(0, rig.par[ch[0]])
        q, x, last = V(0, 0, 0, 1), V(0, 0, 0), None
        for n in ch:
            r = P.get(n, V(0, 0, 0, 1)); rq, rt = (r[0], V(0, 0, 0) if r[1] is None else r[1]) if isinstance(r, tuple) else (r, V(0, 0, 0)); x = x + q2m(q) @ (rig.pos[n] - (rig.pos[last] if last else 0) + rt); q = qm(q, rq); last = n
        return q, x
    def hat_at(P, x, q, k=1.):
        """pone el sombrero en un lugar del mundo (k: cuánto se separó de la cabeza)"""
        hq, hx = fk(P, 'head'); loc = q2m(inv(hq)) @ (np.asarray(x, float)-hx) - (rig.pos['hat']-rig.pos['head']); m = mix({'hat': P.get('hat', V(0, 0, 0, 1))}, {'hat': (qm(inv(hq), q), loc)}, k); P['hat'] = m['hat']; return P
    HAT0 = rig.pos['hat']
    WOW = dict(br=10, ang=-10, up=-.22, pup=.55); SER = dict(br=-3, ang=16, up=.24, lo=.12, pup=.9); JOY = dict(br=9, ang=-6, up=.05, lo=.75, pup=1.15)

    def take_off(p):
        """mira arriba decidido, se encoge del todo, estira el cuerpo y da un primer aletazo enorme"""
        up_ = K_((30, 10, .30, 40, 8, 4), h=-.05, pitch=2, chest=(4, -8, 0), neck=(10, -8, 0), head=(26, -10, 0), tl=(26, -4, 4), fc=dict(br=8, ang=-5, up=-.12, gaze=(0, 22)))
        cr_ = K_((-34, -26, .46, 66, 18, -4), h=-.165, hz=.02, pitch=-46, chest=(-26, -8, 0), neck=(24, -8, 0), head=(42, -12, 0), tl=(52, -4, 14), fc=dict(br=-1, ang=6, up=.30, lo=.35, pup=.8), hat=-4)
        cr2 = K_((-46, -34, .34, 70, 22, -6), h=-.178, hz=.03, pitch=-52, chest=(-28, -8, 0), neck=(26, -8, 0), head=(46, -12, 0), tl=(58, -4, 16), fc=dict(br=-2, ang=6, up=.55, lo=.5, pup=.8), hat=-6)
        st = fly_base(0, pt=8, look=4, h=.20, gr=-14); wing(st, 1, roll=74, sweep=6, fold=0, pitch=16, tip=26, fan=14); wing(st, -1, roll=74, sweep=6, fold=0, pitch=16, tip=26, fan=14); tail(st, up=-14, fan=-3); face(st, br=10, ang=-6, up=-.18, gaze=(0, 14)); st['chest'] = E(8, 0, 0); st['hat'] = E(9, 0, 0)
        dn = fly_base(0, pt=-24, look=20, h=.27, gr=10); wing(dn, 1, roll=-52, sweep=20, fold=0, pitch=44, tip=-26, fan=16); wing(dn, -1, roll=-52, sweep=20, fold=0, pitch=44, tip=-26, fan=16); tail(dn, up=16, fan=14); dn['chest'] = E(-16, 0, 0); dn['jaw'] = Rq(X_, 20); face(dn, br=8, ang=-4, lo=.4)
        if p < .60: return seq(p, [(0, surf(0), 'io'), (.11, up_, 'out'), (.23, cr_, 'io'), (.31, cr2, 'lin'), (.42, st, 'out'), (.57, dn, 'in'), (.60, dn, 'lin')])
        q = (p-.60)/.40; f = fly((.45 + .55*q) % 1); hq, ht = f['hips']; w = 1-ez(q/.7, 'io'); D_ = V(0, .20*w, 0); f['hips'] = (hq, ht+D_); f['board'] = (f['board'][0], f['board'][1]+D_); a = seq(.60, [(0, dn, 'lin'), (.5, dn, 'lin'), (.60, dn, 'lin')]); return mix(a, f, ez(q/.42, 'io'))
    add('take_off', 1.4, take_off)
    # ---------- caída al agua y vuelta ----------
    def fall(p):
        """frena en seco, sale volando, manotea en el aire como caricatura, mira abajo, se resigna y clavado; el sombrero cae despacio y queda flotando"""
        t = p*1.4; A_ = (-.13, .02, 0, .02, 20)
        hit = K_((52, 26, .10, 20, 18, 10), (60, 22, .05, 20, 18, 10), h=-.05, hz=.05, pitch=20, chest=(16, 0, 6), neck=(-14, 0, 0), head=(-20, 0, -8), tl=(-6, 0, 16), jaw=26, fc=WOW, bq=Q(Rq(X_, 10)), hat=-10)
        fwd = K_((66, -18, .0, 6, 24, 16), h=.24, hz=-.16, yaw=16, pitch=-22, lean=8, chest=(10, 0, -8), neck=(-6, 0, 0), head=(6, 0, 8), tl=(-20, 0, 18), jaw=36, air=A_, fc=dict(br=13, ang=-14, up=-.28, pup=.42), hat=8)
        gulp = K_((-52, 4, .30, 50, -14, -4), h=.47, hz=-.32, yaw=4, pitch=-50, lean=3, chest=(-4, 0, 0), neck=(-10, 0, 0), head=(-20, 0, 12), tl=(24, 0, 0), jaw=3, air=(-.185, .03, 30, .0, 10), fc=dict(br=(12, 3), ang=(-16, -10), up=.40, gaze=(0, -24), pup=.6))
        dive_ = K_((-70, -30, .88, 52, 0, -6), h=.12, hz=-.46, yaw=0, pitch=-128, chest=(-6, 0, 0), neck=(6, 0, 0), head=(-6, 0, 0), tl=(-26, 0, -4), jaw=0, air=(-.19, -.01, -30, .01, 24), fc=dict(br=-4, ang=-10, up=1.0, lo=.6))
        und = K_((-70, -30, .9, 52, 0, -6), h=-1.10, hz=-.50, yaw=0, pitch=-166, chest=(-4, 0, 0), neck=(4, 0, 0), head=(-4, 0, 0), tl=(-20, 0, 0), jaw=0, air=(-.19, -.01, -30, .01, 24), fc=dict(up=1., lo=.6))
        P = seq(p, [(0, surf(0), 'io'), (.07, hit, 'out'), (.24, fwd, 'out'), (.46, gulp, 'io'), (.52, gulp, 'lin'), (.68, dive_, 'in'), (.90, und, 'lin'), (1, und, 'lin')])
        w = np.clip((p-.10)/.06, 0, 1)*np.clip((.44-p)/.06, 0, 1); a = 2*pi*t*6.5                                    # manoteo y patas corriendo en el aire
        for i, s in enumerate((1, -1)):
            Pw = {}; wing(Pw, s, roll=26+58*np.sin(a+.5*i), lag=26+58*np.sin(a+.5*i-.8), sweep=8, fold=.05, pitch=10, tip=10, fan=12); P.update(mix({n: P[n] for n in Pw}, Pw, w)); n = 'leg_'+N[s]; P[n] = qm(P[n], Rq(X_, 46*np.sin(a*.8+pi*i)*w)); P[n+'_2'] = qm(P[n+'_2'], Rq(X_, -26*(1+np.sin(a*.8+pi*i+1.2))*w))
        k2 = np.clip((p-.66)/.05, 0, 1)*np.clip((.90-p)/.05, 0, 1)
        for i, s in enumerate((1, -1)): P['leg_'+N[s]] = qm(P['leg_'+N[s]], Rq(X_, 34*np.sin(t*2*pi*7+pi*i)*k2))         # patalea al hundirse
        P['head'] = qm(P['head'], Rq(Z_, 9*np.sin(a*.7)*w)); bb = 1-np.exp(-p*6); hx, hq, ht = 0, *P['hips']
        P['board'] = (Q(Rq(Y_, 34*bb), Rq(Z_, 30*np.sin(t*9)*np.exp(-t*2.4)), Rq(X_, 26*np.exp(-t*5)*np.sin(t*14))), V(0, .10*np.exp(-t*4)*np.sin(t*9), .16*bb))
        if p > .46:                                                                                      # el sombrero se queda en el aire y baja meciéndose
            q0, x0 = fk({**P0h, 'hat': V(0, 0, 0, 1)}, 'hat'); u = (p-.46)/.54; sw = np.sin(u*7.5)*(1-u*.5); hat_at(P, V(x0[0]+.14*sw, max(x0[1]*(1-u*1.0)+.10*np.sin(pi*min(u*3, 1)), .015), x0[2]-.02), Q(Rq(Z_, -24*sw), Rq(Y_, 90*u), Rq(X_, 8*np.sin(u*9)*(1-u))), np.clip((p-.46)/.03, 0, 1))
        return P
    P0h = K_((-52, 4, .30, 50, -14, -4), h=.47, hz=-.32, yaw=4, pitch=-50, lean=3, chest=(-4, 0, 0), neck=(-10, 0, 0), head=(-20, 0, 12), air=(-.185, .03, 30, .0, 10)); HF = V(.0, .015, 0)
    add('fall_water', 1.4, fall)
    def climb(p):
        """asoma con el sombrero encima y los ojos por el borde, brinca a la tabla, casi se cae, se sacude entero, escupe un chorrito y se acomoda el sombrero"""
        t = p*2.4
        lowp = K_((-20, 20, .5, 30, 0, 0), h=-1.02, hx=.10, hz=.04, yaw=40, pitch=-6, chest=(0, 0, 0), neck=(0, 0, 0), head=(6, -20, 0), tl=(-20, 0, 0), air=(-.18, .03, 20, 0, 14), fc=dict(up=.8), hat=0)
        peek = K_((-14, 40, .30, 10, -10, 4), h=-.80, hx=.10, hz=.04, yaw=40, pitch=-4, chest=(0, 0, 0), neck=(2, 0, 0), head=(8, -34, 0), tl=(-10, 0, 0), air=(-.18, .06, 30, 0, 14), fc=dict(br=9, ang=-12, up=-.12, gaze=(16, 6), pup=.7), hat=-9)
        hop = K_((76, 0, .0, 12, 22, 14), h=.15, hz=.0, pitch=-2, chest=(6, -8, 0), neck=(6, -8, 0), head=(10, -14, 0), tl=(-24, 0, 12), jaw=22, air=(-.16, -.03, 24, .03, 26), fc=dict(br=11, ang=-6, up=-.2, pup=.8), hat=14)
        cat = K_((60, 14, .06, 20, 20, 12), (-40, -6, .12, 30, -16, 10), h=-.135, hx=.05, pitch=-28, lean=-20, chest=(-10, -9, -12), neck=(8, -9, -10), head=(16, -14, -14), tl=(44, 26, 12), bq=Q(Rq(Z_, -13), Rq(X_, 3)), jaw=16, fc=WOW, hat=-14)
        cat2 = K_((-34, -6, .12, 30, -14, 10), (56, 14, .08, 20, 18, 12), h=-.12, hx=-.02, pitch=-20, lean=16, chest=(-6, -9, 9), neck=(8, -9, 8), head=(12, -14, 12), tl=(38, -30, 12), bq=Q(Rq(Z_, 10), Rq(X_, 2)), jaw=6, fc=dict(br=8, ang=-14, up=-.1, pup=.7), hat=-10)
        coil = K_((-30, -10, .62, 44, 0, 0), h=-.15, pitch=-34, chest=(-18, -9, 0), neck=(-6, -9, 0), head=(-14, -14, 0), tl=(40, -6, 0), fc=dict(br=-4, ang=6, up=1, lo=.7), hat=-16)
        shk = K_((16, 0, .22, 30, 10, 14), h=-.07, pitch=-8, chest=(4, -9, 0), neck=(4, -9, 0), head=(8, -14, 0), tl=(24, -6, 16), fc=dict(br=2, ang=6, up=1, lo=.8), jaw=8, hat=-12)
        spit = K_((-20, 8, .42, 40, 6, 0), h=-.085, pitch=-18, chest=(-12, -9, 0), neck=(14, -9, 0), head=(4, -20, 0), tl=(28, -10, 0), jaw=20, fc=dict(br=(4, 0), ang=(4, 10), up=.55, lo=.2), hat=-12)
        cool = K_((2, 0, .36, 40, 10, 0), (28, 52, .52, 8, -8, 0), h=-.066, pitch=-4, chest=(6, -9, 0), neck=(4, -9, 0), head=(18, -18, 0), tl=(30, -8, 4), fc=dict(br=(9, -1), ang=(-4, 14), up=(.05, .30), lo=.35), hat=4)
        P = seq(p, [(0, lowp, 'lin'), (.085, peek, 'out'), (.15, peek, 'io'), (.175, lowp if False else K_((-60, 10, .2, 30, -16, 8), h=-.90, hx=.10, hz=.04, yaw=38, pitch=-10, head=(0, -20, 0), air=(-.13, .03, 20, 0, 14), fc=dict(up=.5), hat=-6), 'io'), (.255, hop, 'out'), (.32, cat, 'in'), (.42, cat2, 'io'), (.49, coil, 'io'), (.53, coil, 'lin'), (.57, shk, 'out'), (.72, shk, 'lin'), (.77, spit, 'io'), (.82, spit, 'lin'), (.88, cool, 'back'), (.94, cool, 'lin'), (1, surf(0), 'io')])
        k = np.clip((p-.545)/.05, 0, 1)*np.clip((.735-p)/.06, 0, 1); f = 2*pi*t*7.5; g = lambda d: np.sin(f-d)*k                # sacudida que recorre el cuerpo de la cabeza a la cola
        P['head'] = qm(P['head'], Q(Rq(Y_, 34*g(0)), Rq(Z_, 12*g(.4)))); P['chest'] = qm(P['chest'], Rq(Y_, 24*g(.9))); P['tail'] = qm(P['tail'], Rq(Y_, 34*g(2.2))); P['tail_2'] = qm(P['tail_2'], Rq(Y_, 26*g(2.9))); q, tt = P['hat'] if isinstance(P['hat'], tuple) else (P['hat'], V(0, 0, 0)); P['hat'] = (qm(q, Q(Rq(Y_, -22*g(.8)), Rq(Z_, 9*g(1.2)))), tt+V(0, .02*k, 0))
        for i, s in enumerate((1, -1)):
            n = 'wing_'+N[s]; P[n] = qm(P[n], Rq(Z_, 24*g(1.2)*s)); P[n+'_2'] = qm(P[n+'_2'], Rq(Z_, 18*g(1.9)*s))
            for j in range(1, 5): P[n+'_p%d' % j] = qm(P[n+'_p%d' % j], Rq(Z_, 14*g(2.4+.3*j)*s))
        j = .5*np.clip((p-.745)/.02, 0, 1)*np.clip((.82-p)/.02, 0, 1); P['jaw'] = qm(P['jaw'], Rq(X_, 10*j*np.sin(f)))
        if p < .10: hat_at(P, V(HF[0]+.10, .015+.012*np.sin(t*9), -.02), Q(Rq(Y_, 40), Rq(Z_, 4*np.sin(t*8))), 1-np.clip((p-.045)/.04, 0, 1))      # el sombrero flota hasta que la cabeza sale debajo
        return P
    add('climb_board', 2.4, climb)
    # ---------- gestos ----------
    def look_back(p):
        """los ojos primero, luego la cabeza de golpe; achica los ojos… ¡y lo ve! Pega un brinco, y vuelve al frente con cara de pelea"""
        t = p*2.4
        eyes = K_((2, -6, .42, 42, 10, 0), h=-.075, chest=(-5, -14, 0), neck=(6, -14, 0), head=(10, -22, -4), fc=dict(br=(6, 2), ang=(0, 6), up=.10, gaze=(26, 0)))
        turn = dict(h=-.085, yaw=42, pitch=-12, tl=(34, -16, 6))
        sq = K_((10, -10, .34, 34, 10, 4), (-6, -18, .52, 40, 6, 0), chest=(-4, 30, 0), neck=(4, 38, 0), head=(6, 56, -6), fc=dict(br=(-4, -2), ang=(18, 12), up=.52, lo=.50, gaze=(16, 0), pup=.9), **turn)
        sq2 = K_((12, -10, .34, 34, 10, 4), (-6, -18, .52, 40, 6, 0), chest=(-10, 32, 0), neck=(-6, 40, 0), head=(-4, 60, -12), fc=dict(br=(-6, -1), ang=(20, 10), up=.62, lo=.62, gaze=(16, 0), pup=.8), **turn)
        wow = K_((30, 30, .06, 14, 26, 16), (34, 24, .08, 14, 26, 16), h=-.02, yaw=42, pitch=4, chest=(12, 30, 0), neck=(10, 38, 0), head=(20, 56, 8), tl=(-4, -20, 20), jaw=34, fc=dict(br=14, ang=-12, up=-.30, gaze=(14, 2), pup=.42), hat=16)
        fight = K_((-20, -14, .52, 58, 12, 0), h=-.125, pitch=-32, chest=(-18, -9, 0), neck=(16, -9, 0), head=(26, -14, 0), tl=(44, -4, 4), fc=dict(br=-7, ang=22, up=.34, lo=.30, pup=.85), hat=-6)
        P = seq(p, [(0, surf(0), 'io'), (.09, eyes, 'out'), (.13, eyes, 'lin'), (.24, sq, 'back'), (.42, sq2, 'io'), (.48, sq2, 'lin'), (.545, wow, 'out'), (.70, wow, 'lin'), (.82, fight, 'in'), (.90, fight, 'lin'), (1, surf(0), 'io')])
        k = np.clip((p-.55)/.03, 0, 1)*np.clip((.74-p)/.05, 0, 1); v = np.sin(2*pi*t*13)*k                                       # tiembla del susto
        P['head'] = qm(P['head'], Q(Rq(Y_, 3.5*v), Rq(Z_, 2.5*v))); P['jaw'] = qm(P['jaw'], Rq(X_, 5*v))
        for s in (1, -1): P['wing_'+N[s]] = qm(P['wing_'+N[s]], Rq(Z_, 5*v*s))
        return P
    add('look_back', 2.4, look_back)
    # giro continuo: las poses se arman con el mismo rumbo (36°) y el salto añade la vuelta en `root`
    def win2(p):
        P = win_(p); ya = float(kf(p, (0, 0), (.10, -22), (.125, -22), (.36, 490), (.40, 488), (.86, 488), (.985, 720), (1, 720))); P['root'] = Rq(Y_, ya); bq, bt = P['board']; w = q2m(Rq(Y_, -ya)); dk = rig.pos['board']; P['board'] = (qm(Rq(Y_, -ya), bq), w @ (dk+bt)-dk); return P
    def win_(p):
        t = p*3.0; F = dict(stance=.55)
        coil = K_((-50, -30, .66, 56, 10, 0), h=-.17, pitch=-40, chest=(-24, -26, 0), neck=(14, -8, 0), head=(24, -4, 0), tl=(52, 14, 0), fc=dict(br=-6, ang=14, up=.7, lo=.6), hat=-6)
        spn = lambda h, f_: K_((8, 10, f_, 30, 0, -4), h=h, pitch=2, chest=(4, 14, 0), neck=(4, 10, 0), head=(8, 10, 0), tl=(-10, 0, 0), fc=JOY, jaw=14, air=(-.15, -.02, 18, -.015, 26))
        land_ = K_((20, 0, .15, 30, 26, 10), h=-.17, pitch=-30, chest=(-16, 0, 0), neck=(6, 4, 0), head=(6, 6, 0), tl=(40, 0, 16), fc=dict(br=-2, up=1, lo=.6), hat=-14, **F)
        tada = K_((58, 14, .0, 4, 24, 16), (50, 10, .02, 4, 24, 16), h=-.02, pitch=16, chest=(14, 0, 0), neck=(4, 6, 4), head=(10, 10, 10), tl=(6, 0, 20), jaw=32, fc=JOY, hat=8, **F)
        wink = K_((64, 10, .0, 4, 20, 12), (-18, 46, .60, 16, 0, 0), h=-.05, hx=.02, pitch=8, lean=-7, chest=(8, 0, 9), neck=(2, 10, 9), head=(2, 14, 14), tl=(20, 12, 8), jaw=10, fc=dict(br=(12, -3), ang=(-6, 10), up=(-.05, 1.), lo=(.35, .8), pup=1.15), hat=2, **F)
        bow = K_((-10, 40, .30, 20, 0, 4), (22, -26, .10, 30, 16, 10), h=-.10, pitch=-46, chest=(-28, 0, 0), neck=(-14, 0, 0), head=(-22, 0, 0), tl=(-6, 0, 14), fc=dict(br=4, ang=-4, up=1, lo=.5), hat=-4, **F)
        P = seq(p, [(0, surf(0), 'io'), (.10, coil, 'io'), (.125, coil, 'lin'), (.20, spn(.30, .55), 'out'), (.27, spn(.32, .75), 'io'), (.335, spn(.03, .20), 'in'), (.375, land_, 'out'), (.43, tada, 'back'), (.60, tada, 'lin'), (.66, wink, 'back'), (.74, wink, 'lin'), (.81, bow, 'io'), (.86, bow, 'lin'), (.97, surf(0), 'io'), (1, surf(0), 'lin')])
        k = np.clip((p-.42)/.04, 0, 1)*np.clip((.62-p)/.04, 0, 1); l = np.sin(2*pi*t*5)                                          # risa: rebota el pecho y el pico
        P['chest'] = qm(P['chest'], Rq(X_, 5*l*k)); P['head'] = qm(P['head'], Rq(X_, 6*np.sin(2*pi*t*5-.8)*k)); P['jaw'] = qm(P['jaw'], Rq(X_, 11*l*k))
        for s in (1, -1): P['wing_'+N[s]] = qm(P['wing_'+N[s]], Rq(Z_, 7*np.sin(2*pi*t*5-.6)*k*s))
        return P
    add('win', 3.0, win2)
    def idle(p):
        b = sn(p); P = B.pose(p, None, (0, 0, 0), h=.004*b-.006, stance=0, pitch=1.5*b, chest=(1.5*b, 0, 0), neck=(-1*b, 6*sn(p, .1), 0), head=(3+1.5*sn(p, .2), 9*sn(p, .1), 4*sn(p, .3)))
        for s in (1, -1): wing(P, s, roll=-83 + 1.5*b, sweep=0, fold=1, pitch=52 + 2*b, tip=0)
        tail(P, up=8+3*sn(p, .2, 2), fan=0, wag=2, p=p); bl = max(blink(p, .3, .02), blink(p, .72, .02)); return face(P, br=8+2*sn(p, .1)-3*bl, ang=-18, up=max(-.20, bl), lo=.26, gaze=(9*sn(p, .16), 0))
    add('idle', 4.0, idle)
    return C
