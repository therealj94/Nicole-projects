// Mototaxi 3D con Colmillín: una sola malla con huesos, una llamada de dibujo. Origen en el suelo bajo el centro, frente hacia -Z, metros.
//   const m=await carga(T,{malla:'…/mototaxi',color,orm,bruma});  // color y orm: texturas ya cargadas (color en sRGB, orm lineal); bruma(material) opcional
//   m.mueve(e,dt); m.grupo; m.suelta()
// e = {x,y,z,alt,giro,sube,lado,vel,vx,dir,ac,der,golpe,golpeLado,gesto,volt,trompo,turbo}. La suspensión, las llantas, el techo, la bandera y la mirada se calculan aquí
const cl=(x,a,b)=>Math.min(b,Math.max(a,x)),mz=(a,b,k)=>a+(b-a)*k,suav=x=>x*x*(3-2*x);
export async function carga(T,op){const[J,B]=await Promise.all([fetch(op.malla+'.json').then(r=>r.json()),fetch(op.malla+'.bin').then(r=>r.arrayBuffer())]);const n=J.v;let o=0;const g=new T.BufferGeometry(),mete=(k,A,c,nor,L=n)=>{const a=new A(B,o,L*c);o+=a.byteLength;if(k)g.setAttribute(k,new T.BufferAttribute(a,c,nor));return a};
 mete('position',Int16Array,4,true);mete('normal',Int8Array,4,true);mete('uv',Uint16Array,2,true);mete('skinIndex',Uint8Array,4,false);mete('skinWeight',Uint8Array,4,true);const I=mete('',Uint16Array,3,false,J.t);g.setIndex(new T.BufferAttribute(I,1));return crea(T,g,J,op)}
export function crea(T,g,J,op){const E=4,hu=J.huesos.map(([n])=>{const b=new T.Bone();b.name=n;return b}),h={};J.huesos.forEach(([n,p,v],i)=>{const q=p==null?[0,0,0]:J.huesos[p][2];hu[i].position.set(v[0]-q[0],v[1]-q[1],v[2]-q[2]);hu[i].base=hu[i].position.clone();if(p!=null)hu[p].add(hu[i]);h[n]=hu[i]});
 const viento={value:0},soplo={value:0};const M=new T.MeshStandardMaterial({color:new T.Color(1,1,1).multiplyScalar(op.claro??1.5),map:op.color,roughnessMap:op.orm,metalnessMap:op.orm,roughness:1,metalness:1,side:T.DoubleSide,envMapIntensity:op.reflejo??1.75});(op.bruma||(m=>m))(M,q=>{});const ant=M.onBeforeCompile;
 // las posiciones vienen en enteros de ±4 m; la bandera ondea en el sombreador
 const pos=q=>{q.uniforms.uVi=viento;q.uniforms.uSo=soplo;q.vertexShader='uniform float uVi,uSo;\n'+q.vertexShader.replace('#include <begin_vertex>',`vec3 transformed=position*${E}.;if(abs(skinIndex.y-3.)<.1){float w=clamp((position.z*${E}.-1.03)*4.,0.,1.);transformed.x+=w*(.03+.05*uSo)*sin(position.z*${E}.*17.-uVi*(6.+9.*uSo)+position.y*9.);}`)};M.onBeforeCompile=(q,r)=>{ant&&ant.call(M,q,r);pos(q)};M.customProgramCacheKey=()=>'mototaxi'+(op.bruma?1:0);
 const Mz=new T.MeshDepthMaterial({depthPacking:T.RGBADepthPacking});Mz.onBeforeCompile=pos;Mz.customProgramCacheKey=()=>'mototaxiz';
 const k=new T.SkinnedMesh(g,M);k.customDepthMaterial=Mz;k.frustumCulled=false;k.castShadow=true;k.receiveShadow=!!op.recibe;k.add(hu[0]);k.updateMatrixWorld(true);k.bind(new T.Skeleton(hu),new T.Matrix4());const gr=new T.Group();gr.rotation.order='YXZ';gr.add(k);
 // resortes: x posición, v velocidad
 const R={};const res=(n,obj,kk,c,dt)=>{const r=R[n]||(R[n]={x:obj,v:0});const N=Math.max(1,Math.ceil(dt/.008)),d=dt/N;for(let i=0;i<N;i++){r.v+=((obj-r.x)*kk-r.v*c)*d;r.x+=r.v*d}return r.x},emp=(n,v)=>{(R[n]||(R[n]={x:0,v:0})).v+=v},lento=(n,obj,k,dt)=>{const r=R[n]??(R[n]=obj);return R[n]=dt?r+(obj-r)*(1-Math.exp(-k*dt)):obj};
 let t=0,rod=0,gA=0,altA=0,vyA=0,gT=0,gN='';
 function mueve(e,dt=0){t+=dt;const V=e.vel||0,vn=cl(V/21,0,1),dir=e.dir||0,der=e.der||0,ac=e.ac||0,alt=e.alt||0,go=e.golpe||0;
  if(dt&&go>gA+.12){const s=e.golpeLado||1;emp('ro',s*3.4*go);emp('he',1.1*go);emp('ca',-s*7*go);emp('al',5*go);emp('ca2',4*go)}gA=go;
  const vy=dt?(alt-altA)/dt:0;if(dt&&altA>.02&&alt<=.02){const f=cl(-vyA,0,9);emp('he',-f*.42);emp('ca2',-f*.8);emp('al',f*1.1);emp('te',-f*.35);emp('sq',-f*.22)}altA=alt;if(dt)vyA=vy;
  // empedrado: cada llanta sube y baja por su lado
  const br=(f,p)=>(Math.sin(t*f+p)+Math.sin(t*f*1.71+p*2.3))*.5*vn*(alt>.02?0:1),bi=br(31,0)*.011,bd=br(29,2.1)*.011,bf=br(34,4)*.011;
  const caida=cl(alt*.5,0,.10);h.rueda_ti.position.y=h.rueda_ti.base.y+bi-caida;h.rueda_td.position.y=h.rueda_td.base.y+bd-caida;h.direccion.position.y=h.direccion.base.y+bf-caida;
  const he=cl(res('he',(bi+bd+bf)*.35+Math.sin(t*47)*.0012*(1-vn),190,13,dt),-.11,.12);
  const lat=dir*vn,ro=cl(res('ro',lat*.095+der*Math.sign(dir)*.06+(bd-bi)*1.1,120,10,dt),-.30,.30),ca=cl(res('pi',ac*(ac<0?.13:.085)+(e.turbo?.05:0)-(bf-(bi+bd)*.5)*.5,95,9,dt),-.17,.17);
  const c=h.cuerpo;c.position.y=c.base.y+he;c.rotation.set(ca,0,ro);                                                       // hacia afuera de la curva
  gr.position.set(e.x,e.y+alt,e.z);gr.rotation.set(e.sube||0,-(e.giro||0),-(e.lado||0));if(e.volt>0){const a=6.2832*suav(cl(e.volt,0,1)),y=.9;gr.rotation.x+=a;gr.position.y+=y*(1-Math.cos(a))}
  rod=(rod+V/J.radio*dt)%6.2832;h.rueda_d.rotation.x=-rod;h.rueda_ti.rotation.x=-rod;h.rueda_td.rotation.x=-rod*(1+.0*der);
  const vol=lento('vo',cl(dir*(1-.35*vn)*.55-der*Math.sign(dir)*.62,-.6,.6),14,dt);h.direccion.rotation.y=-vol;
  // techo y bandera llegan tarde
  const te=res('te',ro*.32+lat*.03,150,7,dt),tp=res('tp',-ca*.7-vn*.018+Math.sin(t*9)*.004*vn,140,7,dt);h.techo.rotation.set(tp,0,te);h.bandera.rotation.set(-.10*vn+res('ba',tp*1.6,90,4,dt),0,res('bb',te*1.7,80,4,dt)+Math.sin(t*13)*.03*vn);viento.value=t;soplo.value=vn;
  // Colmillín: se mete en la curva, mira hacia donde va, voltea, saluda, celebra
  if(e.gesto!==gN){gN=e.gesto||'';gT=0}gT+=dt;const ge=gN,on=x=>cl(gT*x,0,1);let mira=dir*.50-(e.vx||0)*.02,sube=-ac*.10-.03,ala=0,izq=0,ladea=dir*.10;const ido=suav(on(5));
  if(ge==='mira_izq')mira=mz(mira,-1.15,ido);if(ge==='mira_der')mira=mz(mira,1.15,ido);if(ge==='saluda'){izq=ido;mira=mz(mira,-.95,ido)}if(ge==='festeja'){ala=ido*(1.0+.25*Math.sin(t*17));sube-=.22*ido}if(e.trompo||ge==='golpeado'){mira+=Math.sin(t*15)*.45;sube+=.12;ladea+=Math.sin(t*11)*.2;ala=Math.max(ala,.55+.3*Math.sin(t*24))}if(ge==='propio'||ge==='rebasa'){ala=ido*(.75+.35*Math.sin(t*19));mira=mz(mira,-.95,ido);ladea+=.12*Math.sin(gT*13)*ido}if(ge==='gana'){ala=ido*(1.05+.30*Math.sin(gT*11));sube-=.26*ido;ladea+=.16*Math.sin(gT*5.5)*ido;mira=mz(mira,.55*Math.sin(gT*2.7),ido)}if(ge==='pierde'){sube+=(.34+.05*Math.sin(gT*2))*ido;mira=mz(mira,.28*Math.sin(gT*3.2),ido);ladea+=.06*ido;ala=Math.max(ala,.10*ido)}if(alt>.25)ala=Math.max(ala,cl((alt-.25)*.9,0,.75)+Math.sin(t*21)*.07);
  if(e.frente!=null)mira=e.frente+mira*.22;
  const p=h.piloto,li=res('li',dir*.20*vn+der*Math.sign(dir)*.10,60,9,dt);const wa=lento('izq',izq,10,dt);p.position.x=p.base.x-.13*wa;p.rotation.set(res('lp',-ac*.13+(e.turbo?-.10:0)-vn*.05,60,9,dt),-dir*.10,-li+wa*.20);p.position.y=p.base.y+res('lh',-he*.6,130,9,dt);
  if(ge==='gana')p.position.y+=.05*Math.abs(Math.sin(gT*5.5))*ido;
  // el vehículo se aplasta al caer y se estira con el turbo
  const sq=cl(res('sq',alt>.12?cl(vy*.010,-.05,.07):0,210,11,dt),-.15,.11),sz=cl(res('sz',e.turbo?.06:0,130,9,dt),-.05,.10);gr.scale.set(1-sq*.55-sz*.30,1+sq-sz*.35,1-sq*.45+sz);
  const cab=h.cabeza;cab.rotation.order='YXZ';cab.rotation.set(lento('su',sube,9,dt)+res('ca2',0,120,9,dt),-lento('mi',mira,8,dt),-lento('la',ladea,8,dt)+li*.55+res('ca',0,110,8,dt));
  const al=lento('ala',ala,12,dt)+Math.max(-.2,res('al',0,90,9,dt)),wi=wa,g1=dir*.16;h.ala_i.rotation.order=h.ala_d.rotation.order='ZYX';h.ala_i.rotation.set(g1,al*.85+wi*1.0,-(al*.62+wi*(1.02+.42*Math.sin(gT*12)))-Math.sin(t*23)*.012*vn);h.ala_d.rotation.set(-g1,-al*.85,al*.62+Math.sin(t*22)*.012*vn);h.ala_i.scale.setScalar(1+.38*wi);h.cola.rotation.set(res('co',ca*1.2+al*.2,70,6,dt),0,res('cl',lat*.2,60,6,dt))}
 return{grupo:gr,malla:k,material:M,huesos:h,mueve,suelta(){g.dispose();M.dispose();Mz.dispose();k.skeleton.dispose()}}}
