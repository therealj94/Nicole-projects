# altura de camara por cuadro cuando no es 2.4 m. cfg.json: "alto":[[segundos de la toma],[metros]]. Se corre despues de cada geo1.py: pasa el movimiento a metros de verdad.
import json,os,numpy as np
from scipy.ndimage import gaussian_filter1d as gf
[os.remove(q) for q in('suelo_ok.npy',) if os.path.exists(q)]
c=json.load(open('cfg.json'));R=np.load('mov.npy');n=len(R)+1
if 'alto' in c:
    if not os.path.exists('hz.npy'):np.save('hz.npy',gf(np.interp(np.arange(n)/24,*c['alto']),8,mode='nearest'))
    h=np.load('hz.npy');R[:,2:4]*=h[:-1,None]/2.4;np.save('mov.npy',R);print('altura',h[::24].round(1),'vel',(R[::12,2]*24).round(1))
