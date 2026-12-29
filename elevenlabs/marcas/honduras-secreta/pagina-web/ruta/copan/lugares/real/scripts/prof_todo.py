# SALTO=2 calcula uno de cada dos cuadros y rellena los demas con el promedio de sus vecinos
# profundidad por cuadro (f/*.jpg -> d/*.npy) ; reparte en 2 procesos: prof_todo.py i n
import sys,glob,os,cv2,numpy as np,onnxruntime as ort
i,n=int(sys.argv[1]),int(sys.argv[2]);so=ort.SessionOptions();so.intra_op_num_threads=2
S=ort.InferenceSession(os.environ.get('MODELO','../modelo/m.onnx'),so,providers=['CPUExecutionProvider']);nm=S.get_inputs()[0].name
L=sorted(glob.glob('f/*.jpg'));K=int(os.environ.get('SALTO',1));q=lambda p:'d/'+os.path.basename(p)[:-4]+'.npy'
for p in [p for j,p in enumerate(L) if j%K==0 or j==len(L)-1][i::n]:
    o='d/'+os.path.basename(p)[:-4]+'.npy'
    if os.path.exists(o):continue
    x=cv2.resize(cv2.imread(p),(322,574),interpolation=cv2.INTER_AREA)[...,::-1].astype('f4')/255
    x=((x-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype('f4');np.save(o,S.run(None,{nm:x})[0][0].astype('f2'))
if K>1 and n==1:
    H=[j for j,p in enumerate(L) if os.path.exists(q(p))]
    for a,b in zip(H,H[1:]):
        A,B=np.load(q(L[a])),np.load(q(L[b]))
        for j in range(a+1,b):np.save(q(L[j]),(A+(B-A)*((j-a)/(b-a))).astype('f2'))
