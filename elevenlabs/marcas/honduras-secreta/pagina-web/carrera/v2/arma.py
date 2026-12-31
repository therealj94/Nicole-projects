"""Traza y viste los 150 m de prueba → pista.json (contrato acordado con Carrera)"""
import json,math,random
random.seed(4);ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(max(0,min(1,(x-a)/(b-a))))
S0,S1,P=-30,260,2;pts=[];rum=[];x=z=0.;H=lambda s:-15*ss(50,78,s)+15*ss(80,104,s)+74*ss(112,178,s)-62*ss(196,250,s)
Y=lambda s:1.1*ss(66,84,s)-.9*ss(86,104,s)+6.8*ss(112,205,s)
s=S0
while s<=S1:
    pts.append([round(x,3),round(Y(s),3),round(z,3)]);rum.append(round(H(s),3));a=math.radians(H(s+P/2));x+=math.sin(a)*P;z-=math.cos(a)*P;s+=P
k=-pts[15][2];pts=[[p[0],p[1],round(p[2]+k,3)] for p in pts]
c=[];C=lambda t,s,x,alto,**o:c.append(dict(t=t,s=round(s,2),x=round(x,2),alto=alto,**o))
K=[(-28,-9,12.3,1,[0,.5],3,dict(alto=4.9,puertas=[.52])),(-8,18,13.2,2,[0,1],3,dict(alto=6.4,fondo=10)),(19,30,12.2,1,[.5,1],2,dict(alto=5,puertas=[.5])),(30.4,52,12.5,0,[.19,.81],0,dict(alto=8.6,balcon=[.01,.99],by=4.4))]
casas=[dict(de=a,a=b,x=-x,banda=t,u=u,lado=l,**o) for a,b,x,t,u,l,o in K]
K=[(-28,6,12.6,0,[0,1],0,dict(alto=8.4,balcon=[.19,.808],by=4.25)),(6.4,17,12.2,1,[0,.5],1,dict(alto=4.9,puertas=[.52])),(17.2,28,12.4,1,[.5,1],2,dict(alto=5.2,puertas=[.5])),(29,48,12.6,0,[.19,.81],3,dict(alto=8.6,balcon=[.01,.99],by=4.4))]
casas+=[dict(de=a,a=b,x=x,banda=t,u=u,lado=l,**o) for a,b,x,t,u,l,o in K]
META=24
# gente detrás de vallas, en escama hacia los que vienen
g=0
for l in(-1,1):
    s=6.
    while s<52:
        if abs(s-META)>2.6:C(f'gente{g%6+1}',s,l*(9.45+random.random()*.2),2.35,yaw=-l*38,esp=random.random()<.4 and 1 or 0,man=.42);g+=1
        s+=2.15
for s,x,t,h in[(4,-11.4,'maceta',1.5),(13.5,11.4,'maceta',1.4),(29.2,11.3,'maceta',1.6),(30.6,-11.3,'maceta',1.5),(18.5,-12.2,'buganvilia',4.2),(28.6,12.3,'buganvilia',4.6),(50,12,'buganvilia',4.4),(53.6,-12.6,'buganvilia',4),(-9.,-16,'palma',10),(20.5,-25,'palma',13),(48,24,'palma',13),(55.5,-11,'palma',12.5),(53.5,10.8,'palma',13),(29,25,'guanacaste',11),(9,-31,'guanacaste',12)]:C(t,s,x,h)
# mercado: puestos con aire entre ellos, segunda fila atrás y mercadería al frente
pu=[];k=0
for l in(-1,1):
    s=59. if l<0 else 55.5
    while s<112:
        if not(l>0 and 76<s<82):pu.append(dict(k=k%3,s=round(s,2),x=l*(12.5+random.random()*.4),giro=round(random.uniform(-4,7),1),esc=round(1.28+random.random()*.14,2)))
        k+=1;s+=9.1+random.random()*1.2
    s=63. if l<0 else 60
    while s<106:pu.append(dict(k=(k+1)%3,s=round(s,2),x=l*(23.5+random.random()*2),giro=round(random.uniform(-8,8),1),esc=1.35));k+=1;s+=11
M=['tinajas','saco','cajas','canasto','saco','tinajas','canasto','cajas']
for l in(-1,1):
    s=54.+(l>0)*1.4;i=int(l>0)*3
    while s<113:
        t=M[i%8];C(t,s,l*(9.75+random.random()*.55),{'tinajas':1.55,'saco':1.35,'cajas':1.4,'canasto':1.25}[t]*random.uniform(.9,1.25),esp=int(random.random()<.5));i+=1;s+=random.choice([1.5,2.3,4.1,5.2])
for s,x,t,h in[(70,-10.9,'palma',11.5),(77,-19,'guineo',4.5),(88,-18.5,'guanacaste',12),(97,-19.4,'guineo',4.8),(111,-11.2,'palma',12),(63.5,18.6,'guineo',4.6),(79,17,'guanacaste',9.5),(79,10.9,'palma',13),(103,18.6,'guineo',4.6),(112,17,'buganvilia',4.2),(74,-34,'guanacaste',13),(96,-36,'guanacaste',14),(70,34,'guanacaste',13),(90,35,'pino',15),(106,33,'guanacaste',13)]:C(t,s,x,h)
# curva: flechas por fuera, mirando al que llega
for i,s in enumerate([124,132,140,148,156,164]):C('flecha3' if i%2 else 'flecha1',s,-10.4,2.5,yaw=8+4*i,man=.3)
for s,x,t,h in[(118,-13,'heliconia',2.4),(121,12.5,'heliconia',2.6),(127,-13.5,'guineo',4.4),(134,13,'guineo',4.2),(143,-15,'palma',9),(150,-22,'guanacaste',10),(168,-20,'guanacaste',12),(186,-17,'palma',10),(196,-26,'guanacaste',12),(206,-15,'pino',13),(212,14,'pino',12),(222,18,'guanacaste',11),(230,-14,'guineo',4.5),(146,24,'guanacaste',8.5),(176,16,'pino',12),(190,18,'palma',11),(130,-40,'guanacaste',12),(158,-50,'guanacaste',13),(180,-44,'pino',14),(120,-52,'pino',15),(142,-62,'guanacaste',12)]:C(t,s,x,h)
si=[dict(de=116,a=232,paso=3.1,x=-12.6,filas=1,sep=1,azar=.35,t=['cafe_rojo','cafe','cafe_rojo'],alto=2.1),dict(de=118,a=236,paso=3.4,x=-16.5,filas=9,sep=5.2,azar=.5,t=['cafe_fila','cafe_fila','cafe'],alto=2.1),dict(de=119,a=236,paso=3.2,x=12.2,filas=5,sep=4.1,azar=.4,t=['cafe','cafe_fila','cafe_rojo'],alto=1.9),
 dict(de=114,a=236,paso=1.9,x=-9.9,filas=1,sep=1,azar=.7,t=['zacate','heliconia','zacate','zacate'],alto=.95),dict(de=114,a=236,paso=2.0,x=9.9,filas=1,sep=1,azar=.7,t=['zacate','zacate','heliconia'],alto=.9),dict(de=52,a=116,paso=5.4,x=-30,filas=2,sep=6,azar=2,t=['seto','guineo','buganvilia','seto'],alto=3.4),dict(de=52,a=116,paso=5.4,x=30,filas=2,sep=6,azar=2,t=['seto','guineo','seto'],alto=3.4)]
cu=[dict(s=s,ds=d,x0=-12.4,x1=12.4,y0=a,y1=b,cae=ca,pat=p) for s,d,a,b,ca,p in[(33,2,7.4,7.3,.8,0),(46,-2,7.6,7.4,.9,1),(68,2,6.2,5.9,.8,0),(96,-2,6.2,6,.8,1)]]
ray=[[34,-3,2.4],[44,3,1.8],[58,-5,3],[66,2,2],[75,-2,2.8],[84,5,2.2],[93,-4,3.2],[103,1,2.4],[128,-6,3],[142,-9,3.4]]
json.dump(dict(v=2,ancho=16,s0=S0,paso=P,puntos=pts,rumbo=rum,meta=META,parrilla=[[a,b] for a,b in[(2,0),(2,-5),(7,4.8),(9.5,-2.4),(12,2.2),(15,-5.2),(17.5,5),(19.5,-1)]],corredores=['colmillin','kevin','lucia','camila','apawsa','beto','dulce','guazalo'],zonas=[dict(de=S0,a=54,id='plaza'),dict(de=54,a=114,id='mercado'),dict(de=114,a=S1,id='cafetal')],casas=casas,puestos=pu,cosas=c,siembra=si,cuerdas=cu,rayos=ray),open('pista.json','w'),separators=(',',':'))
print(len(pu),'puestos',len(c),'cosas')
