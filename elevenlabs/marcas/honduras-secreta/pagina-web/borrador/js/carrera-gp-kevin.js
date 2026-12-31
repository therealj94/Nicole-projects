// Kevin en su moto: una sola malla con huesos, una llamada de dibujo. Mismo contrato que mototaxi.js
//   const m=await carga(T,{malla:'…/kevin',color,orm,bruma}); m.mueve(e,dt); m.grupo; m.suelta()
// e = {x,y,z,alt,giro,sube,lado,vel,vx,dir,ac,der,golpe,golpeLado,gesto,volt,trompo,turbo}. gesto: saluda, rie, mira_izq, mira_der, festeja, golpeado, propio (o rebasa: puño al aire), gana, pierde
const cl=(x,a,b)=>Math.min(b,Math.max(a,x)),mz=(a,b,k)=>a+(b-a)*k,suav=x=>x*x*(3-2*x);
import {desempaca,crea as base} from './carrera-gp-corredor.js?v=14';
export async function carga(T,op){const{g,J}=await desempaca(T,op.malla);return crea(T,g,J,op)}
export function crea(T,g,J,op){const{grupo:gr,malla:k,material:M,huesos:h,pon,goma,ojos,suelta,emp,res,lento}=base(T,g,J,op);
 // brazos: el codo se calcula para que el guante siga agarrado del manubrio aunque la moto gire, brinque o se sacuda
 const v=()=>new T.Vector3(),Q=()=>new T.Quaternion(),mT=new T.Matrix4(),mI=new T.Matrix4(),qT=Q(),qD=Q(),q1=Q(),q2=Q(),q3=Q(),t=v(),d=v(),po=v(),co=v(),aux=v(),up=v();
 const br=['i','d'].map(s=>{const S=h['hombro_'+s],C=h['codo_'+s],W=h['mano_'+s],a=C.abs.clone().sub(S.abs),b=W.abs.clone().sub(C.abs);return{s,S,C,W,a:a.length(),b:b.length(),ua:a.clone().normalize(),ub:b.clone().normalize(),g:W.abs.clone().sub(h.direccion.abs),polo:v().set(s==='i'?-.75:.75,-.62,.30)}});
 const brazo=(B,w,mano,polo,gira)=>{t.copy(B.g).applyMatrix4(h.direccion.matrix).applyMatrix4(mI);if(w>0)t.lerp(mano,w);d.copy(t).sub(B.S.position);let L=cl(d.length(),.08,B.a+B.b-.004);d.normalize();po.copy(B.polo);if(w>0)po.lerp(polo,w);po.addScaledVector(d,-po.dot(d)).normalize();const c=cl((B.a*B.a+L*L-B.b*B.b)/(2*B.a*L),-1,1),s=Math.sqrt(1-c*c);co.copy(d).multiplyScalar(c).addScaledVector(po,s);q1.setFromUnitVectors(B.ua,co);B.S.quaternion.copy(q1);aux.copy(d).multiplyScalar(L).addScaledVector(co,-B.a).normalize();up.copy(B.ub).applyQuaternion(q1);q2.setFromUnitVectors(up,aux).multiply(q1);if(gira)q2.premultiply(q3.setFromAxisAngle(aux,gira));B.C.quaternion.copy(q1).invert().multiply(q2);qD.setFromRotationMatrix(h.direccion.matrix).premultiply(q3.copy(qT).invert());B.W.quaternion.copy(q2).invert().multiply(qD)};
 const alto=v(),poAl=v(),festD=v();let T0=0,rod=0,gA=0,altA=0,vyA=0,gT=0,gN='',par=2.4;
 function mueve(e,dt=0){T0+=dt;const x=T0,V=e.vel||0,vn=cl(V/21,0,1),dir=e.dir||0,der=e.der||0,ac=e.ac||0,al=e.alt||0,go=e.golpe||0,sd=Math.sign(dir);
  if(dt&&go>gA+.12){const s=e.golpeLado||1;emp('ro',s*4.6*go);emp('he',1.0*go);emp('cr',s*8*go);emp('cx',5*go);emp('tz',s*5*go);emp('tx',-3*go);emp('vo',s*7*go)}gA=go;
  const vy=dt?(al-altA)/dt:0;if(dt&&altA>.02&&al<=.02){const f=cl(-vyA,0,9);emp('he',-f*.40);emp('sq',-f*.42);emp('cx',f*.8);emp('tx',f*.5);emp('hi',-f*.3)}altA=al;if(dt)vyA=vy;
  const su=al>.02?0:1,bt=(Math.sin(x*33)+Math.sin(x*56+2))*.5*vn*su*.011,bd=(Math.sin(x*33-1.5)+Math.sin(x*56+.6))*.5*vn*su*.011,cae=cl(al*.5,0,.09);h.rueda_tra.position.y=h.rueda_tra.base.y+bt-cae;h.direccion.position.y=h.direccion.base.y+bd-cae*.8;
  // la moto se acuesta hacia adentro de la curva, y más al derrapar
  const lat=e.lat??dir*vn,ro=cl(res('ro',lat*.40+der*sd*.16+Math.sin(x*2.1)*.012*vn,85,16,dt),-.72,.72),z=h.raiz;z.rotation.z=-ro;const he=cl(res('he',(bt+bd)*.45+Math.sin(x*51)*.0014*(1-vn),210,13,dt),-.085,.09);
  const c=h.moto;c.position.y=c.base.y+he;c.rotation.x=cl(res('pi',ac*(ac<0?.10:.055)+(e.turbo?.09:0)+(bd-bt)*.6,100,10,dt),-.14,.16);
  gr.position.set(e.x,e.y+al,e.z);gr.rotation.set(e.sube||0,-(e.giro||0),-(e.lado||0));if(e.volt>0){const a=6.2832*suav(cl(e.volt,0,1)),y=.9;gr.rotation.x+=a;gr.position.y+=y*(1-Math.cos(a))}
  rod=(rod+V/J.radio*dt)%6.2832;h.rueda_del.rotation.x=h.rueda_tra.rotation.x=-rod;const vol=cl(lento('vm',cl((e.rue??dir)*(1-.55*vn)*.50-der*sd*.50,-.55,.55),22,dt)+res('vo',0,150,7,dt),-.6,.6);d.set(...J.eje);h.direccion.quaternion.setFromAxisAngle(d,-vol);h.direccion.updateMatrix();
  goma(e,dt,vyA);
  // Kevin
  let gs=e.gesto||'';if(gs==='rebasa')gs='propio';if(gs!==gN){gN=gs;gT=0}gT+=dt;const ge=gN,ido=suav(cl(gT*4.5,0,1)),pega=!!e.trompo||ge==='golpeado',gan=ge==='gana',per=ge==='pierde',pr=ge==='propio',rie=ge==='rie'||gan||pr||ge==='saluda'||ge==='festeja';let mt=dir*.16,mc=dir*.42-(e.vx||0)*.02,sc=-ac*.10,la=ro*.55,sal=0,fe=0;
  const atras=ge==='saluda',lado=ge==='mira_der'?1:-1;if(atras){mt=mz(mt,-.62,ido);mc=mz(mc,-1.32,ido);la=mz(la,-.10,ido)}if(ge==='mira_izq'||ge==='mira_der'){mt=mz(mt,lado*.42,ido);mc=mz(mc,lado*1.12,ido)}if(ge==='rie'){mc=mz(mc,Math.sin(gT*2.2)*.30,ido);la+=Math.sin(gT*5)*.10*ido;sc-=.10*ido}if(ge==='saluda')sal=ido;if(pr){mt=mz(mt,.30,ido);mc=mz(mc,.75,ido);la+=Math.sin(gT*6)*.10*ido}if(per){sc+=.40*ido;mc=mz(mc,Math.sin(gT*3.4)*.26,ido)}if(ge==='festeja'||gan){fe=ido;if(gan)mt=mz(mt,Math.sin(gT*3.1)*.30,ido);sc-=.26*ido}
  if(e.frente!=null){mc=e.frente+mc*.22;mt=e.frente*.5+mt*.2}
  const ja=rie?Math.abs(Math.sin(gT*11))*ido:0,tie=pega?1:0;if(pega){mc+=Math.sin(x*17)*.30;la+=Math.sin(x*13)*.24;sc+=.16+Math.sin(x*21)*.07}
  const ca=h.cadera;ca.position.y=ca.base.y+cl(res('hi',cl(al*.10,0,.03)-he*.5,140,11,dt),-.03,.045);ca.rotation.set(0,0,ro*.10);const to=h.torso;to.rotation.order='YXZ';const agacha=-(vn*.10+(e.turbo?.16:0)+Math.max(0,ac)*.05)+Math.max(0,-ac)*.10+(sal+fe)*.12;to.rotation.set(res('tx',agacha+Math.sin(x*2.3)*.012+ja*.035+tie*Math.sin(x*19)*.06,90,11,dt),-lento('mt',mt,8,dt),-res('tz',-ro*.22+tie*Math.sin(x*15)*.16,80,8,dt));to.position.y=to.base.y+ja*.008;
  const cz=h.cabeza;cz.rotation.order='YXZ';cz.rotation.set(lento('sc',-sc-agacha*.9,9,dt)+res('cx',0,120,8,dt)*.5-ja*.07,-lento('mc',mc,8,dt),-lento('la',-la*.35,8,dt)+res('cr',0,105,7,dt)*.6);
  for(const n of['moto','cadera','torso'])h[n].updateMatrix();mT.multiplyMatrices(c.matrix,ca.matrix).multiply(to.matrix);mI.copy(mT).invert();qT.setFromRotationMatrix(mT);
  const ws=lento('ws',sal||fe||(per?ido:0),11,dt),wf=lento('wf',fe||(per||pr?ido:0),11,dt),on=Math.sin(gT*13);alto.set(-.46-.10*on,.40+.05*on,.17);poAl.set(-.9,-.45,.0);if(fe)alto.set(-.46,.46+.03*Math.sin(gT*16),-.02);if(per)alto.set(-.27,.70,-.22);brazo(br[0],ws,alto,poAl,per?0:ws*2.7+on*.12*ws);festD.set(.46,.46+.03*Math.sin(gT*16+1),-.02);if(per)festD.set(.27,.70,-.22);if(pr)festD.set(.42,.30+.14*Math.abs(Math.sin(gT*5.5)),-.22);poAl.set(.9,-.45,0);brazo(br[1],wf,festD,poAl,0);
  const ab=ws>.35&&!fe&&!per?1:1e-4;h.abierta.scale.setScalar(ab===1?1.3:ab);h.mano_i.scale.setScalar(ab===1?1e-4:1);
  ojos(pega?Math.sin(x*23):dir*.7+(mc>.3?.8:mc<-.3?-.8:0),per?-.9:0,dt);
  par-=dt;if(par<-.12)par=1.6+2.7*Math.abs(Math.sin(x*7.3));pon(pega||go>.35||(per&&par>=0)?2:rie&&gT>.10?1:par<0?3:0,dt)}
 return{grupo:gr,malla:k,material:M,huesos:h,mueve,suelta}}
