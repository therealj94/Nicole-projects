/* Honduras Secreta · carrera (oculta) · piezas: usa los .glb si ya están; si falta alguno, una pieza sencilla con el mismo nombre y medida. */
import * as T3 from './vendor/three-r188-full.min.js';
import {CORR,OBJ} from './carrera-logica.js?v=10';
const V=new URL(import.meta.url).searchParams.get('v')||'1',M='m3d/carrera/',I='img/carrera/';
export {T3,V};
const col=new T3.Color();
const pinta=(g,c,f)=>{col.set(c);const n=g.attributes.position.count,a=new Float32Array(n*3),p=g.attributes.position;for(let i=0;i<n;i++){const s=f?f(p.getX(i),p.getY(i),p.getZ(i)):1;a[i*3]=col.r*s;a[i*3+1]=col.g*s;a[i*3+2]=col.b*s}g.setAttribute('color',new T3.BufferAttribute(a,3));g.deleteAttribute('uv');return g.index?g.toNonIndexed():g};
const caja=(w,h,d,x,y,z,c,ry=0,rx=0)=>{const g=new T3.BoxGeometry(w,h,d);if(rx)g.rotateX(rx);if(ry)g.rotateY(ry);g.translate(x,y,z);return pinta(g,c)};
const bola=(r,x,y,z,c,sy=1,sz=1,n=10)=>{const g=new T3.SphereGeometry(r,n,Math.ceil(n*.7));g.scale(1,sy,sz);g.translate(x,y,z);return pinta(g,c,(a,b)=>.72+.28*Math.min(1,(b-y+r)/(r*1.6)))};
const cil=(a,b,h,x,y,z,c,n=12,rx=0,rz=0)=>{const g=new T3.CylinderGeometry(a,b,h,n);if(rx)g.rotateX(rx);if(rz)g.rotateZ(rz);g.translate(x,y,z);return pinta(g,c)};
const une=L=>{const g=T3.mergeGeometries(L);g.computeVertexNormals();return g};
const FR=['#d9472b','#e98a2a','#7fae3a','#e9c43a','#b5342c'];
const PIEZAS={
 puesto(i){const L=[],w=['#7a5638','#6d4a30','#84603f'][i],t=['#c9452f','#2f7f8a','#d9a441'][i];for(const x of[-11.5,11.5])for(const z of[-5,5])L.push(caja(.9,15,.9,x,7.5,z,w));const a=new T3.BoxGeometry(27,.5,16);a.rotateX(.2);a.translate(0,16,2);L.push(pinta(a,t));L.push(caja(24,4.2,8,0,2.1,-1,w));L.push(caja(24.4,.5,8.6,0,4.4,-1,'#9a744c'));for(let k=0;k<26;k++)L.push(bola(1.15,-10.5+(k%9)*2.6,5.3+(k/9|0)*1,-3+(k/9|0)*1.7,FR[(k*7+i)%5],1,1,8));L.push(caja(24,13,.4,0,7,-5.6,'#5c4632'));return une(L)},
 cajon_fruta(){const L=[];for(let k=0;k<4;k++){L.push(caja(8,.95,.35,0,.6+k*1.05,2.3,'#a07848'),caja(8,.95,.35,0,.6+k*1.05,-2.3,'#8f6a3e'),caja(.35,.95,4.6,3.85,.6+k*1.05,0,'#96703f'),caja(.35,.95,4.6,-3.85,.6+k*1.05,0,'#96703f'))}for(let k=0;k<12;k++)L.push(bola(1.15,-2.8+(k%4)*1.9,4.1+(k/4|0)*.35,-1.4+(k/4|0)*1.4,'#e8922e',1,1,8));return une(L)},
 canasto(){return une([cil(3.4,2.5,4.6,0,2.3,0,'#b98a4c',16),cil(3.6,3.6,.6,0,4.6,0,'#9a6f38',16),bola(2.9,0,4.4,0,'#6b9c3c',.5,1,12)])},
 canasto_tumbado(){return une([cil(2.5,2.4,6,0,2.45,0,'#b98a4c',16,0,Math.PI/2),bola(1.1,4,1.1,.8,'#d9472b'),bola(1.1,4.3,1.1,-1.4,'#e98a2a')])},
 saco_cafe(){return une([bola(3,0,2.9,0,'#b69a6b',.98,.95,14),cil(2.2,2.6,1.4,0,5.6,0,'#c4a878',14),bola(2.1,0,6,0,'#4a2c1b',.35,1,12)])},
 tinaja(){return une([bola(2.5,0,2.6,0,'#b5633c',1.02,1,14),cil(1.5,1.3,1.4,0,5.3,0,'#a4542f',14),cil(1.75,1.75,.35,0,6,0,'#8f4526',14)])},
 racimo_guineo(){const L=[];for(let k=0;k<7;k++){const g=new T3.CapsuleGeometry(.6,3,3,7);g.rotateX(1.2);g.rotateY((k-3)*.32);g.translate((k-3)*.55,.9+(k%2)*.7,.3);L.push(pinta(g,'#e3bd33'))}return une(L)},
 colgante_mango(){return une([cil(.12,.12,3.4,0,-1.7,0,'#6a4b30',5),bola(1.5,0,-4.4,0,'#dd7a2c',1.25,.95,12)])},
 colgante_guineo(){const L=[cil(.12,.12,2.4,0,-1.2,0,'#6a4b30',5)];for(let k=0;k<8;k++){const g=new T3.CapsuleGeometry(.42,2.2,3,6);g.translate(0,-1.4,0);g.rotateX(.6);g.rotateY(k*.785);g.translate(0,-2.4,0);L.push(pinta(g,'#d8c03c'))}return une(L)},
 colgante_ajo(){return PIEZAS.colgante_guineo()},
 mango(){return une([bola(1.5,0,1.42,0,'#e0762c',.95,1.28,14)])},sandia(){return une([bola(1.95,0,1.9,0,'#2f7a36',.98,1.02,14)])},tomate(){return une([bola(.95,0,.9,0,'#d23222',.92,1,12),cil(.1,.1,.4,0,1.8,0,'#4b7a2c',5)])},
 cajon_vacio(){const L=[];for(const y of[.4,1.15,1.8])L.push(caja(2.9,.45,.16,0,y,.95,'#b58a54'),caja(2.9,.45,.16,0,y,-.95,'#a87d48'),caja(.16,.45,1.8,1.4,y,0,'#a87d48'),caja(.16,.45,1.8,-1.4,y,0,'#a87d48'));return une(L)},
 canastilla(){return une([cil(1.45,1.1,2,0,1,0,'#c39a5c',14),cil(1.55,1.55,.3,0,2.05,0,'#9a6f38',14),bola(1.2,0,1.95,0,'#7a3b8f',.45,1,10)])},
 portal(){return une([caja(1.6,11,1.6,-8.2,5.5,0,'#8a5f38'),caja(1.6,11,1.6,8.2,5.5,0,'#8a5f38'),caja(18.6,2.4,1,0,10.4,0,'#d8a53c'),caja(18.6,.4,1.3,0,9.1,0,'#c9452f'),caja(18.6,.4,1.3,0,11.7,0,'#2f7f8a')])},
 obj_caja(){return une([caja(1.5,1.5,1.5,0,.8,0,'#e8b23a'),caja(1.6,.3,1.6,0,.8,0,'#c9452f'),caja(.3,1.6,1.6,0,.8,0,'#2f7f8a')])},
 obj_llanta(){const g=new T3.TorusGeometry(.62,.3,9,18);g.rotateY(Math.PI/2);return une([pinta(g,'#23211f'),cil(.36,.36,.3,0,0,0,'#9a948a',10,0,Math.PI/2)])},
 obj_platano(){const L=[];for(let k=0;k<4;k++){const g=new T3.ConeGeometry(.3,1.2,5);g.rotateX(1.25);g.translate(0,.25,.55);g.rotateY(k*Math.PI/2);L.push(pinta(g,'#ecc935'))}L.push(cil(.12,.2,.8,0,.6,0,'#d9b52c',6));return une(L)},
 obj_lodo(){return une([cil(1.9,2.1,.08,0,.05,0,'#4a3220',18)])},obj_cohete(){return une([cil(.3,.3,1.1,0,.9,0,'#d23222',10),(()=>{const g=new T3.ConeGeometry(.36,.5,10);g.translate(0,1.7,0);return pinta(g,'#e9c43a')})(),caja(.08,1,.08,.3,.4,0,'#caa06a')])},
 obj_jicara(){return une([bola(.8,0,.8,0,'#7a4a26',.85,1,12)])},obj_bocina(){return une([(()=>{const g=new T3.ConeGeometry(.6,1.2,12,1,true);g.rotateX(Math.PI/2);g.translate(0,.8,-.2);return pinta(g,'#e9b23a')})(),bola(.3,0,.8,.6,'#23211f')])}};
const nomb=n=>n.startsWith('puesto_')?PIEZAS.puesto('abc'.indexOf(n.at(-1))):PIEZAS[n]&&PIEZAS[n]();
/* vehículo sencillo: mismas partes que pide el contrato */
function carrito(id){const k=CORR[id],G=new T3.Group(),cu=new T3.Group();cu.name='cuerpo';const ma=new T3.MeshStandardMaterial({vertexColors:true,roughness:.45,metalness:.1,side:T3.DoubleSide}),c=k.c,mo=/^moto( |$)/.test(k.v),mt=k.v==='mototaxi',os='#2a2522',L=[];
 if(mo)L.push(caja(.32,.4,1.25,0,.78,.1,c),caja(.3,.16,.8,0,1.02,.45,os),caja(.9,.08,.08,0,1.16,-.5,os));
 else if(mt)L.push(caja(1.4,.75,1.35,0,.78,.45,c),caja(1.05,.6,.9,0,.72,-.6,c),caja(1.45,.1,2.05,0,1.95,.05,'#4a372b'),...[[-.64,-.75],[.64,-.75],[-.64,.95],[.64,.95]].map(([x,z])=>caja(.06,1,.06,x,1.45,z,c)),caja(1.2,.5,.12,0,1.25,.72,os));
 else L.push(caja(1.5,.55,2.1,0,.72,0,c),caja(1.2,.35,.7,0,1.05,.65,k.v==='busito'?c:os),caja(1.3,.1,.5,0,1.05,-.7,c),...(k.v==='busito'?[caja(1.5,.95,1.7,0,1.45,.2,c),caja(1.55,.12,1.8,0,2,.2,'#efe6cf')]:[caja(.08,.9,.08,-.6,1.4,.35,os),caja(.08,.9,.08,.6,1.4,.35,os),caja(1.3,.08,.08,0,1.85,.35,os)]));
 L.push(caja(.24,.14,.06,-.5,.85,mo?.75:1.14,'#ff3a22'),caja(.24,.14,.06,.5,.85,mo?.75:1.14,'#ff3a22'));cu.add(new T3.Mesh(une(L),ma));G.add(cu);
 const pi=new T3.Group();pi.name='piloto';const piel={colmillin:'#d8301f',guazalo:'#b9b3a8',apawsa:'#3f9a3a'}[id]||'#a86f48',ro={colmillin:'#d8301f',apawsa:'#cbb98a'}[id]||c;pi.add(new T3.Mesh(une([cil(.26,.32,.62,0,1.22,.05,ro,10),caja(.8,.14,.14,0,1.32,-.12,id==='colmillin'?'#2f7fd1':ro)]),ma));const ca=new T3.Group();ca.name='cabeza';ca.position.set(0,1.68,.02);ca.add(new T3.Mesh(une([bola(.27,0,0,0,piel,1,1,12),bola(.3,0,.08,0,/colmillin|guazalo|apawsa/.test(id)?'#d9c9a0':c,.72,1.02,12)]),ma));pi.add(ca);cu.add(pi);
 const ru=(n,x,z,r=.36)=>{const g=une([(()=>{const g=new T3.CylinderGeometry(r,r,mo?.18:.32,14);g.rotateZ(Math.PI/2);return pinta(g,'#1f1d1c')})(),(()=>{const g=new T3.CylinderGeometry(r*.5,r*.5,mo?.2:.34,8);g.rotateZ(Math.PI/2);return pinta(g,'#b9b2a4')})()]),m=new T3.Mesh(g,ma);m.name=n;m.position.set(x,r,z);G.add(m)};
 if(mo){ru('rueda_d',0,-.72,.4);ru('rueda_t',0,.62,.4)}else if(mt){ru('rueda_d',0,-.95);ru('rueda_ti',-.68,.72);ru('rueda_td',.68,.72)}else{ru('rueda_di',-.74,-.74);ru('rueda_dd',.74,-.74);ru('rueda_ti',-.76,.72,.4);ru('rueda_td',.76,.72,.4)}return G}

/* texturas de reserva, dibujadas aquí mismo */
function adoquin(){const n=512,c=document.createElement('canvas');c.width=c.height=n;const x=c.getContext('2d');x.fillStyle='#4a4038';x.fillRect(0,0,n,n);let q=7;const r=()=>(q=(q*16807)%2147483647)/2147483647,F=8,h=n/F;for(let j=0;j<F;j++){const C=5+(j%3===1?1:0),w=n/C,o=(j%2)*w*.45;for(let i=0;i<C;i++)for(const d of[0,-n]){const a=i*w+o+d,g=95+r()*50;x.fillStyle=`rgb(${g*1.06|0},${g*.94|0},${g*.82|0})`;x.beginPath();x.roundRect(a+3,j*h+3,w-6,h-6,10);x.fill();x.fillStyle='#ffffff14';x.beginPath();x.roundRect(a+7,j*h+6,w-18,h*.35,8);x.fill()}}for(let i=0;i<5000;i++){x.fillStyle=r()<.5?'#0000001a':'#ffffff10';x.fillRect(r()*n,r()*n,2,2)}return c}
function madera(){const c=document.createElement('canvas');c.width=512;c.height=256;const x=c.getContext('2d');let q=3;const r=()=>(q=(q*16807)%2147483647)/2147483647;for(let j=0;j<4;j++){const g=105+r()*40;x.fillStyle=`rgb(${g*1.12|0},${g*.84|0},${g*.6|0})`;x.fillRect(0,j*64,512,64);for(let i=0;i<60;i++){x.fillStyle=r()<.5?'#00000014':'#fff1';x.fillRect(r()*512,j*64+r()*64,60+r()*200,1+r()*2)}x.fillStyle='#1c120a';x.fillRect(0,j*64,512,3)}return c}
const tex=(s,o={})=>{const t=new T3.CanvasTexture(s);return ajT(t,o)},ajT=(t,o)=>{t.wrapS=t.wrapT=T3.RepeatWrapping;t.colorSpace=o.dato?T3.NoColorSpace:T3.SRGBColorSpace;t.anisotropy=8;t.generateMipmaps=true;t.minFilter=T3.LinearMipmapLinearFilter;t.needsUpdate=true;return t};
/* si el archivo todavía no existe no es un error: se sigue con la pieza sencilla */
const trae=async u=>{for(let i=0;;i++)try{const r=await fetch(u+'?v='+V);if(r.status===404||!r.ok&&r.status<500)return null;if(!r.ok)throw 0;return await r.arrayBuffer()}catch(e){if(i>2)return null;await new Promise(z=>setTimeout(z,400*2**i))}};
const L=new T3.GLTFLoader();const glb=async n=>{const b=await trae(M+n+'.glb');if(!b)return null;try{return(await L.parseAsync(b,'')).scene}catch(e){console.warn('carrera: '+n,e);return null}};
const imagen=async(n,o)=>{const b=await trae(I+n);if(!b)return null;try{const m=await createImageBitmap(new Blob([b]),{imageOrientation:'none'});const t=new T3.Texture(m);t.flipY=false;return ajT(t,o||{})}catch(e){return null}};
export const par=(b,l)=>{b.userData={par:l,bueno:1};l.userData={par:b,bueno:0};return b};
export class Kit{
 constructor(){this.hay={};this.falta=[];this.pz={};this.veh={}}
 /* lo primero: mercado, objetos y el corredor propio. Los rivales van llegando por detrás */
 async abre(lugar,yo,prog){let n=0;const L0=[['kit',()=>glb('kit_'+lugar)],['veh',()=>glb('veh_'+yo)],['suelo',()=>imagen(lugar+'_suelo.webp')],['sueloN',()=>imagen(lugar+'_suelo_n.webp',{dato:1})],['sueloR',()=>imagen(lugar+'_suelo_r.webp',{dato:1})],['madera',()=>imagen(lugar+'_madera.webp')],['objs',()=>Promise.all(['caja',...OBJ].map(o=>glb('obj_'+o)))]],R={};
  await Promise.all(L0.map(async([k,f])=>{R[k]=await f();prog&&prog(++n/L0.length)}));
  this.suelo=R.suelo||tex(adoquin());this.sueloN=R.sueloN;this.sueloR=R.sueloR;this.madera=R.madera||tex(madera());this.base=new T3.MeshLambertMaterial({vertexColors:true});
  if(R.kit)this.lee(R.kit);['caja',...OBJ].forEach((o,i)=>{if(R.objs[i])this.lee(R.objs[i],'obj_'+o)});if(R.veh)this.veh[yo]=R.veh;else this.falta.push('veh_'+yo);return this}
 /* pieza → [{geo,mat}] en el sistema de la pieza, lista para repetir */
 lee(sc,todo){sc.updateMatrixWorld(true);const pon=(n,o)=>{const inv=new T3.Matrix4();if(!todo)inv.makeTranslation(-o.position.x,0,-o.position.z);const P=[];o.traverse(m=>{if(m.isMesh){const g=m.geometry.clone();g.applyMatrix4(m.matrixWorld);g.applyMatrix4(inv);P.push({geo:g,mat:this.mate(m.material)})}});if(P.length)this.pz[n]=P};if(todo)pon(todo,sc);else for(const o of(sc.children.length===1&&sc.children[0].children.length>3?sc.children[0].children:sc.children))pon(o.name,o)}
 mate(m){if(!this.mm)this.mm=new Map();if(!this.mm.has(m)){const k=m.emissiveMap||m.emissive&&(m.emissive.r+m.emissive.g+m.emissive.b)>0,q=new T3.MeshLambertMaterial({map:m.map,color:m.color,vertexColors:m.vertexColors,side:m.side,alphaTest:m.alphaTest||(m.transparent?.02:0),normalMap:m.normalMap||null,transparent:m.transparent,depthWrite:!m.transparent});if(k){q.emissive=m.emissive.clone();q.emissiveMap=m.emissiveMap}if(q.map)q.map.anisotropy=8;/* el material bueno es el del modelo; el liviano (sin relieve) solo entra si el teléfono no da */if(m.isMeshStandardMaterial&&!m.transparent){const b=m.clone();b.alphaTest=q.alphaTest;q.normalMap=null;this.mm.set(m,par(b,q))}else this.mm.set(m,q)}return this.mm.get(m)}
 pieza(n){if(this.pz[n])return this.pz[n];const g=nomb(n);if(!g)return null;this.falta.push(n);return this.pz[n]=[{geo:g,mat:this.base}]}
 /* copia de un vehículo: raíz + partes que se mueven */
 vehiculo(id,rival){const src=this.veh[id];let o;if(src){let q=src;const lod=[];src.traverse(x=>{if(/_lod1$/.test(x.name))lod.push(x)});o=src.clone(true);const f=[];o.traverse(x=>{const l=/_lod1$/.test(x.name);if(lod.length&&(l?!rival:lod.some(y=>y.name===x.name+'_lod1')&&rival))f.push(x)});f.forEach(x=>x.removeFromParent())}else o=carrito(id);
  const r={o,ru:[],di:[]};o.traverse(x=>{const n=x.name.replace(/_lod1$/,'');if(/^rueda_/.test(n)&&!/^rueda_/.test(x.parent.name||'')){r.ru.push(x);if(n==='rueda_d'||n==='rueda_di'||n==='rueda_dd')r.di.push(x);x.rotation.order='YXZ'}else if(n==='cabeza')r.ca=x;else if(n==='piloto')r.pi=x;else if(n==='cuerpo')r.cu=x;if(x.isMesh)x.castShadow=true});return r}
 async trae(id){if(this.veh[id]||this.pide&&this.pide[id])return false;(this.pide=this.pide||{})[id]=1;const s=await glb('veh_'+id+'_lod1')||await glb('veh_'+id);if(!s){this.falta.push('veh_'+id);return false}this.veh[id]=s;return true}
}
