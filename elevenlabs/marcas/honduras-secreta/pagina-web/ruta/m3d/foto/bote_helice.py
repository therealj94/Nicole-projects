"""Bote de Don Guazalo: hace girar la hélice pareja. Placa sin aspas (toma fija sin hélice, alineada) + una pala recortada y repetida 4 veces.
Uso: bote_helice.py carpeta (con bote2.mp4 y boat0.jpg) -> bh/000..005 giro recto, br/000.. risa con la hélice girando"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from recorta import *
D = sys.argv[1]; c = cv2.VideoCapture(D+'/bote2.mp4'); F = []
while 1:
    k, f = c.read()
    if not k: break
    F.append(f)
R = F[0]; Z = cv2.resize(cv2.imread(D+'/boat0.jpg'), (960, 960), interpolation=cv2.INTER_AREA); s = cv2.SIFT_create(6000); m = np.full((960, 960), 255, np.uint8); cv2.circle(m, (306, 476), 165, 0, -1); k0, d0 = s.detectAndCompute(cv2.cvtColor(R, 6), m); k, d = s.detectAndCompute(cv2.cvtColor(Z, 6), None); M = [a for a, b in cv2.BFMatcher().knnMatch(d, d0, 2) if a.distance < .75*b.distance]
A, _ = cv2.findHomography(np.float32([k[x.queryIdx].pt for x in M]), np.float32([k0[x.trainIdx].pt for x in M]), cv2.RANSAC, 4); V = np.median(R[:20].reshape(-1, 3), 0); P = cv2.warpPerspective(Z, A, (960, 960), borderValue=tuple(map(float, V))).astype(np.float32)
def poli(q, s=1.): w = np.zeros((960, 960), np.uint8); cv2.fillPoly(w, [np.int32(np.float32(q)/3*8+[150*8, 320*8])], 255, cv2.LINE_AA, 3); return cv2.GaussianBlur(w.astype(np.float32)/255, (0, 0), s)[..., None]
hub = (306.6, 473.4); Rf = R.astype(np.float32); tubo = poli([(446, 520), (500, 520), (500, 780), (515, 800), (578, 835), (578, 890), (480, 890), (446, 800)], .7); P = P*(1-tubo)+Rf*tubo
pal = recorta(R); pal[..., 3:] *= poli([(70, 150), (108, 68), (162, 80), (300, 236), (385, 335), (425, 385), (395, 420), (340, 412), (70, 185)], .6); pal[..., :3] *= pal[..., 3:]
y, x = np.mgrid[:960, :960]; cubo = np.clip(37.5-np.hypot(x-hub[0], y-hub[1]), 0, 1)[..., None]
def aspas(im, t):
    o = im.copy(); ac = np.zeros((960, 960, 4), np.float32)
    for q in np.arange(-6, 6.1, 1): # estela corta de movimiento
        a = np.zeros((960, 960, 4), np.float32)
        for j in range(4): b = cv2.warpAffine(pal, cv2.getRotationMatrix2D(hub, -(t+q+90*j), 1), (960, 960)); a = b+a*(1-b[..., 3:])
        ac += a/13
    o = ac[..., :3]*255+o*(1-ac[..., 3:]); return np.clip(o*(1-cubo)+Rf*cubo, 0, 255).astype(np.uint8)
for q in ('bh', 'br'): os.makedirs(D+'/'+q, exist_ok=True)
for i in range(6): cv2.imwrite(D+'/bh/%03d.png' % i, aspas(P, i*15))
der = np.clip((x-412)/6, 0, 1).astype(np.float32); vieja = np.zeros((960, 960), np.float32)
for j in (1, 2): vieja = np.maximum(vieja, cv2.warpAffine(pal, cv2.getRotationMatrix2D(hub, -90*j, 1.04), (960, 960))[..., 3])
der *= 1-(cv2.GaussianBlur(cv2.dilate(vieja, np.ones((9, 9))), (0, 0), 2) > .05); der *= y < 640; der = cv2.GaussianBlur(der, (0, 0), 1.2)[..., None]
for i, n in enumerate((2, 5, 8, 11, 14, 17, 19, 17, 14, 11, 8, 5)): cv2.imwrite(D+'/br/%03d.png' % i, aspas(P*(1-der)+F[n]*der, i*15))
