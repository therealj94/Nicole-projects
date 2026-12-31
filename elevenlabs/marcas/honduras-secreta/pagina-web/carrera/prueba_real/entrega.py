"""python3 entrega.py carpeta_enc salida [n0 n1] : F/fNNN.png (1536x1920) + prof.png (7 columnas) -> fNNN.webp 1024x1216, zNNN.png (formato escena.mjs) y fotos.json con todas las que haya en salida"""
import sys, json, glob, os, numpy as np; from PIL import Image, ImageFilter
E, S = sys.argv[1:3]; a, b = map(int, sys.argv[3:5]) if len(sys.argv) > 3 else (0, 99); C = json.load(open(E+'/camaras.json')); N = [round(c['s']/4) for c in C]; P = Image.open(E+'/prof.png').convert('RGB')
for f in sorted(glob.glob(E+'/F/f*.png')):
    n = int(os.path.basename(f)[1:4])
    if not a <= n <= b: continue
    i = N.index(n); im = Image.open(f).convert('RGB').resize((1024, 1280), Image.LANCZOS); z = P.crop(((i % 7)*512, (i//7)*640, (i % 7+1)*512, (i//7+1)*640))
    cielo = Image.fromarray(((np.asarray(z)[..., 0] > 254)*255).astype(np.uint8)).filter(ImageFilter.MinFilter(9)).resize(im.size).filter(ImageFilter.GaussianBlur(2)); im.paste(im.filter(ImageFilter.MedianFilter(21)).filter(ImageFilter.GaussianBlur(3)), (0, 0), cielo)      # motas del cielo
    im.crop((0, 32, 1024, 1248)).save(S+'/f%03d.webp' % n, quality=95, method=6); z.crop((0, 16, 512, 624)).save(S+'/z%03d.png' % n, optimize=True)
L = [dict(i=n, pos=C[N.index(n)]['pos'], quat=C[N.index(n)]['quat'], fov_vertical=80) for n in N if os.path.exists(S+'/f%03d.webp' % n)]; json.dump(L, open(S+'/fotos.json', 'w')); print(len(L), 'fotos')
