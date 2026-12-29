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
    for s, v in ((1, c), (-1, c if d is None else d)): P['lid_'+N[s]] = Rq(X_, -118*v)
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
        P['chest'] = E(*chest); P['neck'] = E(*neck); P['head'] = E(*head); P['jaw'] = Rq(X_, jaw); P['hat'] = E(hat, 0, 0); feet = {}
        for sd in (1, -1):
            a0 = r.pos['leg_'+N[sd]+'_foot']; st = V(.05*sd - .01, a0[1], .185*sd - .02); y0 = 34 if sd < 0 else 62; pf = a0*(1-stance) + st*stance
            if air is not None: q = Q(hq, Rq(X_, air[2])); feet[sd] = (r.pos['hips']+ht + q2m(hq) @ (V((.07+air[3])*sd, air[0], air[1])), q, air[4])
            else: feet[sd] = (BM @ pf + bt, Q(bq, Rq(Y_, (y0 if sd < 0 else y0)*stance)), grip)
        s.legs(P, feet, hq, ht); return P

def clips(rig):
    B = Body(rig); C = []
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
        tail(P, up=30 + 6*b2*amp + 6*abs(k) - 2*cr_, side=15*k - 8, fan=2 + 5*abs(k), wag=4, p=p, k=2); return P
    def sid(p): P = surf(p); lids(P, blink(p, .62)); return P
    add('surf_idle', 3.0, sid); add('surf_left', 2.0, lambda p: surf(p, -1)); add('surf_right', 2.0, lambda p: surf(p, 1)); add('crouch', 1.2, lambda p: surf(p, 0, 1, .7))
    # ---------- salto y aterrizaje ----------
    def ease(a, b, t): t = np.clip(t, 0, 1); t = t*t*(3-2*t); return mix(a, b, t)
    def hang(p):                          # en el aire con la tabla en las patas
        P = B.pose(p, Q(Rq(X_, 9+3*sn(p)), Rq(Z_, 3*sn(p, .2)), Rq(Y_, 6)), (0, .035, 0), h=-.03, yaw=30, pitch=-24, lean=0, chest=(-6, -8, 0), neck=(8, -8, 0), head=(18, -12, 0), grip=16, hat=-5)
        for s in (1, -1): wing(P, s, roll=22+5*sn(p, .1*s), sweep=4, fold=.03, pitch=44, tip=12, fan=8, flut=2.6, ph=.3*s, p=p, k=6)
        tail(P, up=4, fan=9, wag=4, p=p); return P
    def jump(p):
        if p < .24: P = ease(surf(0), surf(0, 0, 1), p/.2)
        elif p < .5:
            up = surf(0); 
            for s in (1, -1): wing(up, s, roll=-38, sweep=2, fold=.0, pitch=8, tip=-14, fan=10)
            up['hips'] = (up['hips'][0], up['hips'][1] + V(0, .055, 0)); tail(up, up=-12); P = ease(surf(0, 0, 1), up, (p-.24)/.14)
            if p > .38: P = ease(up, hang(0), (p-.38)/.12)
        else: P = hang((p-.5)/.5)
        return P
    add('jump', 1.0, jump)
    def land(p):
        deep = surf(.0, 0, .75)
        for s in (1, -1): wing(deep, s, roll=34, sweep=6, fold=.05, pitch=44, tip=20, fan=10)
        deep['hips'] = (deep['hips'][0], deep['hips'][1] - V(0, .012, 0)); tail(deep, up=30, fan=12)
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
        tail(P, up=-16 + 9*np.sin(a-.9), fan=4 + 4*dn, wag=2, p=p); P['hat'] = Rq(X_, -3*np.sin(a-.3)); return P
    add('fly', .84, fly)
    def glide(p, k=0., dive=0.):
        b = sn(p); P = fly_base(p, pt=-42 - 20*dive + 1.5*b, look=28 + 14*dive, lean=-27*k + 1.2*sn(p, .3), yw=-4*k, bob=.012*b, bz=3*sn(p, .2)); P['neck'] = E(12, -8*k, 5*k); P['head'] = E(28 + 14*dive, -12*k, 13*k)
        for s in (1, -1):
            e = k*s; wing(P, s, roll=6 + 5*sn(p, .1) + 1.5*sn(p, .3*s, 2) - 9*e - 5*dive, sweep=2 - 7*max(0, e) - 16*dive, fold=.0 + .07*max(0, e) + .20*dive, pitch=68 + 14*dive + 3*e + 1.5*sn(p, .2, 2), tip=21 + 7*sn(p, .15) + 4*abs(k) - 8*dive, fan=8 + 3*sn(p, .4) + 4*max(0, -e) - 9*dive, flut=1.9 + 1.4*dive, ph=.37*s, p=p, k=13 if not dive else 9)
        tail(P, up=-3 - 14*dive + 3*sn(p, .1), side=13*k, fan=9 + 5*abs(k) - 9*dive, wag=2.2, p=p, k=3); return P
    def gl(p): P = glide(p); lids(P, blink(p, .5, .02)); return P
    add('glide', 4.0, gl); add('bank_left', 3.0, lambda p: glide(p, -1)); add('bank_right', 3.0, lambda p: glide(p, 1)); add('dive', 1.6, lambda p: glide(p, 0, 1))
    def take_off(p):
        lo = surf(0, 0, 1); tp = surf(0)
        for s in (1, -1): wing(tp, s, roll=62, sweep=8, fold=.04, pitch=18, tip=14, fan=12); 
        tail(tp, up=26, fan=10); tp['hips'] = (tp['hips'][0], tp['hips'][1] - V(0, .04, 0)); dn = fly(.42)
        if p < .16: return ease(surf(0), lo, p/.15)
        if p < .36: return ease(lo, tp, (p-.16)/.17)
        if p < .54: return ease(tp, dn, (p-.36)/.17)
        q = (p-.54)/.46; f = fly((.42 + .58*q) % 1); return ease(dn, f, q/.25)
    add('take_off', 1.3, take_off)
    # ---------- caída al agua y vuelta ----------
    def fall(p):
        a = surf(0); q = p; up = .42*np.sin(pi*np.clip((q-.08)/.62, 0, 1)); dn = -1.0*np.clip((q-.60)/.40, 0, 1)**1.3; y = up + dn; tum = float(kf(q, (0, 0), (.1, 10), (.25, -35), (.62, -128), (1, -168)))
        P = B.pose(p, None, (0, 0, 0), h=y, hz=float(kf(q, (0, 0), (.15, .02), (.6, -.42), (1, -.55))), yaw=36*(1-min(1, q*3)) + 24*q, pitch=tum, lean=14*np.sin(pi*q), stance=1, chest=(8*np.sin(q*20), 0, 0), neck=(18, 0, 0), head=(24, 0, 10*np.sin(q*24)), air=(-.17-.02*np.sin(q*30), .03*np.sin(q*34), 10, .035, 20), jaw=26*np.clip(q*8, 0, 1)*(1-np.clip((q-.7)*6, 0, 1)), hat=-14*np.sin(pi*q))
        for i, s in enumerate((1, -1)):
            en = np.clip((q-.62)/.2, 0, 1); ro = (30 + 42*np.sin(2*pi*(q*4.2+.15*i)))*(1-en) - 55*en; wing(P, s, roll=ro, lag=(30 + 42*np.sin(2*pi*(q*4.2+.15*i-.12)))*(1-en) - 55*en, sweep=10*(1-en), fold=.1 + .55*en, pitch=14 + 30*en, tip=8, fan=10, flut=2, p=p, k=8)
        tail(P, up=18*np.sin(q*22), fan=12, wag=5, p=p, k=4); lids(P, -.12 if q < .7 else 1); bb = 1-np.exp(-q*5); P['board'] = (Q(Rq(Z_, 24*np.sin(q*15)*np.exp(-q*2.6)), Rq(X_, 12*np.sin(q*12)*np.exp(-q*2)), Rq(Y_, 26*bb)), V(0, .03*np.sin(q*14)*np.exp(-q*2), .30*bb*0))
        return P if q > .08 else ease(a, P, q/.08)
    add('fall_water', 1.5, fall)
    def swim(p):                          # en el agua, agarrado de la tabla
        P = B.pose(p, Q(Rq(Z_, 8+3*sn(p*2)), Rq(X_, 2*sn(p*2, .2))), (0, .008*sn(p*2), 0), h=-.60 + .02*sn(p*2, .1), hx=.30, hz=.05, yaw=64, pitch=-22, chest=(-8, 0, 0), neck=(8, -20, 0), head=(22, -28, 6), air=(-.18, .05, 20, 0, 10), hat=-6)
        wing(P, 1, roll=12, sweep=34, fold=.22, pitch=8, tip=-8); wing(P, -1, roll=16, sweep=40, fold=.22, pitch=8, tip=-8); tail(P, up=10, fan=6, wag=5, p=p, k=2); return P
    def climb(p):
        if p < .3: P = swim(p)
        elif p < .62:
            q = (p-.3)/.32; mid = surf(0, 0, .9); mid['hips'] = (mid['hips'][0], mid['hips'][1]+V(.03, .03, 0))
            for s in (1, -1): wing(mid, s, roll=40-85*q, sweep=0, fold=.05, pitch=14, tip=14, fan=8)
            P = ease(swim(.3), mid, q); hq, ht = P['hips']; P['hips'] = (hq, ht + V(0, .16*np.sin(pi*q), 0))
        else:                             # se sacude el agua y queda listo
            q = (p-.62)/.38; mid = surf(0, 0, .9); mid['hips'] = (mid['hips'][0], mid['hips'][1]+V(.03, .03, 0)*max(0, 1-q*3)); 
            for s in (1, -1): wing(mid, s, roll=-45, sweep=0, fold=.05, pitch=14, tip=14, fan=8)
            P = ease(mid, surf(0), q/.75); k = np.sin(pi*np.clip(q/.85, 0, 1))**2; sh = np.sin(q*2*pi*5)
            P['chest'] = qm(P['chest'], Rq(Y_, 15*sh*k)); P['head'] = qm(P['head'], Q(Rq(Y_, 20*np.sin(q*2*pi*5-.9)*k), Rq(Z_, 9*sh*k))); P['tail'] = qm(P['tail'], Rq(Y_, 24*np.sin(q*2*pi*5-1.6)*k)); P['hat'] = E(5*sh*k, 0, 6*sh*k)
            for s in (1, -1): n = 'wing_'+N[s]; P[n] = qm(P[n], Rq(Z_, 13*np.sin(q*2*pi*5-.5)*k*s)); 
            lids(P, .9*np.clip(k*1.6, 0, 1))
        return P
    add('climb_board', 1.7, climb)
    # ---------- gestos ----------
    def look_back(p):
        P = surf(0); k = float(kf(p, (0, 0), (.24, 1), (.72, 1), (1, 0))); n = float(np.sin(np.clip((p-.3)/.35, 0, 1)*pi*4))*.6*k
        P['chest'] = qm(P['chest'], Rq(Y_, 34*k)); P['neck'] = qm(P['neck'], Rq(Y_, 40*k)); P['head'] = qm(Q(Rq(Y_, 58*k), Rq(X_, 6*k + 5*n), Rq(Z_, -8*k)), P['head']); P['jaw'] = Rq(X_, 17*k*(.6+.4*abs(n)))
        wing(P, 1, roll=6 + 10*k, sweep=-6, fold=.16+.1*k, pitch=16, tip=10+5*n); lids(P, blink(p, .14, .05), max(blink(p, .14, .05), .95*float(kf(p, (0, 0), (.46, 0), (.52, 1), (.6, 1), (.66, 0), (1, 0))))); return P
    add('look_back', 2.0, lambda p: ease(surf(0), look_back(p), min(p, 1-p)/.16))
    def win(p):
        P0 = surf(0); k = float(kf(p, (0, 0), (.12, 0), (.24, 1), (.86, 1), (1, 0))); cr_ = blink(p, .10, .07); h = abs(np.sin(2*pi*np.clip((p-.2)/.66, 0, 1)*1.5))*k
        P = B.pose(p, Q(Rq(X_, 2+3*np.sin(p*20)*k)), (0, 0, 0), h=.0 - .06*(1-h), yaw=36+100*k, pitch=4-8*h, stance=1, chest=(6, 10*k, 0), neck=(4, 12*k, 0), head=(-2-8*h, 14*k, 8*np.sin(2*pi*p*3)*k), jaw=24*k, hat=8*h)
        for s in (1, -1): wing(P, s, roll=46 + 20*h + 7*np.sin(2*pi*p*6 + s), lag=40 + 26*h, sweep=6, fold=.05, pitch=6, tip=10, fan=12, flut=3, ph=.3*s, p=p, k=9)
        tail(P, up=22+14*h, fan=12, wag=6, p=p, k=3); lids(P, .55*k*(h > .25)*min(1, h)); return mix(P0, P, min(1, k*1.0)) if k < .999 else P
    add('win', 2.4, win)
    def idle(p):
        b = sn(p); P = B.pose(p, None, (0, 0, 0), h=.004*b-.006, stance=0, pitch=1.5*b, chest=(1.5*b, 0, 0), neck=(-1*b, 6*sn(p, .1), 0), head=(3+1.5*sn(p, .2), 9*sn(p, .1), 4*sn(p, .3)))
        for s in (1, -1): wing(P, s, roll=-83 + 1.5*b, sweep=0, fold=1, pitch=52 + 2*b, tip=0)
        tail(P, up=8+3*sn(p, .2, 2), fan=0, wag=2, p=p); lids(P, max(blink(p, .3, .02), blink(p, .72, .02))); return P
    add('idle', 4.0, idle)
    return C
