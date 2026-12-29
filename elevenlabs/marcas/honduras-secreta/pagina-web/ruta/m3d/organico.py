"""Cuerpos orgánicos: suma suave de formas -> malla -> reducción en Blender -> uv -> textura proyectada desde las vistas."""
from kit import *
import subprocess, tempfile, cv2
from scipy.ndimage import binary_erosion, binary_fill_holes, gaussian_filter
BL = os.environ.get('BL_PY', '/tmp/claude-0/-home-user-Nicole-projects/dd5b2fc2-184e-5514-b789-f8432119b327/scratchpad/bl/bin/python')
class Org:
    def __init__(s): s.p = []
    def ell(s, bone, c, r, R=None, k=None): s.p.append(('e', bone, np.asarray(c, float), np.broadcast_to(np.asarray(r, float), 3), np.eye(3) if R is None else R, k)); return s
    def cap(s, bone, a, b, ra, rb, k=None, flat=None):
        """cápsula cónica; flat=(eje, factor) la aplana"""
        s.p.append(('c', bone, np.asarray(a, float), np.asarray(b, float), ra, rb, k, flat)); return s
    def d(s, P):
        out = []
        for q in s.p:
            if q[0] == 'e': _, _, c, r, R, _ = q; l = (P-c) @ R; k0 = np.linalg.norm(l/r, axis=-1); k1 = np.linalg.norm(l/r**2, axis=-1); out.append(k0*(k0-1)/np.maximum(k1, 1e-9))
            else:
                _, _, a, b, ra, rb, _, fl = q; X = P
                if fl: ax, fa = nrm(fl[0]), fl[1]; m = np.eye(3) + (1/fa-1)*np.outer(ax, ax); ab = (b-a) @ m; X = (P-a) @ m; A = X; BB = ab
                else: A = P-a; BB = b-a
                h = np.clip((A @ BB)/max(BB @ BB, 1e-9), 0, 1); out.append((np.linalg.norm(A - h[..., None]*BB, axis=-1) - (ra + (rb-ra)*h))*(fl[1] if fl and fl[1] < 1 else 1))
        return out
    def field(s, P, k):
        D = s.d(P); o = None
        for q, d in zip(s.p, D):
            kk = q[5] if q[0] == 'e' else q[6]; kk = k if kk is None else kk
            if o is None: o = d; continue
            h = np.clip(.5+.5*(d-o)/kk, 0, 1); o = d*(1-h)+o*h - kk*h*(1-h)
        return o
    def mesh(s, k, vox, tris, smooth=1):
        from skimage.measure import marching_cubes
        lo = np.min([np.minimum(q[2]-q[3].max(), 1e9) if q[0] == 'e' else np.minimum(q[2], q[3])-max(q[4], q[5]) for q in s.p], 0)-3*vox; hi = np.max([q[2]+q[3].max() if q[0] == 'e' else np.maximum(q[2], q[3])+max(q[4], q[5]) for q in s.p], 0)+3*vox
        ax = [np.arange(a, b, vox) for a, b in zip(lo, hi)]; F = np.zeros([len(a) for a in ax], np.float32); Y, Z = np.meshgrid(ax[1], ax[2], indexing='ij')
        for i, x in enumerate(ax[0]): F[i] = s.field(np.stack([np.full_like(Y, x), Y, Z], -1), k)
        v, f, _, _ = marching_cubes(F, 0); v = v*vox+lo; return blender(v, f, tris, smooth)
    def weights(s, v, sig, only=None):
        D = np.array(s.d(np.asarray(v))); W = np.exp(-np.maximum(D-D.min(0), 0)/sig); o = []
        for i in range(len(v)):
            w = {}
            for q, x in zip(s.p, W[:, i]): w[q[1]] = max(w.get(q[1], 0), x)
            o.append({b: x for b, x in w.items() if x > .02})
        return o
def blender(v, f, tris, smooth=1, uvs=True, island=.01, angle=66):
    """reduce y desenvuelve; devuelve v, f, uv con vértices partidos en costuras y normales suaves"""
    d = tempfile.mkdtemp(); np.savez(d+'/i.npz', v=v, f=f); code = f"""
import bpy, numpy as np, bmesh
z=np.load({d+'/i.npz'!r}); bpy.ops.wm.read_factory_settings(use_empty=True); m=bpy.data.meshes.new('m'); m.from_pydata(z['v'].tolist(),[],z['f'].tolist()); o=bpy.data.objects.new('o',m); bpy.context.collection.objects.link(o); bpy.context.view_layer.objects.active=o; o.select_set(True)
if {smooth}: q=o.modifiers.new('s','SMOOTH'); q.iterations={smooth*3}; q.factor=.5; bpy.ops.object.modifier_apply(modifier='s')
r={tris}/max(1,len(m.polygons)); q=o.modifiers.new('d','DECIMATE'); q.ratio=min(1,r); q.use_collapse_triangulate=True; bpy.ops.object.modifier_apply(modifier='d')
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.mesh.quads_convert_to_tris()
bpy.ops.uv.smart_project(angle_limit=np.radians({angle}),island_margin={island}); bpy.ops.object.mode_set(mode='OBJECT')
V=np.array([x.co[:] for x in m.vertices]); F=np.array([list(p.vertices) for p in m.polygons]); U=np.array([x.uv[:] for x in m.uv_layers[0].data]).reshape(-1,3,2); np.savez({d+'/o.npz'!r},v=V,f=F,u=U)
"""
    open(d+'/s.py', 'w').write(code); r = subprocess.run([BL, d+'/s.py'], capture_output=True, text=True)
    if not os.path.exists(d+'/o.npz'): raise RuntimeError(r.stderr[-1500:])
    z = np.load(d+'/o.npz'); V_, F_, U_ = z['v'], z['f'], z['u']; n = normals(V_, F_)
    keys = {}; nv, nu, nn, nf = [], [], [], []
    for t, u in zip(F_, U_):
        g = []
        for a, b in zip(t, u):
            q = (int(a), round(float(b[0]), 5), round(float(b[1]), 5))
            if q not in keys: keys[q] = len(nv); nv.append(V_[a]); nu.append((b[0], 1-b[1])); nn.append(n[a])
            g.append(keys[q])
        nf.append(g)
    subprocess.run(['rm', '-rf', d]); return np.array(nv), np.array(nf), np.array(nu), np.array(nn)
def sheet(path): return np.array(Image.open(path).convert('RGB')).astype(float)
def cutout(img, box, thr=22, er=3, close=15):
    """recorta una vista: devuelve imagen con los bordes extendidos (sin fondo) y su máscara"""
    x0, y0, x1, y1 = box; a = img[y0:y1, x0:x1]; h, w = a.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]; e = np.zeros((h, w), bool); e[:4] = e[-4:] = True; e[:, :4] = e[:, -4:] = True
    A = np.stack([np.ones(e.sum()), xx[e]/w, yy[e]/h, (yy[e]/h)**2], 1); bg = np.stack([np.ones(h*w), xx.ravel()/w, yy.ravel()/h, (yy.ravel()/h)**2], 1) @ np.linalg.lstsq(A, a[e], rcond=None)[0]; dif = np.abs(a - bg.reshape(h, w, 3)).max(-1)
    m = cv2.morphologyEx((dif > thr).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3))); n, lab, st, _ = cv2.connectedComponentsWithStats(m); m = np.isin(lab, [i for i in range(1, n) if st[i, 4] > 150]); m = cv2.morphologyEx(np.pad(m.astype(np.uint8), 20), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (close, close)))[20:-20, 20:-20] if close else m; m = binary_fill_holes(m); o = img.copy(); o[y0:y1, x0:x1] = bleed(a, binary_erosion(m, iterations=er)); full = np.zeros(img.shape[:2], bool); full[y0:y1, x0:x1] = m; return o, full
def bake(size, v, f, uv, n, views, pw=3.):
    """views: [(imagen, fn(P)->(px,py), dirección hacia la cámara, peso | fn(P))]"""
    mk, at = raster(size, uv, f, np.concatenate([v, n], 1)); P = at[..., :3]; N = nrm(at[..., 3:]); C = np.zeros((size, size, 3)); W = np.zeros((size, size, 1)) + 1e-6
    for im, fn, d, w in views:
        d = np.asarray(d, float); q = np.clip((np.abs(N[..., 0]) if d[0] == 2 else N @ d), 0, 1)**pw; q = (q*(w(P, N) if callable(w) else w))[..., None]; x, y = fn(P); C += sample(im, x, y)*q; W += q
    return bleed(C/W, mk), mk
