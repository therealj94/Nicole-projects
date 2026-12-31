"""Frases nuevas del Gran Premio Catracho (V2). id | español | inglés | dirección | máximo en segundos"""
COL="""presenta_1|¡Bienvenidos al Gran Premio Catracho! Ocho corredores, tres vueltas ¡y una sola meta!|Welcome to the Catracho Grand Prix! Eight racers, three laps, and one finish line!|big sports announcer, thrilled|7
presenta_2|Plaza, mercado, café, selva y playa: ¡todo eso en una sola vuelta!|Town square, market, coffee hills, jungle and beach, all in a single lap!|sports announcer, amazed|6.5
presenta_3|¡Otra carrera! Y estos ya le agarraron el gusto a ganar.|Another race! And these folks have gotten a taste for winning.|playful, cheeky|5.5
objetivo_4|Para pasar, llegá entre los primeros cuatro.|Finish in the top four to move on.|friendly, encouraging|3.4
objetivo_3|Hoy pasan solo los primeros tres.|Only the top three move on today.|a bit tense|3
objetivo_2|Hoy pasan solo dos. ¡Con todo!|Only two move on today. Give it your all!|tense, excited|3.4
objetivo_1|Hoy solo sirve ganar.|Today, only first place counts.|serious, dramatic|2.6
cuenta_3|¡Tres!|Three!|announcer counting down, strong|.9
cuenta_2|¡Dos!|Two!|announcer counting down, strong|.9
cuenta_1|¡Uno!|One!|announcer counting down, strong|.9
cuenta_ya|¡Ya!|Go!|shouting with joy|1.1
arranque_bien_1|¡Eso es salir!|What a start!|thrilled|1.7
arranque_bien_2|¡Salimos disparados!|We shot right out!|thrilled|1.9
arranque_mal_1|¡Muy rápido! Se ahogó.|Too soon! It stalled.|comic, disappointed|2.3
arranque_mal_2|¡Despacio! Patinamos.|Oops, wheels spun!|comic, surprised|1.7
explica_cafe|¡Café! ¡A volar!|Coffee! Speed boost!|excited|1.95
explica_mango|¡Mango! Al que va adelante.|Mango! Hit the one ahead.|playful|1.95
explica_llanta|¡Llanta! ¡Rueda y pega!|A tire! It bounces.|playful|1.95
explica_cascara|¡Cáscara! ¡Que resbalen!|Peel! Make them slip.|mischievous|1.95
explica_jicara|¡Jícara! Te cuida de un golpe.|Gourd! Blocks one hit.|warm, quick|1.95
explica_lodo|¡Lodo! ¡Que no vean!|Mud! They can't see!|mischievous|1.95
explica_abejas|¡Abejas! ¡Al primero!|Bees! Get the leader!|mischievous|1.95
vuelta2_1|¡Segunda vuelta!|Second lap!|excited|1.6
vuelta2_2|¡Una menos! Faltan dos.|One down! Two to go.|excited|2.2
ultima_vuelta_1|¡Última vuelta!|Final lap!|shouting, very excited|1.7
ultima_vuelta_2|¡Última vuelta! ¡Ahora o nunca!|Final lap! Now or never!|shouting, very excited|2.7
meta_1|¡Meta!|Finish!|shouting with joy|1.2
meta_2|¡Cruzamos la meta!|We crossed the line!|overjoyed|1.9
podio_1|¡Primer lugar! ¡Esta carrera es tuya!|First place! This race is yours!|overjoyed|3.2
podio_2|¡Segundo lugar! ¡Qué carrerón!|Second place! What a race!|very happy|2.8
podio_3|¡Tercer lugar! ¡Al podio!|Third place! Onto the podium!|very happy|2.6
pasaste_1|¡Pasaste! Vamos a la que sigue.|You're through! On to the next one.|happy|2.8
pasaste_2|¡Adentro! La próxima viene más brava.|You made it! The next one's tougher.|happy, cheeky|3
pasaste_3|¡Seguimos en la Copa!|We're still in the Cup!|comic, relieved|2.8
no_pasaste_1|Esta vez no alcanzó. ¿Otra?|Not quite this time. Again?|warm, encouraging|2.6
no_pasaste_2|¡Faltó poquito! La próxima es tuya.|So close! The next one's yours.|encouraging|2.9
no_pasaste_3|Ya conocés la pista. ¡Otra vez!|You know the track now. Go again!|encouraging|2.8
mejor_vuelta_1|¡Tu mejor vuelta!|Your best lap!|amazed, happy|1.7
atajo_1|¡Por el atajo!|Shortcut!|mischievous, excited|1.4
te_tiran_mango|¡Te tiraron un mango!|Somebody threw a mango!|surprised, comic|1.9
te_tiran_llanta|¡Te tiraron una llanta!|Tire coming!|urgent, comic|1.7
te_tiran_cascara|¡Era una cáscara!|It was a banana peel!|dizzy, comic|1.7
te_tiran_lodo|¡Puro lodo! No veo nada.|Mud! I can't see a thing.|comic, surprised|2.3
te_tiran_abejas|¡Corré, que son abejas!|Bees! Speed up!|urgent, comic|1.9
te_salva_jicara|¡La jícara nos cuidó!|The gourd saved us!|relieved, happy|1.9
peligro_1|¡A un lado!|Look out!|urgent|1.2
peligro_2|¡Ojo atrás!|Behind you!|urgent|1.2"""
NOM=dict(guazalo="Don Guazalo",kevin="Kevin",camila="Camila",lucia="Lucía",apawsa="Apawsa",dulce="Dulce",beto="Beto")
RIV={"guazalo":("¡Mis botones de oro!|My golden buttons!|outraged, comic","¿Quién tiró eso?|Who threw that?|outraged, theatrical"),
"kevin":("¡Ay, me diste!|Ow, you got me!|surprised, laughing","¡Ya vas a ver!|Just you wait!|playful, determined"),
"camila":("¡Buen tiro!|Nice shot!|surprised, impressed","¡Ey, iba ganando!|Hey, I was winning!|indignant, comic"),
"lucia":("¡Doy vueltas!|I'm spinning!|dizzy, giggly","¡Otra vez, otra vez!|Again, again!|joyful, giggly"),
"apawsa":("¡Qué falta de respeto!|How very rude!|offended, dignified","Eso no es de la selva.|That's not from the jungle.|dry, offended"),
"dulce":("¡Ay, Moski, qué susto!|Whoa! Hang on, Moski!|startled, laughing","¡Qué trancazo!|What a bump!|surprised, comic"),
"beto":("¡Le voy a decir a mi abuela!|I'm telling my grandma!|indignant, comic","¡Todo me da vueltas!|Everything's spinning!|dizzy, comic")}
L2={}
for z in COL.split("\n"): i,a,b,d,m=z.split("|"); L2[i]=dict(quien="col",es=a,en=b,dir=d,max=float(m))
for q,n in NOM.items():
    L2[f"le_diste_{q}"]=dict(quien="col",es=f"¡Le diste a {n}!",en=f"You got {n}!",dir="thrilled, laughing",max=2)
    L2[f"te_pasa_{q}"]=dict(quien="col",es=f"¡Nos pasó {n}!",en="There goes Apawsa!" if q=="apawsa" else f"{n} passed us!",dir="surprised, comic",max=1.9)
    for k,z in enumerate(RIV[q],2): a,b,d=z.split("|"); L2[f"{q}_choca_{k}"]=dict(quien=q,es=a,en=b,dir=d,max=1.8)
# de la V1: quedan guardadas; el Gran Premio no las usa (nadie sale a media carrera ni hay rondas)
V1=["salida_4","rebasa_2","ultimo_3","ronda_1","ronda_2","ronda_3","ronda_4","fuera_rival_1","fuera_rival_2","fuera_rival_3","fuera_rival_4"]+[f"{q}_fuera_1" for q in NOM]
if __name__=="__main__": print(len(L2),V1)
