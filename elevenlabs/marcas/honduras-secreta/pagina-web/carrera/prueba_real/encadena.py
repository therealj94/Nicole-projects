"""Encadena las fotos hacia atras: lo que ya se ve en la foto siguiente (mas adelante en la calle) se reproyecta con la
profundidad y NO se vuelve a inventar; el modelo solo pinta lo nuevo (suelo y orillas cercanas). Asi la misma piedra es la misma en todas.
python3 encadena.py final n foto.jpg    -> guarda F/fNNN.png (foto final de la posicion n)
python3 encadena.py mezcla n salida.jpg -> imagen de partida para n: lo reproyectado + render donde falta
SOLO=1 al terminar: solo corrige las cosas, no toca piso ni cielo. ATRAS=1: hereda también de la foto anterior (para unir dos cadenas sin costura)
Q=1.5 trabaja a 1536x1920 (la foto trae ese detalle; el mosaico no). Carpeta: prof.png (mosaico de 7 columnas de z en 24 bits a media resolucion), base.jpg (mosaico de 7 columnas de renders 1024x1280), camaras.json"""
import sys, json, os, numpy as np
from PIL import Image, ImageFilter
Image.MAX_IMAGE_PIXELS = None; Q = float(os.environ.get('Q', 1)); W, H = int(1024*Q), int(1280*Q); F = 608*Q/np.tan(np.radians(40)); C = json.load(open('camaras.json')); N = [round(c['s']/4) for c in C]; K7 = 7; os.makedirs('F', exist_ok=True); ix = N.index
_d = np.asarray(Image.open('prof.png').convert('RGB')).astype(np.float64); _b = None
def Z(n):
    i = ix(n); a = _d[(i//K7)*640:(i//K7+1)*640, (i % K7)*512:(i % K7+1)*512]; z = (a[..., 0]+a[..., 1]/255+a[..., 2]/65025)/255*167; z[z > 166.9] = 1e4; z = z.repeat(2, 0).repeat(2, 1); return z if Q == 1 else z[((np.arange(H)+.5)/Q).astype(int)][:, ((np.arange(W)+.5)/Q).astype(int)]
def base(n):
    global _b
    if _b is None: _b = Image.open('base.jpg').convert('RGB')
    i = ix(n); return np.asarray(_b.crop(((i % K7)*1024, (i//K7)*1280, (i % K7+1)*1024, (i//K7+1)*1280)).resize((W, H))).astype(np.float32)
def R(n):
    x, y, z, w = C[ix(n)]['quat']; return np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])
def bl(a, r):
    for _ in (0, 1):
        for e in (0, 1):
            c = np.cumsum(np.pad(a, [(r+1, r) if k == e else (0, 0) for k in range(3)], mode='edge').astype(np.float64), e); n = a.shape[e]
            a = ((c[2*r+1:2*r+1+n]-c[:n]) if e == 0 else (c[:, 2*r+1:2*r+1+n]-c[:, :n]))/(2*r+1)
    return a.astype(np.float32)
def bil(I, x, y):
    x0 = np.clip(np.floor(x).astype(int), 0, W-2); y0 = np.clip(np.floor(y).astype(int), 0, H-2); a = np.clip(x-x0, 0, 1)[..., None]; b = np.clip(y-y0, 0, 1)[..., None]
    return (I[y0, x0]*(1-a)+I[y0, x0+1]*a)*(1-b)+(I[y0+1, x0]*(1-a)+I[y0+1, x0+1]*a)*b
def orilla(z, r=3):                                                    # cerca de un salto de profundidad los contornos de la foto no son de fiar
    g = 1/np.minimum(z, 400)                                          # un plano es recto en 1/z: solo cuentan los quiebres
    e = np.zeros_like(z, bool); e[:, 2:-2] |= np.abs(g[:, 4:]-2*g[:, 2:-2]+g[:, :-4]) > .05*g[:, 2:-2]; e[2:-2] |= np.abs(g[4:]-2*g[2:-2]+g[:-4]) > .05*g[2:-2]
    return np.asarray(Image.fromarray((e*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(2*r+1))) > 0
def lleva(I, m, n):
    u, v = np.meshgrid(np.arange(W)+.5, np.arange(H)+.5); z = Z(n); p = np.stack([(u-W/2)/F*z, -(v-H/2)/F*z, -z], -1)@R(n).T+np.array(C[ix(n)]['pos']); q = (p-np.array(C[ix(m)]['pos']))@R(m); zz = -q[..., 2]; s = np.where(zz > .05, zz, .05)
    x = q[..., 0]/s*F+W/2-.5; y = -q[..., 1]/s*F+H/2-.5; zm = Z(m); X = np.clip(np.rint(x), 0, W-1).astype(int); Y = np.clip(np.rint(y), 0, H-1).astype(int); zd = zm[Y, X]
    ok = (zz > .05) & (x > 6) & (x < W-7) & (y > 6) & (y < H-7) & ((np.abs(zd-zz) < .035*zz+.06) | ((z > 9e3) & (zd > 9e3))) & ~orilla(zm)[Y, X]
    k = z/s; o = bil(I, x, y); o1 = bil(bl(I, 1), x, y); t = np.clip((1/np.maximum(k, 1e-3)-1.3), 0, 1)[..., None]; return o*(1-t)+o1*t, ok
def junta(n, atras=False):
    """lo que las fotos siguientes ya saben de la vista n; con atras, también lo que vio (de más lejos) la foto anterior"""
    A = np.zeros((H, W, 3), np.float32); M = np.zeros((H, W), bool); hay = [m for m in N if os.path.exists('F/f%03d.png' % m)]
    for m in sorted([m for m in hay if n < m <= n+4], reverse=True)+([m for m in sorted(hay, reverse=True) if n-2 <= m < n][:1] if atras else []):
        o, ok = lleva(np.asarray(Image.open('F/f%03d.png' % m).convert('RGB')).astype(np.float32), m, n); q = ok & ~M; A[q] = o[q]; M |= ok
    M &= ~orilla(Z(n), 2); g = np.asarray(Image.fromarray((M*255).astype(np.uint8)).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MedianFilter(9))) > 0; return A, g & M
def suave(M, r): return np.asarray(Image.fromarray((M*255).astype(np.uint8)).filter(ImageFilter.MinFilter(2*(r//2)+1)).filter(ImageFilter.GaussianBlur(r/2.5))).astype(np.float32)[..., None]/255*M[..., None]
if sys.argv[1] == 'mezcla':
    n = int(sys.argv[2]); A, M = junta(n, True); b = base(n); w = suave(M, 8)
    if M.any():                                                       # acerca el render al color de la foto, para que el salto no confunda
        f = M & (Z(n) < 40); mb, sb, ma, sa = b[f].mean(0), b[f].std(0), A[f].mean(0), A[f].std(0); b = np.clip((b-mb)*np.clip(sa/sb, .7, 1.5)+ma, 0, 255)
    Image.fromarray(np.clip(A*w+b*(1-w), 0, 255).astype(np.uint8)).save(sys.argv[3], quality=95); print(n, 'reproyectado %.0f%%' % (M.mean()*100))
else:
    n = int(sys.argv[2]); I = np.asarray(Image.open(sys.argv[3]).convert('RGB').resize((W, H), Image.LANCZOS)).astype(np.float32); A, M = junta(n)
    if os.environ.get('ATRAS') or os.environ.get('SOLO'):                # solo cosas (ni piso ni cielo)
        u, v = np.meshgrid(np.arange(W)+.5, np.arange(H)+.5); z = Z(n); y = (np.stack([(u-W/2)/F*z, -(v-H/2)/F*z, -z], -1)@R(n).T)[..., 1]+C[ix(n)]['pos'][1]; dist = np.minimum(z, 200); h_ = [(dist[r, W//2], y[r, W//2]) for r in range(H-1, H//2, -8)]; d_, y_ = map(np.array, zip(*[q for i_, q in enumerate(h_) if i_ == 0 or q[0] >= max(t[0] for t in h_[:i_])])); suelo = np.interp(dist, d_, y_)      # altura del piso a esa distancia: la calle sube y baja
        cosa = (y > suelo+.45+.02*dist) & (z < 9e3); print('cosas %.0f%%' % (cosa.mean()*100))
        if os.environ.get('ATRAS'): A2, M2 = junta(n, True); q = M2 & ~M & cosa; A[q] = A2[q]; M |= q
        else: M &= cosa
    if M.any():
        w = suave(M, 10); print(n, 'diferencia modelo/reproyeccion', np.abs(A-I)[M].mean().round(1)); S = Z(n) > 9e3; J = np.zeros_like(I); ws = np.asarray(Image.fromarray((S*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.2))).astype(np.float32)[..., None]/255
        for c_ in (S, ~S):                                                # el cielo y las cosas se corrigen aparte: si no, el cielo aclara el borde de los techos
            m_ = M & c_; pw = ws if c_ is S else 1-ws
            if not m_.any(): J += I*pw; continue
            k = bl(np.dstack([m_.astype(np.float32)]), 45); c = bl((A-I)*m_[..., None], 45)/np.maximum(k, .02); g = I+c*np.clip(k*3, 0, 1)
            if c_ is S: t = bl(A*m_[..., None], 45)/np.maximum(k, .02); q = np.clip(k*20, 0, 1); g = t*q+g*(1-q)          # cielo sin dato: el color del cielo de al lado, no el toldo que se inventó el modelo
            J += g*pw
        I = np.clip(A*w+J*(1-w), 0, 255)
    Image.fromarray(I.astype(np.uint8)).save('F/f%03d.png' % n)
