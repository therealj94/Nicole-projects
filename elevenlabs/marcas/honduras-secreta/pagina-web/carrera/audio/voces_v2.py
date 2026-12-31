"""Voces del Gran Premio (V2). tomas | elige. Usa el mismo método de voces_carrera.py, pero solo escribe las frases nuevas."""
import voces_carrera as V; from voces_carrera import *; from guion_v2 import L2,V1
L.update(L2); V.MP["lucia"]="_v2_"
def lista():
    J=[]
    for i,q in L2.items():
        w=q["quien"]; P={"col":(("v4",4),),"guazalo":(("v4",3),("v3",2)),"kevin":(("v3",4),),"camila":(("v3",3),("v4",3)),"lucia":(("v2",8),),"apawsa":(("v2",5),),"dulce":(("v4",3),("v2",2)),"beto":(("v2",5),)}[w]
        J+=[(i,"es",m,n) for m,k in P for n in range(k)]+[(i,"en",m,n) for m,k in ((("v4",2),) if w in("col","guazalo","dulce","lucia") else ((P[0][0],2),)) for n in range(k)]
    return J
if __name__=="__main__" and sys.argv[1]=="tomas": cola(lista())
if __name__=="__main__" and sys.argv[1]=="elige":
    real=V.SAL; tmp=TMP/"carrera/sal2"; tmp.mkdir(exist_ok=True); V.SAL=tmp; ac=D/"acento.json"; o=ac.read_text(); A=json.loads(o)
    for k,v in A.items():
        if k.startswith("lucia"): v[4]=v[4]+v[0]      # a Lucía también se le mira el acento de España
    ac.write_text(json.dumps(A))
    import pickle; ca=TMP/"carrera/huellas.pkl"; H=pickle.loads(ca.read_bytes()) if ca.exists() else {}; h0,t0=hu.huella,hu.tono      # medir la voz es lento: se guarda
    def g(f,n):
        def r(x):
            k=(n,hash(x.tobytes())) if 0 else (n,__import__("hashlib").md5(x.tobytes()).hexdigest())
            if k not in H: H[k]=f(x)
            return H[k]
        return r
    hu.huella,hu.tono=g(h0,"h"),g(t0,"t")
    try: V.elige(); ca.write_bytes(pickle.dumps(H))
    finally: ac.write_text(o)
    N=json.loads((tmp/"voces.json").read_text()); J=json.loads((real/"voces.json").read_text())
    for i in L2:
        J[i]=N[i]
        for l in("es","en"): (real/N[i][l]).write_bytes((tmp/N[i][l]).read_bytes())
    for i in V1: J[i]["uso"]="v1"
    (real/"voces.json").write_text(json.dumps(J,ensure_ascii=False,indent=1)); print("nuevas",len(L2),"en voces.json",len(J))
