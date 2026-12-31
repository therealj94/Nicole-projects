"""Lugares del circuito hechos por Carrera con el método de Modelos: selva, puente y suelos nuevos. python3 lugares.py carpeta_hojas carpeta_salida recortes_actual.json"""
import sys,json,os,numpy as np,cv2
SAL=sys.argv[2]+'/';REC=sys.argv[3]
src=open('prepara.py').read();exec(src[:src.index("s=L('suelos')")]);S=SAL;os.makedirs(S,exist_ok=True)
s2=open('prepara2.py').read();exec(s2[s2.index('def hoja('):s2.index("hoja('merc'")])
at=json.load(open(REC));w0=w
def verde(A,C,cel): # quita el morado que el fondo deja entre las hojas; no toca piedra ni agua
    for k in cel:
        r,q=divmod(k,4);z=A[r*C:(r+1)*C,q*C:(q+1)*C];B,G,R=z[...,0],z[...,1],z[...,2];p=np.clip((B-.72*G)/(.22*G+4),0,1);z[...,2]=R*(1-p)+np.minimum(R,G*.98)*p;z[...,0]=np.minimum(B,G*(.74 if k!=5 else .86))
def orla(A,C,k): # orilla de hojas dispareja para que el muro de monte no termine en un corte recto
    r,q=divmod(k,4);z=A[r*C:(r+1)*C,q*C:(q+1)*C];R=np.random.RandomState(3);m=np.zeros((C,C),np.float32)
    n=sum(cv2.resize(R.rand(g,g).astype(np.float32),(C,C),interpolation=cv2.INTER_CUBIC)*p for g,p in((9,.45),(24,.35),(60,.2)))
    xs=np.where(z[...,3].max(0)>110)[0];x=np.arange(C);d=np.minimum(x-xs.min(),xs.max()-x)/C;z[...,3]*=np.clip((d[None]-(n-.28)*.30)*60,0,1)
def palma(A,C): # hojas de palma menos secas: el naranja pasa a verde, el tronco no se toca
    z=A[:int(C*.80),:3*C];B,G,R=z[...,0],z[...,1],z[...,2];p=np.clip((G-1.22*B)/(.10*G+6),0,1)*np.clip((R-.86*G)/(.16*G+4),0,1);l=.3*R+.59*G+.11*B;z[...,2]=R*(1-p)+(G*.80+.04*R)*p;z[...,1]=G*(1-p)+(l*1.02)*p
def w(n,i,q=82):
    if n=='selva':orla(i,768,6);verde(i,768,range(8));i[...,:3]=255*np.clip(i[...,:3]/255*1.04,0,1)**.92
    if n=='playa':verde(i,768,(0,1,2,3,10));palma(i,768)
    if n=='playa':i[...,:3]=255*np.clip(i[...,:3]/255*1.04,0,1)**.90
    if n=='calle':verde(i,768,(8,))
    w0(n,i,q)
hoja('selva','selva',False,'arbolon arbolalto helechon rama helecho hojota espesura heliconias estela piedras tronco cascada'.split(),768)
hoja('playa','playa',False,'cocoladea cocorecto cocotres uvaplaya palafito champa cayuco parasol cangrejo rocas cocos deriva'.split(),768)
hoja('calle','calle',False,'iglesia farola tapia fuente geranio agave carretilla gallina muralla balcon farolpared barriles'.split(),768)
json.dump(at,open(S+'recortes.json','w'))
s=L('suelos2');h=s.shape[0]//2;c=lambda a,b:s[a*h+14:a*h+h-14,b*h+14:b*h+h-14]
for n,i,f in(('lodo',c(0,0),2.2),('arena',c(0,1),1.7),('roca',c(1,1),2.4)):
    o=sin_costura(i,1024);w('s_'+n,o,82);w('s_'+n+'_n',normal(o,f,512),80)
# tablas: de rendija a rendija, para que repita sin costura a lo largo
t=c(1,0);g=t.mean((1,2));g=np.convolve(g,np.ones(9)/9,'same');H_=len(g);a=int(np.argmin(g[int(.05*H_):int(.17*H_)])+.05*H_);b=int(np.argmin(g[int(.82*H_):int(.93*H_)])+.82*H_);print('tablas',a,b,H_);t=rs(t[a:b],1024,768);w('s_tabla',t,82);w('s_tabla_n',rs(normal(cv2.resize(t,(1024,1024)),2.4,512),512,384),80)
