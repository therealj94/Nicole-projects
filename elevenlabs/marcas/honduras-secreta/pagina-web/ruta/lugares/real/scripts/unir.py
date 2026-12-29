import cv2,numpy as np,subprocess
def g(n,k):
    subprocess.run(['ffmpeg','-v','error','-y','-i',f'cl/{n}.mp4','-vf',f'select=eq(n\\,{k}),scale=216:384','-frames:v','1','_x.png']);return cv2.imread('_x.png').astype(float)
m=lambda a:[x.mean((0,1)).round(1).tolist() for x in(a[:120],a[200:])]
for a,b in((('canales1',240),('canales2',0)),(('canales2',120),('canales3',0)),(('canales3',264),('boca1',0)),(('boca1',192),('boca2',0)),(('arrecife1',192),('arrecife2',0)),(('arrecife2',98),('olap',0)),(('olap',120),('arrecife2',108)),(('arrecife2',240),('vuelo1',0)),(('vuelo1',216),('vuelo2',0)),(('vuelo2',216),('bahia',0)),(('bahia',360),('bahia',0)),(('llegar',0),('canales1',0))):
    A,B=g(*a),g(*b);print(a,b,'dif',np.abs(A-B).mean().round(2),m(A),m(B))
