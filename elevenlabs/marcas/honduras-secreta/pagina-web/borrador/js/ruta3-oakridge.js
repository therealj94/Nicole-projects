/* Oak Ridge con fondo real: textos, voces, tramos y estorbos. Los videos y su agua libre los da Lugares (data/ruta_real).
   segs[t] = segundo del video donde empieza (y punto de control) · peligros: t = segundo en que Colmillín llega, x = metros a los lados,
   lv 0 en todos los niveles · 1 desde Aventurero · 2 solo Leyenda */
const N={explorador:{gz:29000,jade:23500,med:[0,5200,6600,7600],est:2600,esc:40},aventurero:{gz:24500,jade:21300,med:[0,5200,7000,8300],est:3400,esc:32},leyenda:{gz:23500,jade:19500,med:[0,5400,7200,8700],est:4200,esc:27}};
export default {
 clave:'hsg_ruta3',m:null,titulo:['Oak Ridge','Oak Ridge'],lugar:'Roatán, Honduras',rotulo:.3,
 intro:['Don Guazalo se lleva el pedazo de jade por el manglar donde cuentan que se escondían los piratas. Sin él, Oak Ridge pierde sus colores. ¡Seguí la luz verde!','Don Guazalo is taking the piece of jade through the mangroves where, they say, pirates used to hide. Without it, Oak Ridge loses its colors. Follow the green light!'],
 logro:['Con tus chispas de jade, el manglar recuperó su color. Don Guazalo sigue adelante: lo lograste','Your jade sparks gave the mangroves their colour back. Don Guazalo is still ahead: you did it'],
 cines:{inicio:[['oak_prologo'],['oak_robo']],final:[['oak_naufrago']],pierde:[['oak_pierde']]},
 musica:'piratas',niveles:N,descubre:/^$/,
 orden:['manglar'], /* de reserva; manda data/ruta_real/indice.json */
 datos:[['El manglar cuida la costa de las tormentas y es guardería de peces.','Mangroves shelter the coast from storms and are a nursery for fish.'],['En 1723, Philip Ashton se escapó de los piratas y se escondió en Roatán. Lo contó él mismo en un libro.','In 1723, Philip Ashton escaped from pirates and hid on Roatán. He told the story himself in a book.']],
 segs:{manglar:[
  {t:0,id:'boca',es:'la boca del manglar',en:'the mouth of the mangroves',l:'¡Seguí la luz verde!',le:'Follow the green light!',tip:'oak_pierde_2',voz:'oak_ruta_manglar_1',voces:['oak_pir_marca','oak_pir_boca_1','oak_pir_boca_2'],dice:[[2.2,'oak_pir_boca_1',2]],dato:[2.8,0]},
  {t:8,id:'laberinto',es:'el laberinto de raíces',en:'the root maze',l:'¡No le pierdas la luz!',le:'Don’t lose the light!',tip:'oak_pierde_2',voz:'oak_ruta_manglar_2',voces:['oak_pir_marca','oak_pir_lab_2','oak_pir_barco_1'],dice:[[10.6,'oak_pir_lab_2',2]]},
  {t:15,id:'barco',es:'el barco hundido',en:'the sunken ship',l:'¡El barco hundido! Entrá por el medio',le:'The sunken ship! Go through the middle',tip:'oak_pierde_2',voz:'oak_pir_barco_1',voces:['oak_pir_barco_2','oak_pir_cofre_2'],dice:[[17.6,'oak_pir_barco_2',2]],fx:[[15.3,'casco_cruje',.7],[19.8,'tunel_sale',.5]]}]},
 peligros:{manglar:[
  {k:'remolino',t:4.2,x:.9,lv:0},{k:'tronco',t:7.2,x:-1.5,w:3.4,lv:0},{k:'remolino',t:9.6,x:-.4,lv:1},{k:'red',t:10.3,x:-.5,lv:1},{k:'marca',t:5.38,x:2.1,lv:0},{k:'marca',t:10.62,x:2.1,lv:0},{k:'marca',t:12.5,x:2.1,lv:0},{k:'tronco',t:13.2,x:0,w:9,lv:0},
  {k:'remolino',t:6,x:-1.6,lv:2},{k:'red',t:8.6,x:.9,lv:2},{k:'remolino',t:14.6,x:.5,lv:1},{k:'remolino',t:15.9,x:-.7,lv:2},{k:'barril',t:18.7,x:0,lv:0}]}
};
