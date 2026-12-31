// Kevin en su moto: una sola malla con huesos, una llamada de dibujo. Mismo contrato que mototaxi.js
//   const m=await carga(T,{malla:'…/kevin',color,orm,bruma}); m.mueve(e,dt); m.grupo; m.suelta()
// e = {x,y,z,alt,giro,sube,lado,vel,vx,dir,ac,der,golpe,golpeLado,gesto,volt,trompo,turbo}. gesto: saluda, rie, mira_izq, mira_der, festeja, golpeado
const cl=(x,a,b)=>Math.min(b,Math.max(a,x)),mz=(a,b,k)=>a+(b-a)*k,suav=x=>x*x*(3-2*x);
export async function carga(T,op){const[J,B]=await Promise.all([fetch(op.malla+'.json').then(r=>r.json()),fetch(op.malla+'.bin').then(r=>r.arrayBuffer())]);const n=J.v;let o=0;const g=new T.BufferGeometry(),mete=(k,A,c,nor,L=n)=>{const a=new A(B,o,L*c);o+=a.byteLength;if(k)g.setAttribute(k,new T.BufferAttribute(a,c,nor));return a};
 mete('position',Int16Array,4,true);mete('normal',Int8Array,4,true);mete('uv',Uint16Array,2,true);mete('skinIndex',Uint8Array,4,false);mete('skinWeight',Uint8Array,4,true);g.setIndex(new T.BufferAttribute(mete('',Uint16Array,3,false,J.t),1));return crea(T,g,J,op)}
export function crea(T,g,J,op){const E=4,h={},hu=J.huesos.map(([n,p,v],i)=>{const b=new T.Bone();b.name=n;return h[n]=b});J.huesos.forEach(([n,p,v],i)=>{const q=p==null?[0,0,0]:J.huesos[p][2],b=hu[i];b.position.set(v[0]-q[0],v[1]-q[1],v[2]-q[2]);b.base=b.position.clone();b.abs=new T.Vector3(...v);if(p!=null)hu[p].add(b)});
 // la cara cambia de cuadro en la hoja: 0 sonríe, 1 se ríe, 2 susto, 3 parpadea
 const cara={value:0},M=new T.MeshStandardMaterial({color:new T.Color(1,1,1).multiplyScalar(op.claro??1.5),map:op.color,roughnessMap:op.orm,metalnessMap:op.orm,roughness:1,metalness:1,side:T.DoubleSide,envMapIntensity:op.reflejo??1.6});(op.bruma||(m=>m))(M);const ant=M.onBeforeCompile;
 const pos=q=>{q.uniforms.uCa=cara;q.vertexShader='uniform float uCa;\n'+q.vertexShader.replace('#include <begin_vertex>',`vec3 transformed=position*${E}.;`).replace('#include <uv_vertex>',`#include <uv_vertex>
#ifdef USE_MAP
vMapUv.x+=skinIndex.z*uCa*.25;
#endif
#ifdef USE_ROUGHNESSMAP
vRoughnessMapUv.x+=skinIndex.z*uCa*.25;
#endif`)};M.onBeforeCompile=(q,r)=>{ant&&ant.call(M,q,r);pos(q)};M.customProgramCacheKey=()=>'kevin'+(op.bruma?1:0);const Mz=new T.MeshDepthMaterial({depthPacking:T.RGBADepthPacking});Mz.onBeforeCompile=pos;Mz.customProgramCacheKey=()=>'kevinz';
 const k=new T.SkinnedMesh(g,M);k.customDepthMaterial=Mz;k.frustumCulled=false;k.castShadow=true;k.receiveShadow=!!op.recibe;k.add(hu[0]);k.updateMatrixWorld(true);k.bind(new T.Skeleton(hu),new T.Matrix4());const gr=new T.Group();gr.rotation.order='YXZ';gr.add(k);
 const R={};const res=(n,obj,kk,c,dt)=>{const r=R[n]||(R[n]={x:obj,v:0});const N=Math.max(1,Math.ceil(dt/.008)),d=dt/N;for(let i=0;i<N;i++){r.v+=((obj-r.x)*kk-r.v*c)*d;r.x+=r.v*d}return r.x},emp=(n,v)=>{(R[n]||(R[n]={x:0,v:0})).v+=v},lento=(n,obj,k,dt)=>{const r=R[n]??(R[n]=obj);return R[n]=dt?r+(obj-r)*(1-Math.exp(-k*dt)):obj};
 // brazos: el codo se calcula para que el guante siga agarrado del manubrio aunque la moto gire, brinque o se sacuda
 const v=()=>new T.Vector3(),Q=()=>new T.Quaternion(),mT=new T.Matrix4(),mI=new T.Matrix4(),qT=Q(),qD=Q(),q1=Q(),q2=Q(),q3=Q(),t=v(),d=v(),po=v(),co=v(),aux=v(),up=v();
 const br=['i','d'].map(s=>{const S=h['hombro_'+s],C=h['codo_'+s],W=h['mano_'+s],a=C.abs.clone().sub(S.abs),b=W.abs.clone().sub(C.abs);return{s,S,C,W,a:a.length(),b:b.length(),ua:a.clone().normalize(),ub:b.clone().normalize(),g:W.abs.clone().sub(h.direccion.abs),polo:v().set(s==='i'?-.75:.75,-.62,.30)}});
 const brazo=(B,w,mano,polo,gira)=>{t.copy(B.g).applyMatrix4(h.direccion.matrix).applyMatrix4(mI);if(w>0)t.lerp(mano,w);d.copy(t).sub(B.S.position);let L=cl(d.length(),.08,B.a+B.b-.004);d.normalize();po.copy(B.polo);if(w>0)po.lerp(polo,w);po.addScaledVector(d,-po.dot(d)).normalize();const c=cl((B.a*B.a+L*L-B.b*B.b)/(2*B.a*L),-1,1),s=Math.sqrt(1-c*c);co.copy(d).multiplyScalar(c).addScaledVector(po,s);q1.setFromUnitVectors(B.ua,co);B.S.quaternion.copy(q1);aux.copy(d).multiplyScalar(L).addScaledVector(co,-B.a).normalize();up.copy(B.ub).applyQuaternion(q1);q2.setFromUnitVectors(up,aux).multiply(q1);if(gira)q2.premultiply(q3.setFromAxisAngle(aux,gira));B.C.quaternion.copy(q1).invert().multiply(q2);qD.setFromRotationMatrix(h.direccion.matrix).premultiply(q3.copy(qT).invert());B.W.quaternion.copy(q2).invert().multiply(qD)};
 const alto=v(),poAl=v(),festD=v();let T0=0,rod=0,gA=0,altA=0,vyA=0,gT=0,gN='',par=2.4;
 function mueve(e,dt=0){T0+=dt;const x=T0,V=e.vel||0,vn=cl(V/21,0,1),dir=e.dir||0,der=e.der||0,ac=e.ac||0,al=e.alt||0,go=e.golpe||0,sd=Math.sign(dir);
  if(dt&&go>gA+.12){const s=e.golpeLado||1;emp('ro',s*4.6*go);emp('he',1.0*go);emp('cr',s*8*go);emp('cx',5*go);emp('tz',s*5*go);emp('tx',-3*go);emp('vo',s*7*go)}gA=go;
  const vy=dt?(al-altA)/dt:0;if(dt&&altA>.02&&al<=.02){const f=cl(-vyA,0,9);emp('he',-f*.40);emp('cx',f*.8);emp('tx',f*.5);emp('hi',-f*.3)}altA=al;if(dt)vyA=vy;
  const su=al>.02?0:1,bt=(Math.sin(x*33)+Math.sin(x*56+2))*.5*vn*su*.011,bd=(Math.sin(x*33-1.5)+Math.sin(x*56+.6))*.5*vn*su*.011,cae=cl(al*.5,0,.09);h.rueda_tra.position.y=h.rueda_tra.base.y+bt-cae;h.direccion.position.y=h.direccion.base.y+bd-cae*.8;
  // la moto se acuesta hacia adentro de la curva, y más al derrapar
  const lat=e.lat??dir*vn,ro=cl(res('ro',lat*.42+der*sd*.16+Math.sin(x*2.1)*.012*vn,85,16,dt),-.72,.72),z=h.raiz;z.rotation.z=-ro;const he=cl(res('he',(bt+bd)*.45+Math.sin(x*51)*.0014*(1-vn),210,13,dt),-.085,.09);
  const c=h.moto;c.position.y=c.base.y+he;c.rotation.x=cl(res('pi',ac*(ac<0?.10:.055)+(e.turbo?.09:0)+(bd-bt)*.6,100,10,dt),-.14,.16);
  gr.position.set(e.x,e.y+al,e.z);gr.rotation.set(e.sube||0,-(e.giro||0),-(e.lado||0));if(e.volt>0){const a=6.2832*suav(cl(e.volt,0,1)),y=.9;gr.rotation.x+=a;gr.position.y+=y*(1-Math.cos(a))}
  rod=(rod+V/J.radio*dt)%6.2832;h.rueda_del.rotation.x=h.rueda_tra.rotation.x=-rod;const vol=cl(lento('vm',cl((e.rue??dir)*(1-.45*vn)*.54-der*sd*.50,-.55,.55),22,dt)+res('vo',0,150,7,dt),-.6,.6);d.set(...J.eje);h.direccion.quaternion.setFromAxisAngle(d,-vol);h.direccion.updateMatrix();
  // Kevin
  if(e.gesto!==gN){gN=e.gesto||'';gT=0}gT+=dt;const ge=gN,ido=suav(cl(gT*4.5,0,1)),pega=!!e.trompo||ge==='golpeado',rie=ge==='rie'||ge==='saluda'||ge==='festeja';let mt=dir*.16,mc=dir*.42-(e.vx||0)*.02,sc=-ac*.10,la=ro*.55,sal=0,fe=0;
  const atras=ge==='saluda',lado=ge==='mira_der'?1:-1;if(atras){mt=mz(mt,-.62,ido);mc=mz(mc,-1.32,ido);la=mz(la,-.10,ido)}if(ge==='mira_izq'||ge==='mira_der'){mt=mz(mt,lado*.42,ido);mc=mz(mc,lado*1.12,ido)}if(ge==='rie'){mc=mz(mc,Math.sin(gT*2.2)*.30,ido);la+=Math.sin(gT*5)*.10*ido;sc-=.10*ido}if(ge==='saluda')sal=ido;if(ge==='festeja'){fe=ido;sc-=.26*ido}
  const ja=rie?Math.abs(Math.sin(gT*11))*ido:0,tie=pega?1:0;if(pega){mc+=Math.sin(x*17)*.30;la+=Math.sin(x*13)*.24;sc+=.16+Math.sin(x*21)*.07}
  const ca=h.cadera;ca.position.y=ca.base.y+cl(res('hi',cl(al*.10,0,.03)-he*.5,140,11,dt),-.03,.045);ca.rotation.set(0,0,ro*.10);const to=h.torso;to.rotation.order='YXZ';const agacha=-(vn*.10+(e.turbo?.16:0)+Math.max(0,ac)*.05)+Math.max(0,-ac)*.10+(sal+fe)*.12;to.rotation.set(res('tx',agacha+Math.sin(x*2.3)*.012+ja*.035+tie*Math.sin(x*19)*.06,90,11,dt),-lento('mt',mt,8,dt),-res('tz',-ro*.22+tie*Math.sin(x*15)*.16,80,8,dt));to.position.y=to.base.y+ja*.008;
  const cz=h.cabeza;cz.rotation.order='YXZ';cz.rotation.set(lento('sc',-sc-agacha*.9,9,dt)+res('cx',0,120,8,dt)*.5-ja*.07,-lento('mc',mc,8,dt),-lento('la',-la*.35,8,dt)+res('cr',0,105,7,dt)*.6);
  for(const n of['moto','cadera','torso'])h[n].updateMatrix();mT.multiplyMatrices(c.matrix,ca.matrix).multiply(to.matrix);mI.copy(mT).invert();qT.setFromRotationMatrix(mT);
  const ws=lento('ws',sal||fe,11,dt),wf=lento('wf',fe,11,dt),on=Math.sin(gT*13);alto.set(-.46-.10*on,.40+.05*on,.17);poAl.set(-.9,-.45,.0);if(fe)alto.set(-.46,.46+.03*Math.sin(gT*16),-.02);brazo(br[0],ws,alto,poAl,ws*2.7+on*.12*ws);festD.set(.46,.46+.03*Math.sin(gT*16+1),-.02);poAl.set(.9,-.45,0);brazo(br[1],wf,festD,poAl,0);
  const ab=ws>.35&&!fe?1:1e-4;h.abierta.scale.setScalar(ab===1?1.3:ab);h.mano_i.scale.setScalar(ab===1?1e-4:1);
  par-=dt;if(par<-.12)par=1.6+2.7*Math.abs(Math.sin(x*7.3));cara.value=pega||go>.35?2:rie&&gT>.10?1:par<0?3:0}
 return{grupo:gr,malla:k,material:M,huesos:h,mueve,suelta(){g.dispose();M.dispose();Mz.dispose();k.skeleton.dispose()}}}
