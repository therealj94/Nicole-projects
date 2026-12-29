# profundidad de 1 de cada n cuadros y el resto por flujo optico entre vecinos. uso: prof_rapido.py n [ancho alto]
import sys,glob,os,cv2,numpy as np,onnxruntime as ort
n=int(sys.argv[1]);w,h=(int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>3 else (322,574)
so=ort.SessionOptions();so.intra_op_num_threads=3;S=ort.InferenceSession('modelo/m.onnx',so,providers=['CPUExecutionProvider']);nm=S.get_inputs()[0].name
N=len(glob.glob('f/*.jpg'));K=sorted({*range(0,N,n),N-1});D=lambda i:f'd/{i+1:04d}.npy'
for i in K:
    if os.path.exists(D(i)):continue
    x=cv2.resize(cv2.imread(f'f/{i+1:04d}.jpg'),(w,h),interpolation=cv2.INTER_AREA)[...,::-1].astype('f4')/255
    x=((x-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype('f4');d=S.run(None,{nm:x})[0][0]
    np.save(D(i),cv2.resize(d,(322,574),interpolation=cv2.INTER_LINEAR).astype('f2'))
dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);gx,gy=np.meshgrid(np.arange(322,dtype='f4'),np.arange(574,dtype='f4'))
g=lambda i:cv2.resize(cv2.imread(f'f/{i+1:04d}.jpg',0),(322,574),interpolation=cv2.INTER_AREA)
W=lambda x,f:cv2.remap(x,gx+f[...,0],gy+f[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
for a,b in zip(K,K[1:]):
    A=B=None
    for i in range(a+1,b):
        if os.path.exists(D(i)):continue
        if A is None:A,B=(np.load(D(k)).astype('f4') for k in(a,b));ga,gb=g(a),g(b)
        c=g(i);t=(i-a)/(b-a);np.save(D(i),(W(A,dis.calc(c,ga,None))*(1-t)+W(B,dis.calc(c,gb,None))*t).astype('f2'))
print('listo',N)
