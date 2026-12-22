import datetime as dt, html
from collections import OrderedDict
D=lambda y,m,d: dt.date(y,m,d)
DIAS=['Lun','Mar','Mié','Jue','Vie','Sáb','Dom']
MES={1:'Enero',2:'Febrero',3:'Marzo',4:'Abril',5:'Mayo',6:'Junio',7:'Julio',8:'Agosto',9:'Septiembre',10:'Octubre',11:'Noviembre',12:'Diciembre'}
# tipo: nav (Navidad), roa (Roatán), new (estreno dic), cla (clásico nov), peli (película), pat (fiestas patrias), esp (especial)
A=OrderedDict()   # anclas: fecha -> (video, serie, tipo, nota)
def a(d,v,s,t,n=''): A[d]=(v,s,t,n)
# Navidad y fin de año
a(D(2026,12,22),'Navidad catracha: 3 maneras de celebrarla','Especial de Navidad','nav','YA PUBLICADO HOY')
a(D(2026,12,24),'La Encomienda','Especial de Navidad','nav','Nochebuena. Si ya salió el 13 de diciembre, se vuelve a compartir')
a(D(2026,12,25),'Wanaragua: la danza de las máscaras','Pueblos de Honduras','nav','Navidad. La Wanaragua se baila de Navidad a Año Nuevo')
a(D(2026,12,28),'Canciones de mi infancia (Parinde, Indio Gualcinse)','Cosas de hondureños','new','Vacaciones: nostalgia en familia')
a(D(2026,12,31),'El Año Viejo','Especial de fin de año','nav','YA PROGRAMADO')
a(D(2027,1,1),'¿Qué tan catracho sos? Test #1','Cosas de hondureños','new','Año Nuevo: arranque divertido')
# Película: domingos
caps=['El mapa en la biblioteca','Los huesos que brillan (Talgua)','Los secretos del fuerte (Omoa)','El arrecife (Roatán)','La niña de la selva (La Mosquitia)','El río y el lorito (Río Plátano)','Don Amapo (Amapala)','El barro que habla (La Campa)','La tormenta','El secreto de las guacamayas (Copán)']
for i,c in enumerate(caps):
    a(D(2027,1,3)+dt.timedelta(weeks=i),f'Película «El mapa de las guacamayas», Cap. {i+1}: {c}','Película (YouTube y Facebook)','peli','Capítulo 4 cae en la quincena de Roatán' if i==3 else ('Final de la película' if i==9 else ''))
a(D(2027,3,14),'Película completa «El mapa de las guacamayas» (unos 14 min)','Película (YouTube y Facebook)','peli','Estreno de la película entera')
# Calentamiento y quincena de Roatán (15 al 31 de enero)
a(D(2027,1,13),'El fuerte de Omoa: secretos','Rutas secretas','new','Calienta la costa norte antes de Roatán')
a(D(2027,1,15),'La barrera de coral en Roatán, Parte 1','Rutas secretas','roa','INICIO QUINCENA DE ROATÁN')
a(D(2027,1,18),'Roatán, Parte 2','Rutas secretas','roa','')
a(D(2027,1,20),'Roatán, Parte 3','Rutas secretas','roa','')
a(D(2027,1,22),'Los isleños: Honduras también habla inglés','Pueblos de Honduras','roa','Ambientado en Roatán')
a(D(2027,1,25),'Kevin y los garífunas, Parte 1','Kevin y las estatuas','roa','Día de la Mujer Hondureña: sumar historia')
a(D(2027,1,27),'Kevin y los garífunas, Parte 2','Kevin y las estatuas','roa','')
a(D(2027,1,29),'El tiburón ballena, Parte 1','Animales secretos','roa','Islas de la Bahía (Utila)')
a(D(2027,2,1),'El tiburón ballena, Parte 2','Animales secretos','roa','Cierre del bloque de islas')
# Humedales / Mosquitia
a(D(2027,2,3),'La ciudad escondida en la selva (Ciudad Blanca)','Lugares fantásticos','new','Día Mundial de los Humedales (2 feb) y Virgen de Suyapa (3 feb)')
a(D(2027,2,5),'Biosfera del Río Plátano, Parte 1','Lugares fantásticos','new','')
a(D(2027,2,8),'Biosfera del Río Plátano, Parte 2','Lugares fantásticos','new','')
a(D(2027,2,10),'El manatí, Parte 1','Animales secretos','cla','Humedales')
a(D(2027,2,12),'El manatí, Parte 2','Animales secretos','cla','')
a(D(2027,2,15),'La orquídea y el pino, Parte 1','Símbolos nacionales','cla','Después del Día del Amor y la Amistad')
a(D(2027,2,17),'La orquídea y el pino, Parte 2','Símbolos nacionales','cla','')
# Semana Santa 2027 (21 al 28 de marzo)
a(D(2027,3,22),'Comayagua: el reloj y las alfombras, Parte 1','Rutas secretas','cla','Semana Santa')
a(D(2027,3,24),'Comayagua: el reloj y las alfombras, Parte 2','Rutas secretas','cla','Alfombras de aserrín del Viernes Santo')
a(D(2027,3,26),'Las rosquillas, Parte 1','Sabores de Honduras','cla','Viernes Santo: temporada de rosquillas en miel')
a(D(2027,3,29),'Las rosquillas, Parte 2','Sabores de Honduras','cla','')
a(D(2027,4,12),'Etnias de Honduras','Pueblos de Honduras','new','Aniversario de la llegada garífuna (12 abr 1797). Abril: mes de la herencia afrohondureña')
a(D(2027,5,12),'La Ceiba y Cayos Cochinos, Parte 1','Rutas secretas','cla','Semana del Carnaval de La Ceiba (mayo)')
a(D(2027,5,14),'La Ceiba y Cayos Cochinos, Parte 2','Rutas secretas','cla','')
a(D(2027,6,7),'San Pedro Sula, Parte 1','¿De qué vive mi ciudad?','cla','Feria Juniana (junio)')
a(D(2027,6,9),'San Pedro Sula, Parte 2','¿De qué vive mi ciudad?','cla','')
a(D(2027,7,19),'Lempira y las artesanías, Parte 1','Kevin y las estatuas','cla','Semana del Día de Lempira (20 jul)')
a(D(2027,7,21),'Lempira y las artesanías, Parte 2','Kevin y las estatuas','cla','')
a(D(2027,7,23),'Los lencas','Pueblos de Honduras','new','Semana de Lempira')
a(D(2027,8,2),'Los isleños (volver a publicar)','Pueblos de Honduras','roa','1 ago: Día de los afrodescendientes de habla inglesa')
# Septiembre, mes de la patria
a(D(2027,9,1),'La bandera, Parte 1','Símbolos nacionales','pat','Día de la Bandera')
a(D(2027,9,3),'La bandera, Parte 2','Símbolos nacionales','pat','')
a(D(2027,9,6),'La tortuga golfina, Parte 1','Animales secretos','cla','Veda de la tortuga golfina (1 al 25 sep)')
a(D(2027,9,8),'La tortuga golfina, Parte 2','Animales secretos','cla','')
a(D(2027,9,10),'¿Qué tan catracho sos? Test #1 (volver a publicar)','Cosas de hondureños','pat','Día del Niño')
a(D(2027,9,13),'Desfiles patrios: Colmillín en el cuadro de honor','Fiestas patrias','pat','Semana de la Independencia')
a(D(2027,9,15),'La Independencia de Honduras','Fiestas patrias','pat','15 de septiembre')
a(D(2027,9,17),'El himno, Parte 1','Símbolos nacionales','pat','')
a(D(2027,9,20),'El himno, Parte 2','Símbolos nacionales','pat','')
a(D(2027,9,22),'El escudo, Parte 1','Símbolos nacionales','pat','')
a(D(2027,9,24),'El escudo, Parte 2','Símbolos nacionales','pat','')
a(D(2027,9,27),'El venado y la guacamaya, Parte 1','Símbolos nacionales','pat','')
a(D(2027,9,29),'El venado y la guacamaya, Parte 2','Símbolos nacionales','pat','')
a(D(2027,10,1),'Morazán y el sueño de Centroamérica, Parte 1','Kevin y las estatuas','pat','Semana del natalicio de Morazán')
a(D(2027,10,4),'Morazán y el sueño de Centroamérica, Parte 2','Kevin y las estatuas','pat','3 oct: natalicio de Morazán')
a(D(2027,4,23),'Letras Secretas Ep. 2 (libro por definir)','Letras Secretas','let','23 abr: Día del Idioma Español y del Libro. Por producir')
for d_ in (D(2027,5,30),D(2027,6,27),D(2027,7,25),D(2027,8,29),D(2027,9,26)):
    a(d_,'Letras Secretas (libro por definir)','Letras Secretas','let','Un libro al mes, último domingo. Por producir')
# Cola de relleno (orden pensado para rotar series; los de 2 partes van seguidos)
Q=[
 [('Las Cuevas de Talgua','Lugares fantásticos','new')],
 [('El secreto del Lago de Yojoa','Rutas secretas','new')],
 [('Tegucigalpa, Parte 1','¿De qué vive mi ciudad?','cla'),('Tegucigalpa, Parte 2','¿De qué vive mi ciudad?','cla')],
 [('Hecho en Honduras Ep. 1: Traje Guacamaya, Parte 1','Hecho en Honduras','new'),('Hecho en Honduras Ep. 1: Traje Guacamaya, Parte 2','Hecho en Honduras','new')],
 [('El Guancasco, un pacto de paz','Cosas de hondureños','new')],
 [('La Cueva de Susmay','Lugares fantásticos','new')],
 [('Sopa de caracol, Parte 1','Sabores de Honduras','cla'),('Sopa de caracol, Parte 2','Sabores de Honduras','cla')],
 [('Hecho en Honduras Ep. 2: Ópalo de Erandique, Parte 1','Hecho en Honduras','new'),('Hecho en Honduras Ep. 2: Ópalo de Erandique, Parte 2','Hecho en Honduras','new')],
 [('El tren de las bananeras','Cosas de hondureños','new')],
 [('Prisión verde (Ramón Amaya Amador)','Letras Secretas','let')],
 [('El quetzal, Parte 1','Animales secretos','cla'),('El quetzal, Parte 2','Animales secretos','cla')],
 [('La Moneda de Tegucigalpa','Cosas de hondureños','new')],
 [('Hecho en Honduras Ep. 3: Traje Marimba, Parte 1','Hecho en Honduras','new'),('Hecho en Honduras Ep. 3: Traje Marimba, Parte 2','Hecho en Honduras','new')],
 [('El sueñito de La Esperanza','Rutas secretas','new')],
 [('Yoro: la lluvia de peces, Parte 1','Rutas secretas','new'),('Yoro: la lluvia de peces, Parte 2','Rutas secretas','new')],
 [('El Cimarrón: Valle de Ángeles','Lugares fantásticos','new')],
 [('Hecho en Honduras Ep. 4: Celaque, Parte 1','Hecho en Honduras','new'),('Hecho en Honduras Ep. 4: Celaque, Parte 2','Hecho en Honduras','new')],
 [('Amapala: el volcán en el mar','Lugares fantásticos','new')],
 [('Café de Marcala, Parte 1','Sabores de Honduras','cla'),('Café de Marcala, Parte 2','Sabores de Honduras','cla')],
 [('Hecho en Honduras Ep. 5: Pulhapanzak, Parte 1','Hecho en Honduras','new'),('Hecho en Honduras Ep. 5: Pulhapanzak, Parte 2','Hecho en Honduras','new')],
 [('Olancho, Parte 1','¿De qué vive mi ciudad?','cla'),('Olancho, Parte 2','¿De qué vive mi ciudad?','cla')],
 [('Hecho en Honduras Final: Fortaleza de Omoa, Parte 1','Hecho en Honduras','new'),('Hecho en Honduras Final: Fortaleza de Omoa, Parte 2','Hecho en Honduras','new')],
 [('La baleada, Parte 1','Sabores de Honduras','cla'),('La baleada, Parte 2','Sabores de Honduras','cla')],
 [('Choluteca, Parte 1','¿De qué vive mi ciudad?','cla'),('Choluteca, Parte 2','¿De qué vive mi ciudad?','cla')],
]
NOTA_Q={'Prisión verde (Ramón Amaya Amador)':'Estreno de la serie. Va justo después del tren de las bananeras: los dos hablan de los campos bananeros','El Guancasco, un pacto de paz':'','Hecho en Honduras Ep. 1: Traje Guacamaya, Parte 1':'Estreno de la serie'}
start,end=D(2027,1,4),D(2027,10,4)
slots=[]; d=start
while d<=end:
    if d.weekday() in (0,2,4) and d not in A: slots.append(d)
    d+=dt.timedelta(1)
P=[(f,)+v for f,v in A.items()]
si=0
for grp in Q:
    # need len(grp) consecutive free slots (consecutive in slot list)
    if si+len(grp)>len(slots): break
    for j,(v,s,t) in enumerate(grp):
        P.append((slots[si+j],v,s,t,NOTA_Q.get(v,'')))
    si+=len(grp)
free=slots[si:]
P.sort(key=lambda p:p[0])
print('items',len(P),'last queue',P and max(p[0] for p in P if p[3] in('new','cla') and p[0]<D(2027,7,1)),'free',len(free),free[:3],free[-3:])
import json; json.dump([str(x) for x in free],open('free.json','w'))
import pickle; pickle.dump(P,open('P.pkl','wb'))
