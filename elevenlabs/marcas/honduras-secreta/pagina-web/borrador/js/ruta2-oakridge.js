/* Honduras Secreta · Ruta Catracha V2 · Oak Ridge, Roatán (inspirado en el pueblo; trazado de ficción).
   El pueblo (piezas, terreno, choques) viene de m3d/ruta/oak_ridge.json. Aquí va solo el recorrido:
   guia: curva por donde fluye la aventura [x, y, z, medio ancho libre]; y>0 = vuelo. Se anda libre alrededor.
   Otro lugar = otro archivo igual, con su vehículo (ver VEH en ruta2.js). */
export default {id:'m1_oak_ridge',lugar:'oak_ridge.json',vehiculo:'tabla',aire:'alas',inicio:52,
 guia:[[4,0,118,34],[0,0,80,26],[0,0,40,13],[0,0,0,10.5],[10,0,-60,10.5],[-8,0,-130,11],[-20,0,-200,12],[5,0,-270,11],[40,0,-330,5],[90,0,-385,3.4],[160,0,-400,3.4],[230,0,-370,3.4],[270,0,-310,3.4],[285,0,-250,3.4],[290,0,-200,8],[294,0,-150,40],[298,0,-100,45],
  [290,24,-46,46],[256,46,2,46],[186,55,18,40],[110,50,-40,36],[42,37,-122,30],[-4,29,-176,32],[-54,28,-172,34],[-68,31,-118,34],[-30,23,-62,24],[0,12.5,-2,13],[0,6.5,74,26],[24,0,156,44],[86,0,176,40],[160,0,186,40],[240,0,214,42],[300,0,270,44],[306,0,345,44],[250,0,405,44],[160,0,425,44],[70,0,400,44],[16,0,335,44],[10,0,258,44],[60,0,205,44],[140,0,190,42],[240,0,180,42],[320,0,172,42],[395,0,184,48],[470,0,176,60],[552,0,186,80]],
 zona:{pueblo:3,iglesia:6,mangle:9,mar:14,ola:16,vuelo:17,sobre:21,baja:26,agua:28,chatarra:29,tiburon:34,fin:44},
 llegada:{seg:8.2,cam:[[-190,60,250],[-104,46,180],[-34,21,124],[-5,7,88]],mira:[[0,6,-120],[0,4,-90],[0,2,-20],[0,1.2,58]]},
 /* monedas: pocas y marcando la ruta interesante: [s, lado, alto, cuántas, forma(0 línea · 1 arco de salto · 2 curva), lado final] */
 monedas:[[70,3,.9,4,2,-2],[100,-2.2,0,5,3,0],[126,-2.2,0,3,3,0],[136,-2.2,6.2,4,1,0],[172,0,.9,4,2,1],[196,1,.9,3,0,0],[250,4,.9,4,2,-3],[322,-4,.9,4,2,2],[480,0,.9,4,0,0],[640,0,.9,4,0,0],[770,0,.9,4,0,0]],
 vuelo:[[1040,0,33],[1130,6,52],[1230,-7,51],[1330,4,36],[1470,3,31],[1590,0,20],[1665,0,11]],
 /* lanchas sueltas [pieza, s, lado, vaivén, ritmo, giro]; cada nivel usa las primeras N */
 deriva:[['lancha',232,0,4,.55,1.2],['cayuco',292,0,4.5,.7,1.4],['lancha_b',176,6.5,2.5,.6,1.1],['cayuco',84,0,4,.8,1.5],['lancha',318,1,3.5,.8,1.3],['lancha_b',262,-1,4.5,.9,1.2],['cayuco',212,0,5,1,1.5]],
 bufaderos:[[858,-7],[884,6],[912,-3]],
 voces:{pueblo:'lug_m1_canales',familias:'lug_m1_familias',mangle:'lug_m1_manglar',vuelo:'lug_m1_vuelo',bahia:'lug_m1_bahia',llegada:'lug_m1_llegada'},
 /* cosas ancladas en la bahía para zigzaguear: [id,x,z,rumbo] */
 /* tramos: datos. tipo = qué estorbos trae (nasas · raices · ola · final); desde = [zona, metros] y ahí queda el punto de control; seg lo usa el servidor.
    Para meter uno en medio (el manglar de los piratas) se agrega aquí con su zona en la guía */
 tramos:[{id:'canales',tipo:'nasas',es:'Canales',en:'Channels',l:'Alcanzá a Don Guazalo antes del arrecife',le:'Catch Don Guazalo before the reef',voz:'oak_meta',tip:'oak_tip_canal'},{id:'manglar',tipo:'raices',desde:['mangle',-4],es:'Manglar',en:'Mangroves',l:'¡Al manglar! Seguí su luz',le:'Into the mangroves! Follow his light',voz:'oak_ruta_manglar_1',escena:'cortina',tip:'oak_tip_manglar'},{id:'ola',tipo:'ola',desde:['mar',-10],es:'La ola',en:'The wave',l:'¡La ola! Deslizá hacia arriba en la cresta',le:'The wave! Swipe up at the crest',tip:'oak_tip_ola'},{id:'bahia',tipo:'final',desde:['agua',4],es:'Bahía',en:'The bay',l:'Cuando eche humo, embestilo. Son tres',le:'When he smokes, ram him. Three times',voz:'oak_ruta_bahia_1',tip:'oak_tip_bahia'}],
 /* escenas en video por momento. Cada renglón usa la primera que exista en vid/ruta/cines.json; si no hay ninguna, el juego sigue solo */
 cines:{inicio:[['oak_prologo'],['oak_robo','oak_intro','c1_apertura']],cortina:[['oak_cortina','oak_manglar']],naufrago:[['oak_naufrago']],final:[['oak_voz'],['oak_color','oak_final_gana']],pierde:[['oak_pierde','oak_final_pierde']]},
 /* el muelle viejo que revienta: tapa de l0 a l1 y deja libre el otro lado */
 bloqueos:[{s:246,l0:-11,l1:1.2}],
 /* lanchas que cruzan el canal: [s, sentido] */
 cruces:[[176,1],[372,-1]],
 bahia:[['barco_pesca',118,160,.5],['lancha',150,184,1.9],['lancha_b',196,166,1.2],['barco_pesca',236,198,2.4],['lancha',268,172,.3],['cayuco',300,186,1.1],['barco_pesca',352,164,1.2],['lancha_b',372,190,2.2],
  /* cayos de mangle */...[[150,322],[196,300],[118,290],[-40,300],[352,300],[180,132],[420,140],[455,226],[520,128],[540,240]].flatMap(([x,z],k)=>[...Array(9)].map((_,i)=>[i%4===3?'palma_a':'mangle',x+Math.cos(i*2.4+k)*i*1.5,z+Math.sin(i*2.4+k)*i*1.1,i+k]))],
 /* escondites [s, lado, alto, segundo mínimo]. El ORDEN y la cantidad deben coincidir con ruta_race_spots del servidor */
 boletos:[[195,-3.6,1,5],[276,-8.5,1,9],[806,-3,1,27],[1230,-8,57,38],[1684,8,8.5,47],[1960,-13,1,54]],
 cofres:[[300,8.5,0,10],[905,15,0,31],[1870,-14,0,51],[1990,13,0,56]],
 extra:[/* piezas añadidas al pueblo para tener dónde subirse: [id, punto s de la guía, lado, giro] */['muelle_rampa',108,-2.2,0],['galera',121.6,-2.2,0],/* casas sobre el canal: se rodean o se pasa por debajo */['or_casa_c',246,4.8,0,1],['or_casa_a',308,-4.8,0,1]]};
