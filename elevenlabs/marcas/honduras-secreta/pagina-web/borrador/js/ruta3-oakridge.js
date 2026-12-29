/* Oak Ridge con fondo real: textos, voces, tramos y estorbos. Los videos y su agua libre los da Lugares (data/ruta_real).
   segs[t] = segundo del video donde empieza (y punto de control) · peligros: t = segundo en que Colmillín llega, x = metros a los lados,
   lv 0 en todos los niveles · 1 desde Aventurero · 2 solo Leyenda. auto: qué se reparte solo en un tramo sin lista propia y cada cuántos segundos por nivel */
export default {
 clave:'hsg_ruta3',lug:'oak',mis:'1-1',portada:'img/ruta/inicio_oak.webp',
 /* medido con 192 carreras simuladas (CONTRATO_V2.md); las cinco postales suman 1000 puntos; falta confirmarlo con personas */medido:{explorador:{gz:150000,jade:140000,med:[0,8400,8900,9500],est:3000},aventurero:{gz:140000,jade:128000,med:[0,9700,10300,11050],est:4500},leyenda:{gz:130000,jade:120000,med:[0,10900,11700,12450],est:6000}},m:null,heroe:'colm_tabla',rival:'chat_bote',titulo:['Oak Ridge','Oak Ridge'],lugar:'Roatán, Honduras',rotulo:.3,
 intro:['Don Guazalo se lleva el pedazo de jade. Sin él, Oak Ridge pierde sus colores. ¡Seguí la luz verde!','Don Guazalo is taking the piece of jade. Without it, Oak Ridge loses its colors. Follow the green light!'],
 logro:['Con tus chispas de jade, este lugar recuperó su color. Don Guazalo sigue adelante: lo lograste','Your jade sparks gave this place its colour back. Don Guazalo is still ahead: you did it'],
 entero:{logro:['Oak Ridge recuperó su color','Oak Ridge has its colour back']},
 cines:{inicio:[['oak_prologo'],['oak_robo']],cortina:[['oak_cortina']],naufrago:[['oak_naufrago']],final:[['oak_olla'],['oak_voz'],['oak_color']],pierde:[['oak_pierde']]},
 escA:24.5,paso:{bahia:['niebla',.35]},momentos:{llegada:[{t:.7,k:'aves',a:'garza',s:5,n:5,l:.8}],canales:[{t:14.8,k:'gotas',s:1.4,o:.6}],manglar:[{t:6.2,k:'aves',a:'garza',s:5.5,n:6,y:.3,l:.6,fx:'garza'},{t:18.9,k:'lenta',s:1},{t:19.1,k:'gotas',s:2}],arrecife:[{t:15.4,k:'lenta',s:1.1},{t:16.1,k:'gotas',s:2.2,fx:'salpicon_grande',b:[30,20,50]}],vuelo:[{t:8.4,k:'aves',a:'garza',s:7,n:6,l:.8}],bahia:[{t:1,k:'fuegos',n:4}]},musica:'piratas',pracEn:'canales',pracIni:1,pracFin:14,tinte:{boca:9},lejos:{boca:[2.6,6.2,11]},guion:{oak_regla_1:['C','¡Mirá! Donde no llega la luz del jade, se va el color.','Look! Where the jade’s light doesn’t reach, the color goes.']},descubre:/^m1_(lancha|pilotes|corredor|mangle|arrecife)$/,
 /* escondites, en el mismo orden que las listas del servidor: tramo, segundo, lado (−1 izquierda, 1 derecha) y altura en el aire */
 esconde:{oro:[['canales',6,-1],['canales',21,1],['boca',8,1],['manglar',11,-1],['arrecife',14,1],['vuelo',13,1,-.7]],cofre:[['canales',13,1],['manglar',17,-1],['arrecife',17,-1],['vuelo',20,-1,-1.5]]},
 postales:{hoja:'postales_oak',n:5,L:[['m1_lancha','canales',4.6,1],['m1_pilotes','canales',11.9,-1],['m1_corredor','canales',19.8,-1],['m1_mangle','manglar',6.6,1],['m1_arrecife','arrecife',6,1]]},
 metas:[{id:'o11_sin_caer',es:'Llegá sin caerte',en:'Finish without falling',f:R=>!R.cai&&!R.der},{id:'o11_aros',es:'Pasá por 6 aros de viento',en:'Fly through 6 wind rings',f:R=>(R.L.aro||[0])[0]>=6},{id:'o11_rayo',es:'Usá el rayo 3 veces',en:'Use the bolt 3 times',f:R=>R.tu>=3},{id:'o11_marcas',es:'Encontrá las tres marcas del náufrago',en:'Find all three castaway marks',secret:1,f:R=>(R.mar||0)>=3}],
 orden:['llegada','canales','boca','manglar','arrecife','vuelo','bahia'],jefe:{id:'bahia'},
 amb:{llegada:'viento_loop',canales:'muelle_loop',boca:'manglar_loop',manglar:'pirata_manglar_loop',arrecife:'olas_loop',vuelo:'viento_loop',bahia:'olas_loop'},
 mus:{llegada:'pueblo',canales:'pueblo',boca:'pueblo',arrecife:'arrecife',vuelo:'pueblo',bahia:'caza'},
 datos:[['El manglar cuida la costa de las tormentas y es guardería de peces.','Mangroves shelter the coast from storms and are a nursery for fish.'],['En 1723, Philip Ashton se escapó de los piratas y se escondió en Roatán. Lo contó él mismo en un libro.','In 1723, Philip Ashton escaped from pirates and hid on Roatán. He told the story himself in a book.'],['Oak Ridge: pueblo pescador de Roatán donde la lancha es el transporte de todos los días.','Oak Ridge: a fishing town in Roatán where boats are everyday transport.'],['Casa sobre pilotes: levantada para quedar arriba del agua… y de los jejenes.','House on stilts: raised above the water, and above the sandflies!']],
 segs:{llegada:[{t:0,id:'llegada',es:'la llegada',en:'the arrival',l:'¡Bajá al canal y seguí la luz verde!',le:'Fly down to the channel and follow the green light!',tip:'oak_pierde_2',voz:'oak_ruta_vuelta_2'}],
 canales:[
  {t:0,id:'canales',es:'los canales',en:'the channels',l:'¡Entre las casas!',le:'Between the houses!',tip:'oak_pierde_2',voz:'oak_ruta_canal_2',voces:['oak_ruta_canal_1','isla_saludo_1','isla_aviso_2'],dice:[[4.5,'isla_saludo_1',0]],dato:[3,3]},
  {t:8,id:'casas',es:'las casas sobre el agua',en:'the houses over the water',l:'¡No le pierdas la luz!',le:'Don’t lose the light!',tip:'oak_pierde_2',voz:'oak_ruta_canal_1',voces:['isla_aviso_1','isla_animo_1'],dice:[[8.8,'isla_aviso_1',1]],avisa:[[10.4,'¡Por debajo de la casa!','Under the house!']]},
  {t:15.5,id:'muelle',es:'el muelle',en:'the dock',l:'¡Que no se te vaya!',le:'Don’t let him get away!',tip:'oak_pierde_2',voz:null,voces:['isla_animo_2','isla_aviso_3'],dice:[[19,'isla_aviso_3',2]],avisa:[[23,'¡Subite al muelle!','Up onto the dock!']],fx:[[18.5,'gaviotas',.5]]}],
 boca:[{t:0,id:'boca',es:'la boca del manglar',en:'the mouth of the mangroves',l:'¡Se mete al manglar!',le:'He’s heading into the mangroves!',tip:'oak_tip_manglar',voz:'oak_ruta_manglar_1',voces:['oak_manglar_1','oak_manglar_2','oak_regla_1'],dice:[[3,'oak_regla_1',2],[8.4,'oak_manglar_1',2],[10,'oak_manglar_2',2]]}],
 manglar:[
  {t:0,id:'entrada',escena:'cortina',es:'el manglar',en:'the mangroves',l:'¡Seguí la luz verde!',le:'Follow the green light!',tip:'oak_pierde_2',voz:'oak_ruta_manglar_1',voces:['oak_pir_marca','oak_pir_boca_1','oak_pir_boca_2'],dice:[[2.2,'oak_pir_boca_1',2]],dato:[2.8,0]},
  {t:8,id:'laberinto',es:'el laberinto de raíces',en:'the root maze',l:'¡No le pierdas la luz!',le:'Don’t lose the light!',tip:'oak_pierde_2',voz:'oak_ruta_manglar_2',voces:['oak_pir_marca','oak_pir_lab_2','oak_pir_barco_1'],dice:[[10.6,'oak_pir_lab_2',2]]},
  {t:15,id:'barco',es:'el barco hundido',en:'the sunken ship',l:'¡El barco hundido! Entrá por el medio',le:'The sunken ship! Go through the middle',tip:'oak_pierde_2',voz:'oak_pir_barco_1',voces:['oak_pir_barco_2','oak_pir_cofre_2'],dice:[[17.6,'oak_pir_barco_2',2]],fx:[[15.3,'casco_cruje',.7],[19.8,'tunel_sale',.5]],sale:'naufrago'}],
 arrecife:[
  {t:0,id:'arrecife',es:'el arrecife',en:'the reef',escena:'naufrago',l:'¡Sobre el arrecife!',le:'Over the reef!',tip:'oak_pierde_2',voz:'oak_meta',voces:['oak_ojo_corriente','oak_ojo_boya','oak_ojo_tiburon']},
  {t:10,id:'ola',es:'la ola',en:'the wave',l:'¡Agarrá esa ola!',le:'Catch that wave!',tip:'oak_pierde_2',voz:'oak_ruta_ola_1',voces:['oak_ruta_ola_2','oak_ojo_tiburon'],dice:[[15.5,'oak_ruta_ola_2',2]]}],
 vuelo:[{t:0,id:'vuelo',es:'el vuelo',en:'the flight',l:'¡Al aire! Subí y bajá',le:'Up in the air! Move up and down',tip:'oak_pierde_2',voz:null,voces:['oak_vuelo_1','oak_ojo_rafaga','oak_ruta_bahia_1']},
  {t:11.9,id:'mar',es:'la vuelta a la bahía',en:'the turn to the bay',l:'¡Hacia la bahía!',le:'On to the bay!',tip:'oak_pierde_2',voz:'oak_ruta_bahia_1'}],
 bahia:[{t:0,id:'bahia',es:'la bahía',en:'the bay',l:'¡A la bahía! Quitale el jade',le:'To the bay! Get the jade back',tip:'oak_tip_bahia',voz:'oak_cohetes_1',voces:['oak_emb_1','oak_emb_2','oak_emb_3','oak_nervio_1','oak_nervio_2','oak_golpe_1','oak_golpe_2','cor_guaz_olla','oak_risa_1','oak_prov_5','oak_gana_2']}]},
 auto:{llegada:{desde:2.5,cada:[3,2.6,2.2],agua:['remolino'],aire:['aro']},canales:{desde:3,cada:[3.4,2.6,2],agua:['boya','red','columna','gris','boya','tronco','remolino']},boca:{desde:2.5,cada:[3,2.3,1.8],agua:['remolino','boya','tronco']},arrecife:{desde:2.5,cada:[3.2,2.5,1.9],agua:['corriente','boya','aleta','remolino','columna'],aire:['aro']},vuelo:{desde:2.4,cada:[2.6,2,1.6],aire:['aro','pelicano','rafaga','aro','pelicano'],agua:['remolino']},bahia:{desde:99,cada:[9,9,9]}},
 bajo:{llegada:-1.9},
 oculto:{llegada:[[0,6.6]],vuelo:[[.7,2.3],[4.3,7],[9.3,11.9]]},
 peligros:{
 llegada:[{k:'aro',t:2.4,x:-.6,h:-.8,lv:0},{k:'aro',t:4,x:.7,h:-.9,lv:0},{k:'aro',t:5.6,x:0,h:-1,lv:0},{k:'rafaga',t:3.3,x:.8,lv:1}],
 /* arrecife: de 13,5 s en adelante la ola manda y va libre */
 arrecife:[{k:'gris',t:6,x:1.2,lv:1},{k:'gris',t:10,x:1.1,lv:2},{k:'boya',t:3.3,x:1,lv:0},{k:'aleta',t:5,x:-.6,lv:0},{k:'remolino',t:6.7,x:1.1,lv:0},{k:'corriente',t:8.2,x:-.4,lv:0},{k:'boya',t:9.3,x:-1,lv:0},{k:'columna',t:10.7,x:.9,lv:0},{k:'aleta',t:12.7,x:.5,lv:0},
  {k:'boya',t:4.2,x:-1.3,lv:1},{k:'boya',t:7.5,x:-1.4,lv:1},{k:'remolino',t:11.6,x:1.2,lv:2}],
 vuelo:[{k:'gris',t:3.5,x:.2,lv:1},{k:'gris',t:10.4,x:.8,lv:1},{k:'gris',t:16,x:-.8,lv:0},{k:'gris',t:13.2,x:-1,lv:2},{k:'aro',t:2.7,x:-.3,lv:0},{k:'pelicano',t:4.3,x:.7,lv:0},{k:'aro',t:5.5,x:-1.1,lv:0},{k:'rafaga',t:6.9,x:.8,lv:0},{k:'aro',t:8.2,x:.9,lv:0},{k:'pelicano',t:9.6,x:-.6,lv:0},{k:'aro',t:11,x:0,lv:0},{k:'rafaga',t:12.5,x:-.9,lv:0},{k:'pelicano',t:14,x:.5,lv:0},{k:'aro',t:15.3,x:-1.2,lv:0},{k:'rafaga',t:16.8,x:.9,lv:0},{k:'aro',t:18.2,x:.6,lv:0},
  {k:'pelicano',t:7.6,x:-.8,lv:1},{k:'pelicano',t:12,x:1,lv:1},{k:'pelicano',t:19.3,x:-.9,lv:1}],
 boca:[
  {k:'remolino',t:2.6,x:1,lv:0},{k:'red',t:4.3,x:-.7,lv:0},{k:'boya',t:6.4,x:.9,lv:1},{k:'boya',t:7.3,x:-.9,lv:0},{k:'tronco',t:9.1,x:0,w:9,lv:0},{k:'remolino',t:10.8,x:.9,lv:0},{k:'boya',t:12,x:-1,lv:1},
  {k:'tronco',t:13.7,x:-1.5,w:3.4,lv:0},{k:'remolino',t:15.1,x:.9,lv:2},{k:'red',t:16.2,x:.8,lv:1},{k:'remolino',t:17.4,x:-1,lv:0}],
 manglar:[
  {k:'remolino',t:4.2,x:.9,lv:0},{k:'tronco',t:7.2,x:-1.5,w:3.4,lv:0},{k:'remolino',t:9.6,x:-.4,lv:1},{k:'red',t:10.3,x:-.5,lv:1},{k:'marca',t:5.38,x:2.1,lv:0},{k:'marca',t:10.62,x:2.1,lv:0},{k:'marca',t:12.5,x:2.1,lv:0},{k:'tronco',t:13.2,x:0,w:9,lv:0},
  {k:'remolino',t:6,x:-1.6,lv:2},{k:'red',t:8.6,x:.9,lv:2},{k:'remolino',t:14.6,x:.5,lv:1},{k:'remolino',t:15.9,x:-.7,lv:2},{k:'barril',t:18.7,x:0,lv:0}]}
};
