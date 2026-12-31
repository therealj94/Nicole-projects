/* Honduras Secreta · carrera (oculta, ?carrera=1) · las pistas: solo datos y geometría, sin dibujo.
   Un tramo = lista de segmentos [largo m, giro en grados (+ derecha), ancho m, subida m] y cosas puestas en él.
   Cosas: [tipo, metro del tramo, x de -1 a 1 (fracción de media pista), ...]. Al reflejar un tramo cambian de signo giro y x. */
export const PASO=2;
/* tipos firmes: radio y cuánto frenan. Los que ruedan salen volando */
export const FIRMES={mango:{r:1.5,f:.5},sandia:{r:1.8,f:.55},canastilla:{r:1.4,f:.42},cajon_vacio:{r:1.4,f:.34,rompe:1},tomate:{r:.95,f:.16,rompe:1}};
export const MERCADO=[
 {id:'salida',es:'Mercado San Isidro',en:'San Isidro market',seg:[[60,0,14,0],[70,22,14,0],[60,-22,13,0],[50,0,13,0]],
  c:[['cajas',92,0,3],['tomate',165,.45],['tomate',170,.55],['cajas',222,0,3]]},
 {id:'mangos',es:'La fila de los mangos',en:'Mango row',seg:[[50,0,13,0],[62,58,12,1],[34,0,12,0],[62,-58,12,-1],[30,0,12,0]],
  c:[['mango',50,-.65],['pad',130,.1],['mango',150,.62],['mango',206,-.6],['tomate',228,.1]]},
 {id:'cajon',es:'La primera rampa',en:'First ramp',seg:[[60,0,13,0],[70,0,14,0],[60,-34,13,0],[30,0,12,0]],
  c:[['cajas',30,0,2],['rampa',62,0,8,9,2.3],['pad',122,0],['canastilla',178,.55]]},
 {id:'mesas',es:'Debajo de las mesas',en:'Under the tables',seg:[[40,0,12,0],[60,48,10.5,-3],[60,-40,10.5,-3],[50,0,11,0]],
  c:[['tunel',34,170],['cajas',120,0,2],['cajon_vacio',178,-.5]]},
 {id:'sacos',es:'La cuesta de los sacos',en:'Coffee sack hill',seg:[[40,0,11.5,1],[54,-46,10.5,4],[54,46,10.5,4],[40,0,11,0],[40,0,12,-3]],
  c:[['cajas',56,0,2],['mango',98,-.62],['mango',132,.62],['cajas',176,0,3]]},
 {id:'tinajas',es:'El patio de las tinajas',en:'Clay pot yard',seg:[[36,0,15,0],[44,20,23,0],[60,50,23,-1],[44,0,22,0],[36,-20,13,0]],
  c:[['isla',62,.28,86,6.4],['pad',84,.74],['pad',118,.74],['cajon_vacio',102,.82],['cajas',104,-.45,3],['tomate',134,-.3]]},
 {id:'zigzag',es:'Zigzag de los puestos',en:'Stall zigzag',seg:[[34,0,12,0],[40,-52,11.5,0],[46,74,11.5,0],[46,-74,11.5,0],[40,52,12,0],[30,0,12,0]],
  c:[['cajas',22,0,2],['tomate',98,.4],['tomate',144,-.4],['pad',214,0]]},
 {id:'platano',es:'La bajada de los guineos',en:'Banana drop',seg:[[40,0,12,2],[50,28,12,-3],[60,0,13,-5],[50,-30,13,-1],[40,0,12,0]],
  c:[['rampa',92,-.05,7,8,1.9],['cajas',164,0,3],['canastilla',208,-.5]]},
 {id:'lena',es:'La herradura de la leña',en:'Firewood hairpin',seg:[[44,0,13,0],[66,122,13.5,1],[40,0,12,0],[44,-40,12,-1],[30,0,12,0]],
  c:[['cajon_vacio',58,-.78],['pad',118,.35],['cajas',128,0,2],['mango',176,-.6]]},
 {id:'callejon',es:'El callejón angosto',en:'Narrow alley',seg:[[36,0,11,0],[50,-34,8.8,0],[56,44,8.8,2],[46,-24,8.8,-2],[36,0,12,0]],
  c:[['tomate',70,.3],['tomate',120,-.35],['tomate',160,.2],['cajas',206,0,2]]},
 {id:'pila',es:'El lodo de la pila',en:'Washtub mud',seg:[[40,0,13,0],[56,-40,20,-1],[56,-20,20,0],[44,40,13,1],[30,0,12,0]],
  c:[['isla',58,-.2,78,5],['lodo',74,-.78,14,5],['pad',98,-.74],['mango',84,.5],['cajas',112,.42,2],['canastilla',172,.4]]},
 {id:'toldo',es:'El túnel de los toldos',en:'Awning tunnel',seg:[[36,0,12,0],[80,96,12.5,-2],[40,0,11.5,0],[44,-50,12,2],[30,0,12,0]],
  c:[['tunel',24,140],['cajas',40,0,2],['pad',128,0],['sandia',182,.6]]},
 {id:'doble',es:'La doble rampa',en:'Double ramp',seg:[[50,0,13,0],[60,0,15,0],[60,0,15,0],[56,36,13,0],[30,0,12,0]],
  c:[['pad',22,0],['rampa',52,.38,6,9,2.6],['mango',62,-.5],['cajas',84,-.45,2],['rampa',118,-.38,6,9,2.6],['mango',128,.45],['cajas',152,.45,2],['tomate',222,0]]},
 {id:'faroles',es:'La recta de los faroles',en:'Lantern straight',seg:[[50,0,13,0],[60,-26,12,1],[70,26,12,-1],[60,0,13,0]],
  c:[['cajas',36,0,3],['cajon_vacio',84,.4],['cajon_vacio',96,-.45],['cajon_vacio',110,.1],['pad',150,-.2],['cajas',206,0,3]]}];
/* práctica: girar, derrapar, volar. Se juega; al final del tramo espera la parrilla */
export const PRACTICA=[
 {id:'practica',es:'Calentamiento',en:'Warm-up',seg:[[50,0,15,0],[60,30,14,0],[56,-34,14,0],[44,0,14,0],[70,120,15,0],[56,0,14,0],[90,0,14,0]],
  c:[['tomate',150,.5],['rampa',352,0,11,9,2.6],['pad',330,0]]}];
/* tramo común para probar el fondo de fotos (?foto=1): 200 m exactos que giran 45°, así ocho vueltas cierran un anillo. Sin espejo ni barajar */
export const PRUEBA=[{id:'prueba',es:'Mercado San Isidro',en:'San Isidro market',exacto:1,seg:[[40,0,8,0],[44,45,8,1.2],[26,0,8,0],[60,0,8,-1.2],[30,0,8,0]],
  c:[['cajas',22,0,2],['pad',102,.1],['rampa',118,0,4,8,2],['cajas',168,0,2]]}];
/* los 104 m que ya tienen fotos definitivas (32 a 136 de ese tramo), en vuelta continua: la costura se tapa con el humo de los comales */
export const BUCLE=[{...PRUEBA[0],id:'bucle',fotos:'prueba',de:32,a:136,c:[['cajas',55,0,2],['pad',70,.1],['rampa',86,0,4,8,2]]}];
/* Circuitos con fondo de fotos: 800 m exactos por lugar. Se corren dos vueltas y se pasa al siguiente por el túnel.
   Todos empiezan y terminan dentro del mismo túnel (los primeros 24 m y los últimos 40): ahí empalma cualquier lugar con cualquiera y cambian la hora y el clima.
   c = cosas de la primera vuelta y de la segunda. Nada de c sale en las fotos: ni cajas, ni rampas, ni lodo */
const TU=[24,760];
export const CIRC={
 mercado:{es:'El mercado',en:'The market',
  seg:[[40,0,8,0],[44,45,8,1.2],[26,0,8,0],[60,0,8,-1.2],[50,-62,8,1.4],[30,0,9,0],[56,84,8,1.8],[40,0,8,0],[60,-102,9,-1],[44,0,8,-2.8],[44,42,8,0],[44,-54,8,.6],[56,0,9.5,0],[60,88,8,0],[40,0,8,1],[50,-50,8,-1],[56,0,8,0]],
  c:[[['cajas',96,0,2],['rampa',118,0,4,8,2],['pad',236,0],['cajas',330,0,2],['tomate',300,-.4],['pad',424,.2],['cajas',470,0,2],['rampa',552,.5,4,8,2],['tomate',590,-.4],['cajas',672,0,2],['tomate',712,.4]],
     [['cajas',60,.3,2],['pad',104,.1],['rampa',118,0,4,8,2],['tomate',166,-.45],['lodo',232,.5,12,3.6],['cajas',322,0,2],['mango',430,-.7],['pad',446,.4],['tomate',500,.35],['cajas',540,-.45,1],['rampa',560,.5,4,9,2.3],['mango',600,-.65],['pad',668,0],['cajas',700,0,2]]]},
 cafetal:{es:'El cafetal',en:'The coffee farm',
  seg:[[36,0,8,0],[50,-48,8,3],[40,0,8,2],[56,72,8,4],[34,0,9,0],[54,-80,8,3],[40,0,8,-2],[60,58,8,-3],[60,0,9,-4],[50,-56,8,-2],[36,0,8,1],[62,106,9,2],[40,0,8,1],[52,-62,8,-2],[44,30,8,-1],[30,0,8,-1],[56,0,8,-1]],
  c:[[['cajas',74,0,2],['lodo',112,-.4,12,3.4],['pad',196,.2],['cajas',290,0,2],['rampa',392,0,4.4,9,2.2],['tomate',430,.4],['cajas',498,0,2],['canastilla',560,.7],['pad',596,-.1],['cajas',690,0,2]],
     [['cajas',56,0,2],['canastilla',108,-.7],['pad',178,.3],['lodo',206,.45,14,3.6],['cajas',284,0,2],['pad',368,.45],['rampa',396,-.5,4,9,2.4],['canastilla',414,.7],['lodo',504,-.45,14,3.6],['cajas',606,0,2],['tomate',664,.4],['cajas',716,0,2]]]},
 selva:{es:'La selva de las ruinas',en:'The jungle ruins',
  seg:[[34,0,8,0],[46,56,8,1],[30,0,8,1],[46,-70,8,0],[44,62,8,-2],[40,0,9,0],[60,-102,8.6,2],[36,0,8,2],[50,48,8,0],[60,0,9,-4],[44,-42,8,0],[46,76,8,1],[46,-76,8,1],[40,0,8,0],[60,96,8.6,-1],[62,-40,8,-1],[56,0,8,0]],
  c:[[['cajas',94,0,2],['tomate',150,.4],['pad',212,0],['cajas',318,0,2],['rampa',400,0,4.4,9,2.3],['tomate',440,-.4],['cajas',520,0,2],['pad',592,.1],['lodo',628,-.4,12,3.4],['cajas',724,0,2]],
     [['cajas',88,0,2],['lodo',138,.45,14,3.6],['pad',206,.5],['cajon_vacio',224,-.5],['cajas',322,0,2],['rampa',398,.5,4,9,2.5],['mango',420,-.7],['pad',470,0],['lodo',560,-.45,12,3.6],['cajas',596,0,2],['tomate',660,.4],['cajas',726,0,2]]]},
 playa:{es:'La playa de Tela',en:'Tela beach',
  seg:[[40,0,8,0],[60,38,9,0],[50,0,10,0],[60,-96,9,0],[40,0,9,1],[56,70,8.6,-1],[60,0,10,0],[50,-58,9,1.4],[44,0,9,0],[60,102,9,-1.4],[46,0,9,0],[50,-66,8.6,0],[56,0,10,1],[42,40,8,-1],[30,0,8,0],[56,0,8,0]],
  c:[[['cajas',114,0,3],['pad',138,.3],['cajas',230,0,2],['rampa',326,0,4.6,9,2.3],['tomate',350,.45],['lodo',396,.45,12,3.8],['cajas',438,0,2],['pad',538,0],['cajas',628,0,3],['rampa',640,.5,4,8,2],['cajas',706,0,2]],
     [['cajas',110,-.4,1],['canastilla',136,.6],['pad',232,0],['lodo',330,-.5,16,4],['rampa',322,.5,4,9,2.4],['cajas',362,0,3],['mango',444,-.65],['cajas',530,0,2],['pad',632,-.4],['canastilla',650,.5],['rampa',656,-.5,4,8,2.2],['cajas',716,0,2]]]},
 calle:{es:'La calle colonial',en:'Colonial street',
  seg:[[36,0,8,0],[46,78,8.6,0],[40,0,8,2],[46,-78,8.6,0],[54,0,8,3],[46,-76,8.6,0],[34,0,9,0],[46,78,8.6,0],[56,0,9,-5],[62,106,9,0],[40,0,8,0],[46,-78,8.6,0],[44,0,8,1],[46,-76,8.6,0],[36,0,8,-1],[44,72,8.6,0],[22,0,8,0],[56,0,8,0]],
  c:[[['cajas',94,0,2],['pad',176,0],['tomate',206,.4],['cajas',280,0,2],['rampa',362,0,4.4,9,2.3],['cajas',472,0,2],['pad',494,.3],['tomate',570,-.4],['cajas',652,0,2],['pad',728,0]],
     [['cajon_vacio',90,-.5],['cajas',104,0,2],['rampa',176,.5,4,8,2.2],['mango',204,-.65],['cajas',278,0,2],['pad',352,-.45],['rampa',366,-.5,4,9,2.5],['cajon_vacio',388,.55],['cajas',474,0,2],['tomate',500,.4],['lodo',566,.45,12,3.6],['cajas',650,0,2],['tomate',728,-.4]]]}};
export const RUTA=['mercado','cafetal','selva','playa','calle'];
/* hora y clima de cada vuelta: la primera de cada lugar es clara, para aprenderlo; la segunda cambia */
const CLI=['tarde','noche','tarde','lluvia','tarde','noche','tarde','lluvia','tarde','noche'];
export const LUGARES={mercado:{es:'El mercado',en:'The market',tramos:MERCADO},prueba:{es:'El mercado',en:'The market',tramos:PRUEBA,circuito:200,peralte:.14},bucle:{es:'El mercado',en:'The market',tramos:BUCLE,circuito:104,peralte:.14},gira:{es:'La vuelta a Honduras',en:'Around Honduras',circuito:800,peralte:.14}};
export const azar=s=>{let a=s>>>0||1;return()=>{a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}};
const sue=t=>t<0?0:t>1?1:t*t*(3-2*t);

/* qué tan cerradas quedan las curvas de verdad: más que lo escrito, sin pasar de un radio que se pueda doblar derrapando */
const CURVA=1.5,cerrada=(L,g)=>{const m=Math.max(Math.abs(g),Math.min(Math.abs(g)*CURVA,L*1.72));return g<0?-m:m};
/* La pista crece por delante conforme se corre; nunca se acaba */
export class Pista{
 constructor(sem,op={}){this.R=azar(sem*31+7);this.lugar=op.lugar||'mercado';this.circ=LUGARES[this.lugar].circuito||0;this.pb=LUGARES[this.lugar].peralte||0;/* listo(lugar): dice si las fotos de ese lugar ya llegaron; si no, se corre otra vuelta */this.listo=op.listo||(()=>true);this.ord=op.orden||RUTA;this.iv=0;this.vu=0;this.n=0;this.K=[];this.W=[];this.dY=[];this.A=[0];this.X=[0];this.Z=[0];this.Y=[0];this.cosas=[];this.tramos=[];this.islas=[];this.rampas=[];this.tuneles=[];this.cola=[];this.fijo=true;this.gir=0;
  if(op.practica)this.pon(PRACTICA[0],1);this.asegura(700)}
 get largo(){return(this.K.length)*PASO}
 vuelta(){if(this.vu>=2&&this.listo(this.ord[(this.iv+1)%this.ord.length])){this.iv++;this.vu=0}const id=this.ord[this.iv%this.ord.length],q=CIRC[id],j=this.tramos.length,v=this.vu++;/* pasada la gira entera, clima al azar y tormentas */const cl=j<CLI.length?CLI[j]:['tarde','noche','lluvia','tormenta'][Math.floor(this.R()*4)];
  this.pon({id,es:q.es,en:q.en,seg:q.seg,exacto:1,c:q.c[v%2]},1);const t=this.tramos.at(-1);t.lugar=id;t.vuelta=v;t.clima=cl;if(j)this.tuneles.push({s0:t.s0,s1:t.s0+TU[0]});this.tuneles.push({s0:t.s0+TU[1],s1:t.s1})}
 pide(){if(this.lugar==='gira'){this.vuelta();return}if(this.circ){for(const t of LUGARES[this.lugar].tramos)this.pon(t,1);return}if(!this.cola.length){const L=LUGARES[this.lugar].tramos;const a=L.map((_,i)=>i);if(!this.fijo){/* después de la primera vuelta, los tramos se barajan sin repetir el último */const u=this.tramos.at(-1)?.def;for(let i=a.length-1;i>0;i--){const j=Math.floor(this.R()*(i+1));[a[i],a[j]]=[a[j],a[i]]}if(L[a[0]]===u)a.push(a.shift())}
   this.cola=a.map(i=>({t:L[i],f:this.fijo}));this.fijo=false}
  const {t,f}=this.cola.shift();const net=t.seg.reduce((s,g)=>s+cerrada(g[0],g[1]),0),az=this.R();
  /* se refleja para no dar la vuelta sobre sí misma; la primera pasada es siempre igual, para poder aprenderla */
  const e=this.gir,m=Math.abs(e+net)>Math.abs(e-net)+20?-1:Math.abs(e+net)<Math.abs(e-net)-20?1:f?1:az<.5?-1:1;this.pon(t,m)}
 pon(t,m){this.gi0=this.A.at(-1);const s0=this.largo,mk=t.seg;let n=0;const kk=[],ww=[],yy=[];let w0=this.W.length?this.W.at(-1):mk[0][2];
  for(const [L,g0,w,dy] of mk){const g=t.exacto?g0:cerrada(L,g0),c=Math.round(L/PASO),r=g*m*Math.PI/180;/* entrada y salida suaves de la curva */const pf=i=>Math.min(1,Math.min(i+.5,c-i-.5)/(c*.28));let sm=0;for(let i=0;i<c;i++)sm+=pf(i);
   for(let i=0;i<c;i++){kk.push(r*pf(i)/sm/PASO);ww.push(w0+(w-w0)*sue((i+1)/Math.min(c,12)));yy.push((dy||0)*(sue((i+1)/c)-sue(i/c)))}w0=w;n+=c;this.gir+=g*m}
  if(t.a){const i0=t.de/PASO,i1=t.a/PASO;for(const q of[kk,ww,yy])q.splice(0,q.length,...q.slice(i0,i1));n=i1-i0}
  for(let i=0;i<n;i++){const a=this.A.at(-1),k=kk[i],am=a+k*PASO/2;this.K.push(k);this.W.push(ww[i]);this.A.push(a+k*PASO);this.X.push(this.X.at(-1)+Math.sin(am)*PASO);this.Z.push(this.Z.at(-1)-Math.cos(am)*PASO);this.Y.push(this.Y.at(-1)+yy[i])}
  const T={i:this.tramos.length,id:t.id,lugar:t.fotos||this.lugar,de:t.de||0,a0:this.gi0||0,def:t,m,s0,s1:s0+n*PASO};this.tramos.push(T);
  for(const q of t.c){const [k,at,x,...r]=q,s=s0+at,w=this.ancho(s);
   if(k==='tunel')this.tuneles.push({s0:s,s1:s0+x});
   else if(k==='isla'){const c={s0:s,s1:s+r[0],x:x*m*w/2,an:r[1]};this.islas.push(c)}
   else if(k==='rampa')this.rampas.push({k,s,x:x*m*(w/2-r[0]/2),an:r[0],L:r[1],h:r[2]});
   else if(k==='cajas')for(let i=0;i<r[0];i++)this.cosas.push({k:'caja',s,x:x*m*w/2+(i-(r[0]-1)/2)*3.1,r:1.35,n:this.n++,t:-9});
   else if(k==='pad')this.cosas.push({k,s,x:x*m*(w/2),r:1.7,L:2.6,n:this.n++});
   else if(k==='lodo')this.cosas.push({k:'charco',s,x:x*m*(w/2),L:r[0]/2,an:r[1]/2,r:r[0]/2,n:this.n++});
   else this.cosas.push({k,s,x:x*m*(w/2-1),r:FIRMES[k].r,n:this.n++,firme:1})}
  this.cosas.sort((a,b)=>a.s-b.s)}
 asegura(s){while(this.largo<s+60)this.pide()}
 ix(s){return Math.max(0,Math.min(this.K.length-1,Math.floor(s/PASO)))}
 k(s){return this.K[this.ix(s)]}
 ancho(s){const i=this.ix(s),f=s/PASO-i,a=this.W[i],b=this.W[Math.min(this.W.length-1,i+1)];return a+(b-a)*Math.max(0,Math.min(1,f))}
 alto(s){const i=this.ix(s),f=s/PASO-i;return this.Y[i]+(this.Y[i+1]-this.Y[i])*f}
 /* peralte: pendiente hacia adentro de la curva, metros por metro de ancho */
 peralte(s){if(!this.pb)return 0;const i=this.ix(s),f=s/PASO-i-.5,k=j=>this.K[Math.max(0,Math.min(this.K.length-1,j))],u=f<0?k(i-1)+(k(i)-k(i-1))*(1+f):k(i)+(k(i+1)-k(i))*f;return -this.pb*Math.max(-1,Math.min(1,u*40))}
 rumbo(s){const i=this.ix(s),f=s/PASO-i;return this.A[i]+(this.A[i+1]-this.A[i])*f}
 /* punto del mundo a s metros y x a la derecha del centro */
 punto(s,x,o={}){const i=this.ix(s),f=s/PASO-i,a=this.A[i]+(this.A[i+1]-this.A[i])*f;o.a=a;o.x=this.X[i]+(this.X[i+1]-this.X[i])*f+Math.cos(a)*x;o.z=this.Z[i]+(this.Z[i+1]-this.Z[i])*f+Math.sin(a)*x;o.y=this.Y[i]+(this.Y[i+1]-this.Y[i])*f+(this.pb?x*this.peralte(s):0);return o}
 rampaEn(s,x){for(let i=this.rampas.length-1;i>=0;i--){const r=this.rampas[i];if(s>=r.s&&s<=r.s+r.L&&Math.abs(x-r.x)<r.an/2+.2)return r;if(r.s<s-60)break}return null}
 suelo(s,x){const r=this.rampaEn(s,x);return this.alto(s)+(this.pb?x*this.peralte(s):0)+(r?r.h*Math.pow((s-r.s)/r.L,1.3):0)}
 tunel(s){return this.tuneles.some(t=>s>=t.s0&&s<=t.s1)}
 tramo(s){for(let i=this.tramos.length-1;i>=0;i--)if(s>=this.tramos[i].s0)return this.tramos[i];return this.tramos[0]}
 /* medio ancho de una isla a esa altura: empieza y termina en punta, así siempre desvía */
 static anIsla(c,s){return Math.min(1,(s-c.s0)/9,(c.s1-s)/9)*c.an/2}
 /* lo que hay entre dos metros (la lista está ordenada) */
 cerca(a,b,f){const C=this.cosas;let lo=0,hi=C.length;while(lo<hi){const m=lo+hi>>1;C[m].s<a?lo=m+1:hi=m}for(;lo<C.length&&C[lo].s<=b;lo++)f(C[lo])}
}
