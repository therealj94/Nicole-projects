# Piezas de Oak Ridge. Uso: <bl>/python piezas.py <carpeta_salida> [id…]
import sys,os,json,math,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
MAD='#cfc8bd';MOSC='#8f877c';BL='#f1ede2'
def pil(s,x,z,top,r=.14,seg=7,cruz=None,c='#ffffff',f=-2.6): # pilote con marca de marea a la altura del agua
    dx,dz=(s.r.random(2)-.5)*.08;s.tubo([(x+dx,f,z+dz),(x+dx*.6,-.35,z+dz*.6),(x,1.75,z),(x,max(top,1.8),z)],[r*1.12,r*1.08,r,r*.96],seg,'pilote',[col(c)*.45,col(c)*.7,col(c),col(c)],v=[0,.02,.9,1.],tapa=(0,1))
def lamina_techo(s,a,b,c,d,ox=.35,ancho=1.05,lod=False,tono=(1,1,1),tint=0): # hojas largas de zinc, de alero (a-b) a cumbrera (d-c); d=c si es triángulo
    P_=[np.asarray(p,float) for p in(a,b,c,d)];a,b,c,d=P_
    if np.linalg.norm(c-d)<1e-6: P_=P_[:3]
    n=np.cross(b-a,c-a);n/=np.linalg.norm(n);U=(b-a)/np.linalg.norm(b-a);W=np.cross(n,U);L=np.array([[(p-a).dot(U),(p-a).dot(W)] for p in P_]);x0,x1=L[:,0].min(),L[:,0].max();h=L[:,1].max();nu=max(1,round((x1-x0)/(ancho*(2 if lod else 1))));nv=max(1,round(h/(4.5 if lod else 2.4)));w=(x1-x0)/nu;mh=h/nv;ox_=s.r.random()<ox;k=1.
    def clip(P,ax,v,sg):
        o=[]
        for p,q in zip(P,P[1:]+P[:1]):
            da,db=sg*(p[ax]-v),sg*(q[ax]-v)
            if da>=-1e-9:o.append(p)
            if da*db<-1e-15:o.append(p+(q-p)*(da/(da-db)))
        return o
    for i in range(nu):
        if s.r.random()<.55: ox_=s.r.random()<ox
        k=.93+.12*s.r.random();fl=s.r.random()<.5
        for j in range(nv):
            q=[p.copy() for p in L]
            for ax,v,sg in((0,x0+i*w,1),(0,x0+(i+1)*w,-1),(1,j*mh,1),(1,(j+1)*mh,-1)):
                q=clip(q,ax,v,sg)
                if len(q)<3: break
            if len(q)<3: continue
            q=np.array(q);uv=np.stack([(q[:,0]-x0-i*w)/w,(q[:,1]-j*mh)/mh],1)
            if fl: uv[:,0]=1-uv[:,0]
            if j%2: uv[:,1]=1-uv[:,1]
            s.add(a+q[:,:1]*U+q[:,1:]*W,np.tile(n,(len(q),1)),uv,[(0,e,e+1) for e in range(1,len(q)-1)],'oxido' if ox_ else 'zinc',np.array(tono)*k*(np.array([1.0,.88,.80]) if ox_ else 1),tint)
    if not lod: s.quad([p-n*.03 for p in P_[::-1]],'tabla','#6f675d') if len(P_)==4 else s.add([p-n*.03 for p in P_[::-1]],[-n]*3,[(0,0),(1,0),(.5,1)],[(0,1,2)],'tabla','#6f675d')
def baranda(s,a,b,y,h=.95,c=BL,paso=.24,lod=False):
    a,b=np.asarray(a,float),np.asarray(b,float);L=np.linalg.norm(b-a);u=V(0,1,0)
    s.viga(a+u*(y+h),b+u*(y+h),(.09,.06),'liso',c)
    if lod: return
    s.viga(a+u*(y+.14),b+u*(y+.14),(.06,.06),'liso',c)
    k=int(L/paso);ry=math.atan2((b-a)[0],(b-a)[2])
    for i in range(1,k):
        if s.r.random()<.04: continue
        p=a+(b-a)*i/k
        with s.push(p+u*(y+.14+(h-.14)/2),ry): s.caja((0,0,0),(.035,h-.14,.035),'liso',c,caras='xXzZ')
def hueco(s,x,y,w,h,z,cel,c='#ffffff',mar=BL,post=None,lod=False): # ventana o puerta sobre pared que mira a -Z
    s.quad([(x+w/2,y-h/2,z-.03),(x-w/2,y-h/2,z-.03),(x-w/2,y+h/2,z-.03),(x+w/2,y+h/2,z-.03)],cel if cel=='puerta' else 'v%d'%(int(abs(x*1.9+y*2.3+z*3.1+w*7))%4),c) # sin azar: de lejos y de cerca es la misma ventana
    if lod:
        if post:
            s.quad([(x+w/2+.13,y-h/2-.07,z-.015),(x-w/2-.13,y-h/2-.07,z-.015),(x-w/2-.13,y+h/2+.1,z-.015),(x+w/2+.13,y+h/2+.1,z-.015)],'liso',mar)
            for dx in(-1,1): cx=x+dx*(w/2+.09+w*.25);X=w*.25;s.quad([(cx+X,y-h/2,z-.05),(cx-X,y-h/2,z-.05),(cx-X,y+h/2,z-.05),(cx+X,y+h/2,z-.05)],'postigo',post)
        return
    for dx in(-1,1): s.caja((x+dx*(w/2+.03),y,z-.05),(.1,h+.1,.1),'liso',mar)
    s.caja((x,y+h/2+.05,z-.07),(w+.28,.11,.15),'liso',mar)
    if cel!='puerta': s.caja((x,y-h/2-.04,z-.08),(w+.24,.07,.18),'liso',mar)
    if post:
        for dx in(-1,1):
            cx=x+dx*(w/2+.09+w*.25)
            u0,u1=(0,1) if dx<0 else (1,0);X=w*.25
            s.quad([(cx+X,y-h/2,z-.07),(cx-X,y-h/2,z-.07),(cx-X,y+h/2,z-.07),(cx+X,y+h/2,z-.07)],'postigo',post,[(u0,0),(u1,0),(u1,1),(u0,1)])
            s.caja((cx,y,z-.03),(X*2,h,.05),'liso',post,caras='xXyY')
def pared(s,w,h,z,color,cel,lod,gab=0,ab=(),mar=BL,post=None): # pared frontal local (mira a -Z) de ancho w; gab=alto de hastial
    pol=[(w/2,0,z),(-w/2,0,z),(-w/2,h,z)]+([(0,h+gab,z)] if gab else [])+[(w/2,h,z)]
    s.cara(pol,cel,1.55 if not lod else 2.2,color,tint=1,jit=.03)
    for a in ab: hueco(s,*a[:4],z,a[4],mar=mar,post=post if a[4]=='ventana' and len(a)>5 else None,lod=lod)
def casa(s,lod=False,w=9,d=7,H=2.75,h=2.75,color='#9cc4b4',peel=.35,techo='x',ox=.35,cor=2.2,corl=0,pisos=1,post='#f0ece0',mar=BL,tono=(1,1,1),pend=.5,extras=()):
    """w=frente, d=fondo, H=alto libre bajo el piso, techo 'x' = cumbrera paralela al agua, 'z' = hastial al agua"""
    cel=lambda r:'lap2' if r.random()<peel else 'lap'
    color=np.minimum((col(color)*.80+.15)*1.38,1.2)
    Y=H+.32;zt=-d/2;zc=zt-cor;xl=-w/2-corl;ht=h*pisos+(.25 if pisos>1 else 0)
    # pilotes: pasillo central libre de 5 m para pasar por debajo
    xs=[xl+.25,-2.6,2.6,w/2-.25] if w+corl>7.5 else [xl+.25,w/2-.25];zs=np.linspace(zc+.25,d/2-.25,4 if not lod else 3)
    for x in xs:
        for z in zs:
            if lod: s.caja((x,H/2-.6,z),(.24,H+1.2,.24),'pilote',caras='xXzZ',m=4)
            else: pil(s,x,z,H+.05,.15+.03*s.r.random())
            s.choque((x,H/2-.5,z),(.4,H+1,.4))
    X0,X1=xl-.1,w/2+.1;Z0,Z1=zc-.12,d/2+.1;xm=(X0+X1)/2;zm=(Z0+Z1)/2
    if not lod:
        for x in xs: s.caja((x,H+.02,zm),(.2,.26,Z1-Z0-.1),'tabla',MOSC)
        for z in np.arange(Z0+.5,Z1,1.5): s.caja((xm,H+.2,z),(X1-X0-.05,.12,.09),'tabla',MOSC,caras='yzZxX')
        for x in(xs[0],xs[-1]): # riostras en cruz
            s.viga((x,.7,zs[1]),(x,H-.15,zs[2]),(.07,.14),'tabla',MOSC);s.viga((x+.09,.7,zs[2]),(x+.09,H-.15,zs[1]),(.07,.14),'tabla',MOSC)
    s.cara([(X0,Y-.06,Z0),(X1,Y-.06,Z0),(X1,Y-.06,Z1),(X0,Y-.06,Z1)],'tabla',2.4,'#5b544b') # panza
    s.cara([(X1,Y,Z0),(X0,Y,Z0),(X0,Y,zt+.05),(X1,Y,zt+.05)],'tabla',1.6 if not lod else 3,MAD,jit=.06,gira=True)
    if corl: s.cara([(-w/2+.05,Y,zt),(X0,Y,zt),(X0,Y,Z1),(-w/2+.05,Y,Z1)],'tabla',1.6 if not lod else 3,MAD,jit=.06)
    for a,b in(((X0,Z0),(X1,Z0)),((X0,Z1),(X1,Z1)),((X0,Z0),(X0,Z1)),((X1,Z0),(X1,Z1))): s.viga((a[0],Y-.1,a[1]),(b[0],Y-.1,b[1]),(.06,.24),'tabla','#b9b0a3')
    s.choque((xm,Y-.15,zm),(X1-X0,.4,Z1-Z0));s.choque((0,Y+ht/2,0),(w,ht,d))
    # paredes
    y1=Y+.55*h;n=max(2,round(w/2.7));xv=np.linspace(-w/2+1.25,w/2-1.25,n);pu=int(s.r.integers(0,n))
    A=[(x,Y+1.07,.95,2.1,'puerta') if i==pu else (x,Y+1.55,1.0,1.35,'ventana',1) for i,x in enumerate(xv)]
    if pisos>1: A+=[(x,Y+h+.25+1.45,1.0,1.35,'ventana',1) for x in xv]
    gx=pend*w/2 if techo=='z' else 0;gz=pend*d/2 if techo=='x' else 0
    with s.push((0,0,0)):
        kw=dict(mar=mar,post=post)
        def P4(W,z,ab,g):
            with s.push((0,Y,0)): pared(s,W,ht,z,color,cel,lod,g,[(a[0],a[1]-Y,*a[2:]) for a in ab],**kw)
        P4(w,zt,A,gx)
        with s.push(ry=pi): P4(w,zt,[(x,Y+1.55,1.0,1.35,'ventana') for x in xv[::2]],gx)
        sv=[(x,Y+1.55+k*(h+.2),1.0,1.35,'ventana',1) for x in(-d/4,d/4) for k in range(pisos)]
        with s.push(ry=pi/2): P4(d,-w/2,sv,gz)
        with s.push(ry=-pi/2): P4(d,-w/2,sv,gz)
    if not lod:
        for sx in(-1,1):
            for sz in(-1,1): s.caja((sx*(w/2+.01),Y+ht/2,sz*(d/2+.01)),(.16,ht,.16),'liso',mar)
        if pisos>1: s.caja((0,Y+h+.1,zt-.02),(w+.1,.2,.1),'liso',mar);
    # techo principal
    o=.55;yt=Y+ht;e=.1
    if techo=='h':
        k=pend;y0=yt-k*o;g=(w-d)/2;yc=yt+k*d/2;A,B=w/2+o,d/2+o;E=[(A,y0+e,-B),(-A,y0+e,-B),(-A,y0+e,B),(A,y0+e,B)];C=[(g,yc+e,0),(-g,yc+e,0)]
        for q in([E[0],E[1],C[1],C[0]],[E[2],E[3],C[0],C[1]]): lamina_techo(s,*q,ox=ox,lod=lod,tono=tono);s.pista(q)
        for q in([E[1],E[2],C[1]],[E[3],E[0],C[0]]): lamina_techo(s,*q,q[2],ox=ox,lod=lod,tono=tono)
        for q,m_ in((E[0],C[0]),(E[3],C[0]),(E[1],C[1]),(E[2],C[1])): s.viga(q,m_,(.22,.06),'liso',np.array(tono)*.75)
        s.viga(C[0],C[1],(.3,.07),'liso',np.array(tono)*.75)
        if lod: s.quad([(p[0],p[1]-.05,p[2]) for p in E[::-1]][::1],'tabla','#6f675d')
        else:
            for p,q in zip(E,E[1:]+E[:1]): s.viga((p[0],y0-.02,p[2]),(q[0],y0-.02,q[2]),(.05,.17),'liso',mar)
    elif techo=='x':
        k=pend;y0=yt-k*o;yc=yt+k*d/2;L=w/2+o
        for sg in(-1,1):
            q=[(sg*-1*L*-1*-1 if 0 else (L if sg<0 else -L),y0+e,sg*(d/2+o)),((-L if sg<0 else L),y0+e,sg*(d/2+o)),((-L if sg<0 else L),yc+e,0),((L if sg<0 else -L),yc+e,0)]
            lamina_techo(s,*q,ox=ox,lod=lod,tono=tono);s.pista(q)
            if lod: s.quad([(q[3][0],q[3][1]-.04,0),(q[2][0],q[2][1]-.04,0),(q[1][0],q[1][1]-.04,q[1][2]),(q[0][0],q[0][1]-.04,q[0][2])],'tabla','#6f675d')
            for x in(-L,L): s.viga((x,y0,sg*(d/2+o)),(x,yc,0),(.05,.2),'liso',mar)
            if not lod: s.caja((0,y0-.02,sg*(d/2+o-.02)),(2*L,.17,.05),'liso',mar)
        s.caja((0,yc+e+.02,0),(2*L+.04,.05,.36),'zinc',np.array(tono)*.75,m=2.2)
    else:
        k=pend;y0=yt-k*o;yc=yt+k*w/2;L=d/2+o
        for sg in(-1,1):
            q=[(sg*(w/2+o),y0+e,L*sg),(sg*(w/2+o),y0+e,-L*sg),(0,yc+e,-L*sg),(0,yc+e,L*sg)]
            lamina_techo(s,*q,ox=ox,lod=lod,tono=tono);s.pista(q)
            if lod: s.quad([(q[3][0],q[3][1]-.04,q[3][2]),(q[2][0],q[2][1]-.04,q[2][2]),(q[1][0],q[1][1]-.04,q[1][2]),(q[0][0],q[0][1]-.04,q[0][2])],'tabla','#6f675d')
            for z in(-L,L): s.viga((sg*(w/2+o),y0,z),(0,yc,z),(.05,.2),'liso',mar)
        s.caja((0,yc+e+.02,0),(.36,.05,2*L+.04),'zinc',np.array(tono)*.75,m=2.2)
    # corredor con techo propio
    ya=Y+h-.12;yb=ya-.55;zp=zc+.06;n=max(3,round((X1-X0)/2.6));px=np.linspace(X0+.12,X1-.12,n+1)
    for lev in range(pisos if 'balcon' in extras else 1):
        yy=Y+lev*(h+.25)
        if lev: s.caja((xm,yy-.1,(zc+zt)/2),(X1-X0,.16,cor),'tabla',MAD)
        for x in px:
            al=ya-Y-.4 if lev==(pisos-1 if 'balcon' in extras else 0) else h+.2
            s.caja((x,yy+al/2,zp),(.12,al,.12),'liso',mar,caras='xXzZ')
        g=n//2
        for i in range(n):
            if lev or i!=g or 'pasarela' in extras: baranda(s,(px[i],0,zp),(px[i+1],0,zp),yy,c=mar,lod=lod)
        for x in(px[0],px[-1]):
            if 'pasarela' not in extras: baranda(s,(x,0,zp),(x,0,zt),yy,c=mar,lod=lod,paso=.3)
    dy=(pisos-1)*(h+.25) if 'balcon' in extras else 0
    if 1:
        yh=ya+dy+(.0);q=[(X1+.3,yb+dy,zp-.45),(X0-.3,yb+dy,zp-.45),(X0-.3,yh+.1,zt),(X1+.3,yh+.1,zt)]
        lamina_techo(s,*q,ox=min(.9,ox+.25),lod=lod,tono=tono);s.pista(q)
        s.caja((xm,yb+dy-.06,zp-.02),(X1-X0,.14,.1),'liso',mar)
        if lod: s.quad([(q[3][0],q[3][1]-.04,q[3][2]),(q[2][0],q[2][1]-.04,q[2][2]),(q[1][0],q[1][1]-.04,q[1][2]),(q[0][0],q[0][1]-.04,q[0][2])],'tabla','#6f675d')
    if corl:
        q=[(X0-.45,yb,-d/2),(X0-.45,yb,d/2+.3),(-w/2,ya+.1,d/2+.3),(-w/2,ya+.1,-d/2)];q=[q[1],q[0],q[3],q[2]] if np.cross(np.subtract(q[1],q[0]),np.subtract(q[2],q[0]))[1]<0 else q
        lamina_techo(s,*q,ox=.7,lod=lod,tono=tono)
        for z in np.linspace(-d/2+1,d/2-.2,3): s.caja((X0+.12,Y+(yb-Y)/2,z),(.12,yb-Y,.12),'liso',mar)
        if not lod: baranda(s,(X0+.12,0,-d/2),(X0+.12,0,d/2),Y,c=mar)
    if lod: return
    # vida: cosas reales de casa isleña
    if 'tanque' in extras: s.torno([(0,0),(.55,0),(.58,.1),(.55,.45),(.58,.5),(.55,.95),(.45,1.12),(.18,1.2),(.18,1.28),(0,1.28)],(w/2-.9,Y+.0,zt-.75),12,'liso','#33383c')
    if 'boyas' in extras:
        for i in range(7): s.bola((-w/2+.35+(i%4)*.24,Y+1.9-.32*(i//4)-.1*s.r.random(),zt-.14),.12,7,5,'liso',['#d9622b','#e8e2d2','#2f7fa0','#e0b030'][int(s.r.integers(0,4))])
    if 'banca' in extras:
        x=xm+1.7 if xm+1.7<w/2-1 else xm;s.caja((x,Y+.45,zt-.35),(1.6,.06,.42),'tabla',MAD);s.caja((x,Y+.8,zt-.14),(1.6,.35,.05),'tabla',MAD)
        for a in(-.7,.7): s.caja((x+a,Y+.22,zt-.35),(.07,.44,.38),'tabla',MAD)
    if 'macetas' in extras:
        for i in range(5):
            x=X0+.4+i*.42;q=['#d8452f','#e9c23a','#2f8f9e','#e8e4d6','#5a9a4a'][(i*2+int(w*2))%5];h_=.2+.1*(i%2);s.torno([(.12,0),(.12,h_),(.105,h_)],(x,Y,zp+.24),7,'liso',q)
            for t in range(6): a=t*1.05+i;l_=.16+.09*((t+i)%3);s.tubo([(x,Y+h_,zp+.24),(x+l_*.6*math.cos(a),Y+h_+.26,zp+.24+l_*.6*math.sin(a)),(x+l_*1.3*math.cos(a),Y+h_+.24+.06*(t%2),zp+.24+l_*1.3*math.sin(a))],[.012,.045,.004],3,'liso','#4f8a3a' if t%2 else '#6da045',viento=[0,.05,.1])
            if i%2==0: s.bola((x,Y+h_+.36,zp+.24),.05,5,3,'liso','#e0457a' if i else '#f0b02a')
    if 'mecedora' in extras: # mecedora de madera
        with s.push((X0+1.5 if 'banca' in extras else xm+1.6,Y,zt-.85),ry=.5):
            c_='#c9573c' if w<9 else '#3f8f8a'
            for x in(-.27,.27):
                s.tubo([(x,.12,-.5),(x,.03,-.2),(x,.03,.2),(x,.14,.55)],.025,4,'liso',c_);s.caja((x,.36,-.24),(.05,.68,.05),'liso',c_);s.viga((x,.06,.2),(x,1.15,.42),(.05,.05),'liso',c_);s.caja((x,.68,0),(.07,.04,.6),'liso',c_)
            for i in range(5): s.caja((0,.42,-.22+i*.11),(.54,.025,.085),'liso',c_);s.viga((-.2+i*.1,.5,.29),(-.2+i*.1,1.1,.41),(.06,.02),'liso',c_)
            s.viga((-.28,1.12,.41),(.28,1.12,.41),(.05,.09),'liso',c_)
    if 'silla' in extras:
        for q,x in(('#e8e4da',xm+.9),('#e0b73c',xm+2.0)):
            with s.push((x,Y,zt-.6),ry=.3*(x-xm)):
                s.caja((0,.45,0),(.46,.05,.46),'liso',q);s.caja((0,.78,.22),(.44,.36,.04),'liso',q)
                for a in(-.2,.2):
                    s.caja((a,.22,-.2),(.04,.45,.04),'liso',q);s.caja((a,.48,.22),(.04,.96,.04),'liso',q)
    if 'escalera' in extras: # escalera al agua
        x=w/2-1.05 # en el vano de la orilla: el paso central queda libre
        for a in(-.3,.3): s.viga((x+a,-.6,zc-.75),(x+a,Y+.05,zc-.1),(.07,.11),'tabla',MAD)
        for i in range(9): t=(i+.5)/9;s.caja((x,-.6+t*(Y+.6),zc-.75+.65*t),(.58,.04,.12),'tabla',MAD,caras='yYzZ')
    if 'hamaca' in extras: # hamaca tejida entre postes
        a_,b_=(px[1],Y+1.75,zp+.1),(px[0],Y+1.75,zp+.1);G,N_,uv,C=[],[],[],[]
        for i in range(9):
            t=i/8;wd=.62*math.sin(pi*t)**.6;y=1.75-1.15*math.sin(pi*t)
            for j in range(4): v=j/3-.5;G.append((a_[0]+(b_[0]-a_[0])*t,Y+y+.5*wd*(abs(v)*2)**2*.6,zp+.35+v*wd*1.5));N_.append((0,1,-v));uv.append((t,j/3));C.append(col(['#d8452f','#f0e2c0','#2f8f9e','#e9b23a'][(i)%4]))
        id=[t for i in range(8) for j in range(3) for t in((i*4+j,i*4+j+1,i*4+j+5),(i*4+j,i*4+j+5,i*4+j+4))];G=np.array(G);fl=np.cross(G[id[8][1]]-G[id[8][0]],G[id[8][2]]-G[id[8][0]])[1]<0;id=[(a,c,b) for a,b,c in id] if fl else id
        s.add(G,N_,uv,id,'liso',np.array(C),0,.05);s.add(G,-np.array(N_),uv,[(a,c,b) for a,b,c in id],'liso',np.array(C)*.7,0,.05)
    if 'farol' in extras: s.caja((xv[pu]+.75,Y+2.05,zt-.14),(.16,.24,.16),'liso','#ffdf96');s.caja((xv[pu]+.75,Y+2.2,zt-.14),(.22,.05,.22),'liso','#3a4044')
    if 'nasas' in extras:
        for i,(a,b) in enumerate(((0,0),(.95,.1),(.4,.02))):
            y=Y+(.24 if i<2 else .7);x=w/2-1.3-a
            for k in range(5): s.caja((x-.4+k*.2,y,zt-.95),(.03,.42,.55),'tabla','#a5957a')
            for yy in(-.2,0,.2): 
                for zz in(-.27,.27): s.caja((x,y+yy,zt-.95+zz),(.86,.03,.03),'tabla','#a5957a')
    if 'antena' in extras: s.tubo([(w/2-1,yt,0),(w/2-1,yt+pend*d/2+1.8,0)],.03,5,'liso','#8d9196')
CASAS=dict(
 a=dict(w=9,d=7,color='#5fc4b4',techo='x',ox=.2,post='#f6f1e2',extras=('banca','boyas','macetas','escalera','farol')),
 b=dict(w=8,d=8.5,color='#f0896c',techo='z',ox=.45,peel=.25,cor=2.4,extras=('tanque','mecedora','macetas','farol')),
 c=dict(w=10.5,d=7.5,color='#f3cf62',techo='x',pisos=2,ox=.25,cor=2.3,post='#3f8f9c',extras=('balcon','boyas','tanque','silla','macetas','escalera'),pend=.42),
 d=dict(w=9.5,d=6.5,color='#5aa6cf',techo='x',ox=.5,corl=2.2,peel=.35,extras=('nasas','macetas','hamaca','farol')),
 e=dict(w=8,d=7,color='#f4eedd',techo='z',ox=.08,tono=(.72,.97,.88),mar='#3f9a90',post='#3f9a90',extras=('macetas','silla','antena','escalera')),
 f=dict(w=11.5,d=8,color='#c9a57c',techo='x',ox=.75,peel=.7,cor=2.8,mar='#efe6d2',post='#c8553d',extras=('nasas','boyas','hamaca','mecedora')),
 g=dict(w=8.5,d=6.5,color='#c79bd0',techo='h',ox=.15,tono=(1.0,.66,.56),peel=.2,cor=2.2,mar='#f7f2e8',post='#7f5b9a',extras=('macetas','mecedora','farol','escalera')),
 h=dict(w=10,d=7,color='#a8d27c',techo='h',ox=.35,peel=.25,cor=2.6,mar='#fbf6ea',post='#f0a93c',pend=.45,extras=('tanque','hamaca','silla','boyas')),
 p=dict(w=11,d=6.5,color='#ef7f86',techo='x',ox=.2,peel=.15,cor=3.4,mar='#fbf4e4',post='#fbf4e4',extras=('pasarela','farol','boyas'))) # p: corredor abierto de lado a lado, se pasa por encima
R={}
def pz(hojas=False,ao=True,**kw):
    def g(f): R[f.__name__]=(f,hojas,ao,kw);return f
    return g
def mk(k,l):
    def f(s): casa(s,l,**CASAS[k])
    f.__name__='or_casa_'+k+('_lod' if l else '');R[f.__name__]=(f,False,True,{})
for i,k in enumerate(CASAS): mk(k,False);mk(k,True)
def tablas(s,x0,x1,z0,z1,y0,y1,paso=.0,c=MAD): # entablado cruzado, inclinado de z0,y0 a z1,y1
    q=[(x0,y0,z0),(x0,y1,z1),(x1,y1,z1),(x1,y0,z0)]
    if np.cross(np.subtract(q[1],q[0]),np.subtract(q[2],q[0]))[1]<0: q=[q[3],q[2],q[1],q[0]]
    s.cara(q,'tabla',1.5,c,jit=.08)
    s.cara([(p[0],p[1]-.1,p[2]) for p in q[::-1]],'tabla',2.4,'#5b544b')
@pz()
def muelle(s): # 8 m de largo, 2,4 de ancho, piso a 1,1 m
    tablas(s,-1.2,1.2,4,-4,1.1,1.1)
    for x in(-1.2,1.2): s.caja((x,1.0,0),(.12,.24,8),'tabla',MOSC)
    s.caja((0,1.02,-4),(2.5,.2,.08),'tabla',MOSC);s.caja((0,1.02,4),(2.5,.2,.08),'tabla',MOSC)
    for z in(-3.6,0,3.6):
        for x in(-1.28,1.28): pil(s,x,z,1.75 if (z!=0) else 1.12,.13);s.choque((x,0,z),(.35,3.4,.35))
        s.caja((0,.85,z),(2.6,.18,.12),'tabla',MOSC)
    s.tubo([(1.28,1.5,-3.6),(1.36,1.1,-2.4),(1.28,1.45,-1.2)],.022,5,'liso','#cdbb92')
    s.choque((0,1,0),(2.5,.25,8));s.pista([(-1.2,1.1,4),(1.2,1.1,4),(1.2,1.1,-4),(-1.2,1.1,-4)])
@pz()
def muelle_lod(s):
    s.cara([(1.2,1.1,4),(1.2,1.1,-4),(-1.2,1.1,-4),(-1.2,1.1,4)],'tabla',2.7,MAD,jit=.08,gira=False);s.caja((0,.98,0),(2.45,.2,8.05),'tabla',MOSC,m=4,caras='xXzZy')
    for z,t in((-3.6,1.75),(0,1.12),(3.6,1.75)):
        for x in(-1.28,1.28): s.caja((x,t/2-.5,z),(.24,t+1,.24),'pilote',m=3,caras='xXzZ' if z==0 else 'xXzZY')
@pz()
def muelle_rampa(s): # varadero inclinado: sube de -0,45 a 2,5 m en 11 m hacia -Z
    tablas(s,-2.3,2.3,5.5,-5.5,-.45,2.5)
    f=lambda z:-.45+(5.5-z)/11*2.95
    for x in(-2.3,0,2.3): s.viga((x,f(5.5)-.18,5.5),(x,f(-5.5)-.18,-5.5),(.16,.26),'tabla',MOSC)
    for z in(-5.2,-2.4,.4):
        for x in(-2.35,2.35): pil(s,x,z,f(z)+(.7 if z<-5 else 0),.15);s.choque((x,f(z)/2-.6,z),(.36,f(z)+1.2,.36))
        s.caja((0,f(z)-.4,z),(4.7,.2,.14),'tabla',MOSC)
    for x in(-2.3,2.3): s.viga((x,f(5.5)+.1,5.5),(x,f(-5.5)+.1,-5.5),(.12,.12),'tabla','#b9b0a3')
    s.pista([(-2.3,-.45,5.5),(2.3,-.45,5.5),(2.3,2.5,-5.5),(-2.3,2.5,-5.5)])
@pz()
def galera(s): # galera de lanchas con techo de lámina transitable, sube hacia -Z y termina como trampolín
    a,b=(2.2,7),(5.2,-7);q=[(-4.6,2.2,7),(4.6,2.2,7),(4.6,5.2,-7),(-4.6,5.2,-7)]
    lamina_techo(s,*q,ox=.55);s.pista(q);f=lambda z:2.2+(7-z)/14*3
    for x in(-4.4,4.4):
        for z in(-6.5,-2.2,2.2,6.4): pil(s,x,z,f(z)-.12,.16);s.choque((x,1.2,z),(.4,4.6,.4))
        s.viga((x,f(6.9)-.14,6.9),(x,f(-6.9)-.14,-6.9),(.14,.24),'tabla',MOSC)
        s.viga((x,f(-6.5)-1.1,-6.5),(x,f(-5)-.25,-5),(.1,.12),'tabla',MOSC)
    for z in np.linspace(-6.8,6.8,7): s.caja((0,f(z)-.1,z),(9.1,.14,.1),'tabla',MOSC)
    for x in(-4.6,4.6): s.viga((x,2.12,7.02),(x,5.12,-7.02),(.05,.2),'liso','#a9bdb8')
    s.caja((0,5.08,-7.02),(9.2,.2,.05),'liso','#a9bdb8');s.caja((0,2.08,7.02),(9.2,.2,.05),'liso','#a9bdb8')
    s.cara([(-3.2,.95,6),(-3.2,.95,-6.4),(-4.4,.95,-6.4),(-4.4,.95,6)],'tabla',1.5,MAD,jit=.08);s.caja((-3.8,.86,-.2),(1.3,.14,12.4),'tabla',MOSC,caras='xXzZy')
@pz()
def iglesia(s): # iglesia de madera con campanario, sobre pilotes; sin letreros
    w,d,H,h=8,13,1.7,4;Y=H+.3;c='#eeeade'
    for x in(-3.7,0,3.7):
        for z in np.linspace(-7.6,6.2,6): pil(s,x,z,H+.1,.17);
    s.choque((0,.6,-.6),(8,3.2,14));s.cara([(-4.1,Y-.05,-8.1),(4.1,Y-.05,-8.1),(4.1,Y-.05,6.6),(-4.1,Y-.05,6.6)],'tabla',2.4,'#5b544b');s.cara([(4.1,Y,-8.1),(-4.1,Y,-8.1),(-4.1,Y,-6.4),(4.1,Y,-6.4)],'tabla',1.6,MAD,gira=True)
    for a,b in(((-4.1,-8.1),(4.1,-8.1)),((-4.1,6.6),(4.1,6.6)),((-4.1,-8.1),(-4.1,6.6)),((4.1,-8.1),(4.1,6.6))): s.viga((a[0],Y-.12,a[1]),(b[0],Y-.12,b[1]),(.08,.3),'tabla','#b9b0a3')
    cel=lambda r:'lap2' if r.random()<.15 else 'lap'
    with s.push((0,Y,0)): pared(s,w,h,-d/2,c,cel,False,3.4,[(-2.4,2,.95,1.9,'ventana',1),(2.4,2,.95,1.9,'ventana',1)],post='#4d7a80')
    with s.push((0,Y,0),ry=pi): pared(s,w,h,-d/2,c,cel,False,3.4,[(0,2,.95,1.9,'ventana')])
    for r in(pi/2,-pi/2):
        with s.push((0,Y,0),ry=r): pared(s,d,h,-w/2,c,cel,False,0,[(x,2,.95,1.9,'ventana',1) for x in(-4.6,-1.6,1.6,4.6)],post='#4d7a80')
    for sg in(-1,1):
        o=.5;k=.85;q=[(sg*(w/2+o),Y+h-k*o+.1,(d/2+.5)*sg),(sg*(w/2+o),Y+h-k*o+.1,-(d/2+.5)*sg),(0,Y+h+3.4+.1,-(d/2+.5)*sg),(0,Y+h+3.5,(d/2+.5)*sg)];lamina_techo(s,*q,ox=.12,tono=(.95,.55,.45));s.pista(q)
        for z in(-(d/2+.5),d/2+.5): s.viga((sg*(w/2+o),Y+h-k*o,z),(0,Y+h+3.4,z),(.06,.24),'liso',BL)
        for z in(-d/2,d/2): s.caja((sg*w/2,Y+h/2,z),(.2,h,.2),'liso',BL)
    # torre
    with s.push((0,Y,-d/2-.6)):
        for r,W in((0,2.6),(pi/2,2.6),(pi,2.6),(-pi/2,2.6)):
            with s.push(ry=r): pared(s,2.6,7.4,-1.3,c,cel,False,0,[(0,1.15,1.5,2.3,'puerta')] if r==0 else []);
            with s.push(ry=r): s.caja((1.3,3.7,-1.3),(.18,7.4,.18),'liso',BL)
        s.caja((0,7.45,0),(3.0,.16,3.0),'liso',BL)
        for sx in(-1,1):
            for sz in(-1,1): s.caja((sx*1.15,8.35,sz*1.15),(.2,1.8,.2),'liso',BL)
        s.torno([(.0,0),(.36,.0),(.3,.12),(.2,.45),(.08,.55),(0,.58)],(0,8.1,0),10,'liso','#8a6a35');s.caja((0,9.2,0),(3.1,.16,3.1),'liso',BL)
        for i in range(4):
            with s.push((0,9.25,0),ry=i*pi/2): lamina_techo(s,(1.65,0,-1.65),(-1.65,0,-1.65),(-.05,3.4,-.05),(.05,3.4,-.05),ox=.1,tono=(.95,.55,.45),ancho=1.7)
        s.caja((0,13.2,0),(.08,1.3,.08),'liso',BL);s.caja((0,13.4,0),(.62,.08,.08),'liso',BL)
    s.choque((0,Y+3,0),(8,7,13));s.choque((0,Y+5.5,-7.1),(2.8,12,2.8))
@pz()
def tendedero(s): # cuerda entre dos postes con ropa que se mueve
    for x in(-2.9,2.9): pil(s,x,0,4.6,.09,6)
    f=lambda x:4.35-.28*(1-(x/2.9)**2);xs=np.linspace(-2.9,2.9,9);s.tubo([(x,f(x),0) for x in xs],.014,4,'liso','#d8d2c4')
    x=-2.55
    for w,h,c in((.75,.95,'#d9d4c6'),(.5,.75,'#b5533f'),(.55,.6,'#5a86a0'),(.95,1.25,'#e2c88a'),(.45,.85,'#4d5a6b'),(.6,.7,'#cf8f86'),(.7,1.0,'#e9e6dc')):
        G,uv,N,W=[],[],[],[];sh=.06
        for j in range(5):
            for i in range(4): u,v=i/3,j/4;G.append((x+w*u*(1-.05*v)+.02*v,f(x+w*u)-h*v,sh*math.sin(u*7+v*3+x)*v));uv.append((u,1-v));N.append((.25*math.cos(u*7+x),0,-1));W.append(v)
        id=[t for j in range(4) for i in range(3) for t in((j*4+i,j*4+i+5,j*4+i+1),(j*4+i,j*4+i+4,j*4+i+5))];G=np.array(G);N=np.array(N,float)
        if np.cross(G[5]-G[0],G[1]-G[0])[2]>0: id=[(a,c_,b) for a,b,c_ in id]
        s.add(G,N,uv,id,'liso',c,0,W,True);s.add(G,-N,uv,[(a,c_,b) for a,b,c_ in id],'liso',col(c)*.8,0,W,True);x+=w+.1
@pz()
def pilotes(s): # pilotes sueltos de amarre
    for x,z,t in((0,0,2.2),(.42,.18,1.9),(.1,.44,2.05)): pil(s,x,z,t,.16)
    s.tubo([(.2+.36*math.cos(a),1.35+.03*math.sin(a*3),.2+.36*math.sin(a)) for a in np.linspace(0,2*pi,13)],.035,5,'liso','#c9b78d');s.choque((.2,.8,.2),(.9,3,.9))
def casco(s,L,B,H,qui,proa,color,inter,franja=None,punta=1.7,popa=.82,n=12,m=6,gr=.05,sub=0): # casco con interior: largo en Z, proa hacia -Z
    def sec(t,ins=0): # t 0 proa … 1 popa
        f=(math.sin(min(1,t*punta)*pi/2)**.75)*(1-(1-popa)*max(0,(t-.55)/.45)**2);b=max(.03,B/2*f-ins);y1=H+proa*(1-t)**2.2;y0=-qui*(1-(1-t)**3)+proa*.55*(1-t)**4+ins*1.4;z=(-L/2+t*L)+ins*(.8-t*1.6)
        return [V(b*math.sin(a)**.75*(1 if a>0 else 1),y0+(y1-y0)*(1-math.cos(a))**1.15,z) for a in np.linspace(0,pi/2,m)]
    def piel(ins,cc,dentro):
        S=[sec(t,ins) for t in np.linspace(.0,1,n)];G,C,uv=[],[],[]
        for i,r in enumerate(S):
            full=[V(-p[0],p[1],p[2]) for p in r[::-1]]+r[1:]
            for j,p in enumerate(full):
                G.append(p);k=abs(j-(m-1))/(m-1);uv.append((k,i/(n-1)));q=col(cc)*(.55+.45*k if dentro else 1)
                if not dentro and franja and k>.82: q=col(franja)
                if not dentro and p[1]<.06: q=q*.55
                C.append(q)
        w=2*m-1;id=[]
        for i in range(n-1):
            for j in range(w-1): a=i*w+j;t=[(a,a+1,a+w+1),(a,a+w+1,a+w)];id+=[(x,z,y) for x,y,z in t] if dentro else t
        G=np.array(G);N=np.zeros_like(G)
        for a,b,c in id: v=np.cross(G[b]-G[a],G[c]-G[a]);N[a]+=v;N[b]+=v;N[c]+=v
        s.add(G,N,uv,id,'liso' if color!='tabla' else 'tabla',np.array(C));return S,G,w
    S,G,w=piel(0,color if color!='tabla' else '#a08a6e',False);S2,G2,_=piel(gr,inter,True)
    for sg in(-1,1): # borda
        a=[V(sg*r[-1][0],r[-1][1],r[-1][2]) for r in S];s.tubo([p+V(-sg*gr/2,.01,0) for p in a],.045,5,'liso' if color!='tabla' else 'tabla',franja or inter)
    e=G[-w:];ei=G2[-w:];c0=e.mean(0) # espejo de popa
    s.add(np.vstack([e,[V(0,e[0][1],e[0][2])]]),[(0,0,1)]*(w+1),[(.3+.4*i/w,.5) for i in range(w+1)],[(w,i,i+1) for i in range(w-1)],'liso',color if color!='tabla' else '#a08a6e')
    s.add(np.vstack([ei,[V(0,ei[0][1],ei[0][2])]]),[(0,0,-1)]*(w+1),[(.3+.4*i/w,.5) for i in range(w+1)],[(w,i+1,i) for i in range(w-1)],'liso',col(inter)*.8)
    return S
def banco(s,S,z,y,L,c,an=.3):
    b=np.interp(z,[r[-1][2] for r in S],[np.interp(y,[p[1] for p in r],[p[0] for p in r]) for r in S])-.09;s.caja((0,y,z),(2*b,.05,an),'tabla',c)
def lan(s,color,franja,inter,lod=False):
    S=casco(s,6.4,1.75,.62,.28,.42,color,inter,franja,**(dict(n=6,m=4) if lod else {}))
    if lod:
        for z in(-1.4,.1,1.5): banco(s,S,z,.4,6.4,MAD)
        s.caja((0,.98,3.34),(.34,.42,.5),'liso','#3c4348');s.caja((0,.4,3.34),(.2,.8,.25),'liso','#6b7074');return
    for z in(-1.4,.1,1.5): banco(s,S,z,.4,6.4,MAD)
    s.caja((0,-.02,.4),(.9,.03,4.2),'tabla',MOSC)
    with s.push((0,.62,3.22)): # motor fuera de borda, sin marca
        s.caja((0,.36,.12),(.34,.42,.5),'liso','#3c4348',bis=.06);s.caja((0,.1,.1),(.26,.14,.34),'liso','#c9ccca',bis=.03);s.caja((0,-.5,.14),(.12,1.1,.2),'liso','#4a5055');s.caja((0,.02,-.12),(.3,.3,.08),'liso','#6b7074');s.tubo([(0,.35,-.15),(0,.42,-.7)],.025,5,'liso','#2c2f31')
    s.torno([(0,0),(.17,0),(.17,.3),(.1,.36),(0,.36)],(.32,.0,2.3),8,'liso','#b5432e');s.tubo([(0,.95,-3.05),(.1,.5,-2.7),(.25,.45,-2.4)],.02,4,'liso','#d8cfae')
    s.choque((0,.4,0),(1.8,1.3,6.6))
@pz()
def lancha(s): lan(s,'#e4e2d8','#3f7f95','#a9b9b7')
@pz()
def lancha_b(s): lan(s,'#c9d3c6','#b4583c','#8fa39a')
@pz()
def lancha_lod(s): lan(s,'#e4e2d8','#3f7f95','#a9b9b7',True)
@pz()
def lancha_b_lod(s): lan(s,'#c9d3c6','#b4583c','#8fa39a',True)
@pz()
def cayuco(s):
    S=casco(s,5.2,.86,.42,.14,.24,'tabla','#8a7357',None,punta=2.0,popa=.5,n=10,m=5,gr=.045)
    for z in(-1.0,1.1): banco(s,S,z,.3,5.2,MAD,.22)
    s.viga((.12,.36,-.9),(.22,.4,1.0),(.04,.04),'tabla','#cdb894');s.caja((.24,.41,1.3),(.17,.025,.6),'tabla','#cdb894');s.choque((0,.25,0),(.9,.8,5.2))
@pz()
def barco_pesca(s): # barco langostero/camaronero de madera, 13 m
    S=casco(s,13,4.2,1.7,.8,1.5,'#dfe3df','#8d8a7e','#2f6a78',punta=1.8,popa=.88,n=14,m=6,gr=.09)
    s.cara([(1.45,1.15,5.9),(1.3,1.15,-3.4),(-1.3,1.15,-3.4),(-1.45,1.15,5.9)],'tabla',1.6,MAD)
    s.quad([(1.45,1.75,-3.4),(.1,2.35,-5.9),(-.1,2.35,-5.9),(-1.45,1.75,-3.4)],'tabla',MAD)
    with s.push((0,1.15,-1.2)):
        for r,W,z in((0,2.6,-1.9),(pi/2,3.8,-1.3),(pi,2.6,-1.9),(-pi/2,3.8,-1.3)):
            with s.push(ry=r): pared(s,W,2.2,z,'#e9e6db','lap',False,0,[(x,1.45,.75,.8,'ventana') for x in((-.62,.62) if W<3 else (-1.2,0,1.2))],mar='#2f6a78')
        s.caja((0,2.28,-.1),(3.1,.12,4.4),'liso','#c7ccc6',bis=.03)
    s.tubo([(0,1.2,1.6),(0,8.6,1.7)],[.11,.06],7,'liso','#d2cdbd')
    for sg in(-1,1):
        s.tubo([(sg*.3,2.2,1.6),(sg*3.1,7.2,1.9)],.055,6,'liso','#d2cdbd');s.tubo([(0,8.4,1.7),(sg*3.1,7.2,1.9)],.014,4,'liso','#55585a');s.tubo([(0,8.4,1.7),(sg*1.8,1.8,5.6)],.014,4,'liso','#55585a')
    s.tubo([(0,8.4,1.7),(0,3.1,-6.1)],.014,4,'liso','#55585a')
    for i in range(6): s.caja((-1+(i%3)*1.0,1.4+.45*(i//3),4.3),(.9,.42,.7),'tabla','#a5957a')
    s.choque((0,1.2,0),(4.3,3,13));s.choque((0,2.6,-1.2),(2.8,3,4));s.choque((0,5.5,1.6),(.4,7,.4))
# --- vegetación ---
def palma(s,alt,inc,n,sem):
    r=s.r;m=9;T=[];
    for i in range(m): t=i/(m-1);T.append((inc*t**1.8,-.3+alt*t,.12*math.sin(t*3)))
    s.tubo(T,[.27-.13*min(1,t*3)-.0*t if t<.33 else .14+.02*(1-t) for t in np.linspace(0,1,m)],8,'corteza','#d8d0c4',viento=[.0+.12*(i/(m-1))**2 for i in range(m)]);c=np.array(T[-1])+V(0,.05,0)
    s.bola(c,.24,7,4,'corteza','#8a7a55',viento=.12)
    for k in range(n):
        a=k*2.39996+r.random()*.3;f=k/n;up=.95-1.15*f+.1*r.random();L=2.9+.7*math.sin(f*pi)+.3*r.random();g=.72+.3*r.random();tn=np.array([.95,1,.85])*g if f<.86 else np.array([1.25,.95,.5])*g
        s.fronda(c+V(.12*math.cos(a),0,.12*math.sin(a)),a,L,.62,up,.75+.35*f,tn,5)
    for k in range(6): a=k*1.05;s.bola(c+V(.26*math.cos(a),-.22-.07*(k%2),.26*math.sin(a)),.135,7,5,'liso','#8a7a3a' if k%3 else '#5d7a35',e=(1,1.2,1),viento=.12)
@pz(True)
def palma_a(s): palma(s,7.6,1.7,18,1);s.choque((.3,3,0),(.6,7,.6))
@pz(True)
def palma_b(s): palma(s,5.4,-1.0,15,2);s.choque((-.2,2.2,0),(.6,5,.6))
@pz(True)
def palma_lod(s):
    s.tubo([(0,-.3,0),(.4,3.6,0),(1.6,7.2,0)],[.24,.15,.13],4,'corteza','#b5ada0')
    for k in range(9): a=k*.7;s.fronda((1.6,7.2,0),a,3.1,.7,.75-.6*(k%2),.85,(.9,.98,.8),2)
def copa(s,cen,R_,n=6,cel='copa',g=1.,gr=3,som=.38,vt=.3,ab=1.75): # copa redonda: un casquete arriba y n alrededor
    r=s.r;R_=np.broadcast_to(np.asarray(R_,float),(3,));t=lambda:np.array([.98,1,.9])*g*(.82+.36*r.random())
    s.casquete(cen,R_*.97,(.1*r.random(),1,.1),ab,cel,t(),vt,gr,r.random()*6,som=som)
    for k in range(n): a=k/n*2*pi+r.random()*.5;s.casquete(cen,R_*(.92+.16*r.random()),(math.cos(a),.12+.3*r.random(),math.sin(a)),ab,cel,t(),vt,gr,(r.random()-.5)*.5,som=som)
def copa_l(s,cen,R_,n=3,g=.9,cel='copa',vt=.25): # copa lejana: domo chico y láminas cruzadas; el filo de hojas da la silueta
    r=s.r;R_=np.broadcast_to(np.asarray(R_,float),(3,));t=lambda:np.array([.95+.1*r.random(),1,.86])*g*(.85+.3*r.random());a0=r.random()*3;s.casquete(cen,R_*.86,(0,1,0),2.5,'copa',t(),vt,2,r.random()*6,som=.5)
    for k in range(n): a=a0+k*pi/n;s.ramo(np.asarray(cen)+V(0,R_[1]*.02,0),R_[0]*2.25,R_[1]*2.2,a,(r.random()-.5)*.2,cel,t(),np.asarray(cen)-V(0,R_[1]*.5,0),vt,som=.42)
@pz(True)
def mangle(s): # mata de mangle rojo de orilla, unos 7 m de ancho
    r=s.r
    for a in(0,1.05,2.1): s.ramo((0,-.5,0),6.6,2.9,a,0,'raices','#d2c8bb',(0,-3,0),0,pie=True,som=.5)
    for k in range(5): a=k*1.26+.3;c=(1.5*math.cos(a),-.5,1.5*math.sin(a));s.ramo(c,3.8,2.2,a+pi/2,0,'raices',np.array([.8,.77,.7])*(.7+.3*r.random()),(0,-3,0),0,pie=True,som=.5,una=False)
    for k in range(6):
        a=k*1.05;q=V(math.cos(a),0,math.sin(a));R0=2.3+.7*r.random();s.tubo([q*.5+V(0,2.6,0),q*(R0*.6)+V(0,1.9,0),q*R0+V(0,.5,0),q*(R0*1.1)+V(0,-.9,0)],[.08,.07,.06,.05],5,'corteza',[col('#8a7763')*.8,col('#8a7763'),col('#6b5c4c')*.7,col('#3d3a2c')*.6])
    copa(s,(0,3.1,0),(3.3,2.3,3.1),6,g=.86);copa(s,(1.5,4.1,.7),(2.1,1.7,2.0),5,g=.98);copa(s,(-1.6,3.9,-.8),(1.9,1.6,2.1),5,g=.92)
    for c_,R0,h0 in(((0,3.2,0),3.3,2.5),((1.5,4.2,.7),2.1,1.8),((-1.6,4,-.8),2.0,1.7)):
        for k in range(3): a=k*1.05+r.random()*.5;s.ramo(c_,R0*2.25,h0*2.25,a,(r.random()-.5)*.25,'copa',np.array([.98,1,.85])*(.75+.2*r.random()),(c_[0],c_[1]-1.5,c_[2]),.35,som=.5)
    for k in range(9): a=k*.7+r.random()*.3;s.ramo((3.05*math.cos(a),2.0+.7*r.random(),2.9*math.sin(a)),1.9,1.7,a+pi/2,-.25,'mangle',np.array([.8,.85,.72])*(.75+.35*r.random()),(0,2,0),.5,som=.7)
    s.choque((0,1.8,0),(5.2,5,5.2))
@pz(True)
def mangle_lod(s):
    for a in(0,1.05,2.1): s.ramo((0,-.5,0),5.4,2.6,a,0,'raices','#a59b8d',(0,-3,0),0,pie=True,som=.5)
    copa_l(s,(0,3.3,0),(3.3,2.5,3.2),3,.95)
def monte_(s,n,near): # pedazo de monte cerrado de unos 18 m
    r=s.r
    for k in range(n):
        a=k*2.39996;d=2.95*math.sqrt(k)*(11/n)**.5;R0=1.15*(2.4+1.9*r.random())*(11/n)**.5;c=V(d*math.cos(a),1.0+2.6*r.random()-.1*d,d*math.sin(a));H0=R0*(.8+.35*r.random());g=.78+.42*r.random()
        if near: copa(s,c,(R0,H0,R0),3,g=g,gr=3,som=.32);[s.ramo(c,R0*2.3,H0*2.3,j*1.3+a,(r.random()-.5)*.3,'copa' if r.random()<.7 else 'mangle',np.array([.95+.15*r.random(),1,.8])*g,c-V(0,H0*.5,0),.3,som=.4) for j in range(2)]
        else: copa_l(s,c,(R0,H0,R0),2,g*1.02)
@pz(True)
def monte(s): monte_(s,9,1)
@pz(True)
def monte_lod(s): monte_(s,7,0)
@pz(True)
def monte_lejos(s): # monte grande para cerros al fondo, unos 34 m
    with s.push(e=(1.95,1.45,1.95)): monte_(s,6,0)
@pz(True)
def almendro(s): # almendro de playa: copa en pisos anchos
    r=s.r;s.tubo([(0,-1,0),(.1,2.6,0),(.2,6.6,.1)],[.3,.22,.1],6,'corteza','#b0a696')
    for y,R0 in((3.4,3.6),(5.0,2.9),(6.5,1.9)):
        s.casquete((.15,y-1.2,0),(R0,1.7,R0),(0,1,0),2.5,'copa',np.array([1.05,1,.75])*(.8+.2*r.random()),.3,4,r.random()*6,som=.35,dos=True)
        for k in range(4): a=k*1.57+r.random();s.casquete((.15,y-1.0,0),(R0,1.1,R0),(math.cos(a),.3,math.sin(a)),1.5,'mangle',np.array([1.0,.98,.75])*(.7+.3*r.random()),.35,3,(r.random()-.5)*.5,som=.5,dos=True)
    s.choque((0,2,0),(.7,5,.7))
@pz(True)
def tunel_mangle(s): # tramo de 12 m (Z) de túnel vivo: libre 8 m de ancho y 5,5 de alto
    r=s.r
    for sg in(-1,1):
        for i in range(5):
            z=-4.8+i*2.4;x=sg*(4.7+.5*r.random());s.ramo((x,-.5,z),4.6,3.6,pi/2+(r.random()-.5)*.7,0,'raices',np.array([.62,.6,.55])*(.75+.35*r.random()),(sg*9,-2,z),0,pie=True,som=.3)
            s.ramo((x+sg*1.3,-.5,z+1),4.8,4.6,pi/2+(r.random()-.5)*.4,0,'raices',(.24,.25,.21),(sg*9,-2,z),0,pie=True,som=.35)
        for i in range(5): # raíces y ramas arqueadas que nacen del dosel y entran al agua
            z=-5.4+i*2.4+1.4*r.random();t=.05+.1*r.random()**2;w=.9*(r.random()-.5);f=1.6*(r.random()-.5);k=.6+.5*r.random();s.tubo([(sg*(1.2+2.2*r.random()),6.1+.5*r.random(),z+f),(sg*(3.2+w*.6),4.9,z+f*.5),(sg*(4.1+w),3.2,z+f*.2),(sg*(4.25+w*.7),1.5,z),(sg*(4.35+w*.3),.2,z-w*.6),(sg*(4.7+w),-1.2,z-w)],[t*.6,t*.8,t,t*.95,t*1.1,t*1.3],6,'corteza',[col('#776958')*.6*k,col('#776958')*.8*k,col('#86755f')*k,col('#7d6d5a')*.9*k,col('#4e4d38')*.6,col('#333423')*.5])
            for j in range(2): zz=z+.3+.7*r.random();x0=4.2+w;s.tubo([(sg*x0,2.2+.8*r.random(),zz-.5),(sg*(x0-.5),1.5,zz),(sg*(x0-.75-.4*r.random()),.3,zz+.25),(sg*(x0-.8),-.9,zz+.3)],[.05,.045,.04,.04],4,'corteza',[col('#86755f')*.8,col('#7d6d5a')*.8,col('#4e4d38')*.6,col('#333423')*.5])
        for i in range(4): # masa exterior, para verlo desde arriba
            z=-4.5+i*3;copa(s,(sg*(6.4+.6*r.random()),3.4,z),(2.9,2.9,2.6),4,g=.88,gr=2,ab=2.0)
    for i in range(4): z=-4.5+i*3;copa(s,((r.random()-.5)*2,5.7,z),(4.6,2.5,2.7),4,g=.92,gr=2,ab=2.0)
    for j in range(4): # bóveda por dentro
        z=-4.5+j*3
        for i in range(5):
            a=pi*(.06+.88*i/4);g=1.05+.6*r.random();s.casquete((0,1.6,z),(5.0,4.9,4.6),(math.cos(a),math.sin(a),(r.random()-.5)*.3),1.15,'copa' if (i+j)%3 else 'mangle',np.array([.9,1,.75])*g,.12,3,r.random()*3,dentro=True,som=.9)
    for i in range(9): # helechos, bromelias y enredaderas que cuelgan de la bóveda
        z=-5.2+i*1.3;a=pi*(.14+.72*((i*.618)%1));p=V(math.cos(a)*4.5,1.7+math.sin(a)*4.3,z);t=1.5+1.0*r.random();s.ramo(p+V(0,.35,0),t,t*.95,(r.random()-.5)*.9,0,'helecho' if i%3 else 'enreda',np.array([1,1,.92])*(1.25+.3*r.random()),(0,-9,z),.35,cuelga=True)
    for i in range(6): z=-5+i*2.1;s.ramo((r.random()*7-3.5,6.35-.0*z,z),2.8,1.6+1.2*r.random(),r.random()*.7,0,'enreda',np.array([.95,1,.85])*(1.1+.35*r.random()),(0,-9,z),.5,cuelga=True)
    for i in range(6): z=-5+i*2;s.ramo((r.random()*5-2.5,6.3,z),3.0,1.7+1.3*r.random(),r.random()*.8,0,'lianas',np.array([.95,1,.75])*(.8+.5*r.random()),(0,-9,z),.6,cuelga=True)
    for sg in(-1,1): s.choque((sg*5.3,2,0),(1.8,6,12))
@pz(True)
def red_pesca(s): # red puesta a secar entre dos palos
    for x in(-2.5,2.5): s.tubo([(x,-2.2,0),(x,1,0),(x,3.6,0)],.075,5,'corteza',['#5a5546','#a89a86','#c2b6a2'])
    G,uv,N,W=[],[],[],[]
    for j in range(4):
        for i in range(7): u,v=i/6,j/3;G.append((-2.5+5*u,3.45-.3*math.sin(pi*u)-2.3*v*(1-.12*math.sin(pi*u)),.16*math.sin(u*9+v*2)*(.3+v)));uv.append((u,1-v));N.append((.3*math.cos(u*9),.2,-1));W.append(.15+.6*v*math.sin(pi*u))
    id=[t for j in range(3) for i in range(6) for t in((j*7+i,j*7+i+8,j*7+i+1),(j*7+i,j*7+i+7,j*7+i+8))];G=np.array(G);N=np.array(N,float)
    if np.cross(G[id[0][1]]-G[id[0][0]],G[id[0][2]]-G[id[0][0]])[2]>0: id=[(a,c,b) for a,b,c in id]
    s.add(G,N,uv,id,'red','#ffffff',0,W,True);s.add(G,-N,uv,[(a,c,b) for a,b,c in id],'red','#ffffff',0,W,True)
    for x in(-2.5,2.5): s.choque((x,1,0),(.3,5.4,.3))
@pz()
def poste_luz(s): # poste de luz con dos cables de 24 m hacia -Z
    s.tubo([(0,-2.5,0),(0,1.6,0),(.05,7.6,0)],[.17,.15,.1],7,'pilote',['#777777','#ffffff','#ffffff'],v=[0,.88,1]);s.caja((.05,7.1,0),(1.7,.12,.12),'tabla',MOSC)
    for x in(-.7,.8):
        s.torno([(.05,0),(.06,.08),(.03,.14)],(x,7.16,0),6,'liso','#e8e8e2');q=[(x,7.3-1.15*(1-(1-2*t)**2),-24*t) for t in np.linspace(0,1,7)];s.tubo(q,.022,3,'liso','#2c2f31',viento=[.12*math.sin(pi*t) for t in np.linspace(0,1,7)])
    s.caja((.22,5.9,0),(.34,.5,.34),'liso','#8d979b',bis=.04);s.choque((0,2.5,0),(.4,10,.4))
@pz()
def gato(s): # gato sentado mirando el canal, 45 cm
    c='#ffffff';k=dict(tint=1);s.bola((0,.17,.06),.15,8,6,'liso',c,(.86,1.1,1.15),**k);s.bola((0,.27,-.03),.115,8,5,'liso',c,(.85,1.25,.85),**k);s.bola((0,.44,-.09),.088,8,6,'liso',c,**k);s.bola((0,.42,-.165),.038,6,4,'liso','#f4efe6')
    for x in(-.05,.05): s.torno([(.034,0),(0,.075)],(x,.5,-.08),4,'liso',c,**k);s.tubo([(x,.26,-.1),(x,.02,-.13)],[.034,.026],5,'liso',c,tapa=(0,1),**k);s.bola((x*.72,.455,-.165),.013,4,3,'liso','#20301c')
    s.tubo([(0,.05,.2),(.13,.035,.27),(.24,.035,.17),(.24,.04,.02)],[.032,.03,.028,.014],5,'liso',c,**k)
@pz()
def boya(s): # boya de pesca flotando
    s.torno([(0,-.3),(.2,-.24),(.3,-.02),(.26,.2),(.1,.34),(0,.36)],(0,0,0),9,'liso',['#8a3a22','#d9502c','#e8562e','#f4ece0','#f4ece0','#f4ece0']);s.tubo([(0,.3,0),(.02,1.15,0)],.025,4,'liso','#d9cfb4');s.quad([(.02,1.12,0),(.42,1.02,.03),(.42,.84,.03),(.02,.86,0)],'liso','#f0b02a',viento=.3);s.quad([(.02,.86,0),(.42,.84,.03),(.42,1.02,.03),(.02,1.12,0)],'liso','#f0b02a',viento=.3)
@pz(True)
def coral(s): # cabeza de coral vista desde arriba y de lado, bajo el agua
    for k in range(4): s.ramo((.5*math.cos(k*2.1),-1.7,.5*math.sin(k*2.1)),2.3-.25*k,1.7-.2*k,k*.78,.12*(k%2),'coral','#ffffff',(0,-3,0),.08,pie=True,som=.7)
@pz()
def peces(s): # cardumen de 14 peces de arrecife mirando a -Z
    r=s.r
    for i in range(14):
        a=['#f2c53a','#3f7fd0','#f28a3a','#e8e6da'][i%4];e=.8+.5*r.random();p=V((r.random()-.5)*3.2,-.9-.8*r.random(),(r.random()-.5)*3)
        with s.push(p,ry=(r.random()-.5)*.5,e=e):
            T_=[(0,0,-.2),(.035,0,-.03),(0,.09,-.02),(-.035,0,-.03),(0,-.08,-.02),(0,0,.13)];F=[(0,2,1),(0,3,2),(0,4,3),(0,1,4),(5,1,2),(5,2,3),(5,3,4),(5,4,1)];T_=np.array(T_)
            for f in F:
                q=T_[list(f)];n=np.cross(q[1]-q[0],q[2]-q[0])
                if n.dot(q.mean(0)-V(0,0,-.03))<0: q=q[::-1];n=-n
                s.add(q,[n/np.linalg.norm(n)]*3,[(.2,.2),(.8,.2),(.5,.8)],[(0,1,2)],'liso',a,0,.1,True)
            q=[(0,0,.1),(0,.09,.24),(0,-.09,.24)];s.add(q,[(1,0,0)]*3,[(0,0),(1,0),(1,1)],[(0,1,2)],'liso',a,0,.2,True);s.add(q,[(-1,0,0)]*3,[(0,0),(1,0),(1,1)],[(0,2,1)],'liso',a,0,.2,True)
@pz()
def cayo(s): # montículo de arena clara, radio 1 m x escala; sube 1.5 m
    n=18;A=[(1.12,-.09),(1.0,-.012),(.93,.012),(.74,.05),(.4,.085),(0,.095)];G,N_,uv,C=[],[],[],[];cc=['#8fb3a0','#b89f74','#dcc596','#f0dfb4','#eedbae','#d9cfa0']
    for i,(q,y) in enumerate(A):
        for j in range(n+1): a=2*pi*(j%n)/n;k=1+.1*math.sin(a*3+1)+.06*math.sin(a*5);G.append((q*k*math.cos(a),y,q*k*math.sin(a)));N_.append((.15*q*math.cos(a),1,.15*q*math.sin(a)));uv.append((.5+.4*math.cos(a)*q/1.2,.5+.4*math.sin(a)*q/1.2));C.append(col(cc[i])*(.95+.08*s.r.random()))
    id=[t for i in range(len(A)-1) for j in range(n) for t in((i*(n+1)+j,(i+1)*(n+1)+j,i*(n+1)+j+1),(i*(n+1)+j+1,(i+1)*(n+1)+j,(i+1)*(n+1)+j+1))];G=np.array(G);t=id[0];id=[(a,c,b) for a,b,c in id] if np.cross(G[t[1]]-G[t[0]],G[t[2]]-G[t[0]])[1]<0 else id
    s.add(G,N_,uv,id,'liso',np.array(C))
if __name__=='__main__':
    out=sys.argv[1];q=sys.argv[2:];os.makedirs(out,exist_ok=True);J=json.load(open(out+'/kit.json')) if os.path.exists(out+'/kit.json') else {}
    for k,(f,hj,ao,kw) in R.items():
        if q and not any(k.startswith(x) for x in q): continue
        t=time.time();s=P(sum(map(ord,k.replace('_lod',''))));f(s);
        if ao: s.horneado(rayos=24 if k.endswith('_lod') else 40,dist=1.9,fuerza=.68)
        J[k]=s.guardar(f'{out}/{k}.glb',k,hj);print(k,J[k]['tris'],J[k]['size'],round(time.time()-t,1),'s',flush=True)
    json.dump(J,open(out+'/kit.json','w'))
