# color.py t0:k t0:k ... : aplica la viveza a f/ con fuerza k por cuadro (interpolada). Corre en la carpeta final (tras ritmo)
import sys,glob,os,cv2,numpy as np;sys.path.insert(0,'..');from vida import vida
P=[tuple(map(float,a.split(':'))) for a in sys.argv[1:]]
assert not os.path.exists('color.ok');cv2.setNumThreads(2)
for p in sorted(glob.glob('f/*.jpg')):
    i=int(p[2:6])-1;k=float(np.interp(i/24,*zip(*P)))
    if k>.01:cv2.imwrite(p,vida(cv2.imread(p),k),[1,96])
open('color.ok','w').close()
