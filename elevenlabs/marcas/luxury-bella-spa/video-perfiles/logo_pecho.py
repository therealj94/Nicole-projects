# Quita el logo dorado generado por IA y pone el logo oficial (negro bordado) — uso: python3 logo_pecho.py in.png out.png x0 y0 x1 y1 cx cy ancho angulo
import sys, cv2, numpy as np
from PIL import Image
src, out = sys.argv[1], sys.argv[2]; x0, y0, x1, y1, cx, cy, wd = map(int, sys.argv[3:10]); ang = float(sys.argv[10])
im = cv2.imread(src); hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
reg = np.zeros(im.shape[:2], np.uint8); reg[y0:y1, x0:x1] = 1
gold = ((hsv[..., 0] > 5) & (hsv[..., 0] < 38) & (hsv[..., 1] > 28) & (hsv[..., 2] > 60)).astype(np.uint8) * reg
gold = cv2.dilate(gold, np.ones((7, 7), np.uint8))
clean = cv2.inpaint(im, gold * 255, 9, cv2.INPAINT_TELEA)
# suavizar el parche limpio para que no se note
bl = cv2.GaussianBlur(clean, (0, 0), 2.2); m3 = cv2.GaussianBlur(gold.astype(float), (0, 0), 3)[..., None]
clean = (clean * (1 - m3) + bl * m3).astype(np.uint8)
lg = Image.open('/home/user/Nicole-projects/elevenlabs/marcas/luxury-bella-spa/logo/logo_luxury_bella_spa_transparente.png')
h = int(lg.height * wd / lg.width); lg = lg.resize((wd * 3, h * 3), Image.LANCZOS).rotate(-ang, expand=True, resample=Image.BICUBIC).resize(None or (0, 0)) if False else lg.resize((wd, h), Image.LANCZOS).rotate(-ang, expand=True, resample=Image.BICUBIC)
a = np.array(lg)[..., 3].astype(float) / 255
a = cv2.GaussianBlur(a, (0, 0), 0.45) * 0.9
H, W = a.shape; px, py = cx - W // 2, cy - H // 2
patch = clean[py:py + H, px:px + W].astype(float)
lum = cv2.cvtColor(patch.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(float); shade = np.clip(lum / np.percentile(lum, 90), 0.55, 1.05)[..., None]
ink = np.array([28, 26, 30], float) * shade + 18 * (shade - 0.8)
clean[py:py + H, px:px + W] = (patch * (1 - a[..., None]) + ink * a[..., None]).clip(0, 255).astype(np.uint8)
cv2.imwrite(out, clean)
