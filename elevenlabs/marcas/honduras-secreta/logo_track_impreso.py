# (estilo impreso) Pega el logo oficial en el parche del sombrero de Colmillín siguiendo el sombrero (KLT) desde cuadros clave.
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
# --- estilo impreso: limpia el interior del parche y "imprime" el logo con la luz del cuadro ---
lg = cv2.imread(LOGO, -1).astype(np.float32)
def thick(L, k):
    a = cv2.dilate(L[..., 3], np.ones((k, k), np.uint8)); rgb = L[..., :3] * (L[..., 3:] / 255.0)
    for _ in range(3):
        rgb = np.where((L[..., 3] < 128)[..., None], cv2.dilate(rgb, np.ones((k, k), np.uint8)), rgb)
    return np.dstack([rgb, a])
TW = 900; MX, MY = cfg.get('mx', 0.07), cfg.get('my', 0.12); CL = cfg.get('clean', 0.05)
k0 = min(keys); q0 = keys[k0]
asp = float((np.linalg.norm(q0[1] - q0[0]) + np.linalg.norm(q0[2] - q0[3])) / (np.linalg.norm(q0[3] - q0[0]) + np.linalg.norm(q0[2] - q0[1])))
TH = int(TW / asp)
sc = min(TW * (1 - 2 * MX) / lg.shape[1], TH * (1 - 2 * MY) / lg.shape[0]); nw, nh = int(lg.shape[1] * sc), int(lg.shape[0] * sc)
LOGO_T = np.zeros((TH, TW, 4), np.float32)
Lr = cv2.resize(thick(lg, max(1, int(lg.shape[1] / nw * cfg.get('thick', 3.0))) | 1), (nw, nh), interpolation=cv2.INTER_AREA)
LOGO_T[(TH - nh) // 2:(TH - nh) // 2 + nh, (TW - nw) // 2:(TW - nw) // 2 + nw] = Lr
CLEAN = np.zeros((TH, TW), np.float32); cv2.rectangle(CLEAN, (int(TW * CL), int(TH * CL)), (int(TW * (1 - CL)), int(TH * (1 - CL))), 1, -1)
CLEAN = cv2.GaussianBlur(CLEAN, (0, 0), TW * 0.015)
RING = np.zeros((TH, TW), np.uint8); cv2.rectangle(RING, (0, 0), (TW - 1, TH - 1), 255, int(TW * CL * 2) + 1)
fade = cfg.get('fade', 4); edges = [tuple(r) for r in cfg['ranges']]
def alpha_t(t):
    for lo, hi in edges:
        if lo <= t <= hi:
            a = 1.0
            if lo > 0: a = min(a, (t - lo + 1) / (fade + 1))
            if hi < n - 1: a = min(a, (hi - t + 1) / (fade + 1))
            return a
    return 0
wr = None if check else cv2.VideoWriter(out, cv2.VideoWriter_fourcc(*'mp4v'), fps, (F[0].shape[1], F[0].shape[0]))
S = np.float32([[0, 0], [TW, 0], [TW, TH], [0, TH]])
for t in range(n):
    f = F[t]
    if t in QUAD and (check is None or t in check) and alpha_t(t) > 0:
        q = QUAD[t].astype(np.float32); H_, W_ = f.shape[:2]
        M = cv2.getPerspectiveTransform(S, q); Mi = np.linalg.inv(M)
        # parche desenrollado a textura para medir su color en el borde (zona limpia)
        flat = cv2.warpPerspective(f, Mi, (TW, TH), flags=cv2.INTER_LINEAR).astype(np.float32)
        bg = np.array(cv2.mean(flat, mask=RING)[:3], np.float32)
        # gradiente de luz: plano ajustado sobre el anillo
        yy, xx = np.nonzero(RING[::8, ::8]); yy *= 8; xx *= 8
        lum = flat[yy, xx].mean(1); A = np.c_[xx / TW, yy / TH, np.ones_like(xx)]
        cf = np.linalg.lstsq(A, lum, rcond=None)[0]; gy, gx = np.mgrid[0:TH, 0:TW]
        plane = (cf[0] * gx / TW + cf[1] * gy / TH + cf[2]) / max(lum.mean(), 1)
        base = bg[None, None] * plane[..., None]
        la = LOGO_T[..., 3:] / 255.0; la = np.clip(la * 1.35, 0, 1) ** 0.8
        ink = np.clip(LOGO_T[..., :3] * np.clip(plane, 0.6, 1.05)[..., None] * np.clip(bg.mean() / 225.0, 0.55, 1.05), 0, 255)
        g = ink.mean(2, keepdims=True); ink = np.clip(g + (ink - g) * 1.25, 0, 255)
        tex = base * (1 - la) + ink * la
        A_ = np.maximum(CLEAN[..., None], la * 0) 
        wt = cv2.warpPerspective(tex, M, (W_, H_), flags=cv2.INTER_AREA)
        wa = cv2.warpPerspective(CLEAN, M, (W_, H_), flags=cv2.INTER_LINEAR)[..., None] * alpha_t(t)
        size = np.linalg.norm(q[1] - q[0]); wt = cv2.GaussianBlur(wt, (0, 0), max(.4, 60 / max(size, 1) * .25) * cfg.get('blur', 1.0))
        grain = f.astype(np.float32) - cv2.GaussianBlur(f, (0, 0), 1.2).astype(np.float32)
        f = np.clip(f * (1 - wa) + (wt + grain * 0.4) * wa, 0, 255).astype(np.uint8)
    if check is not None:
        if t in check:
            if t in QUAD:
                cx, cy = QUAD[t].mean(0).astype(int); r = int(max(60, np.linalg.norm(QUAD[t][1] - QUAD[t][0]) * 1.3))
                cv2.imwrite(f'{out}_c{t}.png', cv2.resize(f[max(0, cy - r):cy + r, max(0, cx - r):cx + r], (220, 220)))
    else: wr.write(f)
if wr: wr.release()
print('ok', len(QUAD))
