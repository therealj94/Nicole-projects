"""Traza y viste los 150 m de prueba → pista.json (contrato acordado con Carrera)"""
import json,math,random
random.seed(4);ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(max(0,min(1,(x-a)/(b-a))))
S0,S1,P=-30,260,2;pts=[];rum=[];x=z=0.;H=lambda s:-15*ss(50,78,s)+15*ss(80,104,s)+74*ss(112,178,s)-62*ss(196,250,s)
Y=lambda s:1.1*ss(66,84,s)-.9*ss(86,104,s)+6.8*ss(112,205,s)
s=S0
while s<=S1:
    pts.append([round(x,3),round(Y(s),3),round(z,3)]);rum.append(round(H(s),3));a=math.radians(H(s+P/2));x+=math.sin(a)*P;z-=math.cos(a)*P;s+=P
k=-pts[15][2];pts=[[p[0],p[1],round(p[2]+k,3)] for p in pts]
c=[];C=lambda t,s,x,alto,**o:c.append({k:v for k,v in dict(t=t,s=round(s,2),x=round(x,2),alto=alto,**o).items() if v is not None})
# casas con volumen: k 0 dos pisos con balcón, 1 corredor de columnas, 2 tienda. El frente queda pegado a la acera
casas=[];AF=[4.4,3.3,3.9];TI=[[1,1,1],[1.05,.90,.82],[.90,1.0,.98],[1.06,.98,.84],[.98,.90,.96]]
def casa(k,s,l,fr=10.3,e=1.25,g=0,t=None):casas.append(dict(k=k,s=s,x=round(l*(fr+AF[k]*e),2),esc=e,giro=g,casa=1,co=TI[(len(casas)*2)%5 if t is None else t]))
for s,k in[(-20,1),(-5,0),(9.6,2),(24,1),(38.6,0),(52.5,2)]:casa(k,s,-1,10.4 if k else 10.0)
for s,k in[(-16,0),(-2,2),(11,0),(25,1),(39.4,2),(52,0)]:casa(k,s,1,10.4 if k else 10.0)
# segunda fila más alta: tapa el cielo entre techos
for s,k,l in[(2,0,-1),(17,0,-1),(31,0,-1),(46,0,-1),(4,0,1),(18,0,1),(32,0,1),(46,0,1)]:casa(k,s,l,22,1.6)
for s,k,l in[(66,0,-1),(83,2,-1),(100,0,-1),(63,2,1),(81,0,1),(99,1,1)]:casa(k,s,l,21,1.55)
META=24
# gente detrás de vallas, en escama hacia los que vienen
g=0
for l in(-1,1):
    s=6.
    while s<52:
        if abs(s-META)>2.6:C(f'gente{g%6+1}',s,l*(9.45+random.random()*.2),2.35,yaw=-l*38,esp=random.random()<.4 and 1 or 0,man=.42);g+=1
        s+=2.15
for s,x,t,h in[(3,-9.6,'maceta',1.7),(17.6,9.7,'maceta',1.8),(31,9.7,'maceta',1.9),(31.4,-9.7,'maceta',1.8),(17.2,-10.2,'buganvilia',4.2),(31.8,10.5,'buganvilia',4.6),(46.2,10.4,'buganvilia',4.6),(45.8,-10.6,'buganvilia',4.4),(-27,-14,'palma',11),(3,-13.5,'palma',12.5),(18,13.5,'palma',12.5),(46,-13.6,'palma',13.5),(46,13.8,'palma',13),(60,-13,'palma',13),(24,-33,'guanacaste',18),(6,-34,'ceiba',19),(40,-36,'ceiba',20),(10,34,'guanacaste',18),(30,35,'ceiba',20),(50,36,'guanacaste',18),(-4,12.4,'palma',13),(33,-14.8,'palma',15),(34,15,'palma',14.5),(50,-32,'guanacaste',20),(20,-9.9,'ollota',2.6),(28,-10,'mantas',2.2),(20.4,10,'cajones',2.6),(28.4,10,'ollota',2.7)]:C(t,s,x,h)
# mercado: puestos con aire entre ellos, segunda fila atrás y mercadería al frente
pu=[];k=0
for l in(-1,1):
    s=63. if l<0 else 62.5
    while s<113:
        if not(l>0 and 76<s<82):pu.append(dict(k=k%3,s=round(s,2),x=l*(12.9+random.random()*.3),giro=round(random.uniform(-4,7),1),esc=round(1.55+random.random()*.15,2)))
        k+=1;s+=9.6+random.random()*.9
# mercadería gigante pegada al bordillo, en grupos
M=[('ollota',2.9),('mangos',2.3),('cajones',2.9),('costal',2.6),('bananos',2.6),('naranjas',2.6),('pinas',3.0),('ollas',2.6),('sandias',2.1),('barril',2.9),('cacao',2.0),('mantas',2.5)]
for l in(-1,1):
    s=55.5+(l>0)*2.2;i=int(l>0)*5
    while s<116:
        t,h=M[i%12];C(t,s,l*(10.05+random.random()*.35),round(h*random.uniform(.88,1.16),2),man=.46);i+=1
        if random.random()<.55:q,g=M[(i+3)%12];C(q,s+1.5,l*(9.5+random.random()*.25),round(g*.5,2),man=.46)
        s+=random.uniform(3.0,4.7)
for s,x,t,h in[(70,-11.4,'palma',13),(91,-11.6,'palma',12.5),(77,-34,'guanacaste',19),(92,-36,'ceiba',22),(79,11.6,'palma',13.5),(101,11.6,'palma',12.5),(63,-12,'palma',14.5),(112,-24,'ceiba',22),(116,24,'ceiba',22),(66,34,'guanacaste',19),(84,-22.5,'palma',16),(74,36,'ceiba',21),(90,36,'guanacaste',19),(106,33,'ceiba',20),(108,-30,'guanacaste',18),(114,-10.8,'bambu',8),(114.5,10.9,'bambu',7.6)]:C(t,s,x,h)
# curva: flechas por fuera, mirando al que llega
for i,s in enumerate([124,132,140,148,156,164]):C('flecha3' if i%2 else 'flecha1',s,-10.4,2.5,yaw=8+4*i,man=.3)
# túnel de árboles: copas que se juntan sobre la pista
for i,(s,x,h) in enumerate([(116,-10.9,15.5),(117.5,11,15.5),(124,10.9,16.5),(125.5,-11,16),(132,-11,16.5),(133,11,15.5),(140.5,11,16),(142,-11.4,16),(150,-12,16.5),(151,11.2,15)]):C('guanacaste',s,x,h,esp=i%3==0,man=.25,osc=.5)
for s,x,t,h in[(118,-10.2,'heliconia',2.8),(121,10.2,'heliconia',2.9),(125,-10.4,'canasta',2.6),(126.5,10.2,'sacos',2.5),(133,-10.6,'cortadores',2.7),(135,10.4,'cortadores',2.6),(141,-10.9,'sacos',2.9),(153,-11.6,'carreta',3.4),(160,-10.4,'cortadores',2.8),(161.5,-10.1,'canasta',1.5),(172,-10.6,'canasta',3.0),(177,-11.2,'sacos',3.0),(188,-10.8,'cortadores',2.8),(150,10.6,'canasta',2.6),(159,10.8,'carreta',3.1),(168,10.5,'cortadores',2.7),(176,10.6,'sacos',2.7),
 (157,-18,'galera',6.6),(178,-19,'casita',7.4),(203,-17,'galera',6.6),(196,18,'casita',7),(148,-19,'mesa',2.5),(152,-25,'mesa',2.7),(166,-17.5,'mesa',2.5),(170,-24,'mesa',2.7),(186,-16.5,'mesa',2.5),(191,-23,'mesa',2.7),(163,16.5,'mesa',2.3),(186,15,'mesa',2.3),
 (156,-27,'guineo',6),(163,-28,'guineo',6),(184,-26,'guineo',5.5),(172,-30,'ceiba',17),(150,-34,'pino',17),(192,-32,'guanacaste',15),(206,-26,'ceiba',16),(214,-15,'palma',12),(212,14,'pino',14),(222,18,'guanacaste',13),(230,-14,'bambu',8),(156,23,'guanacaste',10),(173,24,'bambu',8),(180,25,'ceiba',12),(192,24,'palma',12),(130,-40,'guanacaste',14),(158,-52,'ceiba',18),(180,-46,'pino',18),(120,-52,'pino',18),(142,-62,'guanacaste',16),(200,-50,'pino',18),(217,-40,'ceiba',18),(206,13,'guanacaste',16),(214,24,'guanacaste',18),(224,-13,'guanacaste',17),(228,13,'guanacaste',18),(236,-12.5,'guanacaste',19),(238,14,'guanacaste',18),(240,26,'ceiba',20),(236,-27,'pino',22),(226,30,'pino',20),(244,-20,'guanacaste',20),(190,-14,'guineo',5),(198,-13,'palma',14),(194,12.8,'palma',14),(168,13.6,'guineo',5.2),(182,14,'guineo',5.5)]:C(t,s,x,h)
for s in(168,174,180,186):C('cerco' if s%4 else 'muro',s,-10.2 if s!=174 else -10.3,1.7,man=.3)
for s in(144.5,155,164,172,181,190):C('muro' if s%2 else 'cerco',s,10.0,1.5,man=.3)
si=[dict(de=117,a=234,paso=3.0,x=-13.6,filas=1,sep=1,azar=.5,t=['cafe_rojo','cafe','cafe_rojo'],alto=2.9),dict(de=118,a=238,paso=3.7,x=-19.5,filas=10,sep=5.0,azar=.7,t=['cafe_fila','cafe_fila','cafe'],alto=2.6),dict(de=118,a=238,paso=3.3,x=13.2,filas=6,sep=4.3,azar=.5,t=['cafe','cafe_fila','cafe_rojo'],alto=2.4),
 dict(de=116,a=236,paso=2.1,x=-9.7,filas=1,sep=1,azar=.6,t=['zacate','heliconia','zacate','cafe_rojo'],alto=1.25),dict(de=116,a=236,paso=2.2,x=9.7,filas=1,sep=1,azar=.6,t=['zacate','zacate','heliconia','cafe_rojo'],alto=1.2)]
# lo que estorba a las piezas del patio se quita en la página con un claro alrededor de cada una
CH=[(3.5,-3.2,1.9,1.5),(13,2.4,2.2,1.6),(18,-5.6,1.5,1.4),(33,.8,2.6,2.1),(43,-3.6,2.2,2.6),(49,4.6,1.8,2.),(57,3.2,2.4,2.6),(66,-1.2,2.3,2.4),(74.5,-3.8,2.,2.8),(82,3.6,2.2,2.2),(91,-3.4,2.6,2.6),(99,1.6,1.8,2.4),(108,2.4,2.4,2.4),(127,3.,1.7,2.2)]
cu=[dict(s=s,ds=d,x0=-12.4,x1=12.4,y0=a,y1=b,cae=ca,pat=p) for s,d,a,b,ca,p in[(13,1,7.6,7.5,.8,1),(33.5,2,7.0,6.9,.8,0),(43,-2,7.4,7.2,.9,1),(51,2,7.0,6.8,.8,0),(60,-2,6.8,6.6,.8,1),(68,2,6.4,6.6,.8,0),(77,-2,6.5,6.3,.8,1),(86,2,6.4,6.2,.8,0),(94,-2,6.7,6.5,.8,1),(103,2,6.4,6.2,.8,0),(111,-1,6.6,6.4,.8,1)]]
ray=[[34,-3,2.4],[44,3,1.8],[58,-5,3],[66,2,2],[75,-2,2.8],[84,5,2.2],[93,-4,3.2],[103,1,2.4],[128,-6,3],[142,-9,3.4]]
json.dump(dict(v=2,ancho=16,s0=S0,paso=P,puntos=pts,rumbo=rum,meta=META,parrilla=[[a,b] for a,b in[(2,0),(2,-5),(7,4.8),(9.5,-2.4),(12,2.2),(15,-5.2),(17.5,5),(19.5,-1)]],corredores=['colmillin','kevin','lucia','camila','apawsa','beto','dulce','guazalo'],zonas=[dict(de=S0,a=54,id='plaza'),dict(de=54,a=114,id='mercado'),dict(de=114,a=S1,id='cafetal')],casas=casas,puestos=pu,charcos=CH,cosas=c,siembra=si,cuerdas=cu,rayos=ray),open('../../borrador/pruebav2/pista.json','w'),separators=(',',':'))
print(len(pu),'puestos',len(c),'cosas')
