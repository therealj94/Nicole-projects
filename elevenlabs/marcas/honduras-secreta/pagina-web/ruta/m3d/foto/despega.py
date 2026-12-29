"""Despegue: la guara sale del mototaxi por la izquierda y queda volando.  Uso: despega.py carpeta(despega.mp4, vuela.mp4, cal.npz) carpeta_personaje
La toma es solo la guara al centro; aquí se le da el recorrido, el tamaño y lo que la tapa del mototaxi mientras sigue adentro."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from recorta import *
from PIL import Image
T, D = sys.argv[1:3]; lee = lambda f: json.load(open(D+'/'+f+'.json')); JM, JT = lee('colm_moto'), lee('colm_tabla'); mv = .00223; FIN = (-1.3, 1.0)
def celda(J, k): p, i = divmod(k, J['cols']*J['filas']); im = Image.open(D+'/'+J['hojas'][p]).convert('RGBA'); c = im.width//J['cols']; x, y = i % J['cols']*c, i//J['cols']*c; return np.array(im.crop((x, y, x+c, y+c))).astype(np.float32)/255
def video(n):
    c = cv2.VideoCapture(T+'/'+n); F = []
    while 1:
        k, f = c.read()
        if not k: return F
        F.append(f)
def sombrero(a, x0, x1, y1, y0=0):
    """caja del sombrero beige: a = RGBA"""
    m = (a[..., 3] > .9) & (a[..., 0] > .5) & (a[..., 1] > .45) & (a[..., 0]-a[..., 2] < .22) & (a[..., 0] >= a[..., 1]-.02); m[y1:] = 0; m[:y0] = 0; m[:, :x0] = 0; m[:, x1:] = 0; m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5))); n, l, s, _ = cv2.connectedComponentsWithStats(m); q = s[1+np.argmax(s[1:, 4])]; return q[:4].astype(float)
V, W = video('despega.mp4'), video('vuela.mp4'); rgba = lambda r: r[..., [2, 1, 0, 3]]
# pie de la tabla dentro de la toma de vuelo: comparar la misma imagen en la celda y en el video
k = JT['estados']['vuela']['cuadros'][0]; a = celda(JT, k)[..., 3] > .5; b = recorta(W[31])[..., 3] > .5; ca = [np.where(a.any(i))[0] for i in (0, 1)]; cb = [np.where(b.any(i))[0] for i in (0, 1)]; mc = JT['alto']/a.shape[0]
pie = [((cb[i][0]+cb[i][-1])/2)*1.0-(((ca[i][0]+ca[i][-1])/2)-JT['pie'][i]*a.shape[0])*mc/mv for i in (0, 1)]; print('pie de vuela en la toma', pie, 'ancho m', (ca[0][-1]-ca[0][0])*mc, (cb[0][-1]-cb[0][0])*mv)
# asiento: el sombrero de la toma cae sobre el del mototaxi recto
m = celda(JM, JM['estados']['gira']['cuadros'][10][0]); mm = JM['alto']/m.shape[0]; hm = sombrero(cv2.resize(m, (800, 800)), 300, 520, 330, 185)/2; r0 = recorta(V[0]); hv = sombrero(rgba(r0), 300, 660, 380); s0 = hm[2]*mm/(hv[2]*mv); print('sombreros', hm, hv, 'escala', s0)
sil = ((hm[0]+hm[2]/2)/m.shape[1]-JM['pie'][0])*JM['alto'], (JM['pie'][1]-(hm[1]+hm[3]/2)/m.shape[0])*JM['alto']; hc = (hv[0]+hv[2]/2, hv[1]+hv[3]/2)
C = (480., 440.) # centro del cuerpo en la toma: de ahí se mueve, crece y se inclina
A0 = (sil[0]+(C[0]-hc[0])*mv*s0, sil[1]-(C[1]-hc[1])*mv*s0); A1 = (FIN[0]+(C[0]-pie[0])*mv, FIN[1]-(C[1]-pie[1])*mv); print('de', A0, 'a', A1)
src = [0, 3, 6, 9, 12, 15, 18, 21, 24, 27, 32, 40, 57, 60, 62, 63, 64, 66, 67, 69, 70, 72, 73, 74, 75, -31]; n = len(src); ss = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
L = 2.72; cel = 500; S = cel-12; X0, YT = -2.24, 2.56; z = np.load(T+'/cal.npz')['sola'][..., 3]; yy, xx = np.mgrid[:800, :800]; oc = z*((yy > 386) | (xx < 184) | (xx > 596) | ((xx > 192) & (xx < 209)) | ((xx > 571) & (xx < 585)) | (yy < 150)); e = JM['alto']/800/(L/S)
MO = np.float32([[e, 0, (-JM['pie'][0]*JM['alto']-X0)/(L/S)], [0, e, (YT-JM['pie'][1]*JM['alto'])/(L/S)]]); oc = np.clip(cv2.warpAffine(oc.astype(np.float32), MO, (S, S), flags=cv2.INTER_AREA), 0, 1); K = []; prev = []
sola = np.clip(cv2.warpAffine(np.load(T+'/cal.npz')['sola'], MO, (S, S), flags=cv2.INTER_AREA), 0, 1)
for i, f in enumerate(src):
    r = recorta(W[-f] if f < 0 else V[f]); r[..., 1] = np.minimum(r[..., 1], np.maximum(r[..., 0], r[..., 2])*np.where((np.maximum(r[..., 0], r[..., 2]) < .55) & (60 < f < 66 or f > 72), .86, 1)) if f > 0 else r[..., 1]; r[..., :3] *= r[..., 3:]; u = ss(3.5, 12.5, i); v = ss(12, n-1, i); w = ss(5, n-2, i); xm = -1.14; bajo = -.05*np.sin(np.pi*ss(0, 5, i))+.10*np.sin(np.pi*ss(4.5, 12.5, i))-.07*np.sin(np.pi*ss(11, 17, i))
    x = A0[0]+(xm-A0[0])*u+(A1[0]-xm)*v; y = A0[1]+(A1[1]-A0[1])*ss(12.5, n-1, i)+bajo; s = s0+(1-s0)*w; g = 14*np.sin(np.pi*ss(2.5, 15.5, i))-5*np.sin(np.pi*ss(15, n-1, i)); q = s*mv/(L/S)
    M = cv2.getRotationMatrix2D(C, g, q); M[0, 2] += (x-X0)/(L/S)-C[0]; M[1, 2] += (YT-y)/(L/S)-C[1]; pr = cv2.GaussianBlur(r, (0, 0), max(.01, .32/q)) if q < .6 else r; p = np.clip(cv2.warpAffine(pr, M, (S, S), flags=cv2.INTER_LINEAR), 0, 1); p *= (1-oc*(1-ss(11, 12.5, i)))[..., None]
    p[..., :3] *= .80+.20*ss(6, 12, i) # adentro le da sombra el techo
    t = p[0].max()+p[:, 0].max()+p[-1].max()+p[:, -1].max(); 
    if t > .1: print('toca el borde', i, t)
    prev.append(p.copy()); p[..., :3] /= np.maximum(p[..., 3:], 1e-3); K.append(np.clip(p, 0, 1))
N = hojas(K, D+'/colm_despega', 4, 4, cel, 82, 90); q6 = lambda t: (t*S+6)/cel; FPS = 14
json.dump({'hojas': N, 'cols': 4, 'filas': 4, 'alto': round(L*cel/S, 3), 'pie': [round(q6(-X0/L), 4), round(q6(YT/L), 4)], 'estados': {'gira': {'angulos': [-28, 28], 'cuadros': [[0], [0]], 'fps': 1}, 'despega': {'fps': FPS, 'una': 1, 'cuadros': list(range(n))}}, 'fin': {'x': FIN[0], 'y': FIN[1]}}, open(D+'/colm_despega.json', 'w'), separators=(',', ':')); print([os.path.getsize(D+'/'+f)//1024 for f in N], 'KB', n/FPS, 's')
fondo = np.array([95, 110, 112])/255.; T_ = [(p[..., :3]+(1-p[..., 3:])*(sola[..., :3]+(1-sola[..., 3:])*fondo)) for p in prev]; np.save(T+'/prev.npy', np.float32(T_))
cv2.imwrite(T+'/d.jpg', 255*np.vstack([np.hstack([cv2.resize(T_[min(i, n-1)], (300, 300), interpolation=cv2.INTER_AREA) for i in range(j, j+7)]) for j in range(0, 28, 7)]))
