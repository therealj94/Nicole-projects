# Constructor de piezas del kit de lugar. Metros, +Y arriba, frente hacia -Z. Escribe GLB crudo; empaca.mjs lo comprime.
import bpy, numpy as np, json, struct, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
pi=math.pi
V=lambda *a:np.array(a,float)
# celda: x,y,ancho,alto en cuartos de atlas
CEL=dict(lap=(0,0,1,1),lap2=(1,0,1,1),tabla=(2,0,1,1),zinc=(3,0,1,1),oxido=(0,1,1,1),pilote=(1,1,1,1),v0=(2,1,.5,.5),v1=(2.5,1,.5,.5),v2=(2,1.5,.5,.5),v3=(2.5,1.5,.5,.5),postigo=(3,1,.5,1),enreda=(3.5,1,.5,.5),fronda=(0,2,2,1),mangle=(2,2,1,1),copa=(3,2,1,1),raices=(0,3,1,1),lianas=(1,3,1,1),liso=(2,3,.5,.5),red=(2.5,3,.5,.5),helecho=(2,3.5,.5,.5),coral=(2.5,3.5,.5,.5),puerta=(3,3,.5,1),corteza=(3.5,3,.5,1))
IN=5/2048
def hx(h):
    c=np.array([int(h[i:i+2],16) for i in (1,3,5)])/255.;return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def col(c): return hx(c) if isinstance(c,str) else np.array(c,float)
class P:
    def __init__(s,semilla=1): s.p=[];s.n=[];s.u=[];s.c=[];s.t=[];s.w=[];s.i=[];s.k=0;s.M=np.eye(4);s.st=[];s.r=np.random.default_rng(semilla);s.noao=[];s.choques=[];s.pistas=[]
    def push(s,mov=(0,0,0),ry=0,rx=0,rz=0,e=1):
        s.st.append(s.M.copy());c,q=math.cos,math.sin
        Y=np.array([[c(ry),0,q(ry),0],[0,1,0,0],[-q(ry),0,c(ry),0],[0,0,0,1.]]);X=np.array([[1,0,0,0],[0,c(rx),-q(rx),0],[0,q(rx),c(rx),0],[0,0,0,1.]]);Z=np.array([[c(rz),-q(rz),0,0],[q(rz),c(rz),0,0],[0,0,1,0],[0,0,0,1.]])
        T=np.eye(4);T[:3,3]=mov;s.M=s.M@T@Y@X@Z@np.diag([*(e if hasattr(e,'__len__') else (e,)*3),1.]);return s
    def pop(s): s.M=s.st.pop()
    def __enter__(s): return s
    def __exit__(s,*a): s.pop()
    def add(s,pts,nor,uv,idx,cel='liso',c='#ffffff',tint=0,viento=0,libre=False):
        pts=np.asarray(pts,float);nor=np.asarray(nor,float);n=len(pts);x,y,w,h=CEL[cel];uv=np.asarray(uv,float)
        u=np.stack([x/4+IN+np.clip(uv[:,0],0,1)*(w/4-2*IN),(y+h)/4-IN-np.clip(uv[:,1],0,1)*(h/4-2*IN)],1)
        P3=pts@s.M[:3,:3].T+s.M[:3,3];N3=nor@np.linalg.inv(s.M[:3,:3]);N3/=np.linalg.norm(N3,axis=1,keepdims=True)+1e-9
        c=np.broadcast_to(np.asarray(col(c)),(n,3))
        s.p.append(P3);s.n.append(N3);s.u.append(u);s.c.append(c);s.t.append(np.broadcast_to(np.asarray(tint,float),(n,)));s.w.append(np.broadcast_to(np.asarray(viento,float),(n,)));s.noao.append(np.full(n,libre))
        s.i.append(np.asarray(idx,int).reshape(-1,3)+s.k);s.k+=n
    def quad(s,q,cel='liso',c='#ffffff',uv=((0,0),(1,0),(1,1),(0,1)),**k):
        q=[np.asarray(p,float) for p in q];n=np.cross(q[1]-q[0],q[2]-q[0]);n/=np.linalg.norm(n);s.add(q,[n]*4,uv,[(0,1,2),(0,2,3)],cel,c,**k)
    # polígono plano cortado en baldosas de `m` metros, para repetir una celda del atlas; cel puede ser una función al azar
    def cara(s,poly,cel='liso',m=1.5,c='#ffffff',tint=0,u=None,jit=0,gira=False,ajusta=False):
        q=[np.asarray(p,float) for p in poly];n=np.cross(q[1]-q[0],q[2]-q[0]);n/=np.linalg.norm(n)
        U=np.asarray(u,float) if u is not None else q[1]-q[0];U=U-n*U.dot(n);U/=np.linalg.norm(U);W=np.cross(n,U)
        if gira: U,W=W,-U
        L=np.array([[(p-q[0]).dot(U),(p-q[0]).dot(W)] for p in q]);mn=L.min(0);mx=L.max(0);mm=list(m) if hasattr(m,'__len__') else [m,m]
        if ajusta: mm=[(mx[k]-mn[k])/max(1,round((mx[k]-mn[k])/mm[k])) for k in (0,1)]
        def clip(P,ax,v,sg):
            o=[]
            for a,b in zip(P,P[1:]+P[:1]):
                da,db=sg*(a[ax]-v),sg*(b[ax]-v)
                if da>=-1e-9:o.append(a)
                if da*db<-1e-15:o.append(a+(b-a)*(da/(da-db)))
            return o
        for i in range(math.ceil((mx[0]-mn[0])/mm[0]-1e-4)):
            for j in range(math.ceil((mx[1]-mn[1])/mm[1]-1e-4)):
                x0,y0=mn[0]+i*mm[0],mn[1]+j*mm[1];pl=list(L)
                for ax,v,sg in((0,x0,1),(0,x0+mm[0],-1),(1,y0,1),(1,y0+mm[1],-1)):
                    pl=clip(pl,ax,v,sg)
                    if len(pl)<3:break
                if len(pl)<3: continue
                pl=np.array(pl);w3=q[0]+pl[:,:1]*U+pl[:,1:]*W;uv=np.stack([(pl[:,0]-x0)/mm[0],(pl[:,1]-y0)/mm[1]],1);k=1+(s.r.random()-.5)*2*jit
                if s.r.random()<.5: uv[:,0]=1-uv[:,0]
                s.add(w3,np.tile(n,(len(pl),1)),uv,[(0,a,a+1) for a in range(1,len(pl)-1)],cel(s.r) if callable(cel) else cel,col(c)*k,tint)
    def caja(s,cen,tam,cel='liso',c='#ffffff',m=None,tint=0,bis=0,caras='xXyYzZ',jit=.05):
        a=np.asarray(cen,float);h=np.asarray(tam,float)/2;cc=col(c)*(1+(s.r.random()-.5)*2*jit)
        for ax,sg,ch in((0,-1,'x'),(0,1,'X'),(1,-1,'y'),(1,1,'Y'),(2,-1,'z'),(2,1,'Z')):
            if ch not in caras: continue
            U,W=(ax+1)%3,(ax+2)%3
            if sg<0:U,W=W,U
            pts=[]
            for su,sw in((-1,-1),(1,-1),(1,1),(-1,1)):
                p=a.copy();p[ax]+=sg*h[ax];p[U]+=su*(h[U]-bis);p[W]+=sw*(h[W]-bis);pts.append(p)
            n=np.zeros(3);n[ax]=sg;du,dw=2*h[U],2*h[W];M=m or max(max(tam),.6);fu,fw=min(1,du/M),min(1,dw/M);k=min(fu,fw);o=s.r.random()*(1-k)
            if du>dw: uv=[(o,0),(o,fu),(o+k,fu),(o+k,0)]
            else: uv=[(o,0),(o+k,0),(o+k,fw),(o,fw)]
            s.add(pts,[n]*4,uv,[(0,1,2),(0,2,3)],cel,cc,tint)
        if bis:
            for ax in range(3):
                U,W=(ax+1)%3,(ax+2)%3
                for su in(-1,1):
                    for sw in(-1,1):
                        def pt(al,wh):
                            p=a.copy();p[ax]+=al*(h[ax]-bis);p[U]+=su*(h[U]-(0 if wh==0 else bis));p[W]+=sw*(h[W]-(bis if wh==0 else 0));return p
                        nu=np.zeros(3);nu[U]=su;nw=np.zeros(3);nw[W]=sw;q=[pt(-1,0),pt(1,0),pt(1,1),pt(-1,1)];id=[(0,1,2),(0,2,3)]
                        if np.dot(np.cross(q[1]-q[0],q[2]-q[0]),nu+nw)<0:id=[(0,2,1),(0,3,2)]
                        s.add(q,[nu,nu,nw,nw],[(.1,0),(.1,1),(.14,1),(.14,0)],id,cel,cc,tint)
    def viga(s,a,b,g,cel='tabla',c='#ffffff',**k):
        a=np.asarray(a,float);b=np.asarray(b,float);d=b-a;L=np.linalg.norm(d);g=g if hasattr(g,'__len__') else (g,g)
        with s.push((a+b)/2,math.atan2(d[0],d[2]),-math.asin(d[1]/L)): s.caja((0,0,0),(g[0],g[1],L),cel,c,**k)
    def tubo(s,pts,rad,seg=8,cel='corteza',c='#ffffff',v=None,tapa=(0,0),tint=0,viento=0,libre=False):
        P_=np.asarray(pts,float);n=len(P_);rad=np.broadcast_to(np.asarray(rad,float),(n,));T=np.gradient(P_,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9
        r=V(1,0,0) if abs(T[0][0])<.8 else V(0,0,1);ps,ns,us,ws,cs,rows,idx=[],[],[],[],[],[],[];cc=[col(x) for x in c] if isinstance(c,list) else [col(c)]*n;vw=np.broadcast_to(np.asarray(viento,float),(n,))
        for i in range(n): r=r-T[i]*r.dot(T[i]);r/=np.linalg.norm(r);rows.append((r.copy(),np.cross(T[i],r)))
        k=0
        for i in range(n-1):
            va,vb=(v[i],v[i+1]) if v is not None else (i%2,1-i%2)
            for e,vv in((i,va),(i+1,vb)):
                rr,b=rows[e]
                for j in range(seg+1): a=j/seg*2*pi;nn=rr*math.cos(a)+b*math.sin(a);ps.append(P_[e]+nn*rad[e]);ns.append(nn);us.append((j/seg,vv));ws.append(vw[e]);cs.append(cc[e])
            for j in range(seg): A=k+j;B=A+1;C=A+seg+1;D=C+1;idx+=[(A,B,D),(A,D,C)]
            k+=2*(seg+1)
        s.add(ps,ns,us,idx,cel,np.array(cs),tint,ws,libre)
        for e,do in((0,tapa[0]),(n-1,tapa[1])):
            if do:
                rr,b=rows[e];nn=T[e]*(-1 if e==0 else 1);q=[P_[e]+(rr*math.cos(j/seg*2*pi)+b*math.sin(j/seg*2*pi))*rad[e] for j in range(seg)];f=[(0,j,j+1) for j in range(1,seg-1)];f=f if e else [(x,z,y) for x,y,z in f]
                s.add(q,[nn]*seg,[(.5+.2*math.cos(j/seg*6.28),.9+.1*math.sin(j/seg*6.28)) for j in range(seg)],f,cel,cc[e],tint,vw[e],libre)
    def torno(s,perfil,cen=(0,0,0),seg=10,cel='liso',c='#ffffff',**k):
        cen=np.asarray(cen,float);pr=np.asarray(perfil,float);n=len(pr);ps,ns,us,cs,idx=[],[],[],[],[];d=np.gradient(pr,axis=0);cc=[col(x) for x in c] if isinstance(c,list) else None
        for i,(r,y) in enumerate(pr):
            for j in range(seg+1):
                a=-j/seg*2*pi;ps.append(cen+V(r*math.cos(a),y,r*math.sin(a)));nn=V(d[i][1]*math.cos(a),-d[i][0],d[i][1]*math.sin(a));ns.append(nn if np.linalg.norm(nn)>1e-6 else V(0,1,0));us.append((j/seg,i/(n-1)));cs.append(cc[i] if cc else None)
        for i in range(n-1):
            for j in range(seg):
                A=i*(seg+1)+j;B=A+1;C=A+seg+1;D=C+1
                if pr[i][0]>1e-6: idx.append((A,B,D))
                if pr[i+1][0]>1e-6: idx.append((A,D,C))
        s.add(ps,ns,us,idx,cel,np.array(cs) if cc else c,**k)
    def bola(s,cen,r,seg=8,an=5,cel='liso',c='#ffffff',e=(1,1,1),**k):
        a=np.linspace(-pi/2,pi/2,an)
        with s.push(cen,e=e): s.torno([(r*math.cos(t) if 0<i<an-1 else 0,r*math.sin(t)) for i,t in enumerate(a)],(0,0,0),seg,cel,c,**k)
    def lamina(s,G,uv,cel,c,N,viento,idx,una=False):
        idx=np.asarray(idx);s.add(G,N,uv,idx,cel,c,0,viento,True)
        if not una: s.add(G,N,uv,idx[:,::-1],cel,c,0,viento,True)
    def fronda(s,base,ang,L,A,sube,cae,c='#ffffff',seg=5,vt=1.,una=False):
        ca,sa=math.cos(ang),math.sin(ang);f=V(ca,0,sa);l=V(-sa,0,ca);G,uv,N,w,C=[],[],[],[],[];cc=col(c);U=V(0,1,0)
        for i in range(seg+1):
            t=i/seg;p=np.asarray(base)+f*(L*t*(1-.22*cae*t))+U*(L*(sube*t-cae*t*t*(.55+.45*t)));cu=.30+.35*t
            for sd in(-1,0,1):
                G.append(p+l*sd*A*math.cos(cu)-U*(abs(sd)*A*math.sin(cu)));uv.append((t,.5+sd*.5));N.append(f*.35*t+U*(1-.35*t)+l*sd*.4);w.append((.2+.8*t*t)*vt);C.append(cc*(.55+.45*min(1,t*2)))
        idx=[]
        for i in range(seg):
            for k in(0,1): a=i*3+k;idx+=[(a,a+4,a+1),(a,a+3,a+4)]
        s.lamina(G,uv,'fronda',np.array(C),N,w,idx,una)
    def ramo(s,cen,w,h,ang,incl,cel,c='#ffffff',centro=(0,0,0),vt=.5,pie=False,som=.45,una=False,cuelga=False):
        c0=np.asarray(cen,float);u=V(math.cos(ang),0,math.sin(ang));nn=V(-math.sin(ang),0,math.cos(ang));up=V(0,1,0)*math.cos(incl)+nn*math.sin(incl);a,b=(0,h) if pie else (-h,0) if cuelga else (-h/2,h/2)
        G=[c0-u*w/2+up*a,c0+u*w/2+up*a,c0+u*w/2+up*b,c0-u*w/2+up*b];ce=np.asarray(centro);N=[(g-ce)+V(0,.45,0)*np.linalg.norm(g-ce) for g in G];k=np.array([1,1,.5,.5]) if cuelga else np.array([som,som,1,1])
        s.lamina(G,[(0,0),(1,0),(1,1),(0,1)],cel,col(c)[None]*k[:,None],N,np.array([0,0,1,1])*vt if pie else np.array([1,1,0,0])*vt if cuelga else np.full(4,.6*vt),[(0,1,2),(0,2,3)],una)
    # casquete: lámina curva pegada a un elipsoide, mirando hacia `d`; da volumen a copas y bóvedas
    def casquete(s,cen,R_,d,ab,cel,c='#ffffff',vt=.3,g=3,giro=0,dentro=False,som=.5,dos=False):
        cen=np.asarray(cen,float);R_=np.broadcast_to(np.asarray(R_,float),(3,));d=np.asarray(d,float);d=d/np.linalg.norm(d);u=np.cross(V(0,1,0),d);u=u/np.linalg.norm(u) if np.linalg.norm(u)>.05 else V(1,0,0);w=np.cross(d,u)
        if giro: u,w=u*math.cos(giro)+w*math.sin(giro),w*math.cos(giro)-u*math.sin(giro)
        G,N,uv,C=[],[],[],[];cc=col(c)
        for j in range(g+1):
            for i in range(g+1):
                a=(i/g-.5)*2;b=(j/g-.5)*2;rr=max(abs(a),abs(b));hh=math.hypot(a,b)+1e-9;an=ab*.56*rr;q=d*math.cos(an)+(u*a+w*b)/hh*math.sin(an);b_=.93+.12*s.r.random();G.append(cen+q*R_*b_);N.append(V(-q[0]*.5,.9,-q[2]*.5) if dentro else q+V(0,.25,0));uv.append((i/g,j/g));C.append(cc*(som+(1-som)*np.clip(.55+.6*q[1],0,1)))
        id=[t for j in range(g) for i in range(g) for t in((j*(g+1)+i,j*(g+1)+i+1,j*(g+1)+i+g+2),(j*(g+1)+i,j*(g+1)+i+g+2,j*(g+1)+i+g+1))]
        if dentro: id=[(a,c_,b) for a,b,c_ in id]
        s.add(G,N,uv,id,cel,np.array(C),0,vt,True)
        if dos: s.add(G,N,uv,[(a,c_,b) for a,b,c_ in id],cel,np.array(C)*.8,0,vt,True)
    # sombra ambiental horneada por vértice
    def horneado(s,piso=0,dist=2.6,fuerza=.8,rayos=40):
        p=np.concatenate(s.p);n=np.concatenate(s.n);c=np.concatenate(s.c).copy();no=np.concatenate(s.noao);I=np.concatenate(s.i)
        bv=BVHTree.FromPolygons([tuple(x) for x in p],[tuple(map(int,t)) for t in I]);g=(1+5**.5)/2;D=[]
        for i in range(rayos*2): z=1-(2*i+1)/(rayos*2);r=math.sqrt(1-z*z);a=2*pi*i/g;D.append((r*math.cos(a),z,r*math.sin(a)))
        D=np.array(D);cache={}
        for i in range(len(p)):
            if no[i]: continue
            key=(*np.round(p[i],3),*np.round(n[i],1))
            if key not in cache:
                o=p[i]+n[i]*.02;d=D[D@n[i]>.08];wt=d@n[i];oc=0.
                for q,w in zip(d,wt):
                    h=bv.ray_cast(Vector(o),Vector(q),dist);t=h[3] if h[0] is not None else None
                    if t is not None: oc+=w*(1-t/dist)**.6
                cache[key]=1-fuerza*min(1,oc/wt.sum())
            c[i]*=cache[key]
        s.cf=c
    def choque(s,cen,tam,ry=0): s.choques.append(dict(c=[round(float(x),2) for x in cen],t=[round(float(x),2) for x in tam],**({'ry':round(ry,3)} if ry else {})))
    def pista(s,q): s.pistas.append([[round(float(x),2) for x in p] for p in q])
    def guardar(s,ruta,nombre,hojas=False):
        p=np.concatenate(s.p).astype('f4');n=np.concatenate(s.n).astype('f4');u=np.concatenate(s.u).astype('f4');c=getattr(s,'cf',np.concatenate(s.c));c=c*(1.4 if hojas else 1);t=np.concatenate(s.t);w=np.concatenate(s.w);I=np.concatenate(s.i)
        a,b,d=p[I[:,0]],p[I[:,1]],p[I[:,2]];ok=np.linalg.norm(np.cross(b-a,d-a),axis=1)>1e-9;I=I[ok].astype('u2' if len(p)<65536 else 'u4')
        C=np.concatenate([np.clip(c,0,1),np.ones((len(p),1))],1);C=(C*65535+.5).astype('u2');K=lambda x:(np.clip(x,0,1)*255+.5).astype('u1');E=np.zeros((len(p),4),'u1');E[:,0]=K(t);F=np.zeros((len(p),4),'u1');F[:,0]=K(w)
        bufs=[(p.tobytes(),5126,'VEC3',12),(n.tobytes(),5126,'VEC3',12),(u.tobytes(),5126,'VEC2',8),(C.tobytes(),5123,'VEC4',8),(E.tobytes(),5121,'SCALAR',4),(F.tobytes(),5121,'SCALAR',4),(I.tobytes(),5123 if I.dtype==np.dtype('u2') else 5125,'SCALAR',0)];bv,ac,bl=[],[],b''
        for k,(q,ct,ty,st) in enumerate(bufs):
            bl+=b'\0'*(-len(bl)%4);v=dict(buffer=0,byteOffset=len(bl),byteLength=len(q),target=34963 if k==6 else 34962)
            if st: v['byteStride']=st
            bv.append(v);A=dict(bufferView=k,componentType=ct,type=ty,count=len(p) if k<6 else I.size)
            if k in(3,4,5):A['normalized']=True
            if k==0:A['min']=p.min(0).tolist();A['max']=p.max(0).tolist()
            ac.append(A);bl+=q
        bl+=b'\0'*(-len(bl)%4);mat=dict(name='l_or_hojas' if hojas else 'l_or',pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=.8))
        if hojas: mat.update(alphaMode='MASK',alphaCutoff=.4)
        J=dict(asset=dict(version='2.0',generator='Ruta Catracha kit'),scene=0,scenes=[dict(nodes=[0])],nodes=[dict(mesh=0,name=nombre)],meshes=[dict(name=nombre,primitives=[dict(attributes=dict(POSITION=0,NORMAL=1,TEXCOORD_0=2,COLOR_0=3,_TINTE=4,_VIENTO=5),indices=6,material=0)])],materials=[mat],bufferViews=bv,accessors=ac,buffers=[dict(byteLength=len(bl))])
        j=json.dumps(J).encode();j+=b' '*(-len(j)%4)
        open(ruta,'wb').write(struct.pack('<III',0x46546C67,2,28+len(j)+len(bl))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(bl),0x004E4942)+bl)
        r=dict(tris=int(len(I)),size=[round(float(x),2) for x in p.max(0)-p.min(0)],min=[round(float(x),2) for x in p.min(0)],foot=0,mat=mat['name'])
        if s.choques: r['choques']=s.choques
        if s.pistas: r['pistas']=s.pistas
        return r
