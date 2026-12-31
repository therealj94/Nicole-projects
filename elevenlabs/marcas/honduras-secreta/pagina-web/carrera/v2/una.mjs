/* Una sola carrera, muchos sorteos: % que la pasa por nivel. node una.mjs carrera sorteos niveles [json que pisa la copa] */
import {copa} from '../../borrador/js/carrera-gp-logica.js?v=14';import {corre,NIV} from './sim.mjs';
const [n,N,Q,X]=[+process.argv[2],+process.argv[3],process.argv[4].split(','),process.argv[5]];if(X)globalThis.COPA_=JSON.parse(X);
for(const q of Q){const h={};let p=0,T=[];for(let i=0;i<N;i++){const {J}=corre(5000+i*37,n,NIV[q]);if(J.fin){h[J.fin.puesto]=(h[J.fin.puesto]||0)+1;p+=J.fin.pasa;T.push(J.fin.t)}}T.sort((a,b)=>a-b);console.log(n,q,'pasa',Math.round(p/N*100)+'%',JSON.stringify(h),T[T.length>>1].toFixed(0)+' s')}
