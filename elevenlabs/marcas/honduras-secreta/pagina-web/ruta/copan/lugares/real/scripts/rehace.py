# reconstruye la carpeta de trabajo (f/ y d/) de un tramo ya publicado. uso: rehace.py id carpeta
import cv2,json,numpy as np,os,sys
B=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../../../../../borrador');i,o=sys.argv[1:3];J=json.load(open(f'{B}/data/ruta_real/{i}.json'));F=1536/2/np.tan(np.radians(73.7/2))
os.makedirs(o+'/f',exist_ok=True);os.makedirs(o+'/d',exist_ok=True);c=cv2.VideoCapture(f'{B}/vid/ruta_real/{i}_a.mp4');n=0
while True:
    ok,q=c.read()
    if not ok:break
    n+=1;cv2.imwrite(f'{o}/f/{n:04d}.jpg',q[:1536],[1,96]);d=cv2.rotate(q[1536:1968,:768,0],cv2.ROTATE_90_CLOCKWISE).astype('f4')/255/3*F*2.4
    np.save(f'{o}/d/{n:04d}.npy',cv2.resize(d,(322,574),interpolation=cv2.INTER_AREA).astype('f2'))
json.dump({k:J[k] for k in J if k in('n','fin','Hz','yh')},open(o+'/viejo.json','w'));print(i,n,J['n'],J['fin'])
