# Pega el logo oficial en el parche del sombrero de Colmillín siguiendo el sombrero (KLT) desde cuadros clave.
# uso: python3 logo_track.py clip.mp4 salida.mp4 claves.json [--check f1,f2,...]
# claves.json: {"ranges":[[ini,fin],...], "keys":{"frame":[[x,y]TL,TR,BR,BL]}, "fade":4}
import cv2, numpy as np, sys, json
LOGO = '/home/user/Nicole-projects/elevenlabs/marcas/honduras-secreta/logo_honduras_secreta_oficial.png'
src, out, cfg = sys.argv[1], sys.argv[2], json.load(open(sys.argv[3]))
check = [int(x) for x in sys.argv[5].split(',')] if len(sys.argv) > 5 and sys.argv[4] == '--check' else None
cap = cv2.VideoCapture(src); fps = cap.get(5); F = []
while True:
    ok, f = cap.read()
    if not ok: break
    F.append(f)
n = len(F); G = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) for f in F]
keys = {int(k): np.array(v, np.float32) for k, v in cfg['keys'].items()}
def hatmask(shape, q, grow):
    c = q.mean(0); qq = (c + (q - c) * grow).astype(np.int32)
    m = np.zeros(shape, np.uint8); cv2.fillConvexPoly(m, qq, 255); return m
def track(K, lo, hi):
    """devuelve {t: quad} siguiendo desde K hacia lo..hi"""
    Q = {K: keys[K]}
    for d, rng in ((1, range(K, hi)), (-1, range(K, lo, -1))):
        q0 = keys[K]; grow = cfg.get('grow', 1.7)
        ref = cv2.goodFeaturesToTrack(G[K], 150, 0.01, 3, mask=hatmask(G[K].shape, q0, grow))
        if ref is None: continue
        cur = ref.copy(); A = np.array([[1, 0, 0], [0, 1, 0]], np.float64)
        for i in rng:
            j = i + d
            p1, st, _ = cv2.calcOpticalFlowPyrLK(G[i], G[j], cur, None, winSize=(21, 21), maxLevel=4)
            b, _, _ = cv2.calcOpticalFlowPyrLK(G[j], G[i], p1, None, winSize=(21, 21), maxLevel=4)
            good = (st[:, 0] == 1) & (np.linalg.norm((b - cur).reshape(-1, 2), axis=1) < 1.0)
            if good.sum() >= 6:
                An, inl = cv2.estimateAffinePartial2D(ref[good], p1[good], method=cv2.RANSAC, ransacReprojThreshold=2.0)
                if An is not None:
                    A = An; keep = good.copy(); keep[good] = inl[:, 0].astype(bool)
                    cur, ref = p1[keep].reshape(-1, 1, 2), ref[keep].reshape(-1, 1, 2)
            Q[j] = cv2.transform(keys[K][None], A)[0]
            if len(cur) < 30:
                qj = Q[j]; new = cv2.goodFeaturesToTrack(G[j], 150, 0.01, 3, mask=hatmask(G[j].shape, qj, grow))
                if new is not None:
                    Ai = cv2.invertAffineTransform(A)
                    cur = np.concatenate([cur, new.astype(np.float32)]); ref = np.concatenate([ref, cv2.transform(new, Ai).astype(np.float32)])
    return Q
QUAD = {}
if 'quads' in cfg:
    raw = {int(k): np.array(v, np.float32) for k, v in json.load(open(cfg['quads'])).items()}
    for lo, hi in cfg['ranges']:
        ts = [t for t in range(lo, hi + 1) if t in raw]; r = cfg.get('smooth', 3)
        P = np.array([raw[t] for t in ts]).reshape(len(ts), -1)
        Ps = np.array([np.convolve(np.pad(P[:, c], r, mode='edge'), np.ones(2 * r + 1) / (2 * r + 1), mode='valid') for c in range(P.shape[1])]).T
        for t, p in zip(ts, Ps): QUAD[t] = p.reshape(4, 2)
    keys = {ts[0]: QUAD[ts[0]]} if not keys else keys
for lo, hi in ([] if 'quads' in cfg else cfg['ranges']):
    ks = sorted(k for k in keys if lo <= k <= hi)
    tr = {k: track(k, lo, hi) for k in ks}
    for t in range(lo, hi + 1):
        before = [k for k in ks if k <= t]; after = [k for k in ks if k >= t]
        if before and after and before[-1] != after[0]:
            a, b = before[-1], after[0]; w = (t - a) / (b - a)
            QUAD[t] = (1 - w) * tr[a][t] + w * tr[b][t]
        else:
            k = (before[-1] if before else after[0]); QUAD[t] = tr[k][t]
    # suavizado
    ts = list(range(lo, hi + 1)); P = np.array([QUAD[t] for t in ts]).reshape(len(ts), -1)
    r = cfg.get('smooth', 2)
    Ps = np.array([np.convolve(np.pad(P[:, c], r, mode='edge'), np.ones(2 * r + 1) / (2 * r + 1), mode='valid') for c in range(P.shape[1])]).T
    for t, p in zip(ts, Ps): QUAD[t] = p.reshape(4, 2)
# textura del parche: fondo crema + logo
lg = cv2.imread(LOGO, -1).astype(np.float32); TW, TH = 600, 400
def texture(aspect, bg):
    th = int(TW / aspect); tex = np.zeros((th, TW, 3), np.float32) + bg
    m = cfg.get('margin', 0.10); aw, ah = TW * (1 - 2 * m), th * (1 - 2 * m); s = min(aw / lg.shape[1], ah / lg.shape[0])
    L = cv2.resize(lg, (int(lg.shape[1] * s), int(lg.shape[0] * s)), interpolation=cv2.INTER_AREA)
    y = (th - L.shape[0]) // 2; x = (TW - L.shape[1]) // 2; a = L[..., 3:] / 255
    tex[y:y + L.shape[0], x:x + L.shape[1]] = tex[y:y + L.shape[0], x:x + L.shape[1]] * (1 - a) + L[..., :3] * a
    al = np.zeros((th, TW), np.float32); cv2.rectangle(al, (3, 3), (TW - 4, th - 4), 1, -1); al = cv2.GaussianBlur(al, (0, 0), 3)
    return tex, al
k0 = min(keys); q0 = keys[k0]
asp = cfg.get('aspect') or float((np.linalg.norm(q0[1] - q0[0]) + np.linalg.norm(q0[2] - q0[3])) / (np.linalg.norm(q0[3] - q0[0]) + np.linalg.norm(q0[2] - q0[1])))
mk = np.zeros(G[k0].shape, np.uint8); cv2.fillConvexPoly(mk, q0.astype(np.int32), 255)
bg0 = np.array(cfg.get('bg') or cv2.mean(F[k0], mask=cv2.erode(mk, np.ones((5, 5))))[:3], np.float32)
lum0 = cv2.mean(G[k0], mask=mk)[0]
tex, al = texture(asp, bg0)
fade = cfg.get('fade', 4); edges = []
for lo, hi in cfg['ranges']: edges.append((lo, hi))
def alpha_t(t):
    for lo, hi in edges:
        if lo <= t <= hi:
            a = 1.0
            if lo > 0: a = min(a, (t - lo + 1) / (fade + 1))
            if hi < n - 1: a = min(a, (hi - t + 1) / (fade + 1))
            return a
    return 0
wr = None if check else cv2.VideoWriter(out, cv2.VideoWriter_fourcc(*'mp4v'), fps, (F[0].shape[1], F[0].shape[0]))
for t in range(n):
    f = F[t]
    if t in QUAD and (check is None or t in check):
        q = QUAD[t].astype(np.float32); H_, W_ = f.shape[:2]
        th = tex.shape[0]; S = np.float32([[0, 0], [TW, 0], [TW, th], [0, th]])
        M = cv2.getPerspectiveTransform(S, q)
        m = np.zeros(G[t].shape, np.uint8); cv2.fillConvexPoly(m, q.astype(np.int32), 255)
        gain = np.clip(cv2.mean(G[t], mask=m)[0] / max(lum0, 1), cfg.get('gmin', .5), 1.6) * cfg.get('boost', 1.0)
        w = cv2.warpPerspective(tex * gain, M, (W_, H_), flags=cv2.INTER_AREA)
        a = cv2.warpPerspective(al, M, (W_, H_)) * alpha_t(t) * cfg.get('opacity', 0.97)
        size = np.linalg.norm(q[1] - q[0]); w = cv2.GaussianBlur(w, (0, 0), max(.5, 60 / max(size, 1) * .35) * cfg.get('blur', 1.0))
        f = np.clip(f * (1 - a[..., None]) + w * a[..., None], 0, 255).astype(np.uint8)
    if check is not None:
        if t in check:
            cv2.imwrite(f'{out}_{t}.png', f)
            if t in QUAD:
                cx, cy = QUAD[t].mean(0).astype(int); cv2.imwrite(f'{out}_c{t}.png', cv2.resize(f[max(0, cy - 90):cy + 90, max(0, cx - 90):cx + 90], (180, 180)))
    else: wr.write(f)
if wr: wr.release()
print('ok', len(QUAD))
