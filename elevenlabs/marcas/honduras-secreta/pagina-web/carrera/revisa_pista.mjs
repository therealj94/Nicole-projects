/* Revisa que la pista no se cruce consigo misma a la vista y cuánto dura sin repetir. node carrera/revisa_pista.mjs */
import {Pista,PASO,MERCADO} from '../borrador/js/carrera-pistas.js?v=14';
let mal=0;for(let q=0;q<40;q++){const P=new Pista(q*91+1);P.asegura(16000);const N=P.K.length;for(let i=0;i<N;i+=2)for(let j=i+34;j<Math.min(N,i+150);j+=2){const d=Math.hypot(P.X[i]-P.X[j],P.Z[i]-P.Z[j]);if(d<(P.W[i]+P.W[j])/2+3){mal++;if(mal<6)console.log('se cruza: semilla',q,'m',i*PASO,j*PASO,P.tramo(i*PASO).id,P.tramo(j*PASO).id,d.toFixed(1))}}
 if(!q){const n=MERCADO.length;console.log('vuelta sin repetir:',P.tramos[n-1].s1,'m =',(P.tramos[n-1].s1/26).toFixed(0),'s a 26 m/s ·',n,'tramos · radio mínimo',(1/Math.max(...P.K.map(Math.abs))).toFixed(1),'m · altura',Math.min(...P.Y).toFixed(0),Math.max(...P.Y).toFixed(0));for(const o of P.cosas)if(Math.abs(o.x)+o.r>P.ancho(o.s)/2+.6)console.log('sale del borde',o.k,o.s,o.x.toFixed(1))}}
console.log('cruces:',mal);
