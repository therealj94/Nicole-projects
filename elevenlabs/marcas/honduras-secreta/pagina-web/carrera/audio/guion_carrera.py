"""Frases de la carrera. id | español | inglés | dirección (claves del equipo Carrera). Colmillín acompaña a quien juega; los demás son rivales (menos de 1,6 s).
Se oyen muchas veces: cortas, sin insultos, y perder siempre anima."""
COL="""salida_1|¡Agarrate, que nos vamos!|Hold on, here we go!|excited
salida_2|¡Que no nos deje el bus!|Don't let the bus leave us!|playful, excited
salida_3|¿Listo? ¡Dale!|Ready? Hit it!|excited
salida_4|El último queda fuera. ¡Vamos!|Last one is out. Let's go!|serious, then excited
rebasa_1|¡Permiso, que llevo prisa!|Excuse me, I'm in a hurry!|cheeky, cheerful
rebasa_2|¡Uno menos adelante!|One less in front!|happy
rebasa_3|¡Adiós, pues!|Bye-bye now!|cheeky
rebasa_4|¡Lo pasamos volando!|We flew right past!|thrilled
rebasa_5|¡Macizo! ¡Dale así!|Awesome! Keep it up.|proud
me_rebasan_1|¡Epa! ¿Y ese?|Hey! Who's that?|surprised, comic
me_rebasan_2|¡Ese era nuestro puesto!|That was our spot!|indignant, comic
me_rebasan_3|¡Por atrás, que lo pasamos!|Tuck in behind and pass!|urgent
derrape_bien_1|¡Qué curva!|What a turn!|thrilled
derrape_bien_2|¡Así se derrapa!|That's how you drift!|proud
derrape_bien_3|¡Nítido!|Smooth!|happy
voltereta_1|¡Voltereta!|Backflip!|thrilled, shouting with joy
voltereta_2|¡Hasta el estómago me dio vuelta!|Even my tummy did a flip!|dizzy, comic
voltereta_3|¡Yo sí sé volar!|I really can fly!|thrilled
choque_1|¡Púchica, mis plumas!|Yikes, my feathers!|startled, comic
choque_2|¡Ay, mi mototaxi!|Ouch, my mototaxi!|hurt, comic
choque_3|¡Eso no estaba ahí!|That wasn't there!|surprised, comic
choque_4|Tranquilo, ¡dale otra vez!|It's okay, go again!|encouraging
ultimo_1|¡Vamos de último! ¡Apurate!|We're last! Hurry!|urgent
ultimo_2|¡Pasá a uno, aunque sea a uno!|Pass one, just one!|urgent, comic
ultimo_3|¡Nos sacan, nos sacan!|They're kicking us out!|urgent, comic
fuera_rival_1|¡Uno menos!|One down!|happy
fuera_rival_2|¡Se quedó atrás!|Left behind!|happy
fuera_rival_3|¡Y seguimos aquí!|And we're still here!|proud
fuera_rival_4|¡Por un pelito!|That was close!|relieved
ronda_1|¡Ronda nueva! Vienen más.|New round! Here come more.|excited
ronda_2|Estos vienen más bravos.|These ones are tougher.|playful, low voice
ronda_3|¡Más rápido, que se pone bueno!|Faster, it's getting good!|excited
ronda_4|¿Y vos creías que ya era todo?|Thought that was all?|playful
lluvia_1|¡Se vino el agua! Suave en la curva.|Here comes the rain! Easy on the turns.|surprised, warning
lluvia_2|¡Se me mojan las plumas!|My feathers are getting wet!|comic
noche_1|Se hizo de noche. Ojo adelante.|Night's here. Eyes ahead.|low voice, tense
noche_2|¡Prendé las luces!|Turn on the lights!|playful
pierde_1|¡Ahí nos quedamos! ¿Otra?|That's it for us! Again?|warm
pierde_2|Ya casi le agarrás. ¡Otra vez!|You've almost got it. Again!|encouraging
pierde_3|Hasta los mejores se caen. ¡Dale!|Even the best crash. Go again!|encouraging
pierde_4|Yo digo que fue el viento.|I say it was the wind.|deadpan, comic
casi_record_1|¡Vas cerquita del récord!|You're so close to the record!|excited, tense
casi_record_2|¡Uno más y es récord!|One more and it's a record!|very excited
record_1|¡Récord! ¡Ese es tuyo!|Record! It's all yours!|overjoyed
record_2|¡Nadie había llegado hasta aquí!|Nobody's ever made it this far!|amazed
record_3|¡Récord nuevo! ¡Contáselo a todos!|New record! Tell everybody!|overjoyed"""
# salida: al presentarse · pasa: rebasa a quien juega · choca: le pegan · tira: usa un objeto · rebasado: quien juega lo pasa · fuera: queda eliminado
RIV={"guazalo":"""salida|¡Abran paso, que voy yo!|Make way for me!|pompous
pasa|¡Todo fríamente calculado!|All calculated!|smug, theatrical
choca|¡Mi olla no!|Not my pot!|alarmed, comic
tira|¡Un regalito!|A little gift!|sly
rebasado|¡Eso no estaba en el plan!|That wasn't in the plan!|outraged, comic
fuera|Me desmayo… con elegancia.|I faint… elegantly.|dramatic, comic""",
"kevin":"""salida|¡Hoy gano yo!|Today I win!|excited boy
pasa|¡Nos vemos adelante!|See you up ahead!|cheerful
choca|¡Oíme, con cuidado!|Hey, careful!|surprised
tira|¡Ahí te va eso!|Here, catch this!|playful
rebasado|¡Ya te alcanzo!|I'll catch you!|determined
fuera|¡Bien jugado!|Good game!|good sport""",
"camila":"""salida|Ya me aprendí la pista.|I already know this track.|confident, clever
pasa|¡Por dentro, siempre!|Always the inside line!|clever, happy
choca|¡Mis lentes!|My glasses!|startled
tira|¡Mirá por dónde vas!|Watch where you're going!|playful
rebasado|Eso no lo calculé.|I didn't plan for that.|thoughtful, comic
fuera|¡La próxima es mía!|Next one's mine!|good sport, playful""",
"lucia":"""salida|¡Yo manejo el bus!|I'm driving the bus!|very excited little girl
pasa|¡Bip, bip! ¡Paso yo!|Beep, beep! My turn!|joyful
choca|¡Uy! ¡Eso saltó!|Oops! Boing!|giggly
tira|¡Un regalo para vos!|A present for you!|sweet, mischievous
rebasado|¡Yo iba adelante!|I was in front!|indignant, funny
fuera|¿Damos otra vuelta?|Can we go again?|hopeful""",
"apawsa":"""salida|En el río no hay semáforos.|No traffic lights here.|proud
pasa|Así se baja la montaña.|That's how you ride a mountain.|proud
choca|¡Mis plumas largas no!|Not my long feathers!|offended
tira|Esto lo manda la selva.|A gift from the jungle.|dry, proud
rebasado|Caramba… ¡qué manejo!|Hmm… nice driving.|surprised, respectful
fuera|Vuelvo mañana.|I'll be back tomorrow.|dignified""",
"dulce":"""salida|Moski, ¡nos vamos!|Moski, here we go!|cheerful
pasa|¡Con permiso!|Coming through!|cheerful
choca|¡Cuidado, que va Moski!|Careful, Moski's here!|worried
tira|¡Ay, se me cayó!|Oops, I dropped it!|mischievous
rebasado|¡Vas bien rápido!|You're really fast!|impressed
fuera|Moski dice que otra.|Moski says one more.|playful""",
"beto":"""salida|¡Mi abuela dice que gano!|My grandma says I'll win!|proud boy
pasa|¡Me sé el atajo!|I know the shortcut!|cheeky
choca|¡Ay, mi casco!|Hey, my helmet!|startled
tira|¡Cuidado abajo!|Look out below!|playful
rebasado|¡Que no sepa mi abuela!|Don't tell my grandma!|embarrassed, comic
fuera|¡Voy por tortillas!|I'm off for tortillas!|resigned, funny"""}
QUIEN={"col":"colmillin","guazalo":"guazalo","kevin":"kevin","camila":"camila","lucia":"lucia","apawsa":"apawsa","dulce":"dulce","beto":"beto"}
L={}
for z in COL.split("\n"):
    i,a,b,d=z.split("|"); L[i]=dict(quien="col",es=a,en=b,dir=d,max=2.6)
for q,t in RIV.items():
    for z in t.split("\n"):
        ev,a,b,d=z.split("|"); L[f"{q}_{ev}_1"]=dict(quien=q,es=a,en=b,dir=d,max=2.1 if (q,ev)==("guazalo","fuera") else 1.6)
if __name__=="__main__": print(len(L))
