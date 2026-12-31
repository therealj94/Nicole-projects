/* Versiones livianas de los vehículos 3D: mismas esquinas, menos caras. Se agregan al final del .bin y en el .json queda l=[[desde,cuántos],…].
   NM=ruta/node_modules node carrera/v2/versiones.mjs   (después de conecta.py, que copia los originales de Modelos) */
import fs from 'fs';import {pathToFileURL} from 'url';
const {MeshoptSimplifier:S}=await import(pathToFileURL(process.env.NM+'/meshoptimizer/index.js').href);await S.ready;
const D=new URL('../../borrador/img/carrera/v2/',import.meta.url).pathname;
for(const id of 'mototaxi2 kevin lucia camila beto apawsa dulce guazalo mina'.split(' ')){const J=JSON.parse(fs.readFileSync(D+id+'.json')),b=fs.readFileSync(D+id+'.bin'),n=J.v,B=b.buffer.slice(b.byteOffset,b.byteOffset+b.length),mo=id==='mototaxi2',oi=n*(mo?24:16);if(J.l){console.log(id,'ya tiene');continue}
 const P=new Int16Array(B,0,n*4),N=new Int8Array(B,n*8,n*4),U=new Uint16Array(B,n*12,n*2),I=new Uint16Array(B,oi,J.t*3),p=new Float32Array(n*3),A=new Float32Array(n*5);
 for(let i=0;i<n;i++){for(let k=0;k<3;k++){p[i*3+k]=P[i*4+k]/32767*4;A[i*5+k]=N[i*4+k]/127}A[i*5+3]=U[i*2]/65535;A[i*5+4]=U[i*2+1]/65535}
 const x=new Uint32Array(I),L=[[0,I.length]],todo=[...I];for(const [f,e] of [[.42,.02],[.15,.06]]){const [q,er]=S.simplifyWithAttributes(x,p,3,A,5,[.25,.25,.25,1.5,1.5],null,Math.floor(x.length*f/3)*3,e,['Prune']);L.push([todo.length,q.length]);todo.push(...q);console.log(id,J.t,'→',q.length/3,'error',er.toFixed(4))}
 J.l=L;J.ti=todo.length/3;const s=Buffer.concat([b.subarray(0,oi),Buffer.from(new Uint16Array(todo).buffer)]);fs.writeFileSync(D+id+'.bin',s);fs.writeFileSync(D+id+'.json',JSON.stringify(J))}
