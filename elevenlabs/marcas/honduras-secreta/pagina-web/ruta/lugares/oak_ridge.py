# Mapa continuo de la muestra (Oak Ridge). Trazado, iglesia y rampas son de ficción. x=este, -z=norte, metros, agua en y=0.
# Uso: <bl>/python oak_ridge.py <crudos>   -> terreno_or crudo, l_mapa_or.webp y oak_ridge.json
import sys,os,json,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
crudo=sys.argv[1];OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../borrador/m3d/ruta');K=json.load(open(crudo+'/kit.json'));r=np.random.default_rng(11)
def curva(P_,paso=2.):
    P_=[np.array(p,float) for p in P_];P_=[2*P_[0]-P_[1]]+P_+[2*P_[-1]-P_[-2]];o=[]
    for a,b,c,d in zip(P_,P_[1:],P_[2:],P_[3:]):
        n=max(2,int(np.linalg.norm(c-b)/paso))
        for i in range(n): t=i/n;o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(o+[P_[-2]])
CAN=[(0,40),(0,0),(10,-60),(-8,-130),(-20,-200),(5,-270),(40,-330)];TUN=[(40,-330),(90,-385),(160,-400),(230,-370),(270,-310),(285,-250),(290,-200)]
can=curva(CAN);tun=curva(TUN)
def dp(q,L): # distancia a línea y punto más cercano
    d=np.linalg.norm(L[None]-np.asarray(q)[:,None],axis=2);return d.min(1),d.argmin(1)
def ruido(x,z,e,s=0):
    x=x/e+s*7.3;z=z/e+s*3.1;return (np.sin(x*1.7+np.sin(z*1.3+s))+np.sin(z*1.9+1.7*np.sin(x*.9))+np.sin((x+z)*1.1+s*2))/3
def costa(x): # línea de costa: al sur es mar; al este se mete la bahía
    t=np.clip((x-225)/50,0,1);t=t*t*(3-2*t);u=np.clip((-150-x)/80,0,1);return 62*(1-t)-215*t-u*70
def tierra(x,z): # metros tierra adentro (negativo = agua)
    q=np.stack([x,z],1);dc,ic=dp(q,can);dt,_=dp(q,tun);an=47+10*np.sin(can[ic][:,1]*.05)+4*np.sin(can[ic][:,1]*.13)
    e=np.minimum(np.minimum(dc-an,costa(x)-z+8*ruido(x,z,24)+13*ruido(x,z,55,7)),dt-15)+3*ruido(x,z,13);
    for cx,cz,R_ in((-118,96,15),(74,104,18),(-60,120,8),(330,40,22)): e=np.maximum(e,R_-np.hypot(x-cx,z-cz)+2.5*ruido(x,z,9)) # cayos
    return e,dt
def alto(x,z):
    e,dt=tierra(x,z);g=lambda a,b:np.clip((e-a)/(b-a),0,1)**1.4
    h=np.where(e<0,np.maximum(e*.32,-5),e*.09).clip(-5,1.1)+g(9,150)*(38+18*ruido(x,z,70,1))+g(60,280)*(34+26*ruido(x,z,120,2))
    return np.where((e>0)&(dt<60),1.0+(h-1.0)*np.clip((dt-18)/42,0,1),h)
# terreno
PASO=11;X=np.arange(-430,560,PASO);Z=np.arange(-660,150,PASO);XX,ZZ=np.meshgrid(X,Z);jx=(r.random(XX.shape)-.5)*4;jz=(r.random(XX.shape)-.5)*4;x=(XX+jx).ravel();z=(ZZ+jz).ravel();y=alto(x,z);e,_=tierra(x,z)
G=np.stack([x,y,z],1);w=len(X);I=[]
for j in range(len(Z)-1):
    for i in range(w-1):
        a=j*w+i;q=[a,a+1,a+w,a+w+1]
        if max(y[q])<-2.2: continue
        I+=[(a,a+w,a+1),(a+1,a+w,a+w+1)]
I=np.array(I);us=np.unique(I);re=-np.ones(len(G),int);re[us]=np.arange(len(us));I=re[I];G=G[us];ee=e[us]
N=np.zeros_like(G);f=np.cross(G[I[:,1]]-G[I[:,0]],G[I[:,2]]-G[I[:,0]])
for k in range(3): np.add.at(N,I[:,k],f)
N/=np.linalg.norm(N,axis=1,keepdims=True)
s=P(1);s.p=[G];s.n=[N];s.u=[G[:,[0,2]]/46.];t=np.clip((ee-2)/12,0,1)[:,None];v=.72+.2*ruido(G[:,0],G[:,2],33,3)+.18*np.clip((G[:,1]-10)/50,0,1)
s.c=[(np.array([.13,.16,.09])*(1-t)+np.array([.66,.86,.50])*t)*v[:,None]];s.t=[np.zeros(len(G))];s.w=[np.zeros(len(G))];s.i=[I]
R0=s.guardar(crudo+'/terreno_or.glb','terreno_or');R0['mat']='l_terreno'
b=bytearray(open(crudo+'/terreno_or.glb','rb').read());b=b.replace(b'"name": "l_or"',b'"name":"l_ter"');open(crudo+'/terreno_or.glb','wb').write(b);K['terreno_or']=R0;json.dump(K,open(crudo+'/kit.json','w'));print('terreno',R0['tris'])
# mapa para el agua: R profundidad (0–8 m), G arrecife, B distancia a la orilla (0–20 m)
from PIL import Image
BX=(-430,560);BZ=(-660,520);W,H=640,int(640*1180/990);gx=np.linspace(*BX,W);gz=np.linspace(*BZ,H);A,B=np.meshgrid(gx,gz);A=A.ravel();B=B.ravel();e=[];
for c in np.array_split(np.arange(len(A)),40): e.append(tierra(A[c],B[c])[0])
e=np.concatenate(e);bar=128+10*np.sin(A*.018)+18*np.sin(A*.007+1);d=(B-bar);prof=np.clip(-e*.16,0,3.2);q=np.stack([A,B],1)
dc=np.concatenate([dp(c,can)[0] for c in np.array_split(q,40)]);prof=np.where(dc<26,np.maximum(prof,3.4*(1-dc/60)),prof)
mar=np.clip((B-costa(A))/20,0,1);lag=1.1+.9*(ruido(A,B,40,4)+.4);arr=np.exp(-(d/20)**2)*(.75+.25*ruido(A,B,8,5));prof=np.where(mar>0,prof*(1-mar)+mar*np.where(d<0,np.clip(lag,.6,2.6),2+np.clip((d-12)*.12,0,6)),prof);prof=np.where(e>0,0,np.clip(prof*(1-.7*arr),0,8));par=np.clip(ruido(A,B,17,6)*1.6-.25,0,1)*mar*np.exp(-np.clip(np.abs(d+30)/70,0,3)**2)*.8
M=np.stack([prof/8,np.maximum(arr,par),np.clip(-e/20,0,1)],1);Image.fromarray((M.clip(0,1)*255).astype('uint8').reshape(H,W,3)).save(OUT+'/l_mapa_or.webp',quality=88,method=6)
# colocación
IN_={}
def pon(k,x,z,ry=0,y=0,e=1,t=None): IN_.setdefault(k,[]).append([round(float(x),2),round(float(y),2),round(float(z),2),round(float(ry),3),round(float(e),3)]+([t] if t is not None else []))
def sobre(L,s_): # punto, tangente y normal derecha a s_ metros de la línea
    q=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(L,axis=0),axis=1))]);i=min(max(int(np.searchsorted(q,s_)),1),len(L)-1);t=(L[i]-L[i-1]);t/=np.linalg.norm(t);p=L[i-1]+t*(s_-q[i-1]);return p,t,V(-t[1],t[0]),q[-1]
def rumbo(d): return math.atan2(-d[0],-d[1]) # -Z local hacia d
LAR=sobre(can,1)[3];COL=['a','b','c','d','e','f'];cas=[]
TIN=[[1,1,1],[1.12,.86,.78],[.82,.95,1.12],[1.1,1.08,.84],[.86,1.06,.84],[1.18,1.12,1.06],[.78,.8,.86]]
def lib(p,m): return all(np.hypot(*(p-q))>m for q in cas)
def casa(p,d,k,e=1,m=12.5):
    p=np.asarray(p,float)
    if not lib(p,m): return False
    cas.append(p);pon('or_casa_'+k,p[0],p[1],rumbo(d),0,e,int(r.integers(0,len(TIN))));return True
S_BAJO=118;S_VAR=196 # casa por debajo y varadero con galera
u=0
for lado in(-1,1):
    s_=14.
    while s_<LAR-8:
        p,t,n,_=sobre(can,s_);n=n*lado;off=17.5+3.2*r.random()+(4 if lado>0 and S_VAR-14<s_<S_VAR+42 else 0)
        if r.random()<.9: k=COL[u%6];u+=1;q=p+n*off;d=-n+t*(r.random()-.5)*.25;casa(q,d,k,1+.08*r.random())
        s_+=13.6+3.5*r.random()
    s_=20.
    while s_<LAR-4: # segunda y tercera fila
        p,t,n,_=sobre(can,s_);n=n*lado
        for off in(36,):
            if r.random()<.72: casa(p+n*(off+5*r.random()),-n+t*(r.random()-.5)*.8,COL[int(r.integers(0,6))],.96+.1*r.random(),13.5)
        s_+=15+5*r.random()
for a,b_,k,g in((-56,58,'d',.2),(-78,50,'a',-.1),(-98,62,'f',.1),(50,60,'b',0),(72,56,'e',.15),(96,64,'c',-.1),(118,58,'a',.1),(140,66,'d',0)): casa((a,b_),V(math.sin(g),1),k) # frente de la bahía
p,t,n,_=sobre(can,S_BAJO);cas=[c for c in cas if np.hypot(*(c-p))>14];
for k in list(IN_): IN_[k]=[q for q in IN_[k] if np.hypot(q[0]-p[0],q[2]-p[1])>14]
pon('or_casa_c',p[0],p[1],rumbo(-t),0,1.18,0);cas.append(p)
for sg in(-1,1): q=p+n*sg*11.5;pon('muelle',q[0],q[1],rumbo(n),0,1.0);
p,t,n,_=sobre(can,S_VAR);q=p+n*7;pon('muelle_rampa',q[0],q[1],rumbo(t));q2=q+t*(5.5+3.2+7);pon('galera',q2[0],q2[1],rumbo(t))
# muelles, lanchas, ropa, pilotes frente a las casas del canal
def cerca_ruta(p): return min(np.hypot(*(p-c)) for c in can)
for c in list(cas):
    dc,i=dp([c],can);dc=dc[0];
    if dc<9 or dc>27: continue
    v=can[i[0]]-c;v/=np.linalg.norm(v);lat=V(-v[1],v[0]);g=r.random();base=c+v*5.9
    if dc>17.2:
        for h in range(1): pon('muelle',*(c+v*(6.6+3.2)+lat*(.4)),rumbo(v),-.05)
    q=c+v*(9.6)+lat*(2.6 if g<.5 else -2.6)
    if cerca_ruta(q)>5.2: pon(['lancha','lancha_b','cayuco'][int(r.integers(0,3))],q[0],q[1],rumbo(v)+(r.random()-.5)*.25+(pi if r.random()<.4 else 0))
    if r.random()<.45: q=c+lat*8.6+v*(1+2*r.random());pon('tendedero',q[0],q[1],rumbo(lat)+pi/2*(1 if r.random()<.7 else .6),-.6)
    if r.random()<.5: q=c+v*9.4+lat*5.6*(1 if r.random()<.5 else -1);pon('pilotes',q[0],q[1],r.random()*6)
IGL=V(-62,-222);cas2=[c for c in cas if np.hypot(*(c-IGL))<15]
for k in list(IN_): IN_[k]=[q for q in IN_[k] if np.hypot(q[0]-IGL[0],q[2]-IGL[1])>13]
pon('iglesia',*IGL,rumbo(V(1,.25)))
for i in range(4): q=IGL+V(12.5+7.9*i,3.3+1.9*i);pon('muelle',q[0],q[1],rumbo(V(1,.25))) if cerca_ruta(q)>10 else 0
for a,b_,g in((-34,66,.5),(30,74,-.7),(108,86,1.4),(-86,78,1.9),(316,-60,.3)): pon('barco_pesca',a,b_,g)
for a,b_,g in((-10,88,.4),(44,92,2.),(150,96,1.),(-60,84,2.6),(262,-120,.8),(322,-150,.2)): pon('lancha' if r.random()<.5 else 'cayuco',a,b_,g)
# túnel de mangle
LT=sobre(tun,1)[3];s_=26.
while s_<LT-24: p,t,n,_=sobre(tun,s_);pon('tunel_mangle',p[0],p[1],rumbo(t)+(pi if r.random()<.5 else 0));s_+=10.6
TSAL=[26.,round(LT-24,1)]
# mangle de orilla, palmas y árboles
cc=np.array(cas);cy=np.stack(np.meshgrid(np.arange(-300,420,6.6),np.arange(-440,125,6.6)),-1).reshape(-1,2)+(r.random((144*110 if 0 else len(np.arange(-300,420,6.6))*len(np.arange(-440,125,6.6)),2))-.5)*3.6
e,dt=tierra(cy[:,0],cy[:,1]);dd=np.array([np.hypot(*(cc-q).T).min() for q in cy]);dcan,_=dp(cy,can);m=(((e>-2.2)&(e<4))|((dt<20)&(e<4)))&(dd>9)&(dt>14)&(dcan>15)
for q in cy[m][:]: pon('mangle',q[0],q[1],r.random()*6.28,-.1,.95+.6*r.random())
# islotes de mangle entre casas, para romper filas
for q in cy[(e<-2.2)&(dt>14)&(dcan>25)&(dcan<48)&(cy[:,1]<20)]:
    if np.hypot(*(np.array(cas)-q).T).min()>9.8 and r.random()<.3: pon('mangle',q[0],q[1],r.random()*6.28,-.25,.6+.35*r.random())
m=(e>4)&(e<16)&(dt>14)&(r.random(len(e))<.13)
for q in cy[m]: pon('palma_a' if r.random()<.6 else 'palma_b',q[0],q[1],r.random()*6.28,float(alto(q[:1],q[1:])[0])-.1,.95+.4*r.random())
g2=np.stack(np.meshgrid(np.arange(-420,540,16.),np.arange(-640,130,16.)),-1).reshape(-1,2);g2=g2+(r.random(g2.shape)-.5)*6;e2,d2=tierra(g2[:,0],g2[:,1]);y2=alto(g2[:,0],g2[:,1])
m=(e2>7)&(d2>17)&((e2<90)|((e2<190)&(r.random(len(e2))<.8)))
for q,yy in zip(g2[m],y2[m]): pon('monte',q[0],q[1],r.random()*6.28,float(yy)-.4,1.1+.45*r.random())
m=(e>3)&(e<12)&(dt>14)&(r.random(len(e))<.06)
for q in cy[m]: pon('almendro',q[0],q[1],r.random()*6.28,float(alto(q[:1],q[1:])[0])-.2,.8+.4*r.random())
pon('terreno_or',0,0)
for k in('mangle','palma_a','palma_b','almendro','lancha','cayuco'): IN_[k]=[q for q in IN_[k] if not(q[2]>-203 and abs(q[0]-(290+(q[2]+200)*.07))<34 and q[2]<-30)] # boca del túnel abierta al mar
# recorrido
def ru(L,y): return [[round(float(a),1),round(float(b_),1) if not hasattr(y,'__len__') else round(float(y[i]),1),round(float(c),1)] for i,(a,b_,c) in enumerate([(p[0],y if not hasattr(y,'__len__') else 0,p[1]) for p in L])]
vu=[(280,18,-20),(200,32,20),(110,34,-40),(40,30,-120),(-10,26,-200),(-60,28,-230),(-110,26,-160),(-120,20,-60),(-90,12,40),(-40,8,110),(20,4,150),(40,0,170)]
cv=curva([(a,c) for a,_,c in vu],4.);nv=[]
for a,b_,c in vu: # el vuelo siempre pasa por encima del monte
    d_=np.hypot(*(cv-np.array([a,c])).T)<38;nv.append((a,round(max(b_,float(alto(cv[d_][:,0],cv[d_][:,1]).max())+15),1),c))
vu=nv;print('vuelo',vu)
J=dict(lugar='Oak Ridge, Roatán (inspirado; trazado de ficción)',unidades='metros; x este, -z norte, y arriba; agua en y=0; frente de cada pieza hacia -z local; instancia = [x,y,z,giroY,escala,indiceTinte?]',
 limites=dict(x=BX,z=BZ),
 recorrido=dict(velocidad=18,duracion_s=95,momentos=[
  dict(id='llegada',modo='camara',camara=[[-190,62,250],[-90,48,170],[-22,20,100],[0,6.5,56]],mira=[[0,6,-120],[0,4,-90],[0,2,-30],[0,1.4,30]],seg=6,voz='lug_m1_llegada'),
  dict(id='canales',modo='surf',linea=ru([p for p in CAN],0),ancho=11,voz=['lug_m1_canales','lug_m1_familias'],hitos=[dict(tipo='casa_por_debajo',s=S_BAJO,alto_libre=3.2),dict(tipo='varadero',lado=7,s=S_VAR-5,y0=-.45,y1=2.5),dict(tipo='techo_galera',lado=7,s=S_VAR+8.7,y0=2.2,y1=5.2),dict(tipo='salto',s=S_VAR+22.7)]),
  dict(id='manglar',modo='surf',linea=ru([p for p in TUN],0),ancho=3.6,techo=5.2,tunel_s=TSAL,voz='lug_m1_manglar',luz=.32),
  dict(id='vuelo',modo='vuelo',ola=[298,0,-100],linea=[[290,0,-200],[298,1,-110],*[list(v_) for v_ in vu]],ancho=40,alto=[1.5,46],voz='lug_m1_vuelo'),
  dict(id='bahia',modo='surf',linea=[[40,0,170],[60,0,200],[120,0,260],[200,0,330],[300,0,480]],ancho=45,chatarra=[75,0,232],tiburon=[205,0,338],voz='lug_m1_bahia')]),
 tintes=TIN,instancias=IN_,
  lod={'muelle':dict(lejos='muelle_lod',m=32,oculta=240),'lancha':dict(lejos='lancha_lod',m=30,oculta=200),'lancha_b':dict(lejos='lancha_b_lod',m=30,oculta=200),**{'or_casa_'+k:dict(lejos='or_casa_'+k+'_lod',m=34) for k in COL},'mangle':dict(lejos='mangle_lod',m=34,oculta=430),'monte':dict(lejos='monte_lod',m=40,oculta=500,oculta_surf=260),'almendro':dict(oculta=230),'palma_a':dict(lejos='palma_lod',m=45),'palma_b':dict(lejos='palma_lod',m=45),**{k:dict(oculta=m_) for k,m_ in dict(cayuco=80,tendedero=100,pilotes=70,tunel_mangle=170).items()}},
 choques={k:v_['choques'] for k,v_ in K.items() if 'choques' in v_ and not k.endswith('_lod')},pistas={k:v_['pistas'] for k,v_ in K.items() if 'pistas' in v_ and not k.endswith('_lod')},
 nota_choques='choques: cajas {c:centro,t:tamaño,ry} en coordenadas de la pieza; pistas: rectángulos inclinados [4 puntos] donde se puede deslizar (muelles, varadero, techos). Aplicar giroY y escala de la instancia.',
 luz=dict(sol=[-.66,.40,-.42],sol_color='#ffd9a0',sol_fuerza=5.2,cielo='#c4d6e2',rebote='#5b5a44',ambiente=1.5,exposicion=1.0,tono='ACESFilmic',niebla='#c9cdc6',niebla_desde=70,niebla_hasta=620,niebla_final_desde=140,niebla_final_hasta=1100,manglar=dict(niebla='#5d7058',desde=6,hasta=95,ambiente=2.0,rayo='#ffe9b8')),
 agua=dict(mapa='l_mapa_or.webp',mapa_canales='R profundidad 0–8 m, G arrecife, B distancia a la orilla 0–20 m',canal='#1f3a33',laguna='#2f8f8a',arrecife='#6d7a4e',hondo='#0f3f58',manglar='#20261a',espuma_arrecife=[128]),
 texturas=dict(atlas='l_atlas_or.webp',atlas_movil='l_atlas_or_s.webp',relieve='l_atlas_or_n.webp',monte='l_dosel.webp',fondo='l_fondo.webp',arena='l_arena.webp',tablas='l_tablas.webp',cielo='l_cielo_or.webp',colinas='l_colinas_or.webp'),
 nota_materiales='Hojas (l_or_hojas) y terreno (l_terreno): usar MeshLambertMaterial, sin brillo; con Standard las copas se ven tostadas a contraluz y gastan más. Madera y lámina (l_or): Standard, roughness 0.72. Un solo material por nombre para todo el pueblo: las texturas son compartidas.',
 atributos=dict(_TINTE='máscara 0–1: color *= mix(vec3(1), tinteInstancia, _tinte)',_VIENTO='0–1: cuánto mece el viento a ese vértice'),
 vida=[dict(tipo='pelicano',en=[14,2.2,-48],accion='levanta vuelo al acercarse'),dict(tipo='garza',en=[96,.4,-376],accion='levanta vuelo'),dict(tipo='garza',en=[214,.4,-384],accion='quieta'),dict(tipo='gente_a',en='corredores de or_casa_*',accion='saluda'),dict(tipo='pescador',en=[-14,0,-168],accion='rema en cayuco'),dict(tipo='tortuga',en=[-70,-1.5,112],accion='nada en el arrecife'),dict(tipo='delfin',en=[95,0,240],accion='salta junto al jugador'),dict(tipo='humo',en=[[-38,7,-96],[44,7,-150]],accion='humo de cocina fino')],
 rayos=[[round(float(v),2) for v in (*(lambda q:(q[0][0]+q[2][0]*o,6.2,q[0][1]+q[2][1]*o))(sobre(tun,s_)),1.1+.8*abs(o))] for s_,o in ((48,.8),(62,-1.1),(95,.4),(118,-.6),(126,1.2),(165,-1.),(200,.7),(214,-.3),(250,1.),(290,-.8),(318,.5))],nota_rayos='[x,y del dosel,z,ancho]: haces de luz que bajan al agua, aditivos y muy suaves',
 descubre=dict(m1_canales=[-40,0,-222]))
json.dump(J,open(OUT+'/oak_ridge.json','w'),ensure_ascii=False,separators=(',',':'));print({k:len(v_) for k,v_ in IN_.items()},os.path.getsize(OUT+'/oak_ridge.json')//1024,'KB')
