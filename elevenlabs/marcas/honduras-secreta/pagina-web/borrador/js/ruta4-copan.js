/* Copán Ruinas con fondo real (?ruta=4, oculto): textos, voces y estorbos del capítulo 2. Los videos los da Lugares (indice_copan.json).
   Reglas de la historia en ruta/copan/BIBLIA_CAP2.md: nada choca ni explota en las ruinas y nadie las toca. */
export default {
 clave:'hsg_ruta4',lug:'copan',mis:'2-1',portada:'img/ruta/inicio_copan.webp',m:null,moto:1,heroe:'colm_moto',rival:'chat_ruedas',indice:'indice_copan',titulo:['Copán Ruinas','Copán Ruinas'],lugar:'Copán, Honduras',rotulo:.3,
 intro:['Don Guazalo va adelante con el jade, y lo gris viene detrás. Manejá el mototaxi por el empedrado mojado: ¡no le pierdas la luz!','Don Guazalo is ahead with the jade, and the gray is right behind. Drive the mototaxi over the wet cobbles: don’t lose the light!'],
 logro:['Las calles de Copán Ruinas siguen con color','The streets of Copán Ruinas keep their colour'],
 cines:{inicio:[['cop_prologo'],['cop_robo'],['cop_prestado']],girasoles:[['cop_girasoles']],libro:[['cop_libro']],alcanza:[['cop_alcanza']],final:[['cop_voz'],['cop_color']],pierde:[['cop_pierde']]},musica:'copan_1',descubre:/^$/,
 /* escondites: ninguno en el túnel ni junto a la Escalinata, para no llamar a nadie hacia la piedra */
 medido:{explorador:{gz:130000,jade:108000,med:[0,8400,9700,10050],est:3000},aventurero:{gz:118000,jade:99000,med:[0,9700,11200,11500],est:4500},leyenda:{gz:106000,jade:90000,med:[0,11100,12550,12900],est:6000}}, /* CONTRATO_V2.md, con las cinco postales */
 esconde:{oro:[['cop_parque',4.6,1],['cop_girasoles',7.3,1],['cop_cafetal',8.4,-1],['cop_vado',5.6,1],['cop_vuelo',5.6,-1,-.7],['cop_regreso',9.5,-1]],cofre:[['cop_parque',10.6,-1],['cop_girasoles',5.3,-1],['cop_cafetal',5.2,-1],['cop_regreso',11.6,-1]]},
 postales:{hoja:'postales_copan',n:5,L:[['m21_girasoles','cop_girasoles',9.8,1,,2],['m21_cafe','cop_cafetal',12.2,-1,,3],['m21_rio','cop_vado',3.6,-1,,5],['m21_guaras','cop_vuelo',4.2,-1,-1,6],['m21_escalinata','cop_plaza',2.8,-1,-1,8]]},
 metas:[{id:'o21_sin_caer',es:'Llegá sin volcar',en:'Finish without crashing',f:R=>!R.cai&&!R.der},{id:'o21_aros',es:'Pasá por 6 aros de viento',en:'Fly through 6 wind rings',f:R=>(R.L.aro||[0])[0]>=6},{id:'o21_rampas',es:'Despegá en 2 rampas',en:'Take off from 2 ramps',f:R=>(R.L.rampa||[0])[0]>=2},{id:'o21_flores',es:'Agarrá la postal de los girasoles sin rozar una flor',en:'Get the sunflower postcard without brushing a flower',secret:1,f:(R,run)=>!R.flor&&run.has('m21_girasoles')}],
 orden:['cop_calle','cop_parque','cop_girasoles','cop_cafetal','cop_termales','cop_vado','cop_vuelo','cop_tunel','cop_plaza','cop_regreso'],
 amb:{cop_calle:'empedrado_loop',cop_parque:'mercado_loop',cop_girasoles:'girasoles_loop',cop_cafetal:'cafetal_loop',cop_termales:'termales_loop',cop_vado:'rio_loop',cop_vuelo:'guacamayas_loop',cop_tunel:'tunel_loop',cop_plaza:'gris_avanza_loop',cop_regreso:'cocina_loop'},
 mus:{cop_calle:'copan_1',cop_parque:'copan_1',cop_girasoles:'copan_2',cop_cafetal:'copan_2',cop_termales:'copan_2',cop_vado:'copan_3',cop_vuelo:'copan_2',cop_tunel:'tonada_mina_marimba',cop_plaza:'carrera_gris',cop_regreso:'copan_1'},
 blando:{cop_girasoles:1,cop_cafetal:1,cop_regreso:1}, /* chocar con la orilla frena y no tumba */
 luzCerca:{cop_tunel:1},
 juntos:{cop_regreso:1}, /* ya lo alcanzó: vuelven los dos a la cocina */
 mojado:{cop_calle:1,cop_parque:1,cop_termales:1,cop_vado:1},
 fx:['mototaxi_marcha_loop','mototaxi_rapido_loop','mototaxi_ralenti_loop','mototaxi_derrape','mototaxi_salta','mototaxi_cae','llanta_charco','carreta_esquiva','madera_cruje','madera_cae'],
 /* voz de las reglas (capítulo 1) y su par en Copán; las que no están se callan */
 vz:{oak_cae_1:'cop_cae_1',oak_cae_2:'cop_cae_2',oak_cae_3:'cop_cae_3',oak_prov_1:'cop_gz_1',oak_prov_2:'cop_gz_2',oak_prov_3:'cop_gz_3',oak_prov_6:'cop_gz_4',oak_prov_8:'cop_gz_5',burla_1:'cop_gz_6',oak_ojo_lejos_1:'cop_ojo_jade_1',oak_ojo_lejos_2:'cop_ojo_jade_2',oak_pierde_2:'cop_pierde_2',oak_vuelo_1:'cop_tr_7',oak_ojo_rafaga:'cop_ojo_ceiba',oak_ojo_tronco:'cop_ojo_tronco',oak_ojo_corriente:'cop_ojo_jala',oak_turbo_1:'cop_man_1',oak_turbo_2:'cop_bien_1'},
 siempre:['cop_man_2','cop_man_4','cop_ojo_charco','cop_ojo_carreta','cop_ojo_flor','cop_bien_1'],
 datos:[['En 1839, el viajero John Lloyd Stephens escribió que pagó 50 dólares por Copán.','In 1839, the traveller John Lloyd Stephens wrote that he paid 50 dollars for Copán.'],['La guara roja es el ave nacional de Honduras desde el 28 de junio de 1993.','The scarlet macaw has been the national bird of Honduras since 28 June 1993.'],['Este campo nació en la pandemia: sembraron girasoles para darles de comer a las vacas.','This field was born in the pandemic: they planted sunflowers to feed the cows.'],
  ['Aquí el café crece a la sombra de otros árboles, y dicen que sabe a chocolate.','Coffee grows here in the shade of other trees, and they say it tastes like chocolate.'],['Esta agua sale de la tierra tan caliente que echa humo.','This water comes out of the ground so hot that it steams.'],['Hace siglos, este río se llevó un pedazo de la Acrópolis.','Centuries ago, this river carried away a piece of the Acropolis.'],['Desde 2011 sueltan guaras en Copán, y ya nacen libres.','Macaws have been released in Copán since 2011, and now they’re being born free.'],
  ['A Rosalila no la botaron: la enterraron con cuidado. El túnel de verdad es mucho más angosto que este.','They didn’t tear Rosalila down: they buried it with care. The real tunnel is much narrower than this one.'],['Solo los primeros quince escalones de la Escalinata estaban en su lugar.','Only the first fifteen steps of the Stairway were still in place.'],['En Honduras casi nadie habla ya el maya ch’orti’. Ocho personas lo aprendieron de nuevo, y en la escuela lo están enseñando.','In Honduras, almost no one speaks Maya Ch’orti’ anymore. Eight people have learned it again, and it’s being taught at school.']],
 segs:{
  cop_calle:[{t:0,id:'calle',es:'la calle empedrada',en:'the cobbled street',l:'¡Agarrate, que es bajada!',le:'Hold on, it’s all downhill!',tip:'cop_tip_calle',voz:'cop_tr_1',dato:[3.4,0]}],
  cop_parque:[{t:0,id:'parque',es:'el parque',en:'the park',l:'¡Con permiso, buenos días!',le:'Excuse me! Good morning!',tip:'cop_tip_calle',voz:'cop_tr_2',dato:[2.6,1]}],
  cop_girasoles:[{t:0,id:'girasoles',escena:'girasoles',es:'los girasoles',en:'the sunflowers',l:'¡Por el camino, no por las flores!',le:'On the path, not the flowers!',tip:'cop_pierde_2',voz:'cop_tr_3'}],
  cop_cafetal:[{t:0,id:'cafetal',es:'el cafetal',en:'the coffee farm',l:'Con niebla, mirá los cercos',le:'In the fog, watch the fences',tip:'cop_tip_niebla',voz:'cop_tr_4'}],
  cop_termales:[{t:0,id:'termales',es:'las aguas termales',en:'the hot springs',l:'¡Cruzá el vapor!',le:'Drive through the steam!',tip:'cop_tip_niebla',voz:'cop_tr_5',dato:[3,4]}],
  cop_vado:[{t:0,id:'vado',es:'el vado del río',en:'the river ford',l:'¡A cruzar el río!',le:'Across the river!',tip:'cop_tip_rio',voz:'cop_tr_6',fx:[[.4,'rio_cruza',.7]]}],
  cop_vuelo:[{t:0,id:'vuelo',es:'el vuelo con las guaras',en:'the flight with the macaws',l:'¡Volá entre las ceibas!',le:'Fly between the ceibas!',tip:'cop_pierde_2',voz:null,voces:['cop_ojo_ceiba','cop_bien_4'],dice:[[5,'cop_bien_4',1]],fx:[[4.6,'guacamayas_vuelan',.6]]}],
  cop_tunel:[{t:0,id:'tunel',es:'el túnel',en:'the tunnel',l:'Seguí la luz del jade',le:'Follow the jade’s glow',tip:'cop_tip_tunel',voz:'cop_tr_8',dato:[3,7],fx:[[0,'tunel_entra',.7]]}],
  cop_plaza:[{t:0,id:'plaza',es:'la plaza',en:'the plaza',l:'¡Lo gris viene detrás! ¡Volá!',le:'The gray is right behind! Fly!',tip:'cop_pierde_2',voz:'cop_tr_9',voces:['cop_ojo_gris'],dice:[[4.4,'cop_ojo_gris',2]]},
   {t:6.7,cierra:1,id:'escalinata',escena:'libro',es:'la Escalinata',en:'the Stairway',l:'La Escalinata, sin tocarla',le:'The Stairway: look, don’t touch',tip:'cop_pierde_2',voz:null}],
  cop_regreso:[{t:0,id:'regreso',escena:'alcanza',es:'el regreso',en:'the way home',l:'¡A la cocina de Doña Mina!',le:'To Doña Mina’s kitchen!',tip:'cop_pierde_2',voz:'cop_tr_10',dato:[6.6,9],sale:'final'}]},
 auto:{cop_termales:{desde:2.4,cada:[3,2.3,1.8],tierra:['charco','bache','charco','rampa']},cop_vado:{desde:2.5,cada:[2.4,1.9,1.5],tierra:['charco','bache'],aire:['aro']},cop_vuelo:{desde:2.4,cada:[2.4,1.9,1.5],aire:['aro','rafaga','aro']},cop_tunel:{desde:2.4,cada:[2.6,2,1.6],aire:['aro']},cop_plaza:{desde:2.4,cada:[2.4,1.8,1.4],aire:['aro','rafaga']},cop_regreso:{desde:2,cada:[3,3,3],tierra:['charco']},cop_parque:{desde:2.2,cada:[3,2.3,1.8],tierra:['charco','naranjas','carreta','bache']},cop_girasoles:{desde:2.5,cada:[3,2.3,1.8],tierra:['bache','charco','rampa','bache']}},
 peligros:{
  /* la puerta de piedra (8,2 a 10,5 s) va libre, y en el túnel solo hay viento: nada toca la piedra */
  cop_vuelo:[{k:'aro',t:2.3,x:-.8,h:-.6,lv:0},{k:'rafaga',t:3.6,x:.8,lv:0},{k:'aro',t:4.9,x:1,h:-1.6,lv:0},{k:'rafaga',t:6.2,x:-.9,lv:1},{k:'aro',t:7.2,x:0,h:-1.1,lv:0}],
  cop_tunel:[{k:'aro',t:2.4,dx:-.3,h:-1,lv:0},{k:'aro',t:4.2,dx:.3,h:-1.4,lv:0},{k:'aro',t:6,dx:-.2,h:-.9,lv:0}],
  cop_plaza:[{k:'aro',t:1.9,dx:0,h:-.7,lv:0},{k:'aro',t:3.7,dx:.4,h:-1.2,lv:0},{k:'rafaga',t:4.7,dx:1,lv:0},{k:'aro',t:5.6,dx:.7,h:-.9,lv:0},{k:'rafaga',t:6.4,dx:1.1,lv:1}],
  /* de 4,5 a 5,7 s va la curva cerrada: libre */
  cop_regreso:[{k:'charco',t:2.3,dx:.7,r:.9,lv:0},{k:'bache',t:3.5,dx:-.8,lv:1},{k:'charco',t:7,dx:-.6,r:1,lv:0},{k:'bache',t:8.6,dx:.8,lv:0},{k:'charco',t:10.4,dx:.5,r:.9,lv:0}],
  cop_cafetal:[
  {k:'bache',t:2.3,dx:-.7,lv:0},{k:'charco',t:4.2,dx:.7,r:.75,lv:0},{k:'rampa',t:6.2,dx:0,lv:0},{k:'bache',t:7.6,dx:.8,lv:0},{k:'charco',t:9.2,dx:-.8,r:.8,lv:0},{k:'carreta',t:11.3,x:1.9,lv:0},{k:'bache',t:13,dx:-.7,lv:0},{k:'bache',t:3.2,dx:.7,lv:1},{k:'bache',t:10.1,dx:.8,lv:1},{k:'bache',t:14,dx:.7,lv:2}],
  cop_parque:[
  {k:'naranjas',t:2.4,x:.9,lv:0},{k:'charco',t:3.8,x:-.8,r:1.1,lv:0},{k:'bache',t:5,x:.5,lv:1},{k:'carreta',t:6.3,x:-1.4,lv:0},{k:'rampa',t:7.7,x:.2,lv:0},{k:'charco',t:9.4,dx:.6,r:.7,lv:0},{k:'naranjas',t:11.7,x:-.4,lv:0},{k:'bache',t:12,x:-.6,lv:1},{k:'bache',t:13.4,dx:.7,lv:0},{k:'bache',t:8.6,x:-1,lv:2}],
  cop_calle:[
  {k:'charco',t:1.9,x:.5,r:1.05,lv:0},{k:'carreta',t:3.3,x:1.5,lv:0},{k:'bache',t:4.2,x:-.6,lv:0},{k:'rampa',t:5.35,x:.4,lv:0},{k:'charco',t:6.9,x:-.7,r:1.2,lv:0},{k:'naranjas',t:7.7,x:.9,lv:0},
  {k:'bache',t:2.7,x:-1.3,lv:1},{k:'bache',t:7.1,x:1.3,lv:2}],
  /* camino angosto: siempre queda el otro lado, o se brinca */
  cop_girasoles:[{k:'bache',t:2.6,dx:-.75,lv:0},{k:'charco',t:4.3,dx:.75,r:.7,lv:0},{k:'rampa',t:6.2,dx:0,lv:0},{k:'bache',t:8.3,dx:.75,lv:0},{k:'charco',t:10.2,dx:-.7,r:.75,lv:0},{k:'bache',t:11.9,dx:-.7,lv:0},{k:'bache',t:3.5,dx:.8,lv:1},{k:'bache',t:9.3,dx:-.8,lv:1},{k:'bache',t:11.1,dx:.8,lv:2}]}
};
