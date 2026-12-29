"""Animaciones de Don Guazalo: pícaro, panzón, patas cortas; todo nace de la cadera."""
from colmillin_anim import *
def fade(p, *k): return kf(p, *k)
def clips(rig):
    r = rig; S = 1.15/560; C = []; L1 = np.linalg.norm(r.pos['leg_r_2']-r.pos['leg_r']); L2 = np.linalg.norm(r.pos['leg_r_foot']-r.pos['leg_r_2'])
    def add(n, d, f):
        def g(p):                                                              # gesto por defecto: cejas pícaras y dientes guardados
            P = f(p)
            if 'brow_r' not in P: gesto(P)
            return P
        C.append(Clip(n, d, g))
    def gesto(P, ang=7, br=0, tor=0, son=0, di=.01):
        """ang/br: cejas (derecha, izquierda) + = enojo / sube · tor: comisura derecha arriba (la que se le ve al mirar atrás) · son: izquierda · di: dientes 0..1"""
        two = lambda v, i: v[i] if isinstance(v, tuple) else v
        for i, s in enumerate((1, -1)): P['brow_'+N[s]] = (Rq(Z_, two(ang, i)*s*1.1+36*s), V(0, two(br, i)*S, 0))
        P['boca_r'] = (V(0, 0, 0, 1), V(5, 15, 7)*S*tor); P['boca_l'] = (V(0, 0, 0, 1), V(-4, 13, 5)*S*son); P['mueca'] = (Rq(X_, -6*tor), V(2, 5, 0)*S*tor, max(.01, di)); return P
    def dedos(P, s, k): q = Q(Rq(Z_, -150*k)); P['arm_'+N[s]+'_dedos'] = q if s > 0 else mirq(q)
    def legs(P, feet, hq, ht):
        hp = r.pos['hips']+ht; HM = q2m(hq)
        for sd, (tg, fq) in feet.items():
            n = 'leg_'+N[sd]; p0 = hp + HM @ (r.pos[n]-r.pos['hips']); d = tg-p0; L = max(np.linalg.norm(d), 1e-4); u = d/L; L = np.clip(L, abs(L1-L2)*1.05+1e-3, (L1+L2)*.998)
            pole = q2m(fq) @ V(.35*sd, .1, -1); pole = nrm(pole-u*(pole @ u)); a = np.arccos(np.clip((L1**2+L*L-L2**2)/(2*L1*L), -1, 1)); kn = p0+(u*np.cos(a)+pole*np.sin(a))*L1; ft = p0+u*L
            def bs(d, pl): y = nrm(d); z = nrm(pl-y*(pl @ y)); return np.stack([np.cross(y, z), y, z], 1)
            R0, R1 = r.pos[n+'_2']-r.pos[n], r.pos[n+'_foot']-r.pos[n+'_2']; zz = V(0, 0, -1); q1 = m2q(bs(kn-p0, pole) @ bs(R0, zz).T); q2 = m2q(bs(ft-kn, pole) @ bs(R1, zz).T)
            P[n] = qm(inv(hq), q1); P[n+'_2'] = qm(inv(q1), q2); P[n+'_foot'] = qm(inv(q2), fq)
    def arm(P, s, down=70, fwd=0, elb=20, twist=0, hand=(0, 0, 0)):
        """down: baja el brazo desde la T · fwd: hacia adelante · elb: dobla el codo · twist: gira hacia dónde dobla"""
        a = 'arm_'+N[s]; o = {a: Q(Rq(Y_, fwd), Rq(Z_, -down), Rq(X_, twist)), a+'_2': Q(Rq(Y_, elb)), a+'_hand': E(*hand)}; P.update(o if s > 0 else {n: mirq(q) for n, q in o.items()})
    def tl(P, p, up=10, side=0, w=9, k=1, ph=0.):
        for i in range(6): n = 'tail' if i == 0 else 'tail_%d' % (i+1); P[n] = Q(Rq(Y_, side/6+w*(.5+i*.18)*sn(p, ph-.11*i, k)), Rq(X_, -up*(.3 if i < 2 else 1)/3+w*.35*sn(p, ph+.3-.1*i, k)))
    def lid(P, c, d=None):
        for s, v in ((1, c), (-1, c if d is None else d)): P['lid_'+N[s]] = Rq(X_, -120*v)
    def ears(P, a, b=None):
        P['ear_r'] = E(a*.4, 0, a); P['ear_l'] = mirq(E((a if b is None else b)*.4, 0, a if b is None else b))
    def base(ht=(0, 0, 0), hip=(0, 0, 0), chest=(0, 0, 0), neck=(0, 0, 0), head=(0, 0, 0), jaw=0, hat=(0, 0, 0), feet=None, hq=None):
        """feet {lado: (dx, dy, dz, grados)}; None: patas en su sitio"""
        P = {}; hq = E(*hip) if hq is None else hq; ht = np.asarray(ht, float); P['hips'] = (hq, ht); P['chest'] = E(*chest); P['neck'] = E(*neck); P['head'] = E(*head); P['jaw'] = Rq(X_, -jaw); P['hat'] = E(*hat); f = {}
        for s in (1, -1): dx, dy, dz, g, *yw = (feet or {}).get(s, (0, 0, 0, 0)); f[s] = (r.pos['leg_'+N[s]+'_foot']+V(dx*s, dy, dz), Q(Rq(Y_, -(yw[0] if yw else 8)*s), Rq(X_, g)))
        legs(P, f, hq, ht); return P
    # ---------- idle: manos en la cintura, respira y mueve la cola ----------
    def idle(p):
        b = sn(p); w = sn(p, .1); P = base((.012*w, -.018+.006*b, 0), (1, 0, 2.2*w), (1.8*b, 0, -2.6*w), (0, 0, 0), (-2-1.5*sn(p, -.12), 9*sn(p, .05)*.8, 3*w), 0, (1.2*sn(p, -.2), 0, 0))
        for s in (1, -1): arm(P, s, 56-2*b, -34, 112, -30, (0, 0, -18))
        tl(P, p, 34, 26, 9); lid(P, .12+.88*max(blink(p, .32), blink(p, .82))); ears(P, 3*sn(p, .2, 2)+10*blink(p, .6, .05)); return P
    add('idle', 2.8, idle)
    # ---------- run: huida agachada, contoneo de lado a lado ----------
    def run(p):
        f = {}
        for s in (1, -1):
            q = (p+(0 if s > 0 else .5)) % 1; c = np.cos(2*pi*q); si = np.sin(2*pi*q); up = max(0, si); f[s] = (-.03, .125*up**1.1, -.155*c+.02, -46*max(0, np.sin(2*pi*q+.9))*(1 if c > -.99 else 1)*.9+22*max(0, np.cos(2*pi*q-.5))**3, 4)
        b = np.cos(4*pi*(p-.06)); P = base((.028*sn(p, .25), -.020+.030*b, -.01), (-17, 13*np.cos(2*pi*p), 7*sn(p, .25)), (-9, -20*np.cos(2*pi*p), -8*sn(p, .25)), (8, 4*np.cos(2*pi*p), 0), (17+4*np.cos(4*pi*(p-.16)), 5*np.cos(2*pi*p), -2*sn(p, .25)), 9+5*b, (-5-7*np.cos(4*pi*(p-.2)), 0, 0), f)
        for s in (1, -1): k = np.cos(2*pi*p)*s; arm(P, s, 58, -8+52*k, 78+18*k, 14, (0, 0, -10))
        tl(P, p, 118, 0, 12, 1, .1); lid(P, 0); ears(P, -16-7*np.cos(4*pi*(p-.2))); return P
    add('run', .52, run)
    # ---------- laugh: carcajada con los brazos abiertos ----------
    def laugh(p):
        h = sn(p, 0, 4); g = sn(p, .1); P = base((0, -.020+.011*h, .015), (9+1.5*h, 4*g, 2*g), (9+4.5*h, 0, -2*g), (4, 0, 0), (7+5*sn(p, -.05, 4), 5*g, 7*g), 33+6*h, (-3*h, 0, 0), {1: (.012, 0, 0, 0), -1: (.012, 0, 0, 0)})
        arm(P, 1, -18+7*sn(p, -.06, 4)+4*g, 30, 24, 0, (0, 0, 16)); arm(P, -1, -10+7*sn(p, -.12, 4)-4*g, 30, 30, 0, (0, 0, 16)); tl(P, p, 128, 30, 14); lid(P, .92); ears(P, 8+5*h); return P
    add('laugh', 1.6, laugh)
    # ---------- look_back: mira por encima del hombro y sonríe ----------
    def look(p):
        a = kf(p, (0, 0), (.08, -.12), (.30, 1.06), (.38, 1), (.74, 1), (.92, -.04), (1, 0)); m = kf(p, (0, 0), (.36, 0), (.46, 1), (.66, 1), (.8, 0), (1, 0)); n = sn(p, 0, 9)*m
        P = base((-.012*a, -.018-.012*abs(a), .01*a), (0, -26*a, -2*a), (3*a+2*n, -36*a, 3*a), (0, -22*a, 0), (4*a+2*n, -34*a, -9*a), 17*m+3*n, (0, 0, 0), {1: (0, 0, .02*a, 0, 8+14*a), -1: (0, 0, -.02*a, 0)})
        arm(P, 1, 58-24*m, -12+40*m, 60+70*m, 24*m, (0, 0, 10*m)); arm(P, -1, 52, -18, 100, 6, (0, 0, -18)); tl(P, p, 34+50*a, 26*(1-a), 9, 2); lid(P, .16+.36*m+.5*blink(p, .2, .05), .16+.36*m+.5*blink(p, .2, .05)); ears(P, 14*a); return P
    add('look_back', 1.8, look)
    # ---------- throw: toma vuelo atrás, paso y latigazo (suelta en .52) ----------
    def throw(p):
        w = kf(p, (0, 0), (.30, 1), (.40, 1.06), (.52, 0), (1, 0)); t = kf(p, (0, 0), (.38, 0), (.54, 1), (.64, 1.08), (.76, .9), (1, 0)); st = kf(p, (0, 0), (.30, .4), (.48, 1), (.72, 1), (1, 0)); lf = kf(p, (0, 0), (.2, 0), (.36, 1), (.48, 0), (1, 0))
        P = base((0, -.018-.026*t-.01*w, .045*w-.055*t), (9*w-15*t, -30*w+30*t, 0), (10*w-22*t, -28*w+30*t, 6*w), (-4*w+8*t, 20*w-14*t, 0), (-4*w+16*t, 28*w-28*t, 0), 6*w+20*t, (-4*w+9*sn(p, 0, 2)*t, 0, 0), {-1: (0, .085*lf, -.13*st, 22*lf), 1: (.01, 0, .02*st, -26*t)})
        fl = kf(p, (0, 0), (.54, 0), (.70, 1), (.8, .9), (1, 0))
        arm(P, 1, 48-70*w-78*t+88*fl, -20-42*w+118*t, 104-34*w-88*t, 6-60*w, (0, 0, -18+34*w-26*t)); arm(P, -1, 50-34*w+6*t, -20+62*w-46*t, 104-62*w-14*t, 6, (0, 0, -18+18*w)); tl(P, p, 34+44*w+40*t, 26-50*w+30*t, 8, 1); lid(P, .1+.3*w); ears(P, 8*w-14*t); return P
    add('throw', 1.05, throw)
    # ---------- trip: manotea, cae de panza y se queda ----------
    def trip(p):
        a = kf(p, (0, 0), (.12, .16), (.30, .30), (.52, 1), (1, 1)); y = kf(p, (0, 0), (.14, .035), (.32, .10), (.54, 0), (.62, .035), (.72, 0), (1, 0)); g = np.clip((p-.10)/.3, 0, 1); d = kf(p, (0, 0), (.3, .25), (.54, 1), (1, 1)); im = np.exp(-((p-.56)/.05)**2); on = 1 if .06 < p < .54 else 0; m = np.clip(1-abs(p-.3)/.24, 0, 1)
        P = {}; hq = Q(Rq(Z_, 7*m), Rq(X_, -86*a)); P['hips'] = (hq, V(0, (-.095)*d+y, -.10*d)); P['chest'] = E(8*d-10*im, 0, 0); P['neck'] = E(14*d, 0, 0); P['head'] = E(20*d-16*im+9*m, 0, 8*np.sin(p*30)*m); P['jaw'] = Rq(X_, -34*m-12*d); P['hat'] = E(-14*im-8*m, 0, 0)
        for s in (1, -1):
            n = 'leg_'+N[s]; k = np.sin(p*26+(0 if s > 0 else pi))*m; P[n] = Rq(X_, 34*k-14*d); P[n+'_2'] = Rq(X_, -30*m-18*d+10*sn(p, 0, 3)*(p > .56)*np.exp(-(p-.56)*9)); P[n+'_foot'] = Rq(X_, -44*d)
            arm(P, s, 50-(70+52*np.sin(p*30+s))*m-60*d*(1-m), -20+(66+30*np.cos(p*30+s))*m+34*d*(1-m), 104-70*m-62*d*(1-m), 6, (0, 0, -18*(1-d)))
        tl(P, p, 34+90*m+20*im, 26*(1-d), 10, 1); lid(P, .16*(1-m)*(1-d)+.95*np.clip((p-.52)/.05, 0, 1)); ears(P, -14*m); return P
    add('trip', 1.3, trip)
    # ---------- play_dead: se pone tieso, cae de espaldas, saca la lengua y espía con un ojo ----------
    def dead(p):
        st = kf(p, (0, 0), (.06, 1), (1, 1)); a = kf(p, (0, 0), (.08, .03), (.16, .10), (.30, 1), (1, 1)); im = np.exp(-((p-.32)/.03)**2); d = kf(p, (0, 0), (.18, 0), (.33, 1), (1, 1)); b = kf(p, (0, 0), (.30, 0), (.345, .035), (.39, 0), (1, 0)); pk = kf(p, (0, 0), (.70, 0), (.74, 1), (.90, 1), (.94, 0), (1, 0)); tw = np.exp(-((p-.50)/.025)**2)-np.exp(-((p-.54)/.025)**2)
        P = {}; P['hips'] = (Rq(X_, 88*a), V(0, -.075*d+b, .10*d)); P['chest'] = E(-3*d, 0, 0); P['neck'] = E(4*d-6*im, 0, 0); P['head'] = E(-8*st*(1-d)+13*d+7*im, 12*d*(1-pk*.5), 10*d); P['jaw'] = Rq(X_, -18*st-14*d); P['tongue'] = (Q(Rq(Y_, 26*d), Rq(X_, 10*d)), V(.030*d, .004*d, -.060*d), 1+.25*d)
        hf = kf(p, (0, 0), (.27, 0), (.42, 1), (1, 1)); P['hat'] = (Q(Rq(X_, -80*hf), Rq(Z_, 10*hf)), V(.05*hf, .19*hf, .13*hf-.22*np.sin(pi*np.clip((p-.27)/.15, 0, 1))))
        for s in (1, -1): n = 'leg_'+N[s]; P[n] = Q(Rq(X_, (74+(14 if s > 0 else 0))*d+16*tw*(s > 0)-7*im), Rq(Z_, 8*s*d)); P[n+'_2'] = Rq(X_, -34*d); P[n+'_foot'] = Rq(X_, (20+10*tw)*d); arm(P, s, 50*(1-st)+8*st*(1-d)+22*d, -20*(1-st)+64*d, 104*(1-st)+72*d, 0, (0, 0, -18*(1-st)-52*d))
        tl(P, p, 34*(1-d), 26, 4*(1-d), 1); P['tail'] = Q(Rq(Y_, 76*d), Rq(X_, 10*d), P['tail']); c = np.clip((p-.22)/.08, 0, 1); lid(P, max(.16*(1-st), c*(1-.75*pk)), max(.16*(1-st), c)); ears(P, -10*st+8*tw)
        for s in (1, -1): P['ear_'+N[s]] = (P['ear_'+N[s]], V(-.028*s, -.034, .0)*hf)
        return P
    add('play_dead', 2.8, dead)
    # ---------- drive: sentado, manos al timón, rebota con las olas ----------
    def drive(p):
        b = sn(p, 0, 2); t = sn(p); P = {}; hq = Q(Rq(X_, 6+1.5*b), Rq(Z_, 2.5*t)); P['hips'] = (hq, V(0, -.068+.007*b, 0)); P['chest'] = E(-12+2*sn(p, -.1, 2), 5*t, -3*t); P['neck'] = E(4, 0, 0); P['head'] = E(4-3*sn(p, -.15, 2), 9*sn(p, .1), 3*sn(p, .05)); P['jaw'] = Rq(X_, -9-4*b); P['hat'] = E(-3*sn(p, -.2, 2), 0, 0)
        for s in (1, -1): n = 'leg_'+N[s]; P[n] = Q(Rq(Y_, -16*s), Rq(X_, 76+2*b)); P[n+'_2'] = Rq(X_, -36-3*b); P[n+'_foot'] = Rq(X_, -6); arm(P, s, 34+13*t*s, 62, 32-10*t*s, 0, (0, 0, -8))
        tl(P, p, 20, 95, 8); lid(P, .2+.8*blink(p, .6)); ears(P, -6-6*sn(p, -.15, 2)); return gesto(P, ang=14, br=-2, tor=.5, son=.2, di=.6)
    add('drive', 1.6, drive)
    # ---------- gestos de villano (sentado en La Chatarra) ----------
    def sit(p, chest=(0, 0, 0), neck=(0, 0, 0), head=(0, 0, 0), jaw=8, hat=0, hip=(0, 0, 0), up=0., R_=None, L_=(34, 62, 32, 0, (0, 0, -8)), tail=(20, 95, 8), lids=.15, ear=-6, legs_=0., **g):
        P = {}; P['hips'] = (Q(Rq(Y_, hip[1]), Rq(X_, 6+hip[0]), Rq(Z_, hip[2])), V(0, -.068+up, 0)); P['chest'] = E(-12+chest[0], chest[1], chest[2]); P['neck'] = E(4+neck[0], neck[1], neck[2]); P['head'] = E(4+head[0], head[1], head[2]); P['jaw'] = Rq(X_, -jaw); P['hat'] = E(hat, 0, 0)
        for s in (1, -1):
            n = 'leg_'+N[s]; P[n] = Q(Rq(Y_, -16*s), Rq(X_, 76+legs_*(1 if s > 0 else .7))); P[n+'_2'] = Rq(X_, -36+legs_*.6); P[n+'_foot'] = Rq(X_, -6); a = R_ if s > 0 else L_; arm(P, s, *(a or (34, 62, 32, 0, (0, 0, -8))))
        tl(P, p, *tail); two = lids if isinstance(lids, tuple) else (lids, lids); lid(P, *two); ears(P, ear); return gesto(P, **g)
    BK = dict(chest=(2, -40, 0), neck=(-2, -44, 0), head=(4, -52, -6))                      # mirando al jugador, por encima del hombro derecho
    AP = (30, -16, 26, 0, (0, 0, 4))                                                         # brazo apoyado en el respaldo
    def smirk(p):
        b = sn(p); w = sn(p, .12); k = .86+.14*sn(p, .05); wag = kf(p, (0, 0), (.42, 0), (.50, 1), (.58, 0), (.66, 1), (.74, 0), (1, 0)); bl = blink(p, .3, .03)
        P = sit(p, chest=(2+1.2*b, -40, 1.5*w), neck=(-2, -50, 0), head=(3+2*w-4*wag, -62+2*w, -9+2.5*b), jaw=5+2*b, hat=-2+3*wag, up=.004*sn(p, 0, 2), R_=(30, -16+3*w, 26, 0, (0, 0, 4+6*b)), lids=(max(.44, bl), max(.20, bl)), ear=6+10*wag, ang=(22, -6+2*w), br=(-5, 9+8*wag), tor=k, son=.15, di=.92+.08*b); return P
    add('smirk', 2.6, smirk)
    ini = drive(0)
    def tramo(p, K):
        """poses clave con acomodo suave"""
        for (a, A_), (b, B_) in zip(K, K[1:]):
            if p <= b: t = np.clip((p-a)/(b-a), 0, 1); t = t*t*(3-2*t); return mix(A_, B_, t)
        return K[-1][1]
    def point(p):
        n = sn(p, 0, 6); j = 1 if .36 < p < .80 else 0
        ant = sit(p, chest=(-8, -20, 0), neck=(4, -22, 0), head=(8, -26, 4), jaw=4, R_=(44, 10, 112, -20, (0, 0, 0)), lids=.3, ang=16, br=-3, tor=.4, di=.3)
        tiro = sit(p, chest=(4, -46, -3), neck=(-2, -50, 0), head=(8+4*n*j, -60, -8), jaw=18+7*n*j, hat=-4, up=.006*n*j, R_=(-10+5*n*j, -40, 6, 0, (0, 0, 6)), lids=(.42, .30), ear=12, ang=(24, 12), br=(-5, 3), tor=1, son=.7, di=1)
        burla = sit(p, chest=(8+2*n*j, -46, 3), neck=(2, -48, 0), head=(16+5*n*j, -54, 6), jaw=30+7*n*j, hat=-3*n*j, up=.008*n*j, R_=(12+8*n*j, -44, 14, 0, (0, 0, -4)), lids=.88, ear=8, ang=(4, 4), br=8, tor=.8, son=.8, di=.01)
        P = tramo(p, [(0, ini), (.14, ant), (.27, tiro), (.55, tiro), (.66, burla), (.82, burla), (1, ini)]); dedos(P, 1, float(kf(p, (0, 0), (.12, .6), (.24, 1), (.82, 1), (.95, 0), (1, 0)))); return P
    add('point', 2.4, point)
    def belly(p):
        h = sn(p, 0, 4); g = sn(p, .1); hit = max(0, sn(p, .1, 4)); P = sit(p, chest=(12+5*h, 5*g, -3*g), neck=(8, 0, 0), head=(20+6*sn(p, -.05, 4), 8*g, 7*g), jaw=34+6*h, hat=-4*h, hip=(6+2*h, 0, 2*g), up=.012+.012*h, R_=(50-26*hit, 68, 14+22*hit, 0, (0, 0, -10)), L_=(58, 58, 22, 0, (0, 0, -20)), tail=(60, 80, 14), lids=.94, ear=8+6*h, legs_=10*max(0, h), ang=(-6, -6), br=9, tor=.7, son=.7); return P
    add('belly_laugh', 1.7, belly)
    def scare(p):
        sh = np.sin(p*2*pi*17)*(1 if .30 < p < .62 else 0); wind = np.sin(p*2*pi*9)
        ve = sit(p, lids=0, jaw=3, ear=-14, chest=(2, -40, 0), neck=(-2, -50, 0), head=(2, -60, 6), R_=AP, ang=(-10, -10), br=11, tor=0)
        brinco = sit(p, up=.15, chest=(16, -26, 0), neck=(8, -44, 0), head=(12, -58, 0), jaw=40, hat=26, hip=(12, -8, 0), R_=(-46, -14, 26, 0, (0, 0, 26)), L_=(-46, 24, 26, 0, (0, 0, 26)), tail=(120, 40, 22), lids=-.12, ear=-30, legs_=30, ang=-26, br=19)
        temb = sit(p, up=.02, chest=(6+1.6*sh, -30+2*sh, 0), neck=(4, -46, 0), head=(6, -60+3*sh, 8+2*sh), jaw=24+7*sh, hat=8+2*sh, R_=(-6, 66, 40, 0, (0, 0, 24)), L_=(-6, 66, 40, 0, (0, 0, 24)), tail=(90, 60, 6), lids=-.10, ear=-24, ang=-24, br=15)
        huye = sit(p, chest=(-26, 6*wind, -8*wind), neck=(12, 0, 0), head=(20, 6*wind, 0), jaw=16, hat=-8, up=.006*wind, R_=(34+18*wind, 66, 24-10*wind, 0, (0, 0, -8)), L_=(34-18*wind, 66, 24+10*wind, 0, (0, 0, -8)), tail=(70, 60, 20), lids=-.05, ear=-24, ang=-18, br=11)
        return tramo(p, [(0, ini), (.10, ve), (.15, ve), (.22, brinco), (.27, brinco), (.35, temb), (.60, temb), (.70, huye), (.90, huye), (1, ini)])
    add('scare', 2.6, scare)
    def villain(p):
        b = sn(p); w = sn(p, .1); r_ = sn(p, 0, 4); P = base((.010*w, -.020+.005*b, .01), (-5, 6*w, 2*w), (-9+2*b, 0, -2*w), (4, 0, 0), (12-2*b, 8*w, -8+3*b), 6+2*b, (-2, 0, 0))
        for s in (1, -1): arm(P, s, 14+5*r_*s, 64, 46+4*r_*s, 0, (0, 0, 10)); 
        tl(P, p, 60, 26, 16); lid(P, max(.42, blink(p, .7)), max(.18, blink(p, .7))); ears(P, 6+4*b); return gesto(P, ang=(22, -4), br=(-5, 9+2*b), tor=.9+.1*b, son=.15, di=.95)
    add('villain', 2.8, villain)
    return C