// Doña Mina da la salida. const m=await carga(T,{malla:'…/mina',color,orm,bruma,recibe}); m.grupo (base en los pies, mirando a -z: girarla hacia la parrilla); m.pose(t,dt)
//   t = segundos respecto a la salida: -3,7 a -1,75 sostiene y mira a los corredores; -1,75 a -0,3 sube la bandera; -0,3 a 0,1 la baja con fuerza; 0,1 a 2 celebra; después saluda suave. Antes de -3,7 espera
import {desempaca,crea as base} from './carrera-gp-corredor.js?v=14';
const cl=(x,a,b)=>Math.min(b,Math.max(a,x)),su=x=>x*x*(3-2*x);
//        t     mano derecha      palo: gira x, z   mano izquierda     torso x, y   sube  talón
const K=[[-3.7,[.20,.12,-.30],[-.10,-.30],[-.26,-.10,-.04],[.02,0],0],[-1.75,[.20,.13,-.30],[-.10,-.28],[-.26,-.10,-.04],[.02,0],0],[-1.45,[.24,.00,-.28],[.25,-.10],[-.26,-.08,-.06],[.12,.10],-.030],[-.75,[.24,.62,-.10],[.10,-.10],[-.30,.10,-.18],[-.08,-.12],.030],[-.30,[.25,.64,-.02],[.34,-.18],[-.34,.16,-.16],[-.14,-.18],.045],[-.06,[.16,.16,-.44],[-1.55,.35],[-.32,-.06,.10],[.34,.24],-.035],[.10,[.02,-.06,-.36],[-1.95,.75],[-.34,-.12,.14],[.40,.32],-.045],[.45,[.26,.58,-.12],[-.10,-.10],[-.30,.56,-.10],[-.06,0],.05]];
export async function carga(T,op){return crea(T,await desempaca(T,op.malla),op)}
export function crea(T,{g,J},op){const b=base(T,g,J,{...op,tela:1}),{huesos:h,grupo:gr,malla,material}=b,v=()=>new T.Vector3(),Q=()=>new T.Quaternion(),q1=Q(),q2=Q(),qF=Q(),qT=Q(),E=new T.Euler(),d=v(),po=v(),co=v(),aux=v(),up=v(),t=v(),mI=new T.Matrix4(),mT=new T.Matrix4(),R={};
 const br=['i','d'].map(s=>{const S=h['hombro_'+s],C=h['codo_'+s],W=h['mano_'+s],a=C.abs.clone().sub(S.abs),c=W.abs.clone().sub(C.abs);return{S,C,W,a:a.length(),b:c.length(),ua:a.normalize(),ub:c.normalize(),sg:s==='i'?-1:1}});
 const res=(n,o,k,c,dt)=>{const r=R[n]||(R[n]={x:o,v:0}),N=Math.max(1,Math.ceil(dt/.008)),e=dt/N;for(let i=0;i<N;i++){r.v+=((o-r.x)*k-r.v*c)*e;r.x+=r.v*e}return r.x};
 // t queda en el lugar al que de verdad llegó la mano
 const brazo=(B,ab)=>{d.copy(t).sub(B.S.position);const L=cl(d.length(),.10,B.a+B.b-.004);d.normalize();po.set(B.sg*ab,-.75,.35);po.addScaledVector(d,-po.dot(d)).normalize();const c=cl((B.a*B.a+L*L-B.b*B.b)/(2*B.a*L),-1,1),s=Math.sqrt(1-c*c);co.copy(d).multiplyScalar(c).addScaledVector(po,s);q1.setFromUnitVectors(B.ua,co);B.S.quaternion.copy(q1);aux.copy(d).multiplyScalar(L).addScaledVector(co,-B.a).normalize();up.copy(B.ub).applyQuaternion(q1);q2.setFromUnitVectors(up,aux).multiply(q1);B.C.quaternion.copy(q1).invert().multiply(q2);t.copy(B.S.position).addScaledVector(d,L)};
 let x=0,par=2,mov=0,ux=0,uy=0;const M3=(a,b,k)=>a.map((p,i)=>p+(b[i]-p)*k);
 function pose(ti,dt=0){if(!(ti>-1e3))ti=-4;x+=dt;let i=0;while(i<K.length-2&&ti>K[i+1][0])i++;const A=K[i],B=K[i+1];let k=cl((ti-A[0])/(B[0]-A[0]),0,1);k=i===4?k*k:i===5?1-(1-k)*(1-k):su(k);const P=[1,2,3,4].map(n=>M3(A[n],B[n],k));let al=A[5]+(B[5]-A[5])*k;
  const fe=su(cl((ti-.12)/.35,0,1)),ca=fe*(1-.65*su(cl((ti-2)/1.2,0,1))),w=x*9.5,mira=su(cl((-1.6-ti)/.3,0,1));
  if(fe>0){const s=Math.sin(w);P[0][0]+=.12*s*ca;P[0][1]+=.03*Math.cos(2*w)*ca-.10*(fe-ca);P[1][1]+=-.55*Math.sin(w-.5)*ca;P[1][0]+=.18*Math.cos(2*w)*ca;P[2][0]+=-.06*Math.sin(w*.9)*ca;P[2][1]+=.04*Math.sin(w*1.8)*ca-.45*(fe-ca);al=.05*Math.abs(Math.sin(w*.75))*ca}
  const re=Math.sin(x*1.7),pe=Math.sin(x*.9);h.cadera.position.set(h.cadera.base.x+.012*pe*mira+.03*Math.sin(w*.75)*ca,h.cadera.base.y+al*.8,h.cadera.base.z);h.cadera.rotation.set(P[3][0]*.25,P[3][1]*.35,.03*pe*mira+.07*Math.sin(w*.75)*ca);h.torso.rotation.set(P[3][0]*.8+.012*re,P[3][1]+.08*pe*mira,-.05*Math.sin(w*.75)*ca);
  const bu=mira*(Math.sin(x*1.35)*.50),cx=-P[3][0]*.75+(fe?-.10*ca:0)+.02*re;h.cabeza.rotation.order='YXZ';h.cabeza.rotation.set(cx,-P[3][1]*.8+(dt?res('cy',bu,60,11,dt):bu),.05*pe*mira+.10*Math.sin(w*.75+1)*ca);
  h.cadera.updateMatrix();h.torso.updateMatrix();mT.multiplyMatrices(h.cadera.matrix,h.torso.matrix);qT.setFromRotationMatrix(mT);
  t.set(...P[0]);brazo(br[1],.85);h.bandera.position.copy(t).applyMatrix4(mT);qF.setFromEuler(E.set(P[1][0],0,-P[1][1]*-1,'ZXY'));h.bandera.quaternion.copy(qF);br[1].W.quaternion.copy(q2).premultiply(qT).invert().multiply(qF);h.bandera.position.sub(aux.copy(h.bandera.abs).sub(h.mano_d.abs).applyQuaternion(qF).multiplyScalar(-1));
  t.set(...P[2]);brazo(br[0],1);const ab=fe>.3?1:0;h.abierta.scale.setScalar(ab?1.25:1e-4);h.mano_i.scale.setScalar(ab?1e-4:1);q1.setFromEuler(E.set(-1.35,0,0));h.abierta.quaternion.copy(q2).premultiply(qT).invert().multiply(q1);h.mano_i.quaternion.set(0,0,0,1);
  // la tela va atrasada del palo
  const ex=P[1][0],ey=P[1][1],vx=dt?(ex-ux)/dt:0,vy=dt?(ey-uy)/dt:0;ux=ex;uy=ey;b.tela.t.value=x;b.tela.v.value.set(dt?res('tx',cl(vx*.05,-.55,.55),90,9,dt):0,dt?res('ty',cl(vy*.05,-.5,.5),90,9,dt):0,.55+.45*cl(Math.abs(vx)*.12+ca,0,1));
  h.trenza.rotation.set(dt?res('rx',-cx-P[3][0]*.5,70,6,dt)+cx*.4:0,0,dt?res('rz',h.cabeza.rotation.y*.25,60,6,dt):0);
  par-=dt;if(par<-.12)par=1.7+2*Math.abs(Math.sin(x*7.3));b.ojos(mira*Math.sin(x*1.35)*.9,0,dt);b.pon(ti>-.45&&ti<2.4?1:ti>-1.75&&ti<=-.45?2:par<0?3:0,dt)}
 pose(-4,0);return{grupo:gr,malla,material,huesos:h,pose,mueve:(e,dt)=>pose(e.t??-4,dt),suelta:b.suelta}}
