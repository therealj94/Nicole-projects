/* Ruta Catracha · Capítulo 1: «La noche que se rompió el cielo» (Roatán → La Mosquitia).
   Solo datos: lugares, obstáculos, misiones y escenas. El motor es js/ruta.js; el guion y los nombres de archivos, ruta/BIBLIA_CAP1.md.
   Datos de lugares: colmillin-ia/datos_generales.md y mas_destinos_fiestas_historia.md (los mismos de Vuelo y Trivia). */

/* ================= obstáculos =================
   uv: [normal, reacción] · w ancho en metros · cw medio ancho de choque · c0/c1 alto mínimo/máximo de choque · full: ocupa los 3 carriles
   per: está en el atlas de personajes · soft: se dibuja con el atlas de efectos · an: animación */
export const KINDS={
 /* feria */
 vaca:{uv:['vaca0','vaca1'],w:1.75,cw:.52,c1:9,an:'resp',snd:'vaca',txt:['¡Muuu! Permiso','Moo! Excuse you']},
 chompipe:{uv:['chom0','chom1'],w:1.15,cw:.36,c1:9,an:'camina',txt:['¡Gluglú!','Gobble!']},
 baleadas:{uv:['bale0','bale1'],w:2,cw:.58,c1:9,an:'resp',txt:['¡Mis baleadas!','My baleadas!']},
 perro:{uv:['perro0'],w:1.65,cw:.5,c1:.55,an:'resp',snd:'perro',look:.01,txt:['Zzz… ¿guau?','Zzz… woof?']},
 cangre:{uv:['cangre'],w:1.5,cw:.5,c1:.45,an:'fila',snd:'cangrejos',txt:['¡Tenaza!','Pinch!']},
 guir:{uv:['guir'],w:7.4,cw:3.4,c0:1.02,c1:3.2,y:1.12,full:1,an:'viento',noflip:1,nosh:1,txt:['¡La decoración!','The decorations!']},
 petardo:{soft:'fuego',w:1.25,cw:.42,c1:.62,an:'chispa',txt:['¡Chispas!','Sparks!']},
 /* mar */
 peli:{uv:['peli0','peli1'],w:1.35,cw:.4,c1:9,y:-.12,an:'boya',snd:'pelicano',txt:['¡Estaba dormido!','I was asleep!']},
 flota:{uv:['flot0','flot1'],w:1.6,cw:.48,c1:9,y:-.12,an:'boya',txt:['¡Mi siesta!','My nap!']},
 lancha:{uv:['lancha'],w:1.7,cw:.5,c1:9,y:-.1,an:'boya',txt:['¡Ey, cipote!','Hey, kiddo!']},
 pila:{uv:['pila'],w:1.7,cw:.52,c1:9,y:-.12,an:'boya',txt:['¡Barriles!','Barrels!']},
 boyas:{uv:['boyas'],w:6.4,cw:3.4,c1:.45,y:-.02,full:1,an:'boya',noflip:1,txt:['¡Las boyas!','The buoys!']},
 oleaje:{soft:'corona',w:7,cw:3.4,c1:.62,y:-1.05,full:1,an:'espuma',nosh:1,txt:['¡Splash!','Splash!']},
 muelle:{uv:['muelle'],w:7.6,cw:3.6,c0:1.02,c1:3,y:-1.95,full:1,an:'nada',noflip:1,nosh:1,txt:['¡La cabeza!','Mind your head!']},
 tibu:{uv:['tib1'],w:2.1,cw:.56,c1:9,y:-.35,an:'boya',noflip:1,txt:['¡Solo quería saludar!','I just wanted to say hi!']},
 tibsalto:{uv:['tib0'],w:5.2,cw:2.2,c0:1,c1:3.4,y:1.05,full:1,an:'nada',noflip:1,nosh:1,txt:['¡Púchica!','Whoa!']},
 /* tormenta */
 pelv:{uv:['pelv0','pelv1'],w:1.7,h:.8,cw:.5,an:'vuela',snd:'pelicano',txt:['¡Mi pescado!','My fish!']},
 gavi:{uv:['gavi'],w:1.5,h:.7,cw:.45,an:'vuela',txt:['¡Mío!','Mine!']},
 vacavuela:{uv:['vaca0','vaca1'],w:1.7,h:1.4,cw:.55,an:'gira',snd:'vaca',txt:['¿Muuu?','Moo?']},
 barrilete:{uv:['barri'],w:1,h:1.45,cw:.38,an:'viento',txt:['¡Mi barrilete!','My kite!']},
 barriles:{uv:['pila'],w:1.4,h:.95,cw:.5,an:'gira',txt:['¡Barriles voladores!','Flying barrels!']},
 mastil:{uv:['mastil'],w:2.3,cw:.34,c1:9,y:-.3,an:'nada',txt:['¡El mástil!','The mast!']},
 tromba:{soft:'tromba',w:4.2,cw:.62,c1:9,y:-.3,an:'tromba',nosh:1,txt:['¡Qué remolino!','What a twister!']},
 rayo:{soft:'rayo2',w:3.6,cw:.42,c1:9,y:-.2,an:'rayo',nosh:1,txt:['¡Ay, mis plumas!','Ow, my feathers!']},
 /* playa */
 castillo:{uv:['castillo'],w:1.9,cw:.56,c1:9,an:'nada',txt:['¡Mi castillo!','My castle!']},
 madera:{uv:['tronco'],w:1.9,cw:.6,c1:.62,y:-.14,an:'nada',txt:['¡Auch, la uña!','Ouch, my toe!']},
 pelit:{uv:['peli0','peli1'],w:1.35,cw:.4,c1:9,an:'resp',snd:'pelicano',txt:['¡Estaba dormido!','I was asleep!']},
 hamaca:{uv:['hamaca'],w:7.4,cw:3.4,c0:1.02,c1:3.4,y:-.05,full:1,an:'viento0',noflip:1,txt:['¡Cinco minutitos más!','Five more minutes!']},
 /* río */
 danto:{uv:['danto0','danto1'],w:1.7,cw:.52,c1:9,y:-.1,an:'boya',txt:['¡Mi sombrero de hoja!','My leaf hat!']},
 lagarto:{uv:['lag0','lag1'],w:1.75,cw:.55,c1:9,y:-.1,an:'boya',txt:['¡Con permiso!','Pardon me!']},
 garrobo:{uv:['gar0','gar1'],w:1.4,cw:.46,c1:.6,an:'resp',txt:['¡Estoy asoleándome!','I was sunbathing!']},
 piedras:{uv:['piedras'],w:1.7,cw:.54,c1:9,y:-.1,an:'nada',stat:1,txt:['¡Piedra!','Rock!']},
 pescador:{uv:['pescador'],w:1.5,cw:.45,c1:9,y:-.1,an:'boya',txt:['¡Me espantás los peces!','You scared the fish!']},
 tronco:{uv:['tronco'],w:6.2,cw:3.4,c1:.6,y:-.95,full:1,an:'boya',noflip:1,txt:['¡Tronco!','Log!']},
 arco:{uv:['arco'],w:8.4,cw:3.7,c0:1.05,c1:4,y:-2.05,full:1,an:'nada',noflip:1,nosh:1,txt:['¡La cabeza!','Mind your head!']},
 mono:{uv:['mono0','mono1'],w:.95,h:1.5,cw:.36,an:'mece',txt:['¡Mi banano!','My banana!']},
 /* lo que lanza Don Guazalo */
 coco:{soft:'coco',w:.75,cw:.36,c1:9,an:'nada',thr:1,txt:['¡Coco!','Coconut!'],snd:'choque'},
 olla:{per:1,uv:['olla'],w:1.15,h:.9,cw:.42,c1:9,an:'nada',thr:1,snd:'olla',txt:['¡La olla de los frijoles!','The bean pot!']},
 llanta:{per:1,uv:['llanta'],w:1.15,h:1.15,cw:.42,c1:.72,an:'rueda',thr:1,txt:['¡Llantazo!','Tire hit!']},
 hama:{per:1,uv:['hama'],w:6,h:2.6,cw:3.3,c0:1.02,c1:3.4,y:.92,full:1,an:'viento0',noflip:1,nosh:1,thr:1,txt:['¡Enredado!','Tangled!']},
 llantas:{per:1,uv:['llanta'],w:1.1,cw:.55,c1:.6,y:-.42,an:'rueda',thr:1,txt:['¡Llantazo!','Tire hit!']}
};

/* ================= lugares ================= */
const SELVA=[{k:['alto','ceiba'],n:13,x:[9,16],h:[11,17],y:-.4,tone:[.7,.95]},{k:['corozo','liana'],n:12,x:[6.2,9],h:[6,9],y:-.3,tone:[.8,1.02]},{k:['helecho','platanillo','hojas'],n:22,x:[4.7,6.6],h:[1.4,2.6],y:-.15,tone:[.82,1.1]}];
export const PLACES={
 feria:{id:'feria',mode:'tierra',es:'Roatán',en:'Roatán',fes:'La isla más grande de Islas de la Bahía',fen:'The largest of the Bay Islands',mus:'feria',mus2:'olas_loop',
  sky:'sky_tarde',atlas:'a_sc_feria',obs:'a_feria',sd:[1,0],side:{t:'t_sand',half:3.5,amp:.35,h0:-.95,h1:-.12,hill:.5,sc:.13,wet:1.2},
  road:{t:'t_tabla',sc:.19,half:2.85,skirt:.55},water:{y:-.95,deep:[.05,.20,.27],shal:[.12,.42,.44],sun:[1,.72,.42],half:60,flow:.5,foam:0,ref:.45,spark:1},
  scn:[{k:'poste',n:8,fix:1,x:[3.05,3.05],h:[4.3,4.3],y:-.05,noflip:1,sway:0},{k:'puesto',n:5,x:[6.2,7],h:[3.1,3.4],y:-.2,side:-1,sway:0,noflip:1},{k:'carrusel',n:2,x:[10,11],h:[5.4,5.4],y:-.1,side:-1,sway:0,off:.4},{k:'palma',n:9,x:[8,15],h:[7,10],y:-.2,side:-1,tone:[.6,.85]},
   {k:'casa',n:3,x:[12,16],h:[5,6],y:-.95,side:1,sway:0},{k:'velero',n:4,x:[8,22],h:[5,7],y:-1,side:1,sway:0},{k:'islote',n:2,x:[26,38],h:[7,9],y:-1,side:1,sway:0}],
  rays:{k:'halo',n:16,h:[1.9,2.4],x:2.9,x1:3.2,y:2.5,a:.85},ob:{block:['vaca','chompipe','baleadas','peli_t'],low:['perro','cangre'],high:['guir'],cross:['chompipe']},
  fog:[.98,.72,.50],fogHi:[.80,.60,.62],fogN:.0085,mist:.30,night:{tint:[.58,.46,.62],fog:[.42,.24,.36],fogHi:[.22,.16,.36]},tint:[1.08,.96,.90],con:1.08,sat:1.12,skyS:420,dust:.85,by:-.00042,amb:{k:'chispa',add:1,n:9,s:[.08,.2],vy:.5,a:.8}},
 mar:{id:'mar',mode:'agua',veh:'tabla',es:'Arrecife de Roatán',en:'Roatán Reef',fes:'Parte del segundo arrecife de barrera más grande del mundo',fen:'Part of the second largest barrier reef in the world',mus:'arrecife',mus2:'olas_loop',
  sky:'sky_roatan',atlas:'a_sc_roatan',obs:'a_mar',sd:[1,0],side:{t:'t_sand',half:9.5,amp:1.1,h0:-.35,h1:.4,hill:1.2,sc:.13,wet:1.6},
  water:{deep:[.00,.36,.50],shal:[.18,.80,.78],sun:[1,1,.94],half:60,flow:1,foam:0,ref:.34,spark:.9,caus:.55},
  scn:[{k:['palma','palmas'],n:16,x:[12,19],h:[7,11],y:.3,side:-1},{k:['hojas','platanillo'],n:10,x:[11,14],h:[1.4,2.4],y:.2,side:-1},{k:'casa',n:3,x:[13,16],h:[5,6],y:-.1,side:1,sway:0},{k:'velero',n:4,x:[9,22],h:[5,8],y:-.15,side:1,sway:0},{k:'islote',n:3,x:[24,40],h:[7,10],y:-.2,side:1,sway:0}],
  ob:{block:['peli','flota','lancha','pila'],low:['boyas','oleaje'],high:['muelle'],cross:['pila']},
  fog:[.52,.79,.87],fogHi:[.72,.88,.97],fogN:.0062,mist:.18,tint:[1.02,1.02,1],con:1.05,sat:1.12,skyS:420},
 torm:{id:'torm',mode:'aire',es:'Mar Caribe',en:'Caribbean Sea',fes:'De Roatán a La Mosquitia, por el cielo',fen:'From Roatán to La Mosquitia, through the sky',mus:'tormenta',mus2:'viento_loop',
  sky:'sky_torm',atlas:'a_torm',obs:'a_torm',water:{deep:[.02,.09,.14],shal:[.09,.24,.29],sun:[1,.85,.6],half:60,flow:2.2,foam:0,ref:.55,spark:.55},
  scn:[{k:'lanchon',n:2,x:[16,26],h:[2,2.6],y:-.2,sway:0},{k:'mastil',n:3,x:[9,18],h:[7,9],y:-.6,sway:0}],
  ob:{bird:['vacavuela','pelv','gavi','barrilete','barriles'],col:['mastil','tromba','rayo'],bar:null},
  fog:[.40,.44,.50],fogHi:[.42,.47,.56],fogN:.0105,mist:.42,tint:[.96,1,1.08],con:1.1,sat:.98,skyS:430,obTone:.95,amb:{k:'raya',add:1,n:46,s:[.25,.5],vy:-15,a:.42}},
 playa:{id:'playa',mode:'tierra',es:'La Mosquitia',en:'La Mosquitia',fes:'Costa del Caribe, departamento de Gracias a Dios',fen:'Caribbean coast, department of Gracias a Dios',mus:'tortugas',mus2:'olas_loop',
  sky:'sky_moski',atlas:'a_sc_roatan',obs:'a_playa',sd:[1,0],side:{t:'t_sand',half:3.6,amp:.3,h0:-.02,h1:.12,hill:1.3,sc:.13,wet:.01},
  road:{t:'t_sand',sc:.13,half:4},water:{y:-.06,shore:3.5,deep:[.18,.42,.50],shal:[.50,.72,.72],sun:[1,.80,.72],half:60,flow:.4,foam:0,ref:.4,spark:.8},
  scn:[{k:['palma','palmas'],n:22,x:[9,18],h:[7,11],y:.4,side:-1,tone:[.72,.95]},{k:['hojas','platanillo'],n:16,x:[6.6,9.5],h:[1.2,2.2],y:.2,side:-1}],
  ob:{block:['castillo','pelit'],low:['madera','cangre'],high:['hamaca'],cross:null},
  fog:[1,.85,.80],fogHi:[.93,.80,.86],fogN:.0075,mist:.32,tint:[1.05,.98,.97],con:1.04,sat:1.08,skyS:430,dust:1.05},
 rio:{id:'rio',mode:'agua',veh:'cayuco',es:'Río Plátano',en:'Río Plátano',fes:'Reserva Patrimonio de la Humanidad desde 1982',fen:'Reserve, World Heritage Site since 1982',mus:'persecucion_1',mus2:'selva_loop',
  sky:'sky_platano',atlas:'a_selva',obs:'a_rio',side:{t:'t_mud',half:4.3,amp:.5,h0:-.3,h1:.45,hill:1.6,sc:.14,wet:1},
  water:{deep:[.10,.17,.11],shal:[.30,.36,.20],sun:[1,.95,.75],half:4.5,amp:.5,flow:1.1,foam:.7,ref:.4,spark:.6},
  scn:SELVA,rays:{n:8,h:[14,20],x:6,y:-1,a:.16},ob:{block:['danto','lagarto','piedras','pescador'],low:['tronco'],high:['arco'],cross:['danto']},
  fog:[.80,.88,.78],fogHi:[.88,.93,.86],fogN:.0135,mist:.55,tint:[1.03,1.02,.96],con:1.08,sat:1.1,skyS:420,amb:{k:'chispa',add:1,n:7,s:[.06,.14],vy:.2,a:.6}},
 rioa:{id:'rioa',mode:'aire',es:'Sobre el Río Plátano',en:'Above the Río Plátano',fes:'Reserva Patrimonio de la Humanidad desde 1982',fen:'Reserve, World Heritage Site since 1982',ob:{bird:['mono','olla','mono'],col:['liana'],bar:null}},
 riot:{id:'riot',mode:'tierra',es:'Selva del Río Plátano',en:'Río Plátano Rainforest',fes:'Reserva Patrimonio de la Humanidad desde 1982',fen:'Reserve, World Heritage Site since 1982',ob:{block:['danto_t','piedras','lagarto_t'],low:['garrobo','tronco_t'],high:['arco'],cross:null}}
};
KINDS.peli_t=Object.assign({},KINDS.peli,{y:0,an:'resp'});KINDS.danto_t=Object.assign({},KINDS.danto,{an:'resp',y:0});KINDS.lagarto_t=Object.assign({},KINDS.lagarto,{an:'resp',y:0});KINDS.tronco_t=Object.assign({},KINDS.tronco,{an:'nada',y:-.75});
PLACES.rioa=Object.assign({},PLACES.rio,PLACES.rioa,{mus:'persecucion_2',ob:{bird:['mono','olla'],col:null,bar:null}});
PLACES.riot=Object.assign({},PLACES.rio,PLACES.riot,{mus:'persecucion_3',water:null,road:{t:'t_mud',sc:.16,half:3.7},side:{t:'t_mud',half:2.9,amp:.25,h0:-.05,h1:.35,hill:1.6,sc:.14,wet:.01},dust:.7});

/* ================= escenas ================= v: voces de respaldo si el video no se puede ver */
export const CINES={
 c1_apertura:{es:'La noche de la feria',en:'The night of the fair',v:['c1_ap_1','c1_ap_2','c1_ap_3']},
 c1_rival:{es:'Don Guazalo escapa',en:'Don Guazalo escapes',v:['c1_ri_1','c1_ri_2']},
 c1_antes:{es:'Una luz en la niebla',en:'A light in the mist',v:['c1_an_1']},
 c1_final:{es:'El primer pedazo',en:'The first piece',v:['c1_fi_1','c1_fi_2','c1_fi_3']}};

/* ================= misiones =================
   len en metros · spd velocidad [inicio, final] · hard dificultad 0–1 [inicio, final] · cps puntos de control (fracción)
   init/row/tick/hud/stars reciben g (ayudas del motor) y g.st (estado). row devuelve true si ya puso la fila. */
const T=(g,a,b)=>g.EN()?b:a;
export const MISSIONS=[
{id:'1-1',es:'Noche de feria',en:'Fair Night',ic:'🎆',place:'feria',cin:'c1_apertura',cout:'c1_rival',ini:'m1_ini',fin:'m1_fin',mus:'feria',fx:['cohete_sube','cohete_revienta','explosion','vaca','perro','cangrejos','bum_grave'],vo:['cohetes','burla'],
 goal:['Alcanzá a Don Guazalo en la feria','Catch up with Don Guazalo at the fair'],st:[['Llegá al final del muelle','Reach the end of the pier'],['Chocá 2 veces o menos','Crash 2 times or fewer'],['Juntá las 8 monedas de jade','Collect all 8 jade coins']],
 len:900,spd:[11.2,15.8],hard:[0,.5],cps:[.36,.68],jade:8,riv:'g',
 night:g=>{const p=g.st.prog;return p<.3?0:Math.min(1,(p-.3)/.34)},
 stars:g=>[true,g.st.hitsN<=2,g.st.jade>=8],
 hud:g=>`<i class="j"></i>${g.st.jade}/8`,
 row(g,s,v,gap){const n=g.st.rowsN;
  if(g.first&&n<=5){const t=['b1','b1','low','b1','high'][n-1];g.lane(s,v,gap,t);return true}
  if(g.st.boom){if(Math.random()<.42){g.lane(s,v,gap,'low',{k:'petardo'});return true}return false}
  if(n%3===0){g.lane(s,v,gap,n%2?'b1':'b2',{k:'coco',thr:1});return true}return false},
 tick(g){const st=g.st;if(!st.boom&&st.prog>.66){st.boom=true;boom(g)}
  if(st.boom&&Math.random()<g.dt*1.9)g.firework();if(st.prog>.5&&!st.b1){st.b1=1;g.say('burla')}}},

{id:'1-2',es:'¡Tiburón!',en:'Shark!',ic:'🦈',place:'mar',ini:'m2_ini',fin:'m2_fin',mus:'arrecife',fx:['tiburon_salta','chapuzon','pelicano','bum_grave','latido','slowmo_in','slowmo_out'],vo:['tiburon'],
 goal:['Juntá las 3 chispas de jade en orden','Collect the 3 jade sparks in order'],st:[['Juntá las 3 chispas','Collect the 3 sparks'],['Chocá 1 vez o menos','Crash once or not at all'],['Rozá 5 obstáculos sin chocar','Skim past 5 obstacles']],
 len:0,spd:[12.2,16.4],hard:[.2,.62],cps:[],riv:null,
 init(g){g.st.gem=g.st.gem||0;g.st.gT=11;g.st.sh=0},
 stars:g=>[true,g.st.hitsN<=1,g.st.near>=5],
 hud:g=>[1,2,3].map(i=>`<i class="gem g${i}${g.st.gem>=i?' ok':g.st.gem===i-1?' on':''}">${i}</i>`).join('')+`<small>↯ ${Math.min(5,g.st.near)}/5</small>`,
 prog:g=>Math.min(1,(g.st.gem+Math.min(.9,g.st.gA||0))/3.35),
 row(g,s,v,gap){const st=g.st;if(st.gem>=3)return true;st.gT-=gap/v;st.gA=Math.max(0,1-st.gT/14);
  if(st.gT<=0){st.gT=5.5;g.gems(s,st.gem+1);return true}
  st.sh++;const lv=st.gem;
  if(st.sh>3&&st.sh%(4-lv)===0){const r=Math.random();if(lv===0||r<.45)g.shark(s,v,gap,lv>1?2:1);else if(r<.75)g.lane(s,v,gap,'high',{k:'tibsalto',leap:1});else g.lane(s,v,gap,'low',{k:'oleaje'});return true}
  return false},
 gem(g,n){const st=g.st;st.gem=n;st.gT=12;st.gA=0;st.cp=null;if(n<3){g.check()}else leap(g)},
 tick(g){const st=g.st;if(st.leapt){st.lpT=(st.lpT||0)+g.dt;if(st.lpT>4.2)g.win()}else g.fin(st.gem)}},

{id:'1-3',es:'El cielo roto',en:'The Broken Sky',ic:'⛈️',place:'torm',ini:'m3_ini',fin:'m3_fin',mus:'tormenta',fx:['trueno','rayo','bum_grave','vaca','slowmo_in','slowmo_out'],vo:['rayo'],
 goal:['Cruzá la tormenta por los anillos antes de que se cierre','Cross the storm through the wind rings before it closes'],st:[['Cruzá la tormenta','Cross the storm'],['Salí con 8 segundos o más','Get out with 8+ seconds left'],['Juntá las 8 monedas de jade','Collect all 8 jade coins']],
 len:960,spd:[12.6,17],hard:[.18,.72],cps:[.4,.72],jade:8,jadeEnd:4,riv:null,
 init(g){g.st.left=Math.max(g.st.left||0,13)},
 stars:g=>[true,g.st.left>=8,g.st.jade>=8],
 hud:g=>`<span class="tm${g.st.left<5?' low':''}">🌀 ${Math.max(0,g.st.left).toFixed(0)}s</span><i class="j"></i>${g.st.jade}/8`,
 dark:g=>1-Math.min(1,g.st.left/7),
 ring(g){g.st.left=Math.min(16,g.st.left+2);return '+2s'},
 row(g,s,v,gap){g.air(s,v,gap,{ring:.82});return true},
 tick(g){const st=g.st;if(st.tw)return;st.left-=g.dt;if(st.left<=0){st.left=0;g.lose(g.EN()?'The storm closed!':'¡Se cerró la tormenta!');return}
  if(!st.mast&&st.prog>.55){st.mast=true;mast(g)}
  st.thT=(st.thT||3)-g.dt;if(st.thT<=0){st.thT=4+Math.random()*4;g.thunder()}
  if(st.prog>=.985&&!st.tw){st.tw=true;twister(g)}}},

{id:'1-4',es:'Pasitos al mar',en:'Little Steps to the Sea',ic:'🐢',place:'playa',ini:'m4_ini',fin:'m4_fin',mus:'tortugas',fx:['cangrejos','pelicano','chapuzon','bum_grave','olas_loop'],vo:['ola'],
 goal:['Llevá las 12 tortuguitas al mar siguiendo las huellas','Lead the 12 baby turtles to the sea along the footprints'],st:[['Llegá con 8 tortuguitas o más','Arrive with 8+ turtles'],['Llegá con las 12','Arrive with all 12'],['Pisá 40 huellas seguidas','Step on 40 footprints in a row']],
 len:900,spd:[11.6,15.2],hard:[.25,.66],cps:[.35,.7],riv:null,
 init(g){if(g.st.tort==null)g.st.tort=12;g.st.steps=0},
 stars:g=>[true,g.st.tort>=12,g.st.bestSteps>=40],
 hud:g=>`🐢 ${g.st.tort}/12<small>🐾 ${g.st.steps}</small>`,
 hit(g){const st=g.st,n=Math.min(2,Math.max(0,st.tort-6));if(n){st.tort-=n;g.pop(T(g,`¡${n} tortuguitas se asustaron!`,`${n} turtles got scared!`),'h');st.lost=(st.lost||0)+n;st.lostT=2.6}st.steps=0},
 row(g,s,v,gap){g.beat(s,v,gap);if(g.st.lost>0&&g.st.lostT<=0){g.st.lost--;g.turtleItem(s-gap*.4)}return true},
 tick(g){const st=g.st;if(st.lostT>0)st.lostT-=g.dt;if(st.prog>=.985&&!st.wv){st.wv=true;wave(g)}}},

{id:'1-5',es:'La Chatarra',en:'The Junk Machine',ic:'🛠️',place:'rio',cin:'c1_antes',cout:'c1_final',ini:'m5_ini',fin:'m5_fin',mus:'persecucion_1',boss:1,fx:['chatarra_loop','olla','explosion','bum_grave','slowmo_in','slowmo_out'],vo:['m5_f2','m5_f3','tronco','burla'],
 goal:['Chocá La Chatarra con el mango turbo hasta desarmarla','Ram the Junk Machine with the turbo mango until it falls apart'],st:[['Recuperá el primer pedazo','Recover the first piece'],['Chocá 3 veces o menos','Crash 3 times or fewer'],['Usá los tres caminos: agua, aire y tierra','Use all three routes: water, air and land']],
 len:0,spd:[13.2,17.6],hard:[.42,.85],cps:[],riv:'c',HP:[2,2,3],
 init(g){const st=g.st;st.ph=st.ph||0;st.hp=this.HP[st.ph];st.wn=0;st.ways=st.ways||['agua'];st.fk=0},
 stars:g=>[true,g.st.hitsN<=3,g.st.ways.length>=3],
 hud(g){const st=g.st;return `<span class="hp">${this.HP.map((n,p)=>`<u>${Array.from({length:n},(_,i)=>`<i class="${p<st.ph||(p===st.ph&&i>=st.hp)?'x':''}"></i>`).join('')}</u>`).join('')}</span><small>${st.ways.map(w=>({agua:'🌊',aire:'🌤️',tierra:'🥾'}[w])).join('')}</small>`},
 prog(g){const st=g.st,H=this.HP;let d=0,t=0;H.forEach((n,p)=>{t+=n;d+=p<st.ph?n:p===st.ph?n-st.hp:0});return d/t},
 row(g,s,v,gap){const st=g.st;if(st.done)return true;if(st.fk===1){st.fk=2;g.fork(s+v*.9,['agua','aire','tierra']);return true}if(st.fk)return true;
  st.wn++;const N=3+st.ph;
  if(st.wn>N){st.wn=st.ph?1:0;g.ram(s,v,gap);return true}
  bossRow(g,s,v,gap,st.ph,st.wn);return true},
 ram(g){const st=g.st;st.hp--;if(st.hp>0){if(st.ph===2&&st.hp===1)g.say('m5_f3');return}
  if(st.ph<2){st.fk=1;g.say(st.ph===0?'m5_f2':'burla');g.riv.far=1}else{st.done=true;finale(g)}},
 fork(g,m){const st=g.st;if(!st.ways.includes(m))st.ways.push(m);st.ph++;st.fk=0;st.hp=this.HP[st.ph];st.wn=0;g.riv.far=0;return {agua:'rio',aire:'rioa',tierra:'riot'}[m]},
 mus3:g=>'persecucion_'+(g.st.ph+1)}
];

/* ================= patrones del jefe: se repiten y se aprenden ================= */
function bossRow(g,s,v,gap,ph,n){const air=g.st.mode==='aire';
 if(air){g.air(s,v,gap,{ring:.25,thr:ph>1?3:2});return}
 const P=[['b1','b2','low'],['b2','high','b2','low'],['b2','low','b2','high','b2']][ph],t=P[(n-1)%P.length];
 g.lane(s,v,gap,t,{thr:1,k:t==='low'?'llantas':t==='high'?'hama':n%2?'olla':'llanta'})}

/* ================= momentos grandes (cámara lenta, cámara, barras). Se pueden saltar con un toque ================= */
function boom(g){const E=g;g.clear(2.6);E.fxs('cohete_sube',.9);g.riv.scare=3;
 g.moment({t:3.1,slow:.3,cam:{y:-.7,ly:2.7,fov:10},say:'cohetes',at:.55,start(){g.actor({sc:'bodega',x:-6.4,y:-.2,z:-26,w:7.4,l:3,vz:7})},ev:[[.35,()=>{g.flash(.55);g.shake(1);g.fxs('explosion',1);g.fxs('bum_grave',.8);g.buzz([60,30,90]);for(let i=0;i<4;i++)g.fx({k:'fuego',x:-6+(i-1.5)*1.3,y:1.6+Math.random()*2.6,z:-22,s:2.6+Math.random()*2.4,gs:5,l:.75+i*.12,a:.62,add:true});for(let i=0;i<7;i++)g.fx({k:'humo',add:false,x:-6+Math.random()*4-2,y:2+Math.random()*3,z:-22.5,s:5,gs:5,vy:2,l:1.8,a:.6,tone:.55})}],
   [.7,()=>g.firework(1)],[.95,()=>g.firework(1)],[1.2,()=>{g.firework(1);g.firework(1)}],[1.6,()=>{g.firework(1);g.firework(1)}],[2.1,()=>g.firework(1)],[2.4,()=>g.firework(1)]]})}
function leap(g){const st=g.st;st.leapt=true;g.clear(3.4);g.finHide();
 g.moment({t:3.6,slow:.2,cam:{y:-1.35,z:.9,ly:3.1,fov:13,x:1.1},say:'tiburon',at:.5,start(){g.fxs('latido',.9)},ev:[[.3,()=>{g.fxs('tiburon_salta',1);g.fxs('slowmo_in',.7);g.splashBig(4.6,-7);g.buzz([20,30,60]);g.actor({k:'tib0',l:3,upd(a,t){const u=Math.min(1,t/2.55);a.x=7-u*14;a.y=-1+Math.sin(u*Math.PI)*4.9;a.z=-6.6+u*4.4;a.w=8.6;a.rot=(.5-u)*-1.15;a.flip=false}})}],
   [1.1,()=>{for(let i=0;i<14;i++)g.fx({k:'gota',add:false,x:Math.random()*7-3.5,y:4+Math.random()*2,z:-3+Math.random()*2,vy:-1,g:2.4,l:2,s:.1+Math.random()*.22,a:.95})}],[2.85,()=>{g.splashBig(-5.4,-3.4);g.fxs('chapuzon',1);g.shake(.8);g.fxs('slowmo_out',.6)}]]})}
function mast(g){const st=g.st,x=st.x>0?-2.7:2.7;g.clear(2.4);g.moment({t:2.7,slow:.28,cam:{y:-.3,ly:1.1,fov:7},say:'rayo',at:.75,start(){g.actor({k:'mastil',x,y:-.4,z:-17,w:3.2,l:2.8,vz:3.2,upd(a,t){a.rot=t>.6?-Math.sign(x)*Math.min(1.25,Math.pow(t-.6,1.6)*.55):0}})},
  ev:[[.55,()=>{g.flash(.6);g.shake(1);g.fxs('rayo',1);g.fxs('bum_grave',.7);g.buzz([50,30,70]);g.fx({k:'rayo2',x,y:6.2,z:-16.5,s:13,l:.5,a:1.2,add:true,sx:.62});for(let i=0;i<14;i++)g.fx({k:'chispa',x,y:5.4,z:-16,vx:Math.random()*8-4,vy:Math.random()*6,g:7,l:1.1,s:.7})}],[1.5,()=>g.fxs('trueno',.9)]]})}
function twister(g){const st=g.st;g.clear(4);
 g.moment({t:4.2,slow:.55,ctl:1,cam:{y:.2,z:1.1,ly:.6,fov:12},start(){st.spinAll=4;g.fxs('viento_loop',.6);g.actor({soft:'tromba',x:0,y:-.6,z:-9,w:13,l:4.1,upd(a,t){a.z=Math.min(-1.2,-24+t*9);a.x=Math.sin(t*1.3)*.4;a.al=t>3.3?Math.max(0,(4.1-t)/.8):1;a.flip=Math.floor(t*9)%2}});
   for(let i=0;i<4;i++)g.item('jade',Math.sin(i*1.7)*1.4,2.3+Math.cos(i*1.7)*1.1,st.dist+st.v*(.7+i*.33));for(let i=0;i<22;i++)g.coin(Math.sin(i*.62)*1.7,2.4+Math.cos(i*.62)*1.3,st.dist+st.v*.5+i*1.25)},
  ev:[[3.4,()=>{g.flash(.5);g.fxs('slowmo_out',.7)}]],end(){g.win()}})}
function wave(g){const st=g.st;g.clear(4);
 g.moment({t:4.4,slow:.42,cam:{y:1.5,z:.6,ly:.6,fov:8},say:'ola',at:.5,start(){g.fxs('bum_grave',.8);g.wave(4.4);st.torGo=true},ev:[[1.2,()=>g.fxs('olas_loop',.9)],[3.2,()=>{g.fxs('chapuzon',1);g.shake(.6);for(let i=-3;i<=3;i++)g.splashBig(i*1.6,-2.5)}],[4.05,()=>g.flash(.95)]],end(){g.waveOff();g.win()}})}
function finale(g){const st=g.st;g.clear(4.4);g.riv.scare=9;
 g.moment({t:4.8,slow:.3,cam:{y:.2,ly:1.4,fov:9},say:'tronco',at:.35,start(){g.fxs('slowmo_in',.7);g.actor({k:'tronco',l:4.8,upd(a,t){const f=Math.min(1,Math.pow(Math.max(0,t-.4)/1.1,2));a.w=11;a.x=0;a.z=-19+t*1.1;a.y=8.5-f*9.2;a.rot=(1-f)*.75}})},
  ev:[[1.5,()=>{g.shake(1);g.flash(.5);g.fxs('explosion',1);g.fxs('bum_grave',.9);g.buzz([80,40,120]);g.riv.boom=1;const z=g.riv.z;for(let i=0;i<4;i++)g.fx({k:'fuego',x:g.riv.x+Math.random()*2-1,y:1+Math.random()*2,z,s:3,gs:6,l:.9,a:1,add:true});for(let i=0;i<6;i++)g.fx({k:'humo',add:false,x:g.riv.x+Math.random()*3-1.5,y:1+Math.random()*2,z:z-.4,s:3.4,gs:4,vy:1.4,l:2,a:.55,tone:.8});
    ['piezas','llanta','olla','hama','llanta','piezas'].forEach((k,i)=>{const vx=(i-2.5)*1.9,vy=6+Math.random()*4;g.actor({k,per:1,l:3,upd(a,t){a.x=g.riv.x+vx*t;a.y=1.2+vy*t-3.6*t*t;a.z=z+t*(1+i*.6);a.w=[2.6,1.1,1.2,2.8,1.1,2][i];a.rot=t*(i%2?4:-3)}})});
    g.actor({k:'g3',per:1,l:3.4,upd(a,t){a.x=g.riv.x+Math.sin(t*2)*.8;a.y=Math.max(-.1,1.5+5*t-2.1*t*t);a.z=z+.6;a.w=1.7;a.rot=Math.sin(t*5)*.35}});g.actor({k:'hama',per:1,l:3.4,upd(a,t){a.x=g.riv.x+Math.sin(t*2)*.8;a.y=Math.max(-3,2.7+5*t-2.1*t*t);a.z=z+.5;a.w=3;a.rot=Math.sin(t*2)*.1}})}],
   [2.9,()=>{g.fxs('corazon',1);g.actor({k:'jade',per:1,glow:1,l:2,upd(a,t){a.x=0;a.y=2.8-Math.min(1.1,t*.9)+Math.sin(t*4)*.06;a.z=-8+t*3.4;a.w=1.25;a.rot=Math.sin(t*2)*.2}})}],[4.3,()=>g.flash(.7)]],end(){g.win()}})}

/* ================= modo infinito con los paisajes del capítulo ================= */
export const INF={start:'mar',by:{agua:['mar','rio'],aire:['torm','rioa'],tierra:['feria','playa','riot']},leap};
export const CAP={n:1,PLACES,KINDS,CINES,MISSIONS,INF,first:'feria',piece:{es:'Pedazo de Roatán',en:'Roatán piece'}};
export default CAP;
