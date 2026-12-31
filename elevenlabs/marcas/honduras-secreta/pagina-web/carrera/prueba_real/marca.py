"""Pega el logo verdadero sobre la lámina del mototaxi: placa trasera y frente del sombrero, con la misma cámara de la gira.
python3 marca.py lamina(.png de lamina.py) base(lam/col) calcomania logo ZT"""
import sys, json, numpy as np, cv2
L, B, CA, LO, ZT = sys.argv[1:6]; ZT = float(ZT); I = cv2.imread(L+'.png', -1).astype(np.float32); J = json.load(open(L+'.json')); c = J['cel'][0]; Q = json.load(open(B+'.json')); K = json.load(open(B+'_cam.json'))
C = np.array(K['pos'], float); f_ = np.array(K['mira'], float)-C; f_ /= np.linalg.norm(f_); r_ = np.cross(f_, [0, 1, 0]); r_ /= np.linalg.norm(r_); u_ = np.cross(r_, f_); F = c/2/np.tan(np.radians(K['fov']/2))*Q['lado']/Q['recorte']
def ve(P, yaw, volt):                                                 # mismo giro que gira.mjs
    P = np.array(P, float); a = -np.radians(yaw); 
    if volt: b = -np.radians(volt); q = P-[0, .8, 0]; P = np.stack([q[:, 0], q[:, 1]*np.cos(b)-q[:, 2]*np.sin(b)+.8, q[:, 1]*np.sin(b)+q[:, 2]*np.cos(b)], 1)
    P = np.stack([P[:, 0]*np.cos(a)+P[:, 2]*np.sin(a), P[:, 1], -P[:, 0]*np.sin(a)+P[:, 2]*np.cos(a)], 1); d = P-C; z = d@f_; return np.stack([d@r_/z*F+c/2, -(d@u_)/z*F+c/2], 1)
def pega(k, im, Pq, yaw, volt, fuerza, luz, borra=False):
    """im BGRA sobre una malla de puntos 3D (ny, nx, 3)"""
    ny, nx = Pq.shape[:2]; p = ve(Pq.reshape(-1, 3), yaw, volt).reshape(ny, nx, 2); S = 4; capa = np.zeros((c*S, c*S, 4), np.float32); x0, y0 = k % J['cols']*c, k//J['cols']*c; cel = I[y0:y0+c, x0:x0+c]; h, w = im.shape[:2]
    for i in range(ny-1):
        for j in range(nx-1):
            d = np.float32([p[i, j], p[i, j+1], p[i+1, j+1], p[i+1, j]])*S; 
            if np.cross(np.r_[d[1]-d[0], 0], np.r_[d[3]-d[0], 0])[2] <= 1: continue      # de espaldas
            s = np.float32([[j*w/(nx-1), i*h/(ny-1)], [(j+1)*w/(nx-1), i*h/(ny-1)], [(j+1)*w/(nx-1), (i+1)*h/(ny-1)], [j*w/(nx-1), (i+1)*h/(ny-1)]]); M = cv2.getPerspectiveTransform(s, d)
            e = max(1, int(round(w/max(np.linalg.norm(p[0, -1]-p[0, 0]), 1)/S/1.3))); g = im if e < 2 else cv2.blur(im, (e, e)); a = cv2.warpPerspective(g, M, (c*S, c*S), flags=cv2.INTER_LINEAR); m = cv2.warpPerspective(np.full((h, w), 255, np.uint8), M, (c*S, c*S), flags=cv2.INTER_LINEAR).astype(np.float32)/255
            m = np.maximum(m*a[..., 3]/255, 0); capa = np.where((m > capa[..., 3])[..., None], np.dstack([a[..., :3]*m[..., None], m]), capa)
    capa = cv2.resize(capa, (c, c), interpolation=cv2.INTER_AREA); al = capa[..., 3:]*(cel[..., 3:]/255)*fuerza
    if borra: z = cv2.GaussianBlur(cv2.dilate((capa[..., 3] > .02).astype(np.float32), np.ones((9, 9))), (0, 0), 2)[..., None]; cel[..., :3] = cel[..., :3]*(1-z)+cv2.medianBlur(cel[..., :3].astype(np.uint8), 25).astype(np.float32)*z
    cel[..., :3] = cel[..., :3]*(1-al)+np.minimum(capa[..., :3]*luz*fuerza*(cel[..., 3:]/255), 255)
ca = cv2.imread(CA); ca = np.dstack([ca, np.full(ca.shape[:2], 255, np.uint8)]).astype(np.float32); lo = cv2.imread(LO, -1).astype(np.float32); ys, xs = np.where(lo[..., 3] > 20); lo = lo[ys.min():ys.max()+1, xs.min():xs.max()+1]
X, Y = np.meshgrid([-.155, .155], [.804, .656]); placa = np.dstack([X, Y, np.full(X.shape, ZT+.047)])
an = np.linspace(-.80, .80, 9); A, Y = np.meshgrid(an, [1.866, 1.77]); fr = np.dstack([-.162*np.sin(A), Y, -.275-.175*np.cos(A)-.02*(1.866-Y)/.096])
n = len(J['yaw'])
for k in range(n+len(J['volt'])):
    y, v = (J['yaw'][k], 0) if k < n else (0, J['volt'][k-n]); y2 = (y+180) % 360-180
    if abs(y2) < 70 and (v < 60 or v > 330): pega(k, ca, placa, y, v, .97, .90)
    if abs(y2) > 95: pega(k, lo, fr, y, v, .92, .82, True)
cv2.imwrite(L+'.png', np.clip(I, 0, 255).astype(np.uint8)); cv2.imwrite(L+'.webp', np.clip(I, 0, 255).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 90])
