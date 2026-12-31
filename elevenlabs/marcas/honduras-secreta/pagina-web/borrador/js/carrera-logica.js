/* Honduras Secreta · carrera (oculta) · las reglas, sin dibujo y con semilla: el mismo código corre en el teléfono y en el simulador (carrera/sim.mjs).
   Reto «El último queda fuera»: 8 corredores; cada tantos segundos sale el último. Los rivales usan la misma física, los mismos topes y los mismos objetos que la persona. */
import {Pista,FIRMES,azar} from './carrera-pistas.js?v=13';
/* valores que se calibran con carrera/sim.mjs */export const VU={cae:.45,abre:.42,c1:.36,c2:1,c3:2.5,i1:1,i2:2,i3:2.5,p1:.26,p2:.31,p3:.335,jv:.3,jt:1.8,jp:.06,cad:.021,roz:.35,prot:2,b0:.026,br:-.012,g0:.021,gr:-.009};
export const DT=1/60,G=21,GIRO=27,AYUDA=.3;
const clamp=(v,a,b)=>v<a?a:v>b?b:v,lerp=(a,b,t)=>a+(b-a)*t,sg=v=>v<0?-1:1;
/* corredores: diferencias chicas y a la vista. vm tope · ac arranque · ag agarre · ma peso */
export const CORR={
 colmillin:{n:'Colmillín',v:'mototaxi',vm:1,ac:1,ag:1,ma:1,an:.8,la:1.15,p:'limpio',c:'#e0261b'},
 guazalo:{n:'Don Guazalo',v:'chatarra',vm:1.005,ac:.92,ag:.97,ma:1.3,an:.85,la:1.2,p:'tramposo',c:'#8a5a3c'},
 kevin:{n:'Kevin',v:'moto',vm:1,ac:1.12,ag:1.05,ma:.72,an:.55,la:1.05,p:'recta',c:'#1f6fd6'},
 camila:{n:'Camila',v:'buggy',vm:.995,ac:1.06,ag:1.04,ma:.95,an:.85,la:1.15,p:'limpio',c:'#f0801e'},
 lucia:{n:'Lucía',v:'busito',vm:1.01,ac:.9,ag:.95,ma:1.4,an:.9,la:1.35,p:'recta',c:'#22b0a8'},
 apawsa:{n:'Apawsa',v:'pickup',vm:.99,ac:1,ag:1.08,ma:1.15,an:.88,la:1.2,p:'limpio',c:'#3f9a3a'},
 dulce:{n:'Dulce',v:'carrito',vm:1,ac:1.05,ag:1,ma:.9,an:.8,la:1.1,p:'agresivo',c:'#e0559a'},
 beto:{n:'Beto',v:'moto de reparto',vm:1.005,ac:1.04,ag:1.02,ma:.85,an:.65,la:1.1,p:'agresivo',c:'#f2c21a'}};
export const RIV=['guazalo','kevin','camila','lucia','apawsa','dulce','beto'];
export const OBJ=['llanta','platano','lodo','cohete','jicara','bocina'];
/* una ronda: a qué paso van, cuánto se equivocan, qué se suma. Nada de esto supera el tope del corredor de la persona */
export function ronda(r){const t=[
  {el:8,g0:.885,g1:.965,er:.13,ma:.42,bl:0,llantas:0,lluvia:0,noche:0,v:25.5},
  {el:8,g0:.895,g1:.968,er:.12,ma:.52,bl:.5,llantas:1,lluvia:0,noche:0,v:26},
  {el:8,g0:.905,g1:.972,er:.105,ma:.62,bl:.6,llantas:1,lluvia:1,noche:0,v:26},
  {el:8,g0:.915,g1:.977,er:.09,ma:.72,bl:.7,llantas:1,lluvia:0,noche:1,v:26.5}];
 if(r<=4)return Object.assign({r},t[r-1]);const q=r-5;/* 5 en adelante: todos más rápido, menos tiempo, clima que rota */
 return{r,el:r<7?7:6,g0:Math.min(.975,.922+q*.006),g1:Math.min(1,.98+q*.002),er:Math.max(.03,.08-q*.006),ma:Math.min(.95,.76+q*.025),bl:.8,llantas:2,lluvia:q%3===1||q>5?1:0,noche:q%3===2||q>5?1:0,v:Math.min(33,27.2+q*.8)}}

export class Juego{
 /* op: practica, jug (id), manda(c,J)=> si viene, un piloto automático maneja a la persona */
 constructor(sem,op={}){this.sem=sem;this.R=azar(sem);this.op=op;this.P=new Pista(op.sorpresa?sem:20261231,{practica:op.practica,lugar:op.lugar,listo:op.listo,orden:op.orden});if(!op.sorpresa)this.P.R=azar(sem^0x5f3a);
  this.t=0;this.pts=0;this.r=1;this.L=ronda(1);this.ev=[];this.tiros=[];this.sueltos=[];this.fin=null;this.practica=!!op.practica;/* la primera salida es a los 10 s y luego cada 8: una partida normal dura cerca de un minuto */this.reloj=this.L.el+2;this.act=!op.practica;this.top=0;this.St={derr:0,imp:0,vol:0,choq:0,golpes:0,obj:0,reb:0};
  const id=op.jug||'colmillin';this.yo=this.nuevo(id,0,0,this.op.piloto||null);this.C=[this.yo];this.llu=this.L.lluvia;
  if(this.practica){this.yo.s=16;this.meta=this.P.tramos[1].s0+26;this.parrilla(this.meta)}
  else{/* salida lanzada: la persona sale quinta */const o=this.mezcla(RIV);let j=0;for(let i=0;i<8;i++){const s=(op.lugar==='bucle'?34:62)-i*4.6,x=i%2?2.6:-2.6;if(i===4){Object.assign(this.yo,{s,x})}else this.C.push(this.rival(o[j++],s,x,i))}for(const c of this.C){c.v=13;/* apoyados en su pedazo de calle, que puede venir peraltada */c.y=this.P.suelo(c.s,c.x)}}
  this.pos()}
 /* cadena: derrape limpio, rebufo completo y pasar rozando suman; cada eslabón sube un poco la velocidad. Se pierde al chocar, con un golpe o si pasan 7 s */
 suma(c,n=1){c.cad=Math.min(6,(c.cad||0)+1);c.cdt=7;if(c===this.yo){this.St.cad=Math.max(this.St.cad||0,c.cad);this.ev.push(['cadena',c.cad])}}
 rompe(c){if(c.cad){if(c===this.yo&&c.cad>1)this.ev.push(['cadena_rota',c.cad]);c.cad=0}}
 mezcla(a){a=a.slice();for(let i=a.length-1;i>0;i--){const j=Math.floor(this.R()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a}
 nuevo(id,s,x,ia){const k=CORR[id];return{id,k,s,x,y:this.P.suelo(s,x),vy:0,v:0,vd:0,vx:0,r:0,st:0,dr:0,dc:0,dq:0,bo:0,bp:0,df:0,air:0,ta:0,fl:-1,nf:0,it:null,ru:0,sh:0,gi:0,gs:1,lo:0,re:0,cd:0,out:0,gas:1,ia,puesto:1,inx:0,tap:0,esp:0}}
 rival(id,s,x,i){const L=this.L,q=i/7,c=this.nuevo(id,s,x,null),u=clamp(q+(this.R()-.5)*.35,0,1);/* en la vuelta corta hay menos curva y menos choque: rivales un poco más firmes, sin pasar nunca del tope de la persona */c.gas=Math.min(1,lerp(L.g0,L.g1,u)+(this.P.lugar==='bucle'?VU.b0+VU.br*(this.r-1):VU.g0+VU.gr*(this.r-1)));const p=c.k.p;c.ia={p,ma:clamp(L.ma+(this.R()-.5)*.2+(u-.5)*.15,0,1),er:L.er*(1.35-u*.7)*(p==='agresivo'?1.2:p==='limpio'?.7:1),bl:p==='agresivo'||p==='tramposo'?L.bl:L.bl*.35,rx:(this.R()-.5)*2.4,ob:.5+this.R(),e:0,ek:0,ln:0,su:0,usa:1+this.R()*2};return c}
 /* los siguientes siete esperan parados a los lados, adelante y a la vista; arrancan cuando la persona llega */
 parrilla(s){const o=this.mezcla(RIV);this.P.asegura(s+400);o.forEach((id,i)=>{const w=this.P.ancho(s+i*5)/2-2.2,c=this.rival(id,s+i*5.2,(i%2?1:-1)*w,i);c.esp=1;this.C.push(c)});this.par=s;this.ev.push(['parrilla',s])}
 pos(){const V=this.C.filter(c=>!c.out).sort((a,b)=>b.s-a.s);V.forEach((c,i)=>{c.puesto=i+1});this.V=V;return V}
 /* en: {x:-1..1 giro, tap:bool} */
 paso(en){if(this.fin)return;const P=this.P,dt=DT;this.t+=dt;P.asegura(this.yo.s+520);const y=this.yo,p0=y.puesto;/* en la gira el clima es de la vuelta, no de la ronda: moja a todos por igual */if(P.lugar==='gira'){const T=P.tramo(y.s);if(T!==this.T){const a=this.T;this.T=T;this.llu=/lluvia|tormenta/.test(T.clima)?1:0;this.ev.push(['tramo',T,a])}}else this.llu=this.L.lluvia;
  if(this.par!=null&&y.s>this.par+3){this.par=null;for(const c of this.C)if(c.esp){c.esp=0;c.v=6}if(this.practica){this.practica=false;this.act=true;this.ev.push(['practica_fin'])}this.act=true;this.reloj=this.L.el+2}
  for(const c of this.C){if(c.out){c.out+=dt;continue}if(c.esp)continue;let u;if(c===y&&!c.ia)u=en;else u=this.piloto(c,dt);this.mueve(c,u,dt)}
  this.choques(dt);this.vuelan(dt);for(const c of this.C){if(c.out||c.esp||c.air||this.nube(c))continue;const m=c.pas||(c.pas=new Map());for(const o of this.C){if(o===c||o.out||o.esp)continue;const d=o.s-c.s,a=m.get(o);if(d>0){m.set(o,1);continue}if(a){m.delete(o);if(d>-2&&c.v>o.v+.8&&c.re<=0&&this.t-(c.toc||-9)>.5){const h=Math.abs(o.x-c.x)-o.k.an-c.k.an;if(h>0&&h<VU.roz+.35){c.gv=0;this.suma(c);if(c===y)this.ev.push(['rozando',o])}}}}}this.pos();if(!this.practica&&y.puesto<p0&&this.act)this.St.reb++;
  this.C=this.C.filter(c=>!c.out||c.out<3);
  if(this.act){const a=Math.ceil(this.reloj);this.reloj-=dt;const b=Math.ceil(this.reloj);if(a!==b&&b<=3&&b>0)this.ev.push(['tic',b]);if(this.reloj<=0)this.saca()}
  if(this.L.llantas&&this.act){this.lt=(this.lt==null?5:this.lt)-dt;if(this.lt<=0){this.lt=(this.L.llantas>1?4.2:7)+this.R()*4;const s=y.s+100,w=P.ancho(s)/2-1.4;if(!P.tunel(s))this.tiros.push({k:'rueda',s,x:(this.R()*2-1)*w,vs:-5-this.R()*4,vx:(this.R()<.5?-1:1)*(2+this.R()*2.5),r:1.05,t:0,de:null,n:P.n++})}}}
 saca(){const V=this.V.filter(c=>!c.esp),u=V.at(-1);if(u===this.yo){const k=this.cul&&this.t-this.cul.t<10?this.cul:null,q=V.at(-2);this.fin={por:'ultimo',pts:this.pts,r:this.r,t:this.t,cul:k&&k.de&&k.de!==u?{id:k.de.id,que:k.que}:null,pasa:q?q.id:null};this.ev.push(['fin']);return}
  u.out=.001;this.pts++;this.ev.push(['fuera',u]);this.pos();
  if(this.V.length>1){this.reloj=this.L.el;return}
  /* quedó solo: ronda siguiente, sin parar */this.r++;this.L=ronda(this.r);this.act=false;this.reloj=this.L.el;this.ev.push(['ronda',this.r]);this.parrilla(this.yo.s+110)}
 impulso(c,t,p,q){if(c.bo<t){c.bo=t}c.bp=Math.max(c.bo>0?c.bp:0,p);if(c===this.yo){this.St.imp++;this.ev.push(['impulso',q])}else this.ev.push(['imp_otro',c])}
 /* humo de la costura en la vuelta de prueba: ahí nadie choca ni pierde velocidad, porque no se ve */
 nube(c){if(this.P.lugar!=='bucle'||c.s<60)return false;const m=c.s%this.P.circ;return m>94||m<20}
 golpe(c,f,g,que,de){if(this.nube(c))return false;/* f: cuánto de la velocidad se pierde · g: segundos sin control */if(c.sh>0){c.sh=0;c.re=1;this.ev.push(['escudo',c]);return false}if(c.re>0)return false;/* después del golpe de otro, dos segundos y medio en que no entra otro; al último no le tiran encima en los tres segundos finales */if(de&&de!==c){if(this.t<(c.pro||0))return false;if(this.act&&this.reloj<3&&c.puesto===this.V.length)return false;c.pro=this.t+VU.prot+g}this.rompe(c);if(c===this.yo)this.cul={t:this.t,que,de};c.v*=1-f;c.gi=Math.max(c.gi,g);c.gs=sg(c.vd||.1);c.re=g+.9;c.dr=0;c.dc=0;c.bo=0;if(c===this.yo)this.St.golpes++;this.ev.push(['golpe',c,que,f,de]);return true}
 mueve(c,u,dt){const P=this.P,k=c.k,L=this.L;const yo=c===this.yo;
  /* los reflejos del volante */const gx=c.gx=c.gi>0?0:clamp(u.x,-1,1);c.st+=(gx-c.st)*Math.min(1,dt*15);
  c.gi=Math.max(0,c.gi-dt);c.re=Math.max(0,c.re-dt);c.bo=Math.max(0,c.bo-dt);if(!c.bo)c.bp=0;c.lo=Math.max(0,c.lo-dt);if(c.cad&&(c.cdt-=dt)<=0)c.cad=0;if(c.sh>0)c.sh=Math.max(0,c.sh-dt);if(c.ru>0){c.ru-=dt;if(c.ru<=0){c.it=this.sorteo(c);if(yo)this.ev.push(['objeto',c.it])}}
  const lluvia=this.llu&&!P.tunel(c.s)?1:0,ag=k.ag*(lluvia?.86:1)*(c.lo>0?.62:1),K=P.k(c.s),Y=Math.min(2.1,GIRO*ag/Math.max(c.v,9));
  if(c.air){c.ta+=dt;c.r+=(c.st*Y*.35-c.r)*Math.min(1,dt*5);if(u.tap&&c.fl<0){c.fl=0;this.ev.push(['voltea',c])}if(c.fl>=0){c.fl+=dt/.6;if(c.fl>=1){c.fl=-1;c.nf++;this.ev.push(['vuelta',c,c.nf])}}}
  else{
   if(u.tap&&c.it&&c.gi<=0)this.usa(c);
   const a=Math.abs(c.st),dr0=c.dr;
   if(this.salt)this.saltito(c,u,a,dt);else if(!c.dr){c.dq=a>.74&&c.v>13&&c.gi<=0?c.dq+dt:0;if(c.dq>.1){c.dr=sg(c.st);c.dc=0;c.dn=0;if(yo)this.ev.push(['derrapa'])}}
   if(dr0){const q=c.st*c.dr;/* carga: más rápido si el derrape va con la curva */c.dc+=dt*(.5+.35*Math.max(0,q)+.45*clamp(K*c.dr*38,0,1));const n=c.dc>VU.c3?3:c.dc>VU.c2?2:c.dc>VU.c1?1:0;if(n>(c.dn||0))c.djt=this.t;if(n!==c.dn){c.dn=n;if(yo)this.ev.push(['carga',n])}
    if((c.db?!c.sl:q<.22)||c.v<9||c.gi>0){if(c.gi<=0&&c.v>=9&&(n===1||n===2||n===3&&this.salt)){if(yo)this.St.derr++;c.gv=0;/* soltar justo cuando cambia el color rinde más: premia la precisión, para la persona y para los rivales */const j=this.t-(c.djt||-9)<VU.jv;this.impulso(c,(n===3?VU.i3:n===2?VU.i2:VU.i1)*(j?VU.jt:1),(n===3?VU.p3:n===2?VU.p2:VU.p1)+(j?VU.jp:0),'derrape'+n+(j?'j':''));this.suma(c,n)}else if(n===3&&yo)this.ev.push(['quemado']);c.dr=0;c.dc=0;c.dq=0;c.dn=0}}
   const yw=c.dr?c.dr*lerp(VU.abre,1.55,clamp((c.st*c.dr+1)/2,0,1))*Y:c.st*Y;c.r+=(yw-c.r)*Math.min(1,dt*13)}
  /* rebufo: ir pegado detrás de alguien */let reb=0;if(!c.air)for(const o of this.C){if(o===c||o.out||o.esp)continue;const d=o.s-c.s;if(d>2.4&&d<15&&Math.abs(o.x-c.x)<1.7&&o.v>12){reb=1;break}}const d0=c.df;c.df=clamp(c.df+(reb?dt/1.0:-dt/.9),0,1);if(d0<1&&c.df>=1){if(yo)this.ev.push(['rebufo']);this.suma(c)}
  /* velocidad */const top=L.v*k.vm*Math.min(1,c.gas)*(1+c.bp)*(1+.075*c.df)*(1+VU.cad*(c.cad||0))*(c.lo>0&&c.bo<=0?.62:1),pe=(P.alto(c.s+3)-P.alto(c.s-1))/4;
  if(!c.air){const v=top*(1-(c.dr?.015:.10*c.st*c.st))-(c.gi>0?9:0);c.v+=(v-c.v)*(v>c.v?(c.bo>0?4.2:.95*k.ac*(c.v<12?1.7:1)):1.15)*dt;c.v-=pe*7*dt}else c.v-=c.v*.03*dt;c.v=Math.max(3,c.v);
  /* rumbo respecto a la pista: la pista gira debajo; se ayuda un poco a seguirla */const cs=Math.cos(c.vd),ds=c.v*cs/Math.max(.45,1-K*c.x)*dt,ay=c.air?(this.nube(c)?1:0):this.nube(c)?1:AYUDA;
  c.vd+=c.r*dt-K*ds*(1-ay)-(c.air?0:c.vd*(1-Math.abs(c.st))*(this.end||1.5)*dt);c.vd=clamp(c.vd,-1.05,1.05);
  const vx=c.v*Math.sin(c.vd),sj=lluvia||c.lo>0?(c.dr?3.4:5):(c.dr?6:12);c.vx+=(vx-c.vx)*Math.min(1,dt*sj);
  const s0=c.s,x0=c.x;c.s+=ds;c.x+=c.vx*dt;
  /* rampas: de costado son pared */const ra=P.rampaEn(c.s,c.x);if(ra&&!P.rampaEn(s0,x0)&&c.y<P.suelo(c.s,c.x)-.55){c.x=ra.x+sg(c.x-ra.x)*(ra.an/2+.25);c.vx*=-.2;c.vd*=.3;c.v*=.985}
  /* quien toma la rampa se acomoda para que las dos llantas vayan sobre la madera */if(!c.air){const r=P.rampaEn(c.s,c.x)||P.rampaEn(c.s+6,c.x);if(r){const m=Math.max(.2,r.an/2-k.an-.15),q=r.x+clamp(c.x-r.x,-m,m);c.x+=clamp(q-c.x,-3.6*dt,3.6*dt)}}
  /* suelo y aire */const gy=P.suelo(c.s,c.x);if(c.air){c.vy-=G*dt;c.y+=c.vy*dt;if(c.y<=gy){this.cae(c,gy)}}else{const vg=(gy-c.y)/dt,ny=c.y+(c.vy-G*dt)*dt;if(ny>gy+.035&&c.v>9){c.air=1;c.ta=0;c.fl=-1;c.nf=0;c.y=ny;c.vy-=G*dt;c.dr=0;c.dc=0;if(yo&&c.vy>4)this.ev.push(['salta']);if(this.salt){c.ho=c.hy=0;if(c.bt>0&&c.vy>4){c.fl=0;this.ev.push(['voltea',c])}}}else{c.vy=clamp(vg,-14,14);c.y=gy}}
  /* bordes *//* con fotos, el borde se siente antes: pegado a una olla la imagen se deforma */this.borde(c,dt);
  /* cosas del piso */const alto=c.y-gy;P.cerca(c.s-9,c.s+3,o=>{const d=o.s-c.s;if(o.k==='charco'){if(alto<.3&&Math.abs(d)<o.L&&Math.abs(o.x-c.x)<o.an)c.lo=Math.max(c.lo,.12);return}if(o.k==='pad'){if(alto<.4&&Math.abs(d)<o.L&&Math.abs(o.x-c.x)<o.r+.3&&!(c.pa===o.n)){c.pa=o.n;this.impulso(c,.85,.26,'pad')}return}
   if(Math.abs(d)>3||alto>1.9||c.hy>.14&&o.k==='raiz')return;if(o.t!=null&&this.t-o.t<(o.k==='caja'?1.6:1e9))return;const rr=o.r+k.an;if(d*d+(o.x-c.x)*(o.x-c.x)>rr*rr)return;
   if(o.k==='caja'){o.t=this.t;if(!c.it&&c.ru<=0)c.ru=this.ruT||.7;this.ev.push(['caja',c,o]);return}
   const F=FIRMES[o.k];if(F.rompe){o.t=this.t;this.ev.push(['rompe',c,o]);this.golpe(c,F.f,0,o.k);c.re=.15}else{if(this.golpe(c,F.f,.4,o.k)){}/* se resbala por el lado */const e=sg((c.x-o.x)||.1);c.x=o.x+e*Math.sqrt(Math.max(0,rr*rr-d*d));c.vx=e*4;c.vd=e*.12}});
  }
 borde(c,dt){const P=this.P,w=P.ancho(c.s)/2-c.k.an-(/bucle|gira|prueba/.test(P.lugar)?.6:.15);if(Math.abs(c.x)>w)this.pared(c,sg(c.x),w*sg(c.x),dt);
  for(let i=P.islas.length-1;i>=0;i--){const q=P.islas[i];if(q.s1<c.s-80)break;if(c.s>q.s0&&c.s<q.s1){const h=Pista.anIsla(q,c.s)+c.k.an;if(Math.abs(c.x-q.x)<h){const e=sg((c.x-q.x)||(this.R()-.5));/* chocar la punta de frente cuesta más */if(c.s-q.s0<7&&Math.abs(c.x-q.x)<1.1)this.golpe(c,.5,.35,'isla');this.pared(c,-e,q.x+e*h,dt)}}}}
 pared(c,l,x,dt){const vn=c.vx*l;c.x=x;if(this.nube(c)){c.vx=0;c.vd*=.5;return}if(vn>1.2){c.vx=-c.vx*.32;c.vd=-c.vd*.28;const f=clamp(vn*.026-.02,0,.42);c.v*=1-f;if(vn>3)this.rompe(c);if(vn>5.2){c.dr=0;c.dc=0}if(vn>9&&c.re<=0){c.gi=.3;c.re=.8}if(c===this.yo)this.St.choq++;this.ev.push(['pared',c,vn,l])}else{c.vx=Math.min(0,c.vx*l)*l;if(c.vd*l>0)c.vd*=.8;c.v-=5*dt;c.ro=.1;/* quien no insiste contra la orilla sale con un rebote suave hacia el camino */if(c.st*l<.25&&c.gi<=0){c.vx=-l*2.4;c.vd=-l*.12}}}
 cae(c,gy){c.air=0;c.y=gy;const f=-c.vy;c.vy=0;if(c.fl>=0&&c.fl<.94){this.golpe(c,.42,.7,'mala');c.re=.4;this.ev.push(['cae_mal',c])}else{const n=c.nf+(c.fl>=.94?1:0);if(n){if(c===this.yo)this.St.vol+=n;/* cada voltereta seguida rinde menos; se recupera derrapando, rebasando o con objetos */const g=c.gv||0,q=g?Math.pow(VU.cae,g):1;c.gv=Math.min(4,g+1);this.impulso(c,(.55+.4*n)*q,.24*(.35+.65*q),'voltereta'+n)}if(c.ta>.35)this.ev.push(['cae',c,f])}c.fl=-1;c.nf=0}
 sorteo(c){const n=this.V.length,q=(c.puesto-1)/Math.max(1,n-1),pe=[1.1,.9,.7,.5+q*1.6,.8,.7];if(c.puesto===1){pe[0]=.4;pe[1]=1.4}let u=this.R()*pe.reduce((a,b)=>a+b,0);for(let i=0;i<pe.length;i++)if((u-=pe[i])<0)return OBJ[i];return'cohete'}
 usa(c){const k=c.it;c.it=null;c.tu=this.t;if(c===this.yo)this.St.obj++;this.ev.push(['usa',c,k]);const P=this.P;
  if(k==='cohete')this.impulso(c,1.5,.34,'cohete');else if(k==='jicara')c.sh=9;
  else if(k==='llanta')this.tiros.push({k:'llanta',s:c.s+2.6,x:c.x,vs:c.v+15,vx:c.v*Math.sin(c.vd)*.5,r:.95,t:0,de:c,n:P.n++});
  else if(k==='platano'||k==='lodo')this.sueltos.push({k,s:c.s-2.4,x:c.x,r:k==='lodo'?2.1:.85,t:0,de:c,n:P.n++,ho:Math.min(1.2,Math.max(0,c.y-P.alto(c.s)))});
  else if(k==='bocina')for(const o of this.C)if(o!==c&&!o.out&&!o.esp&&Math.abs(o.s-c.s)<11){const e=sg((o.x-c.x)||.1);if(o.sh>0){o.sh=0;continue}o.vx+=e*9;o.vd=clamp(o.vd+e*.35,-1,1);o.v*=.86;o.dr=0;this.ev.push(['aparta',o,c])}}
 vuelan(dt){const P=this.P;for(const o of this.tiros){o.t+=dt;if(o.k==='llanta')o.vs=Math.max(o.vs,34);o.s+=o.vs*dt/Math.max(.5,1-P.k(o.s)*o.x);o.x+=o.vx*dt;const w=P.ancho(o.s)/2-o.r;if(Math.abs(o.x)>w){o.x=w*sg(o.x);o.vx*=-.85}
   for(const q of P.islas)if(o.s>q.s0&&o.s<q.s1){const h=Pista.anIsla(q,o.s)+o.r;if(Math.abs(o.x-q.x)<h){const e=sg(o.x-q.x);o.x=q.x+e*h;o.vx=Math.abs(o.vx)*e}}
   for(const c of this.C){if(c.out||c.esp||(c===o.de&&o.t<1.2))continue;if(c.y-P.alto(c.s)>1.7)continue;const a=c.s-o.s,b=c.x-o.x;if(Math.abs(a)<o.r+c.k.la*.8&&Math.abs(b)<o.r+c.k.an*.85){if(c.re<=0||c.sh>0)this.golpe(c,o.k==='llanta'?.52:.45,.75,o.k,o.de);o.t=99}}
   if(o.k==='llanta'&&!o.av&&this.yo.s>o.s&&this.yo.s-o.s<45&&o.de!==this.yo){o.av=1;this.ev.push(['aviso',o])}}
  this.tiros=this.tiros.filter(o=>o.t<(o.k==='llanta'?6:22)&&o.s>this.yo.s-60&&o.s<this.yo.s+260);
  for(const o of this.sueltos){o.t+=dt;for(const c of this.C){if(c.out||c.esp||(c===o.de&&o.t<1))continue;const alt=c.y-P.alto(c.s);if(alt>1||this.nube(c))continue;if(Math.abs(c.s-o.s)<o.r+.6&&Math.abs(c.x-o.x)<o.r+c.k.an*.6){if(o.k==='platano'){this.golpe(c,.4,.8,'platano',o.de);o.t=99}else{if(c.lo<=.1)this.ev.push(['enlodado',c]);c.lo=Math.max(c.lo,1.1)}}}}
  this.sueltos=this.sueltos.filter(o=>o.t<(o.k==='lodo'?14:40)&&o.s>this.yo.s-90)}
 choques(dt){const C=this.C;for(let i=0;i<C.length;i++){const a=C[i];if(a.out)continue;for(let j=i+1;j<C.length;j++){const b=C[j];if(b.out||a.esp&&b.esp||this.nube(a)||this.nube(b))continue;const ds=b.s-a.s;if(Math.abs(ds)>3.2)continue;const L=a.k.la+b.k.la,A=a.k.an+b.k.an,dx=b.x-a.x;if(Math.abs(ds)>L||Math.abs(dx)>A||Math.abs(a.y-b.y)>1.4)continue;
   const px=A-Math.abs(dx),ps=L-Math.abs(ds),ma=a.esp?9:a.k.ma*(a.bo>0?1.35:1),mb=b.esp?9:b.k.ma*(b.bo>0?1.35:1),ta=mb/(ma+mb),tb=1-ta;
   if(px<ps*.9||Math.abs(ds)<L*.55){/* de lado: empujón según el peso */const e=sg(dx||.1),va=a.vx,vb=b.vx,vr=(va-vb)*e;a.x-=e*px*ta;b.x+=e*px*tb;if(vr>0){const im=vr*1.25+1.2;a.vx-=e*im*ta;b.vx+=e*im*tb;a.vd-=e*.05*ta*vr*.3;b.vd+=e*.05*tb*vr*.3;if(vr>1.4){a.toc=b.toc=this.t;if(vr>3.2){this.rompe(a);this.rompe(b)}this.ev.push(['toque',a,b,vr])}}}
   else{/* por detrás: el de atrás frena y empuja */const [d,t,md,mt]=ds>0?[b,a,mb,ma]:[a,b,ma,mb],vr=t.v-d.v;const f=ps;t.s-=f*.5;d.s+=f*.5;if(vr>0){const im=vr*1.2;t.v-=im*md/(ma+mb);d.v+=im*mt/(ma+mb);if(vr>2)this.ev.push(['toque',t,d,vr])}}}}}

 /* ---- piloto automático: ve la pista como la persona, con sus errores. Devuelve lo mismo que un dedo ---- */
 piloto(c,dt){const P=this.P,I=c.ia,v=c.v,R=this.R;const o=I.o||(I.o={x:0,tap:false});o.tap=false;
  I.e=Math.max(0,I.e-dt);if(!I.e&&R()<I.er*dt){I.ek=['largo','ciego','flojo'][Math.floor(R()*3)];I.e=I.ek==='ciego'?1.8:I.ek==='largo'?.75:1.1;if(c!==this.yo)this.ev.push(['error',c,I.ek])}
  const mal=I.e>0?I.ek:'';
  /* decide cada tanto, no en cada cuadro: es su tiempo de reacción */I.ti=(I.ti||0)-dt;if(I.ti<=0){I.ti=I.de||lerp(.16,.06,I.ma);
   const la=9+v*.62,w=P.ancho(c.s+la)/2-1.7;let kf=0;for(let i=1;i<=5;i++)kf+=P.k(c.s+v*.22*i);kf/=5;I.kf=kf;
   let tx=clamp(kf*55,-1,1)*w*(.25+.55*I.ma)+I.rx*(1-Math.min(1,Math.abs(kf)*30));if(I.ma>(I.sa||.42)){const kl=P.k(c.s+v*1.5);/* quien derrapa entra abierto y no se pega al borde de adentro */if(c.dr)tx=-c.dr*.1*w;else if(Math.abs(kl)>.014&&Math.abs(P.k(c.s+v*.4))<.012)tx=-sg(kl)*w*.45*I.ma}
   /* huecos, estorbos, cajas y rivales */const ev=[];if(mal!=='ciego'){P.cerca(c.s+2,c.s+la*1.25,q=>{if(q.firme&&(q.t==null))ev.push([q.x,q.r+c.k.an+.5,q.s-c.s]);else if(q.k==='charco'&&I.ma>.4)ev.push([q.x,q.an+.6,Math.max(3,q.s-q.L-c.s)])});for(const q of this.sueltos)if(q.s>c.s+1&&q.s<c.s+la)ev.push([q.x,q.r+1.1,q.s-c.s]);for(const q of this.tiros)if(q.k==='rueda'&&q.s>c.s&&q.s<c.s+la*1.5)ev.push([q.x+q.vx*(q.s-c.s)/(v+7),q.r+1.4,(q.s-c.s)*.7])}
   let mejor=0;P.cerca(c.s+4,c.s+la*1.5,q=>{if(q.k==='caja'&&!c.it&&c.ru<=0&&this.t-q.t>1.4&&I.ob>.6){const z=1/(1+Math.abs(q.x-c.x));if(z>mejor){mejor=z;tx=q.x}}else if(q.k==='pad'&&I.ma>.45&&Math.abs(q.x-c.x)<5){const z=1.2/(1+Math.abs(q.x-c.x));if(z>mejor){mejor=z;tx=q.x}}});
   for(const r of P.rampas){if(r.s<c.s||r.s>c.s+la*1.8)continue;if(I.ma>.4||Math.abs(c.x-r.x)<r.an/2)tx=r.x;else ev.push([r.x,r.an/2+1.1,r.s-c.s])}
   for(const q of P.islas){if(c.s>q.s1-4||c.s+la*1.6<q.s0)continue;const e=c.s>q.s0-6?sg(c.x-q.x):(I.lado=q.s0===I.is?I.lado:(I.is=q.s0,R()<.25+.5*I.ma?sg(q.x):-sg(q.x)));const h=P.ancho(Math.max(c.s,q.s0+12))/2,a=q.x+e*(q.an/2+.4),b=e*(h-.3);tx=clamp(tx,Math.min(a,b)+1.05,Math.max(a,b)-1.05)}
   /* adelantar, o cerrar el paso */for(const q of this.C){if(q===c||q.out)continue;const d=q.s-c.s;if(d>0&&d<9&&q.v<v+.5&&Math.abs(q.x-c.x)<2)ev.push([q.x,2.1,Math.max(2,d-2)]);else if(I.bl&&d<-2.5&&d>-12&&q.v>v-1&&R()<I.bl*.35&&!ev.length)tx=lerp(tx,q.x,.7);else if(q===this.yo&&I.p==='agresivo'&&Math.abs(d)<2.2&&Math.abs(q.x-c.x)<4&&R()<.25*I.bl)tx=q.x}
   /* mide varias líneas posibles y toma la que menos estorbos cruza */if(ev.length){let mc=1e9,mx=tx;const al=v*.6;for(let a=-w;a<=w+.01;a+=Math.max(.7,w/7)){let z=Math.abs(a-tx)*.5+Math.abs(a-c.x)*.22;for(const [x,r,d] of ev){const h=c.x+(a-c.x)*Math.min(1,Math.max(0,d)/al),q=r-Math.abs(h-x);if(q>0)z+=(q+.6)*7}if(z<mc){mc=z;mx=a}}tx=mx;I.es=1}else I.es=0;
   I.tx=clamp(tx,-w,w)+(R()-.5)*(1-I.ma)*1.6}
  const K=P.k(c.s+v*.1),Y=Math.min(2.1,GIRO*c.k.ag*(this.llu?.86:1)/Math.max(v,9)),dv=Math.atan2(I.tx-c.x,9+v*.42);
  let r=(dv-c.vd)*(3+I.ma*2.2)+K*v*(1-AYUDA);if(mal==='largo')r*=.25;
  let x=r/Y;const sabe=I.ma>(I.sa||.42);
  if(c.dr){const m=r*c.dr/Y;x=clamp(((m-.42)/1.3)*2-1,.26,1)*c.dr;const meta=I.ma>.7&&Math.abs(I.kf)>.012?VU.c2+.06:VU.c1+.1;const f=c.x*c.dr>P.ancho(c.s)/2-2.2,z=I.kf*c.dr<.007;/* suelta al tener la carga, al terminar la curva o al quedarse sin calle */if(f||I.es&&m<.05||c.dc>meta+(meta>VU.c2?0:(1-I.ma)*.5)||z&&(c.dc>VU.c1+.01||m<-.1)||c.dc>2.5)x=0}
  else if(sabe&&!I.es&&c.v>14&&Math.abs(x)>.5&&x*K>0&&Math.abs(K)>.013&&Math.abs(I.kf)>.012)x=sg(x);else if(!sabe||Math.abs(K)<.013)x=clamp(x,-.72,.72);/* los que no saben derrapar doblan sin soltar la cola */
  o.x=clamp(x,-1,1);if(mal==='flojo')o.x*=.6;
  /* en el aire: voltereta si le alcanza */if(c.air&&c.fl<0&&sabe){const t=(c.vy+Math.sqrt(Math.max(0,c.vy*c.vy+2*G*(c.y-P.alto(c.s+c.v*.6)))))/G;if(t>.6*(1+.35*(1-I.ma))+.03)o.tap=true}
  /* objetos */if(c.it&&!c.air){I.usa-=dt;if(I.usa<=0){let ya=false;const q=c.it;if(q==='cohete')ya=Math.abs(I.kf)<.012;else if(q==='jicara')ya=true;else if(q==='llanta')ya=this.C.some(e=>e!==c&&!e.out&&!e.esp&&e.s-c.s>5&&e.s-c.s<34&&Math.abs(e.x-c.x)<2.2);else if(q==='bocina')ya=this.C.some(e=>e!==c&&!e.out&&Math.abs(e.s-c.s)<7);else ya=this.C.some(e=>e!==c&&!e.out&&c.s-e.s>3&&c.s-e.s<16);if(ya||I.usa<-9){o.tap=true;I.usa=1.2+R()*3*(1.2-I.ma)}}}
  return o}
}
