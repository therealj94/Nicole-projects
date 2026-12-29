# profundidad por cuadro (f/*.jpg -> d/*.npy) ; reparte en 2 procesos: prof_todo.py i n
import sys,glob,os,cv2,numpy as np,onnxruntime as ort
i,n=int(sys.argv[1]),int(sys.argv[2]);so=ort.SessionOptions();so.intra_op_num_threads=2
S=ort.InferenceSession(os.environ.get('MODELO','../modelo/m.onnx'),so,providers=['CPUExecutionProvider']);nm=S.get_inputs()[0].name
for p in sorted(glob.glob('f/*.jpg'))[i::n]:
    o='d/'+os.path.basename(p)[:-4]+'.npy'
    if os.path.exists(o):continue
    x=cv2.resize(cv2.imread(p),(322,574),interpolation=cv2.INTER_AREA)[...,::-1].astype('f4')/255
    x=((x-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype('f4');np.save(o,S.run(None,{nm:x})[0][0].astype('f2'))
