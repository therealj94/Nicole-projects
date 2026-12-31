/* Honduras Secreta · Gran Premio Catracho (oculto) · las reglas, sin dibujo y con semilla. Física, derrape, rebufo y choques: los mismos de carrera-logica.js.
   8 corredores, 3 vueltas, nadie sale a media carrera. Los rivales usan la misma física, los mismos topes y los mismos objetos que la persona: sin ventaja escondida. */
import {Juego,CORR,RIV,DT,VU,G,GIRO,AYUDA} from './carrera-logica.js?v=14';
import {azar} from './carrera-pistas.js?v=14';
import {Circuito,LARGO} from './carrera-gp-pista.js?v=14';
export {DT,CORR,LARGO,VU};
/* medida real de cada vehículo 3D: medio ancho y medio largo, en metros */const OR=[0,0],ALTO=1.95;export const MEDIDA={colmillin:[.75,1.2],kevin:[.48,1.1],lucia:[.74,1.24],camila:[.75,1.26],beto:[.64,1.19],apawsa:[.77,1.39],dulce:[.79,1.33],guazalo:[.72,1.24]};
const clamp=(v,a,b)=>v<a?a:v>b?b:v,lerp=(a,b,t)=>a+(b-a)*t,sg=v=>v<0?-1:1;
/* objetos: [nombre, verbo, qué hace] en español e inglés */
export const OBJETOS={
 cafe:{es:['Café catracho','ACELERAR','Turbo de 2 segundos'],en:['Honduran coffee','SPEED UP','2 second turbo']},
 mango:{es:['Mango','TIRAR','Le pega al de adelante'],en:['Mango','THROW','Hits the racer ahead']},
 llanta:{es:['Llanta','RODAR','Rueda y rebota en las orillas'],en:['Tire','ROLL','Rolls and bounces off the edges']},
 cascara:{es:['Cáscara de guineo','DEJAR','Queda atrás: el que la pisa resbala'],en:['Banana peel','DROP','Stays behind: whoever hits it slips']},
 jicara:{es:['Jícara','PROTEGER','Te salva de un golpe'],en:['Gourd','SHIELD','Saves you from one hit']},
 lodo:{es:['Lodo','SALPICAR','Ensucia la vista de los de adelante'],en:['Mud','SPLASH','Blocks the view of racers ahead']},
 abejas:{es:['Abejas','MANDAR','Persiguen al primer lugar'],en:['Bees','SEND','They chase first place']}};
export const OBJ=Object.keys(OBJETOS);
/* la Copa: qué puesto hace falta y qué tan bravos vienen. Desde la quinta siempre hay que ganar y siguen mejorando hasta un tope */
export function copa(n){const T=[/* la primera: dos bravos adelante y cuatro alcanzables atrás */
  {meta:4,clima:'tarde',g0:.81,g1:.982,ma:.6,er:.08,tira:9,v:25.5,ri:.06},
  {meta:3,clima:'lluvia',g0:.895,g1:.99,ma:.6,er:.08,tira:7,v:26,ri:.06,ob:1},
  {meta:2,clima:'noche',g0:.905,g1:.985,ma:.62,er:.075,tira:6.8,v:26.5,ri:.06,ob:1},
  {meta:1,clima:'tormenta',jp:.07,g0:.9,g1:.951,ma:.62,er:.07,tira:6.5,v:27,ri:.04,ob:1}];if(n<=4)return Object.assign({n},T[n-1]);const q=n-5;
 /* de la quinta en adelante separa la mano, no la suerte: soltar el derrape justo al cambiar de color empuja más (a todos por igual) y los rivales suben de a poquito */return{n,meta:1,clima:['tarde','lluvia','noche','tormenta'][q%4],jp:.12,ri:.01,ob:1,g0:Math.min(.97,.886+q*.007),g1:Math.min(1,.944+q*.0035),ma:Math.min(.86,.64+q*.022),er:Math.max(.03,.065-q*.004),tira:Math.max(5.5,7-q*.15),v:Math.min(29,27.2+q*.2)}}
/* salida hablada: segundos que faltan cuando empieza cada frase; en 0 se dice ¡FUERA! */export const MARCAS=3.7,LISTOS=1.75;const SAL=4.3;
export class GP{
 constructor(sem,op={}){this.sem=sem;this.R=azar(sem);this.op=op;this.n=op.n||1;this.V_=op.vueltas||3;this.L=copa(this.n);this.P=new Circuito(sem,{nivel:this.n});this.meta=this.V_*LARGO;/* al soltar el dedo se endereza en un cuarto de segundo: no sigue de lado como en un riel */this.end=3.4;this.t=0;this.r=this.n;this.pts=0;this.ev=[];this.tiros=[];this.sueltos=[];this.fin=null;this.practica=false;this.act=false;this.reloj=99;this.ruT=1.25;this.St={derr:0,imp:0,vol:0,choq:0,golpes:0,obj:0,reb:0,usos:{},atino:0,esq:0};
  this.llu=/lluvia|tormenta/.test(this.L.clima)?1:0;this.yo=this.nuevo(op.jug||'colmillin',0,0,op.piloto||null);const o=this.mezcla(RIV);this.C=[];/* parrilla de dos en dos; la persona sale sexta: hay a quién pasar desde el primer segundo */let j=0;for(let i=0;i<8;i++){const s=-7-i*4.4,x=i%2?3.1:-3.1;if(i===5){Object.assign(this.yo,{s,x});this.C.push(this.yo)}else this.C.push(this.rival(o[j++],s,x,i))}
  for(const c of this.C)Object.assign(c,{v:0,y:this.P.suelo(c.s,c.x),vta:0,tv:0,mej:0,cie:0,prv:[],mt:0});this.cu=SAL;this.fase='cuenta';this.am=-9;this.pos()}
 rival(id,s,x,i){const L=this.L,u=clamp((7-i)/7+(this.R()-.5)*.5,0,1),c=this.nuevo(id,s,x,null),p=c.k.p;c.gas=lerp(L.g0,L.g1,u);c.ia={p,ma:clamp(L.ma+(this.R()-.5)*.2+(u-.5)*.15,0,1),er:L.er*(1.35-u*.7)*(p==='agresivo'?1.2:p==='limpio'?.7:1),bl:p==='agresivo'||p==='tramposo'?.4+this.n*.08:.12,rx:(this.R()-.5)*7,ob:1,e:0,ek:0,usa:1+this.R()*2,sal:this.R()};return c}
 nube(){return false}
 pos(){const V=this.C.slice().sort((a,b)=>(a.fin&&b.fin)?a.fin-b.fin:a.fin?-1:b.fin?1:b.s-a.s);V.forEach((c,i)=>c.puesto=i+1);this.V=V;return V}
 /* en: {x giro, tap en el aire, usa botón de objeto} */
 paso(en){if(this.fase==='listo')return;const dt=DT,y=this.yo,P=this.P;
  if(this.fase==='cuenta'){const a=this.cu;this.cu-=dt;for(const[n,q]of[[1,MARCAS],[2,LISTOS]])if(a>q&&this.cu<=q)this.ev.push(['luz',n]);/* arranque turbo: tocar justo cuando se prenden todos los faroles; muy antes, patina */const to=(en&&(en.tap||en.usa));if(to&&!y.ia&&this.cu<1&&!y.sal_)y.sal_=Math.abs(this.cu)<=.32?1:-1;if(this.cu<=0){this.fase='corre';this.ev.push(['ya']);for(const c of this.C){if(c.ia)c.sal_=c.ia.sal<.12+c.ia.ma*.55?1:c.ia.sal>.93?-1:0;c.v=2}}return this.C.forEach(c=>c.y=P.suelo(c.s,c.x))}
  this.t+=dt;P.mueve(this.t);/* medio segundo de gracia después del ¡YA! para tocar */if(!y.ia&&!y.sal_&&this.t<.34&&en&&(en.tap||en.usa))y.sal_=1;
  for(const c of this.C)if(c.sal_&&!c.salio){c.salio=1;if(c.sal_>0){this.impulso(c,1.15,.3,'salida');c.v=Math.max(c.v,9);if(c===y)this.ev.push(['turbo',1])}else{c.pat=.75;if(c===y)this.ev.push(['turbo',0])}}
  for(const c of this.C){let u;if(c===y&&!c.ia)u=en||{x:0};else{if(c!==y&&!c.fin)this.ritmo(c,dt);u=this.piloto(c,dt)}{/* botón de saltar: apretarlo en el aire, o justo antes del borde de una rampa, da la voltereta */const pr=!!u.sal&&!c.sl;c.sl=!!u.sal;c.bt=pr?.3:Math.max(0,(c.bt||0)-dt);c.pr=pr;if(pr&&c.air)u.tap=true}if(c.usT>0)c.usT-=dt;if(u.usa&&c.it&&c.gi<=0&&!c.fin)this.usa(c);if(c.pat>0){c.pat-=dt;c.v=Math.min(c.v,3.2)}c.cie=Math.max(0,c.cie-dt);if(c===y&&!c.fin)this.suelto(c,u.x||0,dt);this.mueve(c,{x:u.x||0,tap:!!u.tap&&!!c.air},dt);const ag=c.y-P.suelo(c.s,c.x)<.3&&P.agua(c.s,c.x);if(ag){if(!c.agua&&c.v>12)this.ev.push(['agua',c]);c.v-=c.v*.09*dt}c.agua=ag;if(c.fin){c.it=null;c.ru=0;c.v=Math.min(c.v,20)}
   /* trabado: si en tres segundos no avanza, se endereza solo hacia el centro */if(!c.fin){if(c.s-(c.us||-99)>5){c.us=c.s;c.ut=this.t}else if(this.t-c.ut>3){c.ut=this.t;const O=P.orillas(c.s);c.x=clamp(c.x,O[0]+3,O[1]-3);c.vd=0;c.vx=0;c.v=8;this.trab=(this.trab||0)+1}}}
  this.choques(dt);/* la vuelta se cuenta después de los empujones, y contra las ya contadas: ni se pierde una ni se cuenta dos veces */this.cruza();this.vuelan(dt);this.roza();const p0=y.puesto;this.pos();if(y.puesto<p0)this.St.reb++;
  const T=P.tramo(y.s);if(T!==this.T){this.T=T;this.ev.push(['zona',T])}
  {const m=((y.s%LARGO)+LARGO)%LARGO;for(const q of P.atajos)if(m>q.s0&&m<q.s0+12&&(y.x-q.x)*q.l>0){const v=q.id+Math.floor(y.s/LARGO);if(this.atV!==v){this.atV=v;this.ev.push(['atajo',y])}}}
  if(this.fin&&(this.finT-=dt)<=0)this.fase='listo'}
 /* ritmo de carrera: quien va solo adelante guarda fuerza y quien se quedó atrás aprieta. Poquito, de a poco, sin saltos y nunca con más motor que la persona */
 ritmo(c,dt){const A=this.L.ri;if(!A)return;if(c.gb==null)c.gb=c.gas;const q=Math.min(1,c.gb+clamp((this.yo.s-c.s)/80,-1,1)*A);c.gas+=clamp(q-c.gas,-.02*dt,.02*dt)}
 /* nadie maneja: si en cinco segundos no se mueve el volante, el vehículo afloja; en cuanto se mueve, vuelve la fuerza. La carrera no se pasa sola */
 suelto(c,x,dt){if(Math.abs(x-(c.qx||0))>.06){c.qx=x;c.qt=0}else c.qt=(c.qt||0)+dt;const q=c.qt>5?1:0;if(q&&!c.qd)this.ev.push(['suelto']);c.qd=q;c.gas=clamp((c.gas??1)+(q?-.12:.8)*dt,this.sg_??.8,1)}
 /* vueltas y meta. Primero se anotan todos los que cruzaron en este cuadro, al centésimo; después se dan los puestos */
 cruza(){let fi=null;for(const c of this.C){const v=Math.floor(c.s/LARGO);if(v<=c.vta)continue;const tv=this.t-c.tv;c.prv.push(tv);if(!c.mej||tv<c.mej)c.mej=tv;c.tv=this.t;c.vta=v;if(c.s>=this.meta&&!c.fin){c.fin=this.t-(c.s-this.meta)/Math.max(1,c.v);(fi=fi||[]).push(c)}else this.ev.push(['vuelta_n',c,v+1])}
  if(fi){this.pos();for(const c of fi)this.ev.push(['meta',c,c.puesto]);if(fi.includes(this.yo))this.termina()}}
 /* choques con la medida real de cada vehículo y girados como van: nadie se mete dentro de otro. Empuje según el peso */
 cabe(c){const P=this.P,w=c.k.an+.02,O=P.orillas(c.s,OR);let x=clamp(c.x,O[0]+w,O[1]-w);for(const q of P.islas){const u=((c.s%LARGO)+LARGO)%LARGO,h=q.an/2+w;if(u>q.s0&&u<q.s1&&Math.abs(x-q.x)<h)x=q.x+sg(x-q.x)*h}const f=x-c.x;c.x=x;return f}
 choques(dt){const C=this.C,T=this.tocan||(this.tocan=new Map());for(let v=0;v<5;v++){let hay=0;for(let i=0;i<C.length;i++)for(let j=i+1;j<C.length;j++){const a=C[i],b=C[j],ds=b.s-a.s;if(ds>3.2||ds<-3.2||Math.abs(a.y-b.y)>ALTO)continue;const dx=b.x-a.x,[wa,la]=MEDIDA[a.id],[wb,lb]=MEDIDA[b.id];const ca=Math.cos(a.vd),na=Math.sin(a.vd),cb=Math.cos(b.vd),nb=Math.sin(b.vd);
   /* cuatro ejes: el frente y el costado de cada uno. Se separan por donde menos se mueven */let m=9,ex=0,es=0;for(let k=0;k<4;k++){const ux=k===0?na:k===1?ca:k===2?nb:cb,us=k===0?ca:k===1?-na:k===2?cb:-nb,d=dx*ux+ds*us,r=(la+.03)*Math.abs(na*ux+ca*us)+(wa+.03)*Math.abs(ca*ux-na*us)+(lb+.03)*Math.abs(nb*ux+cb*us)+(wb+.03)*Math.abs(cb*ux-nb*us)-Math.abs(d);if(r<=0){m=0;break}if(r<m){m=r;const e=d<0?-1:1;ex=ux*e;es=us*e}}if(m<=0)continue;hay=1;
   const ma=a.k.ma*(a.bo>0?1.35:1),mb=b.k.ma*(b.bo>0?1.35:1),ta=mb/(ma+mb),tb=1-ta;a.x-=ex*m*ta;b.x+=ex*m*tb;a.s-=es*m*ta;b.s+=es*m*tb;const fa=this.cabe(a),fb=this.cabe(b);/* lo que la orilla no dejó mover a uno, lo cede el otro */if(fa*ex>0){b.x+=fa;this.cabe(b)}else if(fb*ex<0){a.x+=fb;this.cabe(a)}if(v)continue;
   const nuevo=this.t-(T.get(i*8+j)??-9)>.25;T.set(i*8+j,this.t);
   if(Math.abs(ex)>=Math.abs(es)){const e=sg(ex),vr=(a.vx-b.vx)*e;if(vr>0){const im=vr*1.25+1.2;a.vx-=e*im*ta;b.vx+=e*im*tb;a.vd-=e*.05*ta*vr*.3;b.vd+=e*.05*tb*vr*.3;if(vr>1.4&&nuevo){a.toc=b.toc=this.t;if(vr>3.2){this.rompe(a);this.rompe(b)}this.ev.push(['toque',a,b,vr])}}}
   else{const[d,t,md,mt]=es>0?[b,a,mb,ma]:[a,b,ma,mb],vr=t.v-d.v;if(vr>0){const im=vr*1.2;t.v-=im*md/(ma+mb);d.v+=im*mt/(ma+mb);if(vr>2&&nuevo)this.ev.push(['toque',t,d,vr])}}}
  if(!hay)break}}
 roza(){for(const c of this.C){if(c.air||c.fin)continue;const m=c.pas||(c.pas=new Map());for(const o of this.C){if(o===c)continue;const d=o.s-c.s,a=m.get(o);if(d>0){if(d<30)m.set(o,1);continue}if(a){m.delete(o);if(d>-2&&c.v>o.v+.8&&c.re<=0&&this.t-(c.toc||-9)>.5){const h=Math.abs(o.x-c.x)-o.k.an-c.k.an;if(h>0&&h<.7){c.gv=0;this.suma(c);if(c===this.yo)this.ev.push(['rozando',o])}}}}}}
 termina(){const y=this.yo,V=this.V;/* a los que faltan se les calcula el tiempo con su propio promedio */const R=V.map(c=>({id:c.id,n:c.k.n,yo:c===y,t:c.fin||this.t+(this.meta-c.s)/Math.max(12,c.s/Math.max(1,this.t)),mej:c.mej,est:!c.fin}));this.fin={puesto:y.puesto,pasa:y.puesto<=this.L.meta,meta:this.L.meta,t:y.fin,mejor:y.mej,vueltas:y.prv.slice(),tabla:R};this.finT=6;if(!y.ia)y.ia={p:'limpio',ma:.7,er:0,bl:0,rx:0,ob:0,e:0,usa:99};this.ev.push(['fin'])}
 /* aquí el derrape largo y bien soltado es lo que más paga; el cortito, poco */
 /* saltito y derrape. Con el botón: salta y, si se mantiene y se gira, cae derrapando; soltarlo da el turbo. Con un solo dedo: girar a fondo salta solo y soltar el giro da el turbo. No toca cómo dobla */
 saltito(c,u,a,dt){c.hc=Math.max(0,(c.hc||0)-dt);const yo=c===this.yo;
  if(c.ho>0){c.ho-=dt;if(c.ho<=0){c.ho=c.hy=0;c.hc=.16;this.ev.push(['cae_saltito',c]);if(c.v>11&&c.gi<=0&&!c.dr){if(c.sl&&a>.2)this.derrapa(c,1);else if(c.ha&&a>.5)this.derrapa(c,0)}}else{const w=1-c.ho/c.hT;c.hy=4*c.hh*w*(1-w)}}
  else if(c.gi<=0&&c.v>5){const P=this.P,en=P.rampaEn(c.s,c.x)||P.rampaEn(c.s+c.v*.3,c.x);if(c.pr&&!en&&!c.hc&&!c.dr)this.salta(c,.34,.55,0);else if(c.dr){if(c.pr)c.db=1}else if(c.sl&&a>.25&&c.v>11&&!en)this.derrapa(c,1);else{c.dq=a>.74&&c.v>13?c.dq+dt:0;if(c.dq>.1&&!en&&!c.hc)this.salta(c,.2,.26,1)}}}
 salta(c,T,h,ha){c.ho=c.hT=T;c.hh=h;c.ha=ha;c.dq=0;this.ev.push(['saltito',c,ha])}
 derrapa(c,b){c.dr=sg(c.st);c.db=b;c.dc=0;c.dn=0;c.dq=0;if(c===this.yo)this.ev.push(['derrapa'])}
 impulso(c,t,p,q){if(/^derrape/.test(q)){const l=q[7]>='2',j=q[8]==='j';t*=l?(j?1.3:1.1):(j?.7:.65);p=l?p:p*.85;/* carreras altas: la precisión paga más, para todos */if(j&&this.L.jp){p+=this.L.jp*(l?1:.5);t*=l?1.35:1.1}}Juego.prototype.impulso.call(this,c,t,p,q)}
 borde(c,dt){const O=this.P.orillas(c.s,this.o_||(this.o_=[0,0])),m=c.k.an+.15;if(c.x<O[0]+m)this.pared(c,-1,O[0]+m,dt);else if(c.x>O[1]-m)this.pared(c,1,O[1]-m,dt);
  for(const q of this.P.islas){const h0=Circuito.anIsla(q,c.s);if(h0<=0)continue;const h=h0+c.k.an;if(Math.abs(c.x-q.x)<h){const e=sg((c.x-q.x)||(this.R()-.5)),m=((c.s%LARGO)+LARGO)%LARGO;if(m-q.s0<5&&Math.abs(c.x-q.x)<.8)this.golpe(c,.42,.3,'isla');this.pared(c,-e,q.x+e*h,dt)}}}
 /* ---- objetos ---- */
 sorteo(c){const q=(c.puesto-1)/7,p={cafe:.7+1.5*q,mango:c.puesto===1?.35:1.25,llanta:.85,cascara:c.puesto===1?1.7:.9-.5*q,jicara:c.puesto===1?1.3:.85-.4*q,lodo:c.puesto===1?0:.8,abejas:c.puesto>=4&&!this.tiros.some(o=>o.k==='abejas')?.25+.6*q:0};
  /* no repite lo mismo dos veces seguidas */if(c.ui)p[c.ui]*=.15;if(c===this.yo)for(const k of OBJ)if(!this.St.usos[k])p[k]*=1.6;let s=0;for(const k of OBJ)s+=p[k];let u=this.R()*s;for(const k of OBJ)if((u-=p[k])<0){c.ui=k;return k}return'cafe'}
 adelante(c,d,an){let m=null,z=d;for(const o of this.C){if(o===c||o.fin)continue;const e=o.s-c.s;if(e>3&&e<z&&Math.abs(o.x-c.x)<an){z=e;m=o}}return m}
 /* de qué lado viene, para la flecha de aviso */
 viene(k,o,de){this.ev.push(['viene',k,sg(o.x-this.yo.x),de,o])}
 usa(c){const k=c.it,P=this.P;c.it=null;c.tu=this.t;if(c===this.yo){this.St.obj++;this.St.usos[k]=(this.St.usos[k]||0)+1}this.ev.push(['usa',c,k]);const T=o=>{o.t=0;o.de=c;o.n=P.n++;this.tiros.push(o);return o};
  if(k==='cafe')this.impulso(c,2,.36,'cafe');else if(k==='jicara')c.sh=9;
  else if(k==='mango')T({k,s:c.s+3,x:c.x,vs:c.v+17,vx:0,r:.75,ob:this.adelante(c,75,9)});
  else if(k==='llanta'){/* va derecho a donde está el de adelante, sin corregir; si no hay nadie, zigzaguea entre las orillas */const a=this.adelante(c,45,7),vs=Math.max(c.v+13,31);T({k,s:c.s+3,x:c.x,vs,vx:a?clamp((a.x-c.x)/Math.max(.5,(a.s-c.s-3)/Math.max(5,vs-a.v)),-5,5)+(this.R()-.5)*.7:(this.R()<.5?-1:1)*(2.6+this.R()*1.8),r:.95})}
  else if(k==='cascara')this.sueltos.push({k,s:c.s-3,x:c.x,r:.68,t:0,de:c,n:P.n++,ho:Math.min(1.5,Math.max(0,c.y-P.suelo(c.s,c.x)))});
  else if(k==='lodo'){const A=this.C.filter(o=>o!==c&&!o.fin&&o.s>c.s&&o.s-c.s<140).sort((a,b)=>a.s-b.s).slice(0,3);/* la bola cae donde iba cada quien al lanzarla: moverse a un lado la esquiva */if(!A.length)T({k:'bola',s:c.s,s0:c.s,x:c.x,x0:c.x,d:40,ob:null,T:1.2});for(const o of A){T({k:'bola',s:c.s,s0:c.s,x:c.x,x0:c.x,xf:o.x+clamp(o.vx,-3,3)*.25,ob:o,T:1.25});if(o===this.yo)this.viene('lodo',o,c)}}
  else if(k==='abejas'){const o=this.V.find(q=>q!==c&&!q.fin);T({k,s:c.s+2,x:c.x,ob:o||null,z:0});if(o===this.yo)this.viene('abejas',c,c)}}
 pega(o,c,f,g){const s=c.sh>0,h=this.golpe(c,f,g,o.k,o.de);if(h&&o.de===this.yo&&c!==this.yo)this.St.atino++;if(!h&&!s&&c===this.yo)this.ev.push(['libre',c]);return h}
 vuelan(dt){const P=this.P,y=this.yo;for(const o of this.tiros){o.t+=dt;
   if(o.k==='mango'||o.k==='llanta'){if(o.k==='mango'&&o.ob&&!o.ob.fin&&o.ob.s>o.s){/* busca despacio: quien se mueve lo esquiva *//* de cerca ya no corrige: el que se movió a tiempo se salva */const q=o.ob.s-o.s>11?clamp((o.ob.x-o.x)*1.8,-3,3):o.vx*.98;o.vx+=(q-o.vx)*Math.min(1,dt*5)}o.s+=o.vs*dt/Math.max(.45,1-P.k(o.s)*o.x);const xa=o.x;o.x+=o.vx*dt;if(o.k==='mango')o.x+=-P.k(o.s)*0;const O=P.orillas(o.s,this.o2||(this.o2=[0,0])),re=l=>{if(o.k==='llanta'){o.vx=-Math.abs(o.vx)*l;o.reb=(o.reb||0)+1;this.ev.push(['rebota',o])}else o.t=99};if(o.x<O[0]+o.r){o.x=O[0]+o.r;re(-1)}else if(o.x>O[1]-o.r){o.x=O[1]-o.r;re(1)}
    for(const q of P.islas){const h=Circuito.anIsla(q,o.s);if(h>0&&Math.abs(o.x-q.x)<h+o.r){const e=sg(xa-q.x);o.x=q.x+e*(h+o.r);if(o.k==='llanta'){o.vx=Math.abs(o.vx)*e}else o.t=99}}
    for(const c of this.C){if(c.fin||(c===o.de&&(o.k==='mango'||o.t<1.3))||o.t>90)continue;if(c.y-P.suelo(c.s,c.x)>1.8)continue;if(Math.abs(c.s-o.s)<o.r+c.k.la*.8&&Math.abs(c.x-o.x)<o.r+c.k.an*.85){this.pega(o,c,o.k==='mango'?.48:.52,.85);this.ev.push(['revienta',o,c]);o.t=99}}
    if(!o.av&&o.de!==y&&o.s<y.s&&y.s-o.s<55&&!y.fin&&(o.k==='llanta'?Math.abs(o.x-y.x)<6:o.ob===y)){o.av=1;o.a_=y;this.viene(o.k,o,o.de)}if(o.a_&&!o.pas_&&o.s>y.s+3){o.pas_=1;if(o.t<90)this.St.esq++}}
   else if(o.k==='bola'){const u=Math.min(1,o.t/o.T);if(o.ob){o.s=lerp(o.s0,o.ob.s+o.ob.v*dt,u);o.x=lerp(o.x0,o.xf,u)}else o.s=o.s0+o.d*u;o.h=Math.sin(u*Math.PI)*7;if(u>=1){o.t=99;const c=o.ob;this.ev.push(['splash',o]);if(c&&!c.fin){if(Math.abs(c.x-o.x)<2.3&&c.y-P.suelo(c.s,c.x)<1.5){if(c.sh>0){c.sh=0;this.ev.push(['escudo',c])}else{c.cie=3.6;this.ev.push(['enlodado',c,o.de]);if(o.de===y)this.St.atino++}}else if(c===y){this.St.esq++;this.ev.push(['esquiva','lodo'])}}}}
   else if(o.k==='abejas'){const c=o.ob;if(!c||c.fin||o.t>16){o.t=99;continue}if(!o.z){if(c.bo>.05&&c.s-o.s<14){o.t=99;this.ev.push(['zafo',c]);if(c===y)this.St.esq++;continue}o.s+=Math.min(52,34+o.t*6)*dt;o.x+=clamp(c.x-o.x,-9*dt,9*dt);if(o.s>c.s-2.5){o.z=1.7;o.s=c.s-2.5;if(c===y)this.ev.push(['zumban'])}}else{o.z-=dt;o.s=c.s-2;o.x=c.x;/* cualquier impulso las deja atrás */if(c.bo>.05){o.t=99;this.ev.push(['zafo',c]);if(c===y)this.St.esq++}else if(o.z<=0){this.pega(o,c,.5,.85);o.t=99}}}}
  this.tiros=this.tiros.filter(o=>o.t<(o.k==='mango'?4.5:o.k==='llanta'?7:20));
  for(const o of this.sueltos){o.t+=dt;/* si queda en tu camino, avisa con tiempo para moverse; una vez por vuelta */if(!y.fin&&!y.ia){const d=P.cerca1(y.s,o.s)-y.s;if(d>4&&d<Math.max(30,y.v*1.55)){const h=Math.abs(o.x-y.x);if(o.av!==y.vta&&h<2.4&&o.de!==y){o.av=y.vta;this.viene('cascara',o,o.de)}}else if(o.av===y.vta&&!o.es_&&d<-2&&d>-6){o.es_=1;this.St.esq++}}for(const c of this.C){if(c.fin||(c===o.de&&o.t<1.2))continue;const d=P.cerca1(c.s,o.s)-c.s;if(Math.abs(d)<o.r+.7&&Math.abs(c.x-o.x)<o.r+c.k.an*.6&&c.y-P.suelo(c.s,c.x)<.9){if(c.hy>.14){if(c===y&&!o.sa_){o.sa_=1;this.St.esq++;this.ev.push(['esquiva','cascara'])}continue}this.pega(o,c,.4,.9);o.t=99;break}}}
  this.sueltos=this.sueltos.filter(o=>o.t<50);
  /* lo roto vuelve a su lugar cuando ya nadie lo mira */for(const o of P.cosas)if(o.firme&&o.t!=null&&this.t-o.t>18)o.t=null}
 /* ---- piloto: ve la pista como la persona y se equivoca como persona ---- */
 piloto(c,dt){const P=this.P,I=c.ia,v=Math.max(c.v,6),R=this.R,o=I.o||(I.o={});o.tap=o.usa=false;const y=this.yo;
  I.e=Math.max(0,I.e-dt);if(!I.e&&R()<I.er*dt){I.ek=['largo','ciego','flojo'][Math.floor(R()*3)];I.e=I.ek==='ciego'?1.8:I.ek==='largo'?.75:1.1;if(c!==y)this.ev.push(['error',c,I.ek])}const mal=c.cie>0?'ciego':I.e>0?I.ek:'';
  I.ti=(I.ti||0)-dt;if(I.ti<=0){I.ti=I.de||lerp(.16,.06,I.ma);const la=9+v*.62,O=P.orillas(c.s+la*.6,I.O||(I.O=[0,0])),w=P.ancho(c.s+la)/2;let lo=O[0]+1.7,hi=O[1]-1.7;let kf=0;for(let i=1;i<=5;i++)kf+=P.k(c.s+v*.22*i);kf/=5;I.kf=kf;
   let tx=clamp(kf*48,-1,1)*(w-1.7)*(.2+.3*I.ma)+I.rx*(1-Math.min(1,Math.abs(kf)*26));const sabe=I.ma>(I.sa||.42);if(sabe){const kl=P.k(c.s+v*1.5);if(c.dr)tx=-c.dr*.1*w;else if(Math.abs(kl)>.014&&Math.abs(P.k(c.s+v*.4))<.01)tx=-sg(kl)*w*.4*I.ma}
   /* camino: con o sin atajo. Se decide una vez, antes de llegar */const m=((c.s%LARGO)+LARGO)%LARGO;for(const q of P.atajos){if(m<q.s0-80||m>q.s1-3)continue;const id=q.id+Math.floor(c.s/LARGO);if(I.at!==id){I.at=id;I.ca=R()<(I.atajo??(.08+.5*I.ma))}const den=(c.x-q.x)*q.l>0;/* si ya no llega a la entrada, sigue por fuera en vez de estrellarse en la punta */if(I.ca&&!den&&m>q.s0-60&&(q.x-c.x)*q.l+1.6>.27*(q.s0+2-m))I.ca=false;const ir=m>q.s0-5?den:I.ca;const h=Circuito.anIsla(q,Math.max(q.s0+8,Math.min(m+la*.7,q.s1-2)))+1.3;if(m>q.s0-(ir?76:62)||den){if(ir){if(q.l>0)lo=q.x+h;else hi=q.x-h;tx=q.x+q.l*(q.an/2+q.ca/2)}else{if(q.l>0)hi=Math.min(hi,q.x-h);else lo=Math.max(lo,q.x+h)}}}
   if(lo>hi)lo=hi=(lo+hi)/2;const ev=[];if(mal!=='ciego'){P.cerca(c.s+2,c.s+la*1.35,q=>{if(q.firme&&q.t==null)ev.push([q.x+(q.am?q.am*q.w*Math.cos(this.t*q.w+q.fa)*(q.s-c.s)/v:0),q.r+c.k.an+.5,q.s-c.s]);else if(q.k==='charco')ev.push([q.x,q.an+.6,Math.max(3,q.s-q.L-c.s)])});for(const q of this.sueltos){const d=P.cerca1(c.s,q.s)-c.s;if(d>1&&d<la*1.1)ev.push([q.x,q.r+1.3,d])}for(const q of this.tiros)if(q.k==='llanta'&&I.ma>.5&&c.s>q.s&&c.s-q.s<26)ev.push([q.x+q.vx*.6,1.9,5])}
   let mej=0;P.cerca(c.s+4,c.s+la*1.9,q=>{if(q.k==='caja'&&!c.it&&c.ru<=0&&this.t-q.t>1.4&&q.x>lo-1&&q.x<hi+1){const z=1/(1+Math.abs(q.x-c.x));if(z>mej){mej=z;tx=q.x}}else if(q.k==='pad'&&I.ma>.4&&Math.abs(q.x-c.x)<5.5&&q.x>lo&&q.x<hi){const z=.8/(1+Math.abs(q.x-c.x));if(z>mej){mej=z;tx=q.x}}});
   for(const r of P.rampas){r.s=P.cerca1(c.s,r.b);if(r.s<c.s||r.s>c.s+la*1.8||r.x<lo-1||r.x>hi+1)continue;if(I.ma>.45&&Math.abs(c.x-r.x)<8||Math.abs(c.x-r.x)<r.an/2)tx=r.x;else ev.push([r.x,r.an/2+1.1,r.s-c.s])}
   for(const q of this.C){if(q===c)continue;const d=q.s-c.s;if(d>0&&d<10&&q.v<c.v+.5&&Math.abs(q.x-c.x)<2)ev.push([q.x,2.2,Math.max(2,d-2)]);else if(I.bl&&d<-2.5&&d>-12&&q.v>c.v-1&&R()<I.bl*.25&&!ev.length)tx=lerp(tx,q.x,.6)}
   if(ev.length){let mc=1e9,mx=tx;const al=v*.6,ps=Math.max(.6,(hi-lo)/16);for(let a=lo;a<=hi+.01;a+=ps){let z=Math.abs(a-tx)*.5+Math.abs(a-c.x)*.22;for(const [x,r,d] of ev){const h=c.x+(a-c.x)*Math.min(1,Math.max(0,d)/al),q=r-Math.abs(h-x);if(q>0)z+=(q+.6)*7}if(z<mc){mc=z;mx=a}}tx=mx;I.es=1}else I.es=0;
   I.tx=clamp(tx+(R()-.5)*(1-I.ma)*1.8,lo,hi);I.lo=lo;I.hi=hi}
  const K=P.k(c.s+v*.1),Y=Math.min(2.1,GIRO*c.k.ag*(this.llu?.86:1)/Math.max(v,9)),dv=Math.atan2(I.tx-c.x,9+v*.42);let r=(dv-c.vd)*(3+I.ma*2.2)+K*v*(1-AYUDA);if(mal==='largo')r*=.25;let x=r/Y;const sabe=I.ma>(I.sa||.42);
  if(c.dr){const m=r*c.dr/Y;x=clamp(((m-.42)/1.3)*2-1,.26,1)*c.dr;const me=I.ma>.7&&Math.abs(I.kf)>.012?VU.c2+.06:VU.c1+.1,px=c.x+c.vx*(.12+.36*I.ma)/* ve venir la orilla */,f=c.dr>0?px>I.hi-.3:px<I.lo+.3,z=I.kf*c.dr<.007;if(f||I.es&&m<.05||c.dc>me+(me>VU.c2?0:(1-I.ma)*.5)||z&&(c.dc>VU.c1+.01||m<-.1)||c.dc>2.4)x=0}
  else if(sabe&&!I.es&&c.v>14&&Math.abs(x)>(I.um??.5)&&x*K>0&&Math.abs(K)>.012&&Math.abs(I.kf)>.011&&(x>0?I.hi-c.x:c.x-I.lo)>3.2&&this.anima(c,I))x=sg(x);else if(!sabe||Math.abs(K)<.012)x=clamp(x,-.72,.72);o.x=clamp(x,-1,1);if(mal==='flojo')o.x*=.6;
  if(c.air&&c.fl<0&&sabe){const t=(c.vy+Math.sqrt(Math.max(0,c.vy*c.vy+2*G*(c.y-P.alto(c.s+c.v*.6)))))/G;if(t>.6*(1+.35*(1-I.ma))+.03)o.tap=true}
  if(c.it&&!c.fin){I.usa-=dt;if(I.usa<=0&&this.quiere(c,I)){o.usa=true;I.usa=1.6+R()*4*(1.25-I.ma)}}
  return o}
 /* no todos derrapan en todas las curvas: se decide una vez por curva */
 anima(c,I){if(I.dfr==null)return true;const k=Math.floor(c.s/45);if(I.dk!==k){I.dk=k;I.da=this.R()<I.dfr}return I.da}
 /* cuándo le conviene usarlo. Contra la persona, los rivales se turnan: una amenaza cada tantos segundos, según la carrera */
 quiere(c,I){const k=c.it,y=this.yo,P=this.P,per=I.usa<-9,li=o=>o!==y||c===y||this.t-this.am>this.L.tira,mar=o=>{if(o===y&&c!==y)this.am=this.t;return true};
  if(this.t<4)return false;if(k==='cafe'){/* desde la segunda lo guardan para salir de las abejas, para la recta o para el final */if(this.L.ob&&this.tiros.some(o=>o.k==='abejas'&&o.ob===c&&c.s-o.s<16))return true;return Math.abs(I.kf||0)<.012&&!c.dr}if(k==='jicara')return I.usa<(this.L.ob?-7:-1.5)||this.L.ob&&this.tiros.some(o=>o.ob===c&&o.de!==c)||this.tiros.some(o=>o.ob===c||o.k==='llanta'&&c.s>o.s&&c.s-o.s<30);
  if(k==='mango'){const o=this.adelante(c,48,5);return o?li(o)&&mar(o):per}
  if(k==='llanta'){const o=this.adelante(c,38,6);return o?li(o)&&mar(o):per}
  if(k==='cascara'){const o=this.C.find(e=>e!==c&&c.s-e.s>(e===y?31:15)&&c.s-e.s<(e===y?46:34)&&Math.abs(e.x-c.x)<4);return o?li(o)&&mar(o):per}
  if(k==='lodo'){const A=this.C.filter(o=>o!==c&&!o.fin&&o.s>c.s&&o.s-c.s<140).sort((a,b)=>a.s-b.s).slice(0,3);if(!A.length||this.L.ob&&A.length<2&&I.usa>-5)return false;return A.includes(y)?li(y)&&mar(y):true}
  if(k==='abejas'){const o=this.V.find(q=>!q.fin);if(!o||o===c)return per;return li(o)&&mar(o)}return per}
}
/* se reutiliza tal cual lo ya probado en la calle */for(const m of['suma','rompe','mezcla','nuevo','golpe','mueve','pared','cae'])GP.prototype[m]=Juego.prototype[m];
GP.prototype.salt=true;
