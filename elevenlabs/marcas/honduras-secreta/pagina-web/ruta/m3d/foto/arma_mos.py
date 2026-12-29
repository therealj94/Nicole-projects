"""Personajes jugables de La Mosquitia: de los videos sobre magenta a las hojas mos_pipante, mos_apawsa y mos_corre.
Uso: arma_mos.py carpeta_videos carpeta_salida [pipante|corre].  Videos en el flujo gTp0eagm71kCARoy9U9N:
p1 gira=LWncoY7CDoYa4lWE7Ywo  p2 salta/agacha=gwasQ5xuaOB4O7rL9qQS  p3 golpe/festeja=1ZtftFve21LEVAYELU37
corre=Fbu8fhqF0aki4hqRaK1m  c2 agacha=YCiSJ0ffBGDKQTW3H4tH  c3 golpe=QPMN3G0UbXgZBGbnLz0c  c4 salto=hnxbv3ahz1Bj6Tv4M5QX
mos_pipante lleva a Apawsa en gris; mos_apawsa es la misma celda con solo él a color: encima, su opacidad es la barra de vida."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from recorta_mag import *
class lee: # un cuadro a la vez, para no llenar la memoria
    def __init__(s, f): s.f = f; s.v = cv2.VideoCapture(f); s.p = 0; s.c = {}
    def __getitem__(s, i):
        if i in s.c: return s.c[i]
        if i < s.p: s.v = cv2.VideoCapture(s.f); s.p = 0
        while s.p <= i: k = s.v.grab(); assert k, i; s.p += 1
        m = s.v.retrieve()[1]
        if i in (0, 82): s.c[i] = m
        return m
def apawsa(im,r):
    """máscara 0..1 de Apawsa: semillas por color y watershed para separarla de Colmillín, Dulce y la madera"""
    f=im.astype(np.float32); hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV); h,s,v=[hsv[...,i].astype(int) for i in range(3)]; a=r[...,3]>.5; H,W=a.shape; yy,xx=np.mgrid[:H,:W]
    verde=a&(h>33)&(h<92)&(s>95)&(v>50); n,l,st,ce=cv2.connectedComponentsWithStats(cv2.morphologyEx(verde.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((9,9)))); c=[i for i in range(1,n) if st[i,4]>500]
    i0=min(c,key=lambda i:st[i,1]); y0=st[i0,1]; cx=np.median(np.where(l==i0)[1]); d=(l==i0)&verde
    for i in c:
        if st[i,1]<y0+190 and abs(ce[i][0]-cx)<190 and ce[i][1]<y0+150: d|=(l==i)&verde
    ys=np.where(d)[0]; yb=np.percentile(ys,96); vivo=a&(s>100)&(v>38); dd=cv2.distanceTransform((~d).astype(np.uint8),cv2.DIST_L2,5); azul=a&~d&(((h>=60)&(h<=135)&(s>45))|((dd<70)&(yy<yb-12)&~((h<35)&(s>60))&(v<110))); rojo=vivo&((h<33)|(h>168))&(s>150); M=np.zeros(a.shape,np.int32); M[~a]=1; M[a&~azul&~rojo&~d]=1
    n,l,st,ce=cv2.connectedComponentsWithStats(cv2.morphologyEx(((h<8)|(h>170)).astype(np.uint8)*(vivo&(s>150)).astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3)))); col=vivo&(h>=14)&(h<33)&(s>170); M[rojo]=3
    abierta=st is not None and (np.ptp(np.where(d)[1])>150)
    for k in range(1,n):
        if st[k,4]<20: continue
        x,y,w,hh,ar=st[k]; c_=ce[k]
        if (ar<900 and y0-30<c_[1]<yb and abs(c_[0]-cx)<60) or (not abierta and abs(c_[0]-cx)<34 and c_[1]>yb and c_[1]<yb+190 and w<62): M[l==k]=2
    M[azul]=0; M[d]=2; RC=((M==3)&(yy>y0+20)).astype(np.uint8); q_,w_,z_,_=cv2.connectedComponentsWithStats(RC); RC=np.isin(w_,[k for k in range(1,q_) if z_[k,4]>900]).astype(np.uint8); dr=cv2.distanceTransform(1-RC,cv2.DIST_L2,5); u=azul&(M==0); M[u&(dr<dd*.55)&(yy>y0+30)]=3; M[u&(h>=107)&(s>110)&(dr<dd*2.2)&(yy>y0+30)&abierta]=3; M[u&(dd<dr*.35)]=2; M[u&(dd>190)]=3
    if not abierta or yb-y0<115: # sentado o agachado: la cola cuelga derecha debajo del cuerpo
        t=a&(np.abs(xx-cx-3)<27)&(yy>yb-25)&(yy<yb+(105 if not abierta else 60))&(s>105)&((h>=80)&(h<=130)|(h>170)|(h<6)); M[t]=2
    M[a&~d&(M==1)&(dd<48)&(yy<yb-35)&(dr>40)]=0
    e=cv2.erode((M==1).astype(np.uint8),np.ones((3,3))); M[(M==1)&(e==0)]=0
    ws=cv2.watershed(cv2.GaussianBlur(im,(0,0),1),M.copy()); m=(ws==2).astype(np.uint8); cer=cv2.morphologyEx(m,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(17,17))); m=np.where((cer>0)&(ws!=3)&(yy<yb),1,m).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3)))
    n,l,st,_=cv2.connectedComponentsWithStats(m); m=np.isin(l,[k for k in range(1,n) if st[k,4]>60]).astype(np.uint8); m=cv2.dilate(m,np.ones((3,3))); fuera=~a&(cv2.dilate(m,np.ones((9,9)))>0); return np.clip(cv2.GaussianBlur(np.maximum(m,fuera).astype(np.float32),(0,0),.8),0,1)

def orla(r, k=12): h, w = r.shape[:2]; f = lambda n: np.clip((np.minimum(np.arange(n), n-1-np.arange(n))-1)/k, 0, 1); r[..., 3] *= np.minimum(f(h)[:, None], f(w)[None]); return r
def af(r, M): q = r.copy(); q[..., :3] *= q[..., 3:]; q = np.clip(cv2.warpAffine(q, M, r.shape[1::-1], flags=cv2.INTER_CUBIC), 0, 1); q[..., :3] /= np.maximum(q[..., 3:], 1e-3); return np.clip(q, 0, 1)
def gira(r, g, p, k=0): # inclina g grados y corre la proa k por pixel de altura
    M = np.vstack([cv2.getRotationMatrix2D(p, -g, 1), [0, 0, 1]]); S = np.array([[1, -k, k*p[1]], [0, 1, 0], [0, 0, 1.]]); return af(r, (S@M)[:2])
def agua(r, hunde): # lo que va bajo el agua se funde siguiendo la curva del casco
    a = r[..., 3] > .5; y = np.mgrid[:a.shape[0], :a.shape[1]][0]; B = np.where(a.any(0), a.shape[0]-1-np.argmax(a[::-1], 0), 0); cen = int(np.median(np.where(B >= B[250:720].max()-6)[0])); X = np.arange(cen-205, cen+206); c = np.polyfit(X-cen, B[X], 4); c = np.polyfit((X-cen)[np.abs(B[X]-np.polyval(c, X-cen)) < 12], B[X][np.abs(B[X]-np.polyval(c, X-cen)) < 12], 4); L = np.full(a.shape[1], 9999.); Z = np.arange(cen-245, cen+246); Z = Z[(Z >= 0) & (Z < a.shape[1])]; L[Z] = np.polyval(c, Z-cen)-hunde*np.clip((250-np.abs(Z-cen))/60, 0, 1); r = r.copy(); r[..., 3] *= np.clip((L[None]-y)/6, 0, 1); return r
def gorro(im, r): # caja del sombrero de Colmillín
    h = cv2.cvtColor(im, cv2.COLOR_BGR2HSV); m = ((h[..., 1] < 75) & (h[..., 2] > 135) & (r[..., 3] > .9)).astype(np.uint8); m[470:] = 0; m[:, 520:] = 0; m = cv2.morphologyEx(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9))), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31))); n, l, s, _ = cv2.connectedComponentsWithStats(m); k = 1+int(np.argmax(s[1:, 4])); return s[k], cv2.GaussianBlur(cv2.dilate((l == k).astype(np.uint8), np.ones((3, 3))).astype(np.float32), (0, 0), 1)
def guarda(id_, est, cels, pie, mpp, cel, cal, SA, igual=None):
    x0, y0, x1, y1 = igual or caja(cels); px, py = pie; m = max(px-x0, x1-px)+3; l = int(max(2*m, y1-y0+6)); X0 = int(px-l//2); Y0 = int((y0+y1)//2-l//2); o = []
    for r in cels: c = np.zeros((l, l, 4), np.float32); H, W = r.shape[:2]; a, b, s, e = max(0, Y0), min(H, Y0+l), max(0, X0), min(W, X0+l); c[a-Y0:b-Y0, s-X0:e-X0] = r[a:b, s:e]; o.append(c)
    f = lambda q: round(float((q*(cel-12)+6)/cel), 4); N = hojas(o, SA+'/'+id_, 5, 5, cel, cal, 88); J = {'hojas': N, 'cols': 5, 'filas': 5, 'alto': round(mpp*l*cel/(cel-12), 3), 'pie': [f((px-X0)/l), f((py-Y0)/l)], 'estados': est}
    json.dump(J, open(SA+'/'+id_+'.json', 'w'), separators=(',', ':')); print(id_, 'ventana', l, len(cels), 'celdas', [os.path.getsize(SA+'/'+n)//1024 for n in N], 'KB', J['alto'], J['pie'])
    for n, q in est.items(): I = np.ravel(sum([[i] if isinstance(i, int) else i for i in q['cuadros']], [])).astype(int); K = caja([cels[i] for i in I]); print('  %-8s ancho %.2f m, alto sobre el pie %.2f m' % (n, max((lambda b: b[2]-b[0])(caja([cels[i]])) for i in I)*mpp, max(pie[1]-caja([cels[i]])[1] for i in I)*mpp))
    return x0, y0, x1, y1
def pipante(T, SA):
    V = {k: lee(f'{T}/{k}.mp4') for k in ('p1', 'p2', 'p3')}; cen, hunde, mpp = 480, 22, .00227; C, A, est = [], [], {}
    def saca(v, i, moja=True, g=None, logo=False):
        im = V[v][i]; r = recorta_m(im); m = apawsa(im, r)
        if moja: r = agua(r, hunde)
        if logo: # al festejar el sombrero gira y pierde el parche: se pone el mismo sombrero de frente
            i0 = V['p3'][82]; r0 = recorta_m(i0); (x, y, w, h, _), k = gorro(i0, r0); (x1, y1, w1, h1, _), k1 = gorro(im, r); e = w1/w*1.04; Mt = np.array([[e, 0, x1+w1/2-(x+w/2)*e], [0, e, y1+85-(y+h)*e]]); g_ = r0.copy(); g_[..., 3] *= k; g_ = af(g_, Mt); t = g_[..., 3:]; r = r.copy(); r[..., 3] *= 1-np.where(im[..., 1] > im[..., 2]*1.12, 0, cv2.dilate(k1, np.ones((13, 13))))*(t[..., 0] < .5)*(np.arange(960)[:, None] < y1+45); r = np.dstack([r[..., :3]*(1-t)+g_[..., :3]*t, np.maximum(r[..., 3], g_[..., 3])])
        r = orla(r); s = r.copy(); s[..., 3] *= m; lum = r[..., :3]@np.array([.114, .587, .299]); r[..., :3] = r[..., :3]*(1-m[..., None])+np.clip(lum*.92+.02, 0, 1)[..., None]*m[..., None]
        if g is not None: r, s = gira(r, g[0], pie, g[1]), gira(s, g[0], pie, g[1])
        C.append(r.astype(np.float16)); A.append(s.astype(np.float16))
    b = np.where((recorta_m(V['p1'][0])[..., 3] > .5)[:, 440:520].any(1))[0][-1]; pie = (float(cen), float(b-hunde)); n = 13; est['gira'] = {'angulos': [round(-28+56*i/(n-1), 2) for i in range(n)], 'fps': 10, 'cuadros': [[i] for i in range(n)]}
    for t in np.linspace(-1, 1, n): i = int(round(82+(t+1)/2*40)); saca('p1', i, True, (t*5.5, t*.10, 0)) # el video gira unos 6 grados; se suma otro tanto alrededor de la popa
    def toma(n, v, I, fps, moja): k = len(C); [saca(v, i, moja, None, n == 'festeja' and i > 86) for i in I]; est[n] = {'fps': fps, 'una': 1, 'cuadros': list(range(k, k+len(I)))}
    toma('salta', 'p2', [9, 15, 21, 23, 25, 27], 14, False); toma('agacha', 'p2', [75, 77, 79, 86], 16, True); toma('golpe', 'p3', [7, 9, 13, 16, 20, 25, 31, 38, 45, 50, 54, 60], 12, True); toma('festeja', 'p3', [83, 85, 92, 102, 103, 104, 105, 106, 107, 117, 118], 10, True); est['susto'] = est['golpe']
    w = guarda('mos_pipante', est, C, pie, mpp, 400, 80, SA); guarda('mos_apawsa', est, A, pie, mpp, 400, 78, SA, w)
def limpia(r): # el magenta que rebota en la panza y entre las patas (menos en el sombrero, por los colores del logo)
    c = r[..., :3]; s = np.clip(np.minimum(c[..., 0], c[..., 2])-c[..., 1]*1.02, 0, 1); y = int(np.where((r[..., 3] > .5).sum(1) > 20)[0][0]); s[:y+105, :490] = 0; c[..., 0] -= s; c[..., 2] -= s; return r
def corre(T, SA):
    V = {k: lee(f'{T}/{k}.mp4') for k in ('corre', 'c2', 'c3', 'c4')}; mpp = .00223*1000/960; C, est = [], {}; pie = (405., 742.)
    def saca(v, i, hueco=-16):
        r = limpia(orla(recorta_m(V[v][i]))); a = (r[..., 3] > .35).astype(np.uint8); n, l, st, ce = cv2.connectedComponentsWithStats(a); g = [k for k in range(1, n) if st[k, 4] > 9000]
        if len(g) < 2: print('pegados', v, i); return r
        col = min(g, key=lambda k: st[k, 0]); mo = max(g, key=lambda k: ce[k][0]); m = cv2.dilate((l == mo).astype(np.uint8), np.ones((7, 7))).astype(np.float32); A, B = r.copy(), r.copy(); B[..., 3] *= m; A[..., 3] *= 1-m
        F = lambda k: [(np.where(l[y] == k)[0].min(), np.where(l[y] == k)[0].max()) if (l[y] == k).any() else None for y in range(l.shape[0])]; fa, fb = F(col), F(mo); d = min(q[0]-p[1] for p, q in zip(fa, fb) if p and q); B = af(B, np.array([[1, 0, -(d+hueco*-1)], [0, 1, 0.]])); o = np.zeros_like(r); al = A[..., 3]+B[..., 3]*(1-A[..., 3]); o[..., :3] = (A[..., :3]*A[..., 3:]+B[..., :3]*(B[..., 3]*(1-A[..., 3]))[..., None])/np.maximum(al, 1e-3)[..., None]; o[..., 3] = al; return o
    I = [int(round(47+39*k/10)) for k in range(10)]; R = [saca('corre', i) for i in I]; b = caja(R); pie = ((b[0]+b[2])/2, 742.); G = [-28, -14, 0, 14, 28]; est['gira'] = {'angulos': G, 'fps': 14, 'cuadros': [list(range(10*j, 10*j+10)) for j in range(5)]}
    for g in G: C.extend(gira(r, g*.32, pie).astype(np.float16) for r in R)
    def toma(n, L, fps, una=True, **k): q = len(C); C.extend(saca(v, i, **k).astype(np.float16) for v, i in L); est[n] = {'fps': fps, **({'una': 1} if una else {}), 'cuadros': list(range(q, q+len(L)))}
    toma('salta', [('c4', i) for i in (12, 24, 51, 53, 58, 66)], 14); toma('agacha', [('c2', i) for i in (66, 68, 70, 84)], 16); toma('golpe', [('c3', i) for i in (2, 46, 47, 49, 51, 54, 57)], 12, hueco=-75); est['susto'] = est['golpe']; q = est['salta']['cuadros']; est['festeja'] = {'fps': 12, 'cuadros': [q[k] for k in (0, 1, 2, 3, 4, 3, 2, 1)]}
    guarda('mos_corre', est, C, pie, mpp, 312, 80, SA)
if __name__ == '__main__': os.makedirs(sys.argv[2], exist_ok=True); [f(sys.argv[1], sys.argv[2]) for n, f in (('pipante', pipante), ('corre', corre)) if len(sys.argv) < 4 or sys.argv[3] == n]
