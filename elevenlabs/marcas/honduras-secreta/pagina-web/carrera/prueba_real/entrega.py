"""python3 entrega.py carpeta_enc salida : F/fNNN.png (1536x1920) + prof.png -> fNNN.webp 1024x1216, zNNN.png (formato escena.mjs) y fotos.json"""
import sys, json, glob, os; from PIL import Image
E, S = sys.argv[1:3]; C = json.load(open(E+'/camaras.json')); P = Image.open(E+'/prof.png').convert('RGB'); L = []
for f in sorted(glob.glob(E+'/F/f*.png')):
    n = int(os.path.basename(f)[1:4]); i = (n-6)//2; c = C[i]; Image.open(f).convert('RGB').resize((1024, 1280), Image.LANCZOS).crop((0, 32, 1024, 1248)).save(S+'/f%03d.webp' % n, quality=90)
    P.crop(((i % 5)*512, (i//5)*640+16, (i % 5+1)*512, (i//5)*640+624)).save(S+'/z%03d.png' % n, optimize=True); L.append(dict(i=n, pos=c['pos'], quat=c['quat'], fov_vertical=80))
json.dump(L, open(S+'/fotos.json', 'w')); print(len(L), 'fotos')
