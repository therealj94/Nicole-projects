"""Tabla de surf de madera de Colmillín. Origen abajo al centro; la cubierta queda a 0,07 m."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from scipy.ndimage import gaussian_filter
OUT = sys.argv[1]; L, W_, TH = 1.62, .25, .07; M = Mesh(); rng = np.random.default_rng(5)
def wd(t): return W_*(np.clip(1-abs((t-.52)/.52)**2.7, 0, 1)**.62 if t < .52 else np.clip(1-((t-.52)/.48)**2.5, 0, 1)**.62*(1-.12*((t-.52)/.48)))
def rk(t): return .15*max(0, (.32-t)/.32)**2.1 + .035*max(0, (t-.8)/.2)**2        # punta levantada
ts = np.concatenate([[0, .012, .035, .075], np.linspace(.13, .87, 11), [.93, .967, .99, 1]]); us = np.linspace(-1, 1, 9)
def pt(t, u, top): w = max(wd(t), .006); e = (1-abs(u)**3.2); y = TH*.5 + (TH*.5*e if top else -TH*.5*e)*(min(1, .25+w/W_)); return V(u*w, y + rk(t) + (0 if top else 0), (t-.5)*L)
for top in (1, 0):
    G = np.array([[pt(t, u, top) for u in us] for t in ts]); v, _, f = grid(G); uv = np.array([(.25*(1+u*wd(t)/W_*.97) + (0 if top else .5), .01+t*.98) for t in ts for u in us]); n = np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]])[:, 1].mean(); M.add(v, uv, f if (n > 0) == bool(top) else f[:, ::-1], 'r')
# quilla
G = np.array([[V(x, y, z) for x in (-.006, .006)] for y, z in ((.012, .52), (.012, .64), (-.10, .70), (-.115, .67), (.012, .52))]); 
for sx in (-1, 1): q = np.array([V(.006*sx, .015, .5), V(.006*sx, .015, .63), V(.002*sx, -.10, .70), V(.002*sx, -.11, .665), V(.004*sx, -.05, .57)]); M.add(q, np.array([[.75, .9]]*5), [(0, 1, 4), (1, 2, 4), (2, 3, 4)] if sx < 0 else [(0, 4, 1), (1, 4, 2), (2, 4, 3)], 'r')
S = 1024; y, x = np.mgrid[0:S, 0:S//2]/np.array([S, S//2]).reshape(2, 1, 1)
def wood(seed, a, b):
    r = np.random.default_rng(seed); n = gaussian_filter(r.normal(size=(S, S//2)), (60, 5)); n /= n.std(); fi = gaussian_filter(r.normal(size=(S, S//2)), (24, .7)); fi /= fi.std(); pl = np.floor(x*7 + 0*y).astype(int); sh = r.uniform(-.5, .5, 8)[pl]; g = np.sin((x*46 + n*1.7 + sh*9)*2.2)*.5+.5; c = V(*a)*(1-g[..., None]*.55) + V(*b)*g[..., None]*.55; c = c*(1 + .10*sh[..., None] + .055*fi[..., None]); d = np.abs(x*7-np.round(x*7)); return c*(1 - .42*np.exp(-(d/.022)**2))[..., None]
T_ = wood(1, (186, 132, 80), (128, 80, 44)); Bt = wood(2, (150, 102, 62), (104, 66, 38)); ax = np.abs(x-.5)*2
# franjas pintadas gastadas: azul turquesa y blanco (bandera), sin letras
wear = gaussian_filter(rng.normal(size=(S, S//2)), 3); wear = np.clip((wear/wear.std()+1.5)/1.4, 0, 1)
for y0, y1, cc in ((.15, .20, (38, 118, 150)), (.205, .222, (232, 226, 210)), (.227, .277, (38, 118, 150))): m = ((y+.05*(1-ax)**1.2 > y0+.0) & (y+.05*(1-ax)**1.2 < y1))[..., None]*wear[..., None]*.86; T_ = T_*(1-m) + V(*cc)*m*(.9+.1*T_.mean(-1, keepdims=True)/120)
wx = gaussian_filter(rng.normal(size=(S, S//2)), 2.2); wx = np.clip(wx/wx.std()-1.1, 0, 1)*np.clip(1-np.hypot((x-.5)/.36, (y-.56)/.24), 0, 1)**.6; T_ = T_*(1-wx[..., None]*.45) + V(236, 230, 214)*wx[..., None]*.45
rail = np.clip((ax-.90)/.1, 0, 1)[..., None]; T_ = T_*(1-.35*rail)
im = Image.fromarray(np.clip(np.concatenate([T_, Bt], 1), 0, 255).astype(np.uint8)).resize((512, 512), Image.LANCZOS)
print(glb(OUT, [('tabla', M, 0)], [im], None, (), 88, [{'name': 'tabla', 'doubleSided': False, 'pbrMetallicRoughness': {'baseColorTexture': {'index': 0}, 'metallicFactor': 0, 'roughnessFactor': .42}}]))
