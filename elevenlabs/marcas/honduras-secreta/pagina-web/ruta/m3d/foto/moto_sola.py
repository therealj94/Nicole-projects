"""Mototaxi vacío calzado sobre el cuadro recto de colm_moto (misma celda, escala y pie).  Uso: moto_sola.py sola.jpg carpeta_personaje [homografia.npy]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from recorta import *
from PIL import Image
D = sys.argv[2]; J = json.load(open(D+'/colm_moto.json')); cl = 800; k = J['estados']['gira']['cuadros'][10][0]; C = J['cols']; y, x = k//C*400, k % C*400
b = np.array(Image.open(D+'/colm_moto_a.webp').convert('RGBA').crop((x, y, x+400, y+400)).resize((cl, cl), Image.LANCZOS)).astype(np.float32); V = np.array([57, 177, 0], np.float32); gb = (b[..., :3]*(b[..., 3:]/255)+V*(1-b[..., 3:]/255)).astype(np.uint8)[..., ::-1].copy()
im = cv2.resize(cv2.imread(sys.argv[1]), (960, 960), interpolation=cv2.INTER_AREA); s = cv2.SIFT_create(6000); m = np.full((960, 960), 255, np.uint8); m[250:475, 330:640] = 0
a, d = s.detectAndCompute(cv2.cvtColor(im, 6), m); a0, d0 = s.detectAndCompute(cv2.cvtColor(gb, 6), None); M = [p for p, q in cv2.BFMatcher().knnMatch(d, d0, 2) if p.distance < .75*q.distance]
H, ok = cv2.findHomography(np.float32([a[p.queryIdx].pt for p in M]), np.float32([a0[p.trainIdx].pt for p in M]), cv2.RANSAC, 3); print('coincidencias', int(ok.sum()), 'de', len(M)); print(H)
r = recorta(im); r[..., :3] *= r[..., 3:]; p = np.clip(cv2.warpPerspective(r, H, (cl, cl), flags=cv2.INTER_AREA), 0, 1)
if len(sys.argv) > 3: np.savez(sys.argv[3], H=H, sola=p)
u = p.copy(); u[..., :3] /= np.maximum(p[..., 3:], 1e-3); u = (np.clip(u, 0, 1)*255+.5).astype(np.uint8)[..., [2, 1, 0, 3]]; Image.fromarray(u).save(D+'/moto_sola_a.webp', quality=88, alpha_quality=95, method=6)
json.dump({'hojas': ['moto_sola_a.webp'], 'cols': 1, 'filas': 1, 'alto': J['alto'], 'pie': J['pie'], 'estados': {'gira': {'angulos': [-28, 28], 'cuadros': [[0], [0]], 'fps': 1}}}, open(D+'/moto_sola.json', 'w'), separators=(',', ':'))
