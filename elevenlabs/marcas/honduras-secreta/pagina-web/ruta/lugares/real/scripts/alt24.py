# alt24.py carpetas... : tramos de agua con camara declarada mas baja que 2.4 m -> todo se lleva a 2.4 (la grilla y el motor usan esa altura) y los cuadros de plano sintetico toman la escala de sus vecinos
import numpy as np,json,sys,os
for X in sys.argv[1:]:
    c=json.load(open(X+'/cfg.json'));H=c['H'][0][1];k=2.4/H;c['H']=[[0,2.4]];c['vfija']=[[a,b,round(v*k,2)] for a,b,v in c.get('vfija',[])];json.dump(c,open(X+'/cfg.json','w'))
    m=np.load(X+'/plano.npy')[:,0];r=np.load(X+'/plano_crudo.npy')[:,0];s=[i for i in range(len(r)) if r[i]>.5]
    for i in s:
        f=f'{X}/d/{i+1:04d}.npy';d=np.load(os.path.realpath(f)).astype('f4');os.remove(f);np.save(f,(d*m[i]).astype('f2'))
    print(X,k,'sinteticos',len(s))
