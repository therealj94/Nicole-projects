/* Honduras Secreta · Gran Premio Catracho (oculto, ?carrera=1&v2=1) · el circuito: solo datos y geometría, sin dibujo.
   Anillo cerrado de 1200 m. s = metros desde la meta (sigue creciendo vuelta tras vuelta); x = metros a la derecha del centro.
   Los atajos van por dentro de las curvas: la pista se abre hacia ese lado y una isla los separa. Ahí se recorre menos de verdad, sin trucos. */
import {FIRMES,azar} from './carrera-pistas.js?v=11';
export const PASO=2,LARGO=1300;
Object.assign(FIRMES,{raiz:{r:1.1,f:.4},cangrejo:{r:1,f:.32},gallina:{r:.75,f:.18},maceta:{r:1,f:.3}});
/* por dónde pasa: [x, z, alto, ancho], calcado de muestras/7_circuito. Curva suave cerrada que pasa cerca de estos puntos; la meta queda en (0,0) */
const GUIA=[[-258,308,3.4,17],[-252,234,3.2,17],[-190,164,2.6,18],[-124,106,2.2,18],[-62,53,2,18],[0,0,2,18],[62,-53,2,17],[130,-96,2,16],[214,-112,2.2,16],[298,-86,2.8,16],[352,-22,3.6,16],[350,52,4.6,16],[298,108,5.8,16],[224,146,7.2,16],[170,204,8.8,15],[182,276,10.4,15],[254,320,12,16],[342,332,13,17],[418,384,12.6,17],[420,478,11,17],[342,542,9.6,16],[216,570,8.6,15],[166,628,8,14],[194,694,7.4,14],[266,730,6.8,14],[340,768,5.6,16],[398,828,4.2,17],[402,910,3,17],[352,978,2,17],[268,1004,1.4,17],[182,978,1,16],[108,922,0.8,17],[36,860,0.8,18],[-42,804,1,18],[-120,750,1.4,17],[-170,684,2,16],[-164,606,2.6,16],[-126,532,3,15],[-126,452,3.2,15],[-184,386,3.4,16]];
/* zonas en metros de la vuelta: se ajustan al trazo con carrera/v2/exporta.mjs */
export const ZONAS=[
 {id:'plaza',es:'Plaza colonial',en:'Colonial square',de:0,a:88},
 {id:'mercado',es:'El mercado',en:'The market',de:88,a:300},
 {id:'cafetal',es:'El cafetal',en:'Coffee hills',de:300,a:540},
 {id:'puente',es:'El puente',en:'The bridge',de:540,a:584},
 {id:'selva',es:'La selva',en:'The jungle',de:584,a:800},
 {id:'playa',es:'La playa',en:'The beach',de:800,a:985},
 {id:'calle',es:'Calle empedrada',en:'Cobbled street',de:985,a:1300}];
/* atajos: isla de s0 a s1; lado con signo de la curva; ca = ancho del camino corto */
const ATAJOS=[{id:'cafetal',lado:1,an:5,ca:5.2},{id:'selva',lado:1,an:6,ca:5,r:26}];
const suave=t=>t<0?0:t>1?1:t*t*(3-2*t),mod=(a,n)=>((a%n)+n)%n;
function trazo(){const N=GUIA.length,b=(i,t,k)=>{const p=j=>GUIA[mod(i+j,N)][k],u=1-t;return(u*u*u*p(-1)+(3*t*t*t-6*t*t+4)*p(0)+(-3*t*t*t+3*t*t+3*t+1)*p(1)+t*t*t*p(2))/6},Q=[];for(let i=0;i<N;i++)for(let j=0;j<60;j++)Q.push([0,1,2,3].map(k=>b(i,j/60,k)));
 /* arranca en la meta: el punto más cercano a (0,0) */let m=0;Q.forEach((q,i)=>{if(Math.hypot(q[0],q[1])<Math.hypot(Q[m][0],Q[m][1]))m=i});const V=[...Q.slice(m),...Q.slice(0,m)];V.push(V[0]);let L=0;const D=[0];for(let i=1;i<V.length;i++)D.push(L+=Math.hypot(V[i][0]-V[i-1][0],V[i][1]-V[i-1][1]));const e=LARGO/L,n=LARGO/PASO,R=[];let k=0;for(let i=0;i<=n;i++){const d=Math.min(L,i*PASO/e);while(k<D.length-2&&D[k+1]<d)k++;const f=(d-D[k])/(D[k+1]-D[k]||1),a=V[k],c=V[k+1];R.push([0,1,2,3].map(j=>(a[j]+(c[j]-a[j])*f)*(j<2?e:1)))}return R}
const T0=trazo();
export class Circuito{
 constructor(sem=1,op={}){this.R=azar(sem*31+7);this.L=LARGO;this.lugar='gp';this.pb=.06;const n=this.nn=LARGO/PASO,h=i=>{const a=T0[mod(i,n)],b=T0[mod(i,n)+1];return Math.atan2(b[0]-a[0],-(b[1]-a[1]))};
  const A=[h(0)];for(let i=1;i<=n;i++){let d=h(i)-A[i-1];d=Math.atan2(Math.sin(d),Math.cos(d));A.push(A[i-1]+d)}/* rumbo en cada nudo: promedio de los dos pedazos que lo tocan */this.vuelta=A[n]-A[0];this.A=A.map((a,i)=>(a+(i?A[i-1]:A[n-1]-this.vuelta))/2);
  this.K=[];for(let i=0;i<n;i++)this.K.push((this.A[i+1]-this.A[i])/PASO);this.X=T0.map(p=>p[0]);this.Z=T0.map(p=>p[1]);this.Y=T0.map(p=>p[2]);this.W=T0.map(p=>p[3]);this.W[n]=this.W[0];
  this.cosas=[];this.islas=[];this.rampas=[];this.tuneles=[{s0:1024,s1:1076}];this.tramos=ZONAS.map((z,i)=>({...z,i,s0:z.de,s1:z.a}));this.n=0;this.atajos=[];/* playa: lenguas de mar sobre la arena. Salpican y frenan un poquito */this.aguas=[{s0:808,s1:832,x:-4.2,an:9},{s0:922,s1:946,x:0,an:18}];
  for(const a of ATAJOS){const z=ZONAS.find(q=>q.id===a.id);/* la curva más larga de la zona, por el lado de adentro */let m=0,b=0,s0=0,ac=0,l=1;for(let s=z.de-20,u=0,g=0;s<=z.a+20;s+=PASO){const k=this.k(s);if(Math.abs(k)>.009&&(!g||Math.sign(k)===g)){if(!g){u=s;g=Math.sign(k);ac=0}ac+=Math.abs(k)*PASO;if(ac>m){m=ac;b=s;s0=u;l=g}}else g=0}
   const q={id:a.id,s0:s0+(a.r||0),s1:b-(a.r||0),l,an:a.an,ca:a.ca};q.x=l*(this.W[this.ix(q.s0)]/2+a.an/2);this.atajos.push(q);this.islas.push(q)}
  if(op.cosas!==false)this.pon(op.nivel||1)}
 /* ---- lectura ---- */
 ix(s){return Math.floor(mod(s,LARGO)/PASO)%this.nn}
 f_(s){const m=mod(s,LARGO)/PASO;return m-Math.floor(m)}
 k(s){return this.K[this.ix(s)]}
 en(Q,s){const i=this.ix(s),f=this.f_(s);return Q[i]+(Q[i+1]-Q[i])*f}
 alto(s){return this.en(this.Y,s)}
 ancho(s){return this.en(this.W,s)}
 rumbo(s){return this.en(this.A,s)+Math.floor(s/LARGO)*this.vuelta}
 /* orillas libres [izquierda, derecha]: en los atajos se abre hacia adentro */
 orillas(s,o=[0,0]){const w=this.ancho(s)/2,m=mod(s,LARGO);o[0]=-w;o[1]=w;for(const q of this.atajos){if(m<q.s0-52||m>q.s1+30)continue;const u=Math.min(suave((m-q.s0+52)/44),suave((q.s1+30-m)/28)),e=Math.max(0,(Math.abs(q.x)+q.an/2+q.ca-w))*u;q.l>0?o[1]+=e:o[0]-=e}return o}
 peralte(s){const i=this.ix(s),f=this.f_(s)-.5,k=j=>this.K[mod(j,this.nn)],u=f<0?k(i-1)+(k(i)-k(i-1))*(1+f):k(i)+(k(i+1)-k(i))*f;return -this.pb*Math.max(-1,Math.min(1,u*36))}
 punto(s,x,o={}){const i=this.ix(s),f=this.f_(s),a=this.A[i]+(this.A[i+1]-this.A[i])*f;o.a=a+Math.floor(s/LARGO)*this.vuelta;o.x=this.X[i]+(this.X[i+1]-this.X[i])*f+Math.cos(a)*x;o.z=this.Z[i]+(this.Z[i+1]-this.Z[i])*f+Math.sin(a)*x;o.y=this.Y[i]+(this.Y[i+1]-this.Y[i])*f+x*this.peralte(s);return o}
 /* lleva algo de la vuelta 0 a la copia más cercana a s */
 cerca1(s,q){return q+Math.round((s-q)/LARGO)*LARGO}
 rampaEn(s,x){for(const r of this.rampas){r.s=this.cerca1(s,r.b);if(s>=r.s&&s<=r.s+r.L&&Math.abs(x-r.x)<r.an/2+.2)return r}return null}
 suelo(s,x){const r=this.rampaEn(s,x);return this.alto(s)+x*this.peralte(s)+(r?r.h*Math.pow((s-r.s)/r.L,1.3):0)}
 tunel(s){const m=mod(s,LARGO);return this.tuneles.some(t=>m>=t.s0&&m<=t.s1)}
 tramo(s){const m=mod(s,LARGO);for(let i=this.tramos.length-1;i>=0;i--)if(m>=this.tramos[i].s0)return this.tramos[i];return this.tramos[0]}
 agua(s,x){const m=mod(s,LARGO);return this.aguas.some(q=>m>q.s0&&m<q.s1&&Math.abs(x-q.x)<q.an/2*Math.sqrt(Math.max(0,Math.sin((m-q.s0)/(q.s1-q.s0)*Math.PI))))}
 static anIsla(c,s){const m=c.s0>s||c.s1<s?mod(s,LARGO):s;return Math.max(0,Math.min(1,(m-c.s0)/13,(c.s1-m)/13))*c.an/2}
 cerca(a,b,f){const m=(a+b)/2;for(const c of this.cosas){c.s=this.cerca1(m,c.b);if(c.s>=a&&c.s<=b)f(c)}}
 asegura(){}
 /* ---- lo que hay en la pista. nivel = número de carrera de la Copa ---- */
 pon(niv){const P=(k,s,x,o={})=>this.cosas.push(Object.assign({k,b:s,s,x,n:this.n++},o)),caja=(s,X)=>X.forEach(x=>P('caja',s,x,{r:1.35,t:-9})),fir=(k,s,x,o)=>P(k,s,x,Object.assign({r:FIRMES[k].r,firme:1},o)),pad=(s,x)=>P('pad',s,x,{r:1.9,L:3}),lodo=(s,x,L,an)=>P('charco',s,x,{L:L/2,an:an/2,r:L/2}),salto=(s,x,an,L,h)=>this.rampas.push({k:'rampa',b:s,s,x,an,L,h});
  const [ca,sv]=this.atajos,mid=q=>(q.s0+q.s1)/2,cen=q=>q.l*(Math.abs(q.x)+q.an/2+q.ca/2);
  /* cinco filas de cajas por vuelta, siempre en tramo ancho y a la vista */caja(64,[-6,-2,2,6]);caja(246,[-5.4,-1.8,1.8,5.4]);caja(606,[-5,-1.7,1.7,5]);caja(842,[-5.4,-1.8,1.8,5.4]);caja(1120,[-5.4,-1.8,1.8,5.4]);
  /* mercado: cajones y tomates que se rompen */for(const [k,s,x] of[['cajon_vacio',112,5.4],['tomate',138,-5],['cajon_vacio',168,-3.6],['tomate',204,4.4],['tomate',224,-4.6]])fir(k,s,x);
  /* cafetal: sacos en la orilla; el atajo es angosto y tiene un cajón */fir('cajon_vacio',ca.s0-22,-ca.l*5.4);fir('cajon_vacio',mid(ca)+18,-ca.l*4.6);/* premio del atajo: acelerador adentro */pad(mid(ca)+30,cen(ca)-.6);fir('cajon_vacio',mid(ca)+4,cen(ca)+1.4);
  /* salto antes del puente */salto(478,0,6.4,9,2.3);
  /* selva: raíces firmes; el atajo tiene lodo */fir('raiz',sv.s0+16,-sv.l*3.8);fir('raiz',mid(sv)+18,-sv.l*5.4);lodo(mid(sv)-14,cen(sv)+sv.l*1.1,20,2.6);pad(mid(sv)+22,cen(sv)-.4);
  /* playa: cangrejos que cruzan y salto sobre el agua */fir('cangrejo',878,0,{am:5.4,w:.75,x0:0,fa:0});salto(900,-3.6,6,8,1.9);fir('cangrejo',952,0,{am:5,w:.95,x0:0,fa:2});
  /* calle: gallina antes del túnel, macetas después; acelerador al salir */fir('gallina',1012,0,{am:4.6,w:.7,x0:0,fa:1});pad(1086,3.6);fir('maceta',1168,-5.6);fir('maceta',1176,5.6);pad(1222,-3.4);salto(1250,3.6,5.6,8,1.7);
  /* las siguientes carreras traen más estorbos */const ex=[['cajon_vacio',186,.6],['raiz',812,3.4],['maceta',1146,-2.4],['cajon_vacio',566,3.6],['cangrejo',850,2]].slice(0,Math.max(0,Math.min(5,niv-1)));for(const [k,s,x] of ex)fir(k,s,x,k==='cangrejo'?{am:3.6,w:1.1,x0:x,fa:4}:{});
  for(const c of this.cosas)c.b=mod(c.b,LARGO)}
 mueve(t){for(const c of this.cosas)if(c.am)c.x=c.x0+c.am*Math.sin(t*c.w+c.fa)}
 /* ---- contrato para el equipo Modelos: ver «V2 · Contrato de datos» en carrera/PLAN.md ---- */
 datos(){const r=v=>+v.toFixed(3),pu=[],or=[];for(let s=0;s<LARGO;s+=4){const p=this.punto(s,0);pu.push([r(p.x),r(p.y),r(p.z),r(this.ancho(s)),r(this.peralte(s))])}for(let s=0;s<LARGO;s+=4)or.push([s,...this.orillas(s).map(r)]);
  return{cerrada:true,largo:LARGO,ancho:16,meta:0,puntos:pu,orillas:or,zonas:ZONAS.map(z=>({id:z.id,de:z.de,a:z.a})),islas:this.islas.map(q=>({de:q.s0,a:q.s1,x:r(q.x),ancho:q.an,atajo:q.ca})),rampas:this.rampas.map(q=>({s:q.b,x:r(q.x),ancho:q.an,largo:q.L,alto:q.h})),tuneles:this.tuneles.map(q=>({de:q.s0,a:q.s1})),aguas:this.aguas.map(q=>({de:q.s0,a:q.s1,x:q.x,ancho:q.an})),
   juego:this.cosas.map(c=>({t:c.k,s:c.b,x:r(c.x0??c.x),radio:c.r,...(c.am?{cruza:c.am}:{})})),cosas:this.adornos().map(c=>({t:c.t,s:r(c.s),x:r(c.x),giro:r(c.g),esc:r(c.e)}))}}
 /* adornos de orilla por posición, siempre los mismos. x = metros del centro, siempre fuera de las orillas */
 adornos(){if(this.ad)return this.ad;const R=azar(4711),L=this.ad=[],q=(t,s,l,d,g=0,e=1)=>{s=mod(s,LARGO);const o=this.orillas(s),x=l<0?o[0]-d:o[1]+d,p=this.punto(s,x);/* no se mete en otro pedazo de la pista */for(let k=0;k<LARGO;k+=6){const j=Math.min(Math.abs(k-s),LARGO-Math.abs(k-s));if(j<26)continue;const c=this.punto(k,0),w=this.orillas(k);if(Math.hypot(c.x-p.x,c.z-p.z)<Math.max(-w[0],w[1])+5)return}L.push({t,s,x,l,g,e})};
  const fila=(a,b,paso,f)=>{for(let s=a;s<b;s+=paso)for(const l of[-1,1])f(s+(R()-.5)*paso*.3,l)};
  fila(-50,86,15,(s,l)=>{q('casa_colonial',s,l,9,0,.95+R()*.15);if(R()<.85)q('publico',s+5,l,2.4);if(R()<.5)q('farol',s-6,l,1.3)});q('iglesia',40,-1,30,0,1);
  fila(92,298,11,(s,l)=>{q(['puesto_fruta','puesto_ropa','puesto_ollas'][R()*3|0],s,l,4.2,0,.9+R()*.25);if(R()<.55)q(['olla_barro','canasto_fruta','sacos'][R()*3|0],s+5,l,1.5)});
  fila(304,536,8,(s,l)=>{for(let k=0;k<3;k++)q('mata_cafe',s+R()*4,l,2.4+k*4.6+R(),0,.8+R()*.5);if(R()<.18)q('casita_finca',s,l,20);if(R()<.2)q('sacos',s,l,1.6)});
  fila(542,584,7,(s,l)=>{q('baranda_puente',s,l,.5)});
  fila(588,798,7,(s,l)=>{/* hasta el 650 los árboles son de foto: se ven desde el cafetal */if(s>650)q('arbol_ceiba',s,l,9+R()*8,0,.8+R()*.6);q('helecho',s+3,l,1.8+R()*2,0,.8+R()*.6);if(R()<.12)q('piedra_maya',s,l,4.5)});
  fila(804,982,10,(s,l)=>{q('palmera',s,l,3+R()*9,0,.85+R()*.4);if(R()<.3)q(['champa','cayuco','sombrilla'][R()*3|0],s+4,l,6+R()*4)});
  fila(990,1238,13,(s,l)=>{if(this.tunel(s)||this.tunel(s+7)||this.tunel(s-7))return;q('casa_colonial',s,l,6.5,0,.9+R()*.15);if(R()<.4)q('maceta_grande',s+5,l,1.2)});
  /* flechas en la entrada de cada curva fuerte, del lado de afuera */for(let s=0;s<LARGO;s+=PASO){const k=this.k(s+10);if(Math.abs(k)>.017&&!(this.uf>s-20)){this.uf=s;q('flecha_curva',s+14,-Math.sign(k),1.5,Math.sign(k))}}return L}
}
