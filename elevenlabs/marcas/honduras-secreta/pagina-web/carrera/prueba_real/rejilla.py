"""Junta los angulos de un vehiculo en una sola lamina sobre verde, para pasarla de una vez a aspecto de foto.
python3 rejilla.py carpeta_gira carpeta_vuelta salida lado_recorte"""
import sys, json; from PIL import Image
g, v, sal, L = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]); K = 512
yaw = [-45+7.5*i for i in range(13)]+[67.5+22.5*i for i in range(11)]; vol = [22.5*i for i in range(16)]
def hoja(cua, cols, nom, carpeta):
    r = -(-len(cua)//cols); O = Image.new('RGB', (cols*K, r*K), (0, 177, 64)); S = Image.new('L', O.size)
    for i, k in enumerate(cua):
        a = Image.open(f'{carpeta}/{k:04d}.png').convert('RGBA'); c = (a.width-L)//2; a = a.crop((c, c, c+L, c+L)).resize((K, K), Image.LANCZOS); O.paste(a, ((i % cols)*K, i//cols*K), a); S.paste(a.getchannel('A'), ((i % cols)*K, i//cols*K))
    O.save(nom, quality=92); S.save(nom[:-4]+'_sil.png')            # silueta real del modelo
hoja([round((y % 360)/360*192) % 192 for y in yaw], 6, sal+'_gira.jpg', g); hoja([round(x/360*96) % 96 for x in vol], 4, sal+'_vuelta.jpg', v)
json.dump(dict(yaw=yaw, volt=vol, recorte=L, lado=1080), open(sal+'.json', 'w'))
