/* Simulador sin pantalla de la carrera: jugadores automáticos de distinto nivel. Son SIMULACIONES, no datos de gente.
   node carrera/sim.mjs [partidas por nivel] [lugar: gira|mercado|prueba] */
import {Juego,DT} from '../borrador/js/carrera-logica.js?v=14';
const N=+process.argv[2]||120,LU=process.argv[3]||'mercado';
/* de = cada cuánto decide (reacción) · ma = manejo · er = errores por segundo · sa = desde qué manejo usa derrape y voltereta */
export const NIV={primera:{de:.30,ma:.2,er:.42,lat:.24,te:.22},normal:{de:.22,ma:.46,er:.26,lat:.17,te:.14},bueno:{de:.16,ma:.7,er:.14,lat:.12,te:.08},muybueno:{de:.11,ma:.9,er:.06,lat:.08,te:.04},maquina:{de:.05,ma:1,er:.015,lat:0,te:0}};
/* lat = segundos entre ver y mover el dedo · te = temblor de la mano. Se aplica solo a la persona simulada */
export function humano(J,n){const base=J.piloto.bind(J),y=J.yo,Q=[],k=Math.round((n.lat||0)*60);let r=0;J.piloto=(c,dt)=>{const o=base(c,dt);if(c!==y)return o;r+=((Math.random()*2-1)*(n.te||0)*3-r)*.08;Q.push({x:Math.max(-1,Math.min(1,o.x+r)),tap:o.tap});return Q.length>k?Q.shift():{x:0,tap:false}};return J}
const q=(a,p)=>a[Math.min(a.length-1,Math.floor(a.length*p))];
if(import.meta.url==='file://'+process.argv[1])for(const k in NIV){const P=[],T=[],V=[],S={};for(let i=0;i<N;i++){const J=new Juego(1000+i*17,{lugar:LU,piloto:Object.assign({p:'limpio',bl:0,rx:0,ob:1,e:0,usa:1},NIV[k])});humano(J,NIV[k]);let n=0;while(!J.fin&&n<60*60*25){J.paso();J.ev.length=0;n++}P.push(J.pts);T.push(J.t);V.push(J.yo.s/J.t);for(const x in J.St)S[x]=(S[x]||0)+J.St[x]/J.t*60/N}
 P.sort((a,b)=>a-b);T.sort((a,b)=>a-b);const R1=P.filter(x=>x>=7).length/N;console.log(k.padEnd(9),'rivales p10/50/90/max',q(P,.1),q(P,.5),q(P,.9),P.at(-1),'· pasa ronda 1',(R1*100|0)+'%','· seg p50',q(T,.5).toFixed(0),'· m/s',(V.reduce((a,b)=>a+b)/N).toFixed(1),'· por min',Object.entries(S).map(([k,v])=>k+' '+v.toFixed(1)).join(' '))}
