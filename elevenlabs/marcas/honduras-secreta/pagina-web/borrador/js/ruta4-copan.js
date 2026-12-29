/* Copán Ruinas con fondo real (?ruta=4, oculto): textos, voces y estorbos del capítulo 2. Los videos los da Lugares (indice_copan.json).
   Reglas de la historia en ruta/copan/BIBLIA_CAP2.md: nada choca ni explota en las ruinas y nadie las toca. */
export default {
 clave:'hsg_ruta4',m:null,moto:1,heroe:'colm_moto',rival:'chat_ruedas',indice:'indice_copan',titulo:['Copán Ruinas','Copán Ruinas'],lugar:'Copán, Honduras',rotulo:.3,
 intro:['Don Guazalo va adelante con el jade, y lo gris viene detrás. Manejá el mototaxi por el empedrado mojado: ¡no le pierdas la luz!','Don Guazalo is ahead with the jade, and the gray is right behind. Drive the mototaxi over the wet cobbles: don’t lose the light!'],
 logro:['Las calles de Copán Ruinas siguen con color','The streets of Copán Ruinas keep their colour'],
 cines:{inicio:[],pierde:[]},musica:'copan_1',descubre:/^$/,
 orden:['cop_calle','cop_parque','cop_girasoles','cop_cafetal','cop_termales','cop_vado','cop_vuelo','cop_tunel','cop_plaza','cop_regreso'],
 amb:{cop_calle:'empedrado_loop',cop_parque:'mercado_loop',cop_girasoles:'girasoles_loop',cop_cafetal:'cafetal_loop'},
 mus:{cop_calle:'copan_1',cop_parque:'copan_1',cop_girasoles:'copan_2',cop_cafetal:'copan_2'},
 blando:{cop_girasoles:1}, /* chocar con la orilla frena y no tumba */
 mojado:{cop_calle:1,cop_parque:1},
 fx:['mototaxi_marcha_loop','mototaxi_rapido_loop','mototaxi_ralenti_loop','mototaxi_derrape','mototaxi_salta','mototaxi_cae','llanta_charco','carreta_esquiva','madera_cruje','madera_cae'],
 /* voz de las reglas (capítulo 1) y su par en Copán; las que no están se callan */
 vz:{oak_cae_1:'cop_cae_1',oak_cae_2:'cop_cae_2',oak_cae_3:'cop_cae_3',oak_prov_1:'cop_gz_1',oak_prov_2:'cop_gz_2',oak_prov_3:'cop_gz_3',oak_prov_6:'cop_gz_4',oak_prov_8:'cop_gz_5',burla_1:'cop_gz_6',oak_ojo_lejos_1:'cop_ojo_jade_1',oak_ojo_lejos_2:'cop_ojo_jade_2',oak_pierde_2:'cop_pierde_2',oak_vuelo_1:'cop_tr_7',oak_turbo_1:'cop_man_1',oak_turbo_2:'cop_bien_1'},
 siempre:['cop_man_2','cop_man_4','cop_ojo_charco','cop_ojo_carreta','cop_ojo_flor','cop_bien_1'],
 datos:[['En 1839, el viajero John Lloyd Stephens escribió que pagó 50 dólares por Copán.','In 1839, the traveller John Lloyd Stephens wrote that he paid 50 dollars for Copán.'],['La guara roja es el ave nacional de Honduras desde el 28 de junio de 1993.','The scarlet macaw has been the national bird of Honduras since 28 June 1993.'],['Este campo nació en la pandemia: sembraron girasoles para darles de comer a las vacas.','This field was born in the pandemic: they planted sunflowers to feed the cows.']],
 segs:{
  cop_calle:[{t:0,id:'calle',es:'la calle empedrada',en:'the cobbled street',l:'¡Agarrate, que es bajada!',le:'Hold on, it’s all downhill!',tip:'cop_tip_calle',voz:'cop_tr_1',dato:[3.4,0]}],
  cop_parque:[{t:0,id:'parque',es:'el parque',en:'the park',l:'¡Con permiso, buenos días!',le:'Excuse me! Good morning!',tip:'cop_tip_calle',voz:'cop_tr_2',dato:[2.6,1]}],
  cop_girasoles:[{t:0,id:'girasoles',es:'los girasoles',en:'the sunflowers',l:'¡Por el camino, no por las flores!',le:'On the path, not the flowers!',tip:'cop_pierde_2',voz:'cop_tr_3',dato:[3,2]}]},
 auto:{cop_parque:{desde:2.2,cada:[3,2.3,1.8],tierra:['charco','naranjas','carreta','bache']},cop_girasoles:{desde:2.5,cada:[3,2.3,1.8],tierra:['bache','charco','rampa','bache']}},
 peligros:{cop_parque:[
  {k:'naranjas',t:2.4,x:.9,lv:0},{k:'charco',t:3.8,x:-.8,r:1.1,lv:0},{k:'bache',t:5,x:.5,lv:1},{k:'carreta',t:6.3,x:-1.4,lv:0},{k:'charco',t:7.8,x:.8,r:1,lv:0},{k:'naranjas',t:9.2,x:-.8,lv:0},{k:'rampa',t:10.6,x:.2,lv:0},{k:'bache',t:12,x:-.6,lv:1},{k:'bache',t:13.4,dx:.7,lv:0},{k:'bache',t:8.6,x:-1,lv:2}],
  cop_calle:[
  {k:'charco',t:1.9,x:.5,r:1.05,lv:0},{k:'carreta',t:3.3,x:1.5,lv:0},{k:'bache',t:4.2,x:-.6,lv:0},{k:'rampa',t:5.35,x:.4,lv:0},{k:'charco',t:6.9,x:-.7,r:1.2,lv:0},{k:'naranjas',t:7.7,x:.9,lv:0},
  {k:'bache',t:2.7,x:-1.3,lv:1},{k:'bache',t:7.1,x:1.3,lv:2}],
  /* camino angosto: siempre queda el otro lado, o se brinca */
  cop_girasoles:[{k:'bache',t:2.6,dx:-.75,lv:0},{k:'charco',t:4.3,dx:.75,r:.7,lv:0},{k:'rampa',t:6.2,dx:0,lv:0},{k:'bache',t:8.3,dx:.75,lv:0},{k:'charco',t:10.2,dx:-.7,r:.75,lv:0},{k:'bache',t:11.9,dx:-.7,lv:0},{k:'bache',t:3.5,dx:.8,lv:1},{k:'bache',t:9.3,dx:-.8,lv:1},{k:'bache',t:11.1,dx:.8,lv:2}]}
};
