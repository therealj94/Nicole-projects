"""Tablas y sombreros de Colmillín. Las tablas cuelgan del hueso board (como tabla.glb) y los sombreros del hueso hat, en la posición 0 y sin giro."""
import sys, os; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from kit import *
import cv2, mapas as mp_
from PIL import ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter
OUT = sys.argv[1]; ID = os.path.basename(OUT)[:-4]; LG = Image.open(H+'/../../../logo_honduras_secreta_oficial.png').convert('RGBA'); LG = LG.crop(LG.getbbox())
def ruido(sh, s, seed): n = gaussian_filter(np.random.default_rng(seed).normal(size=sh), s, mode='wrap'); return n/n.std()
def logo(w, h, fondo, pad=.07, flip=False, costura=(150, 128, 92)):
    """placa con el logo oficial y costura alrededor"""
    b = Image.new('RGB', (w*2, h*2), fondo); d = ImageDraw.Draw(b); m = int(h*2*.045)
    for x in range(m, w*2-m, 18): d.line((x, m, x+10, m), costura, 3); d.line((x, h*2-m, x+10, h*2-m), costura, 3)
    for y in range(m, h*2-m, 18): d.line((m, y, m, y+10), costura, 3); d.line((w*2-m, y, w*2-m, y+10), costura, 3)
    k = min(w*2*(1-2*pad)/LG.width, h*2*(1-2.6*pad)/LG.height); l = np.array(LG.resize((int(LG.width*k), int(LG.height*k)), Image.LANCZOS)).astype(float); al = l[..., 3:]/255; l[..., :3] = bleed(l[..., :3], al[..., 0] > .5)
    al = np.clip(np.maximum(al, gaussian_filter(al, (2.2, 2.2, 0))*2.1), 0, 1); lm = l[..., :3].mean(-1, keepdims=True); l[..., :3] = (lm+(l[..., :3]-lm)*1.25)*np.clip(1.25-lm/330, .55, 1); l[..., 3:] = al*255; l = Image.fromarray(np.clip(l, 0, 255).astype(np.uint8)); b.paste(l, ((w*2-l.width)//2, (h*2-l.height)//2), l); b = b.resize((w, h), Image.LANCZOS)
    return b.transpose(Image.FLIP_LEFT_RIGHT) if flip else b
def mat(rough, **k): return [{'name': ID, 'doubleSided': k.pop('dos', False), 'pbrMetallicRoughness': {'baseColorTexture': {'index': 0}, 'metallicFactor': 0, 'roughnessFactor': rough}, **k}]

def tablas():
    import tabla as t                                                       # misma forma y mismo punto de anclaje que tabla.glb
    M = t.M; W, HH = 512, 1024; yy, xx = np.mgrid[0:HH, 0:W]; x = xx/W; y = yy/HH; ax = np.abs(x-.5)*2; wear = np.clip((ruido((HH, W), 3, 5)+1.7)/1.3, 0, 1)[..., None]; big = ruido((HH, W), 40, 8)[..., None]
    capa = lambda b, a, k=1.: b*(1-a[..., 3:]/255*wear*k) + a[..., :3]*(a[..., 3:]/255)*wear*k                       # pintura gastada sobre la madera
    def dib(f, w=W, h=HH): i = Image.new('RGBA', (w*2, h*2), (0, 0, 0, 0)); f(ImageDraw.Draw(i), i); return np.array(i.resize((w, h), Image.LANCZOS)).astype(float)
    ro = .55; extra = {}
    if ID == 'tabla_oakridge':                                              # tablones pintados como las casas sobre el agua
        base = t.wood(11, (178, 128, 80), (120, 78, 44)); cs = [(36, 142, 160), (240, 232, 212), (236, 178, 58), (222, 92, 70), (240, 232, 212), (36, 142, 160)]; pl = np.minimum((x*6).astype(int), 5); c = np.array(cs, float)[pl]*(1+.05*big); a = np.dstack([c, np.full((HH, W), 235.)]); T_ = capa(base, a, .96); T_ *= (1-.45*np.exp(-((x*6-np.round(x*6))/.03)**2))[..., None]
        def casas(d, i):
            for k, (cx, col, te) in enumerate(((230, (222, 92, 70), (120, 48, 44)), (512, (250, 244, 228), (36, 142, 160)), (794, (240, 190, 70), (150, 74, 40)))):
                y0 = 640; d.rectangle((cx-96, y0-110, cx+96, y0+30), fill=(*col, 255), outline=(60, 44, 36, 255), width=5); d.polygon([(cx-124, y0-104), (cx, y0-196), (cx+124, y0-104)], fill=(*te, 255), outline=(60, 44, 36, 255)); d.rectangle((cx-22, y0-60, cx+22, y0+30), fill=(70, 52, 44, 255))
                for sx in (-62, 62): d.rectangle((cx+sx-18, y0-66, cx+sx+18, y0-30), fill=(255, 246, 206, 255), outline=(60, 44, 36, 255), width=4)
                for sx in (-78, -26, 26, 78): d.line((cx+sx, y0+30, cx+sx, y0+104), fill=(74, 54, 42, 255), width=11)
            for r in range(3): d.line([(q, 760+r*26+11*np.sin(q/36+r)) for q in range(110, 915, 6)], fill=(245, 250, 246, 255), width=9)
        fr = np.clip(1-np.abs(y-.325)/.085, 0, 1)[..., None] > 0; T_ = np.where(fr, V(24, 104, 128)*(1+.06*big), T_); T_ = capa(T_, dib(casas)); Bt = t.wood(12, (150, 102, 62), (104, 66, 38))*(1-.8*wear) + V(36, 142, 160)*.8*wear; pf = (244, 234, 208)
    elif ID == 'tabla_guacamaya':                                          # dos guacamayas y plumas pintadas
        g = np.clip(y*1.15-.05, 0, 1)[..., None]; T_ = V(20, 116, 140)*(1-g) + V(8, 58, 84)*g; T_ = T_*(1+.05*big)
        def plumas(d, i):
            cs = [(206, 34, 32), (242, 184, 38), (32, 96, 176)]
            for k in range(3):
                for sx in (-1, 1):
                    for j in range(11):
                        r = 330-k*62; an = np.radians(-12+j*13.5); cx, cy = 512+sx*40, 1010; ex, ey = cx+sx*r*np.cos(an)*1.18, cy+r*np.sin(an)*1.25-80; vx, vy = ex-cx, ey-cy; n = np.hypot(vx, vy); px, py = -vy/n*(26-3*k), vx/n*(26-3*k); d.polygon([(cx, cy), (cx+vx*.6+px, cy+vy*.6+py), (cx+vx*.92+px*.8, cy+vy*.92+py*.8), (ex, ey), (cx+vx*.92-px*.8, cy+vy*.92-py*.8), (cx+vx*.6-px, cy+vy*.6-py)], fill=(*cs[2-k], 255), outline=(12, 30, 44, 255))
            b = LG.crop((int(LG.width*.76), 0, LG.width, int(LG.height*.54)))                                        # la guacamaya del logo, en grande
            for w_, px, py, fl in ((620, 210, 180, 0), (430, 300, 1130, 1)): q = b.resize((w_, int(b.height*w_/b.width)), Image.LANCZOS); q = q.transpose(Image.FLIP_LEFT_RIGHT) if fl else q; al = q.split()[3]; o = Image.new('RGBA', q.size, (250, 238, 206, 255)); o.putalpha(al.filter(ImageFilter.MaxFilter(13))); i.alpha_composite(o, (px, py)); i.alpha_composite(q, (px, py))
        T_ = capa(T_, dib(plumas), 1.); wear[:] = wear*.3+.7; Bt = np.zeros((HH, W, 3)); s_ = (y*3+.12*np.sin(x*9)) % 3; Bt[:] = np.where((s_ < 1)[..., None], V(206, 34, 32), np.where((s_ < 2)[..., None], V(242, 184, 38), V(32, 96, 176)))*(1+.05*big); pf = (250, 240, 214); ro = .38
    elif ID == 'tabla_jade':                                               # piedra verde pulida con grecas doradas
        v1 = np.abs(ruido((HH, W), 26, 21)+.5*ruido((HH, W), 9, 22)); ve = np.exp(-(v1/.10)**2)[..., None]; cl = np.clip(ruido((HH, W), 55, 23)*.28+.5, 0, 1)[..., None]; T_ = V(18, 104, 76)*(1-cl) + V(86, 178, 130)*cl; T_ = T_*(1-.55*ve) + V(196, 232, 204)*.55*ve + ruido((HH, W), 1.2, 24)[..., None]*3; Bt = T_*.72
        def greca(d, i):
            o = (226, 178, 74, 255); so = (10, 58, 44, 255)
            def tr(pts, w): d.line([(a+4, b+5) for a, b in pts], so, w, 'curve'); d.line(pts, o, w, 'curve')
            for sx in (-1, 1):
                X = lambda q: 512+sx*q
                for k in range(12): y0 = 420+k*100; tr([(X(392), y0), (X(392), y0+66), (X(318), y0+66), (X(318), y0+22), (X(356), y0+22), (X(356), y0+44)], 11)
                tr([(X(420), 380), (X(420), 1660)], 9)
            c = (512, 640)                                                                                          # sol con cara de guacamaya, inventado para el juego
            for k in range(16): a = 2*pi*k/16; a1, a2 = a-.12, a+.12; d.polygon([(c[0]+176*np.cos(a1), c[1]+176*np.sin(a1)), (c[0]+236*np.cos(a), c[1]+236*np.sin(a)), (c[0]+176*np.cos(a2), c[1]+176*np.sin(a2))], fill=o)
            d.ellipse((c[0]-164, c[1]-164, c[0]+164, c[1]+164), outline=o, width=13); d.ellipse((c[0]-120, c[1]-120, c[0]+120, c[1]+120), fill=(12, 72, 54, 255), outline=o, width=7)
            for sx in (-1, 1): d.ellipse((c[0]+sx*52-27, c[1]-50, c[0]+sx*52+27, c[1]+4), outline=o, width=9); d.ellipse((c[0]+sx*52-9, c[1]-32, c[0]+sx*52+9, c[1]-14), fill=o)
            d.polygon([(c[0]-30, c[1]-6), (c[0]+30, c[1]-6), (c[0]+22, c[1]+44), (c[0], c[1]+84), (c[0]-22, c[1]+44)], fill=o)
        wear[:] = 1; T_ = capa(T_, dib(greca)); pf = (238, 230, 204); ro = .24
    else:                                                                    # tabla_cayuco: tronco labrado con borda y cuerda
        ad = ruido((HH//2, W//2), (7, 3.5), 31); ad = cv2.resize(ad, (W, HH)); T_ = t.wood(32, (146, 92, 52), (88, 50, 28))*(1+.11*np.clip(ad, -1.6, 1.6))[..., None]; Bt = t.wood(33, (112, 70, 42), (64, 38, 24))*(1+.12*np.clip(ad, -1.5, 1.5))[..., None]; pf = (236, 222, 188); ro = .8
        def banda(d, i):
            for y0, c in ((330, (222, 92, 60)), (380, (240, 226, 190)), (430, (34, 128, 146))): d.line([(0, y0), (1024, y0)], (*c, 255), 34)
            for k in range(13): x0 = 60+k*76; d.polygon([(x0, 520), (x0+38, 474), (x0+76, 520), (x0+38, 566)], outline=(240, 226, 190, 255), width=9)
        T_ = capa(T_, dib(banda), .9); uvb = (.505, .3, .56, .7)
        for sx in (-1, 1):                                                  # borda
            P = [V(sx*(t.wd(q)-.012), t.TH*.5+t.rk(q)+.034, (q-.5)*t.L) for q in np.concatenate([[.03], np.linspace(.09, .91, 13), [.965]])]; v, uv, f = tube(P, [.012]+[.021]*13+[.012], 7, uvb); M.add(v, uv, f, 'r')
        for q in (.115, .13, .145, .855, .87, .885):                        # amarre de cuerda
            w = t.wd(q)+.012; P = [V(w*np.cos(a), t.TH*.5+t.rk(q)+(.040 if np.sin(a) > 0 else .046)*np.sin(a)*1.05, (q-.5)*t.L) for a in np.linspace(0, 2*pi, 17)]; v, uv, f = tube(P, [.0085]*17, 5, (.95, .95, .99, .99), cap=False); M.add(v, uv, f, 'r')
        Bt[950:, 440:] = V(206, 178, 124)
    rail = np.clip((ax-.90)/.1, 0, 1)[..., None]; T_ = T_*(1-.30*rail)
    w_, h_ = 330, 118; T_[738:738+h_, 256-w_//2:256+w_//2] = np.array(logo(w_, h_, pf)); w_, h_ = 330, 116; Bt[430:430+h_, 256-w_//2:256+w_//2] = np.array(logo(w_, h_, pf, flip=True))
    im = Image.fromarray(np.clip(np.concatenate([T_, Bt], 1), 0, 255).astype(np.uint8)); TX, MT = mp_.barniz(im, *{'tabla_oakridge': (1.5, .64, .22, .32), 'tabla_guacamaya': (.5, .46, .45, .16), 'tabla_jade': (.35, .34, .55, .10), 'tabla_cayuco': (2.0, .72, .15, .40)}[ID]); print({**glb(OUT, [(ID, M, 0)], TX, None, (), 84, [{'name': ID, 'doubleSided': False, **MT}]), 'mojado': {'color': .78, 'roughness': .6}, 'nota': 'Accesorio: se cuelga del hueso board en lugar de tabla.glb, misma posición (0).'})

def sombreros():
    out = OUT; sys.argv[1] = '/tmp/_nada.glb'; import colmillin as c                                                    # usa la misma cabeza: medidas y ladeo del sombrero de siempre
    M = Mesh(); an = np.linspace(0, 2*pi, 33); AT = 1024; tx = np.zeros((AT, AT, 3)); yy, xx = np.mgrid[0:AT, 0:AT]; R = c.R; tl = c.tilt; hp = lambda r, y, a, fz=1.05, rip=1.: tl @ V(r*np.sin(a), y, r*np.cos(a)*fz); up_ = c.up_
    def copa(pr, uv, hp=hp): G = np.array([[hp(r, y, a) for a in an] for r, y in pr]); v, u, f = grid(G, uv); M.add(v, u, orient(v, f, np.array([tl @ V(0, y*.6, 0) for _, y in pr])), 'hat')
    def disco(pr, box, s=1):
        G = np.array([[hp(r, y, a) if np.isscalar(y) else tl @ V(r*np.sin(a), y[0](a), r*np.cos(a)*1.05) for a in an] for r, y in pr]); v, _, f = grid(G); rm = max(r for r, _ in pr); x0, y0, w = box; M.add(v, np.array([((x0+w/2+r/rm*w*.485*np.sin(a))/AT, (y0+w/2+r/rm*w*.485*np.cos(a))/AT) for r, _ in pr for a in an]), up_(v, f, s), 'hat')
    def placa(radio, y0, y1, ang, box, z=-1, off=2.2):
        G = np.array([[hp(radio(y)+off, y, (pi if z < 0 else 0)+q) for q in np.linspace(-ang, ang, 9)] for y in np.linspace(y1, y0, 4)]); v, u, f = grid(G, R(*box, .5)); f = f if np.cross(v[f[0][1]]-v[f[0][0]], v[f[0][2]]-v[f[0][0]])[2]*z > 0 else f[:, ::-1]; M.add(v, u, f, 'hat')
    def ala(pr, box, box2):
        """pr: [(radio, u, caída(ángulo))]; arriba y forro"""
        for s, off, bx in ((1, 0, box), (-1, -3.2, box2)):
            G = np.array([[tl @ V(r*np.sin(a), y(a)+(off if r > 99 else off*.4), r*np.cos(a)*1.05) for a in an] for r, y in pr]); v, _, f = grid(G); rm = pr[-1][0]; x0, y0, w = bx; M.add(v, np.array([((x0+w/2+r/rm*w*.485*np.sin(a))/AT, (y0+w/2+r/rm*w*.485*np.cos(a))/AT) for r, _ in pr for a in an]), up_(v, f, s), 'hat')
        r, y = pr[-1]; G = np.array([[tl @ V((r+q)*np.sin(a), y(a)+o, (r+q)*np.cos(a)*1.05) for a in an] for q, o in ((0, 0), (1.2, -1.6), (0, -3.2))]); v, _, f = grid(G); M.add(v, np.tile([(box[0]+6)/AT*0+(box[0]+box[2]/2)/AT, (box[1]+box[2]*.02)/AT], (len(v), 1)), orient(v, f, np.zeros((1, 3))), 'hat')
    n1 = ruido((AT, AT), .8, 3); n2 = ruido((AT, AT), 28, 4); fr = lambda a: max(0, -np.cos(a)); ro = .9
    LGP = (0, 700, 480, 860)
    if ID == 'sombrero_pescador':                                           # gorro azul lavado, ala blanda, anzuelos de plumas y corcho
        b = V(52, 98, 124)*(1+.05*n1+.09*n2+.05*np.sin(xx*pi/2)*np.sin(yy*pi/2))[..., None]; tx[:] = b
        for y in (20, 26, 172, 178): tx[y:y+2, :] = tx[y:y+2, :]*.4 + V(220, 222, 206)*.6*(np.arange(AT) % 9 < 6)[None, :, None] + tx[y:y+2, :]*.6*(np.arange(AT) % 9 >= 6)[None, :, None]
        tx[196:236] = V(214, 184, 124)*(1+.10*np.sin((xx+yy)[196:236]*pi/6)+.05*n1[196:236])[..., None]                                  # cinta de cuerda
        q = np.hypot(xx-256, yy-440); m = (yy > 240) & (yy < 640) & (xx < 512); rr = q/194; tx[m] = b[m]*(1+.06*np.sign(np.sin(rr[m]*40))[:, None]*.5)
        for r in (.70, .78, .86, .94): tx[m & (np.abs(rr-r) < .006)] *= 1.25
        m2 = (yy > 240) & (yy < 640) & (xx >= 512); tx[m2] = V(196, 172, 128)*(1+.05*n1[m2])[:, None]
        copa([(64, 88), (80, 81), (89, 66), (94, 40), (98, 5)], R(0, 0, 1024, 190)); disco([(0, 90), (40, 90), (64, 88)], (740, 700, 270)); copa([(99.4, 22), (100.6, 14), (101, 4)], R(0, 198, 1024, 234))
        dr = lambda u: (lambda a: 4-(46-17*fr(a)**1.5)*u**1.2+3*np.sin(3*a)*u); ala([(98, dr(0)), (110, dr(.28)), (124, dr(.62)), (138, dr(1.))], (56, 244, 392), (568, 244, 392)); fondo = (240, 230, 204); rad = lambda y: float(np.interp(y, [5, 40, 66, 81], [98, 94, 89, 80]))
        tx[880:900, 0:60] = V(206, 52, 40); tx[880:900, 60:120] = V(244, 196, 60); tx[880:900, 120:180] = V(196, 150, 100); tx[880:900, 180:240] = V(206, 210, 214)
        for a0, cu, L in ((pi+.95, 0, 20), (pi+1.18, 60, 17), (pi-1.0, 60, 19), (pi-1.25, 0, 16)):                              # moscas de pescar prendidas en la cinta
            p = hp(103, 15, a0); o = nrm(hp(110, 15, a0)-p)
            for k in (-1, 0, 1): vv, _, ff = leaf(L, 4.2, 2, bend=.2, cup=.2); gx = nrm(V(0, 1, 0)+o*.45+np.cross(o, V(0, 1, 0))*.45*k); v = c.place(vv, p, gx, o); M.add(v, (( (cu if k else 60-cu)+30)/AT, 890/AT), ff, 'hat')
        p = hp(104, 13, pi+1.5); o = nrm(hp(110, 13, pi+1.5)-p); v, u, f = tube([p-V(0, 0, 9), p+V(0, 0, 9)], [6.5, 6.5], 9, (0, 0, 1, 1)); M.add(v, (150/AT, 890/AT), f, 'hat')
        for s_ in (-1, 1): v, u, f = ball(p+V(0, 0, 10*s_), (4, 4, 5), 6, 4); M.add(v, (30/AT, 890/AT), f, 'hat')
    elif ID == 'sombrero_junco':                                            # junco tejido de Santa Bárbara, copa con pellizco y cinta
        def tej(x, y, e): a = np.sin((x+y)*pi/e)*np.sin((x-y)*pi/e); return .5+.5*np.sign(a)*np.abs(a)**.6
        w = tej(xx, yy, 7.); tx[:] = (V(226, 198, 142)*w[..., None] + V(196, 160, 100)*(1-w[..., None]))*(1+.05*n1+.05*n2)[..., None]
        for (cx) in (256, 768):
            q = np.hypot(xx-cx, yy-440); th = np.arctan2(yy-440, xx-cx); m = (yy > 240) & (yy < 640) & (np.abs(xx-cx) < 256); w2 = .5+.5*np.sign(np.sin(q*pi/6)*np.sin(th*70)); k = (1. if cx < 500 else .74); tx[m] = ((V(228, 200, 146)*w2[..., None] + V(194, 156, 96)*(1-w2[..., None]))*(1+.05*n1+.04*n2)[..., None]*k)[m]; tx[m & (np.abs(q-186) < 7)] = V(150, 104, 58)*k
        tx[196:236] = V(96, 46, 34)*(1+.04*n1[196:236])[..., None]; tx[200:203] = tx[229:232] = V(214, 164, 72)
        def hj(r, y, a, fz=1.05): pz = max(0, y-46)/50; return tl @ V(r*np.sin(a)*(1-.20*pz*fr(a)**2), y*1.0+(9*np.cos(2*a)*0-9*pz*np.exp(-(np.sin(a)*r/22)**2)), r*np.cos(a)*fz*(1+.05*pz))
        copa([(66, 104), (80, 99), (87, 84), (91, 56), (96, 28), (98, 4)], R(0, 0, 1024, 190), hj); G = np.array([[hj(r, y, a) for a in an] for r, y in ((0, 92), (26, 95), (48, 101), (66, 104))]); v, _, f = grid(G); M.add(v, np.array([((875+r/66*130*np.sin(a))/AT, (835+r/66*130*np.cos(a))/AT) for r in (0, 26, 48, 66) for a in an]), up_(v, f, 1), 'hat')
        copa([(97.2, 26), (99.4, 15), (100, 4)], R(0, 198, 1024, 234)); dr = lambda u: (lambda a: 4-(15*fr(a)-20*abs(np.sin(a))**2.2+7*max(0, np.cos(a)))*u**1.4)
        ala([(98, dr(0)), (116, dr(.3)), (136, dr(.66)), (156, dr(1.))], (56, 244, 392), (568, 244, 392)); fondo = (244, 234, 208); rad = lambda y: float(np.interp(y, [4, 28, 56, 84], [98, 96, 91.5, 87.5]))
    else:                                                                    # sombrero_capitan: gorra blanca, banda azul, cordón dorado y visera
        tx[:] = V(238, 236, 228)*(1+.012*n1+.02*n2)[..., None]; tx[196:236] = V(24, 36, 66)*(1+.05*n1[196:236])[..., None]; m = (yy > 240) & (yy < 640); tx[m] = V(22, 24, 34)*(1+.03*n1[m])[:, None]
        tx[880:900, 0:240] = V(222, 172, 62)*(1+.22*np.sin(np.arange(240)*pi/5))[None, :, None]; tx[14:17, :] *= .82; ro = .55
        copa([(97, 38), (98.6, 34), (99, 2)], R(0, 198, 1024, 234)); copa([(112, 62), (119, 56), (117, 49), (98, 35)], R(0, 0, 1024, 190), lambda r, y, a, fz=1.05: hp(r, y+10*fr(a)*np.clip((y-35)/20, 0, 1), a)); G = np.array([[hp(r, y+10*fr(a)*(r/112)**2, a) for a in an] for r, y in ((0, 70), (50, 69), (90, 66), (112, 62))]); v, _, f = grid(G); M.add(v, np.array([((875+r/112*130*np.sin(a))/AT, (835+r/112*130*np.cos(a))/AT) for r in (0, 50, 90, 112) for a in an]), up_(v, f, 1), 'hat')
        aa = np.linspace(-1.12, 1.12, 17); vis = lambda u, q, o: tl @ V((98+u*40*np.cos(q*1.33)**.8)*np.sin(q), 4-u*17+o, -(98+u*40*np.cos(q*1.33)**.8)*np.cos(q)*1.05)
        for s, o in ((1, 1.2), (-1, -1.2)): G = np.array([[vis(u, q, o) for q in aa] for u in np.linspace(0, 1, 4)]); v, u, f = grid(G, R(60, 260, 460, 620)); M.add(v, u, up_(v, f, s), 'hat')
        G = np.array([[vis(1, q, o) for q in aa] for o in (1.2, -1.2)]); v, u, f = grid(G, R(60, 260, 460, 620)); M.add(v, u, orient(v, f, np.zeros((1, 3))), 'hat')
        v, u, f = tube([hp(101.5, 7+2*np.cos(q*2), pi+q) for q in np.linspace(-1.2, 1.2, 15)], [2.6]*15, 6, (0, 882/AT, 238/AT, 898/AT)); u = np.asarray(u)[:, ::-1] if 0 else u; M.add(v, u, f, 'hat')
        for q in (-1.22, 1.22): v, u, f = ball(hp(101, 7.6, pi+q), 4.6, 7, 5); M.add(v, (90/AT, 890/AT), f, 'hat')
        fondo = (244, 238, 222); rad = lambda y: 101. if y < 30 else 113.
    lw, lh = LGP[2]-LGP[0], LGP[3]-LGP[1]; tx[LGP[1]:LGP[3], LGP[0]:LGP[2]] = np.array(logo(lw, lh, fondo))
    if ID == 'sombrero_capitan':                                            # parche al frente sobre banda y copa; otro atrás
        for z, a_, r0 in ((-1, .50, 104), (1, .62, 101)): placa(lambda y, r0=r0, z=z: r0+max(0, y-30)*(.62 if z < 0 else .75), 6, 50 if z < 0 else 46, a_, LGP, z, 1.5)
    else: y0 = 27 if ID == 'sombrero_junco' else 25; placa(rad, y0, y0+44, .52, LGP); placa(rad, y0-1, y0+50, .66, LGP, 1)
    M.v = list(np.array(M.v)*c.S); im = Image.fromarray(np.clip(tx, 0, 255).astype(np.uint8)); h = mp_.alto(tx, 5., .5); rg = np.full((AT, AT), ro); rg[880:900, 0:240] = .35
    if ID == 'sombrero_capitan': rg[240:640] = .22; h[240:640] *= .2
    if ID == 'sombrero_junco': rg[196:236] = .55
    M.c = (lambda o: o[:, None]+(1-o[:, None])*V(.10, .06, .04)*.6)(mp_.sombra([M], .10, 40, .5)[0])
    print({**glb(out, [(ID, M, 0)], [im, mp_.normal(h, 1.5, 512), mp_.orm(rg)], None, (), 80, [{'name': ID, 'doubleSided': True, 'pbrMetallicRoughness': {'baseColorTexture': {'index': 0}, 'metallicRoughnessTexture': {'index': 2}, 'metallicFactor': 0, 'roughnessFactor': 1}, 'normalTexture': {'index': 1, 'scale': .9}}]), 'mojado': {'color': .74, 'roughness': .45}, 'nota': 'Accesorio: ocultar la malla sombrero de colmillin.glb y colgar este GLB del hueso hat, posición 0 y sin giro.'})
tablas() if ID.startswith('tabla') else sombreros()
