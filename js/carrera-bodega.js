/* Honduras Secreta · carrera (oculta) · bajada de las fotos del camino, sin pantallas de carga.
   Orden: lo que viene ya → el resto de este lugar en chico → el lugar siguiente en chico → todo en grande, si la red da.
   Se guardan en su propio almacén del teléfono: la segunda vez no gastan datos. b = lugar+número → {c chica, f grande, z distancia} */
const B='img/carrera/foto/',AL='carrera-fotos-1';
export class Bodega{
 constructor(op={}){this.b=new Map();this.meta={};this.mal=new Map();this.act=0;this.mb=0;this.kb=0;this.op=op;this.ah=!!(navigator.connection||{}).saveData;this.al=typeof caches!=='undefined'?caches.open(AL).catch(()=>null):Promise.resolve(null)}
 nom(l,k,t){return`${B}${l}/${t}${String(k).padStart(3,'0')}.${t==='z'?'png':'webp'}`}
 async pide(u,l){const a=await this.al,w=this['v'+l],q=u+(w?'?f='+w:'');if(a){const h=await a.match(q).catch(()=>0);if(h)return[h,1]}const c=new AbortController(),t=setTimeout(()=>c.abort(),25000);try{const r=await fetch(q,{signal:c.signal});if(!r.ok)throw r.status;const b=await r.blob();if(a)a.put(q,new Response(b,{headers:{'content-type':b.type}})).catch(()=>{});return[new Response(b),0]}finally{clearTimeout(t)}}
 /* fotos.json va siempre a la red: dice qué fotos hay y su versión */
 async lugar(l){if(this.meta[l])return this.meta[l];if((this.mal.get(l)||0)>performance.now())return null;this.mal.set(l,performance.now()+20000);try{const r=await fetch(`${B}${l}/fotos.json`,{cache:'no-cache'});if(!r.ok)return null;const m=await r.json();m.hay=new Set(m.hay||m.fotos.map((_,i)=>i));m.id=l;if(m.f)this['v'+l]=m.f;return this.meta[l]=m}catch(e){return null}}
 hay(l,k){const m=this.meta[l];return!!m&&m.hay.has(k)}
 de(l,k){return this.b.get(l+k)}
 lista(l,k){const e=this.b.get(l+k);return!!e&&!!e.z&&!!(e.c||e.f)}
 async baja(l,k,t){const id=l+k+t;if(this.yendo?.has(id))return;(this.yendo||(this.yendo=new Set())).add(id);this.act++;const t0=performance.now(),n=this.act;try{const [r,g]=await this.pide(this.nom(l,k,t),l),b=await r.blob(),ms=performance.now()-t0;const e=this.b.get(l+k)||{};e[t]=b;this.b.set(l+k,e);if(!g){this.kb+=b.size/1024;/* velocidad de la red, contando lo que baja a la vez */if(b.size>30000){const v=b.size*8/1000/Math.max(ms,8)*n;this.mb=this.mb?this.mb*.8+v*.2:v}}this.mal.delete(id)}catch(e){this.mal.set(id,performance.now()+1500+Math.random()*2500)}this.act--;this.yendo.delete(id)}
 falta(l,k,ts){if(!this.hay(l,k))return null;const e=this.b.get(l+k)||{};for(const t of ts){if(t==='c'&&e.f||e[t])continue;const id=l+k+t;if(this.yendo?.has(id)||(this.mal.get(id)||0)>performance.now())continue;return[l,k,t]}return null}
 /* cerca: [[lugar,k],…] en orden · l lugar de ahora · k0 dónde va · s lugar que sigue */
 surte(cerca,l,k0,s){const G=this.mb>9&&!this.ah,mx=6;const da=(q,n)=>{if(!q||this.act>=n)return false;this.baja(...q);return true};
  /* con red lenta, primero una de cada dos */const ls=this.mb&&this.mb<3?[...cerca.filter(q=>!(q[1]&1)),...cerca.filter(q=>q[1]&1)]:cerca;for(const [a,k] of ls)while(this.act<mx&&da(this.falta(a,k,['z',G?'f':'c']),mx));
  if(this.act>=4)return;const N=l&&this.meta[l]?this.meta[l].fotos.length:0;/* primero una de cada dos: con eso ya se puede correr */for(const p of[0,1])for(let i=0;i<N&&this.act<4;i++){const k=(k0+i)%N;if((k&1)===p)while(da(this.falta(l,k,['z','c']),4));}
  if(this.act>=4||!s)return;const m=this.meta[s];if(!m){this.lugar(s);return}for(const p of[0,1])for(let k=p;k<m.fotos.length&&this.act<4;k+=2)while(da(this.falta(s,k,['z','c']),4));
  if(this.act||this.ah||this.mb<4)return;for(let i=0;i<N&&this.act<3;i++)da(this.falta(l,(k0+i)%N,['f']),3);if(this.act)return;for(let k=0;k<m.fotos.length&&this.act<3;k++)da(this.falta(s,k,['f']),3)}
 /* ¿se puede entrar a ese lugar sin que falte nada? la primera mitad, una foto de cada dos, en chico */
 listo(l){const m=this.meta[l];if(!m)return false;let n=0;for(let k=0;k<m.fotos.length/2;k+=2)if(m.hay.has(k)){if(!this.lista(l,k))return false;n++}return n>0}
 /* suelta de la memoria los lugares que ya pasaron (siguen en el almacén); del primero se queda lo chico, para «otra vez» */
 suelta(quedan,uno){for(const [k,e] of this.b){const l=k.replace(/\d+$/,'');if(quedan.includes(l))continue;if(l===uno){if(e.c)delete e.f}else this.b.delete(k)}}
}
