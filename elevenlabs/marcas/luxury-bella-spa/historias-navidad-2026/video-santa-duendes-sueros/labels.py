# Corrige los textos de las etiquetas de los 5 sueros Bioline Jatò en un cuadro generado.
# uso: python3 labels.py entrada.png salida.png
import sys, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
src, dst = sys.argv[1], sys.argv[2]
im = cv2.imread(src)
orig = im.copy()
FONT = '/tmp/claude-0/-home-user-Nicole-projects/dd5b2fc2-184e-5514-b789-f8432119b327/scratchpad/lbsx/Montserrat[wght].ttf'
# (region a limpiar x0,y0,x1,y1, x texto, y primera linea (centro), interlineado, lineas)
JOBS = [
    ((358, 1813, 442, 1880), 362, 1824, 15.3, ['5%', 'PEPTIDES', '2%', 'EXOSOMES']),
    ((358, 1951, 462, 1980), 362, 1960, 11.5, ['LIFTING EFFECT', 'EFFET LIFTANT']),
    ((547, 1813, 645, 1880), 550, 1825, 15.0, ['10%', 'NIACINAMIDE', '3%', 'ESOSOMI']),
    ((712, 1847, 792, 1880), 715, 1855, 15.0, ['3%', 'ESOSOMI']),
    ((712, 1952, 822, 1972), 715, 1961, 11.5, ['ZERO POLLUTION']),
    ((899, 1813, 1008, 1880), 902, 1825, 15.0, ['2%', 'COLLAGEN-VEG', '2%', 'EXOSOMES']),
    ((899, 1951, 985, 1980), 902, 1959, 12.0, ['REPLUMPING', 'COMBLEUR']),
    ((1027, 1809, 1112, 1874), 1031, 1819, 15.0, ['3%', 'CERAMIDES', '2%', 'EXOSOMES']),
    ((1027, 1941, 1132, 1986), 1031, 1950, 13.0, ['BARRIER REPAIR', 'BARRIERE', 'REPARATEUR']),
]
g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)
for (x0, y0, x1, y1), *_ in JOBS:
    reg = g[y0:y1, x0:x1]
    bgv = np.percentile(reg, 85)
    m = np.zeros(g.shape, np.uint8)
    m[y0:y1, x0:x1] = (reg < bgv - 28).astype(np.uint8) * 255
    m = cv2.dilate(m, np.ones((5, 5), np.uint8))
    im = cv2.inpaint(im, m, 4, cv2.INPAINT_TELEA)
pil = Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB)).convert('RGBA')
layer = Image.new('RGBA', pil.size, (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
for (x0, y0, x1, y1), tx, ty, lh, lines in JOBS:
    small = lh < 14
    size = 10 if small else 14
    f = ImageFont.truetype(FONT, size); f.set_variation_by_axes([600 if small else 500])
    for i, t in enumerate(lines):
        # ajustar al ancho disponible
        while d.textlength(t, font=f) > (x1 - tx - 2) and size > 7:
            size -= 1; f = ImageFont.truetype(FONT, size); f.set_variation_by_axes([600 if small else 500])
        d.text((tx, ty + i * lh), t, font=f, fill=(48, 48, 56, 235), anchor='lm')
layer = layer.filter(ImageFilter.GaussianBlur(0.35))
pil.alpha_composite(layer)
out = cv2.cvtColor(np.array(pil.convert('RGB')), cv2.COLOR_RGB2BGR)
# devolver el moño rojo encima
hsv = cv2.cvtColor(orig, cv2.COLOR_BGR2HSV)
bow = (((hsv[..., 0] < 8) | (hsv[..., 0] > 170)) & (hsv[..., 1] > 120) & (hsv[..., 2] > 60)).astype(np.uint8)
bow[:1500] = 0; bow[1900:] = 0; bow[:, :500] = 0; bow[:, 1000:] = 0
bow = cv2.GaussianBlur(cv2.dilate(bow * 255, np.ones((3, 3), np.uint8)), (0, 0), 1)[..., None] / 255.0
out = (out * (1 - bow) + orig * bow).astype(np.uint8)
cv2.imwrite(dst, out)
# quitar el texto vertical deformado del costado de los frascos
im2 = cv2.imread(dst)
g2 = cv2.cvtColor(im2, cv2.COLOR_BGR2GRAY).astype(np.float32)
m = np.zeros(g2.shape, np.uint8)
for x0, x1, th in [(474, 494, 28), (653, 663, 45), (826, 842, 28), (1143, 1162, 28)]:
    reg = g2[1805:1975, x0:x1]; bgv = np.percentile(reg, 85)
    m[1805:1975, x0:x1] = (reg < bgv - th).astype(np.uint8) * 255
m = cv2.dilate(m, np.ones((3, 3), np.uint8))
cv2.imwrite(dst, cv2.inpaint(im2, m, 4, cv2.INPAINT_TELEA))
