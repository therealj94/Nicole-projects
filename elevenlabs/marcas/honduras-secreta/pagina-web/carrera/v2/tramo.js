// Los 150 m de muestra: ocho corredores con línea y velocidad propias, cámara, agua y polvo. Lo usan la prueba de escritorio y la página del teléfono.
import {crea} from './mundo.js';
export async function tramo(canvas,W,H,op){const G=Math.PI/180,cl=(x,a,b)=>Math.min(b,Math.max(a,x)),ss=(a,b,x)=>{x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x)};let t0=0;
const m=await crea(canvas,W,H,op),{T,cam,pi,D}=m;
// reloj fijo: cada corredor tiene salida, velocidad y línea. El mundo se dibuja con el mismo código en vivo o cuadro a cuadro
const T0=1.3,v=D.parrilla.map(([s,x],i)=>({s0:s,x0:x,vm:[21.6,19,23,20.6,17.9,21.9,19.3,21.9][i],ac:[12.5,10.5,15,10.5,11,11.5,11,12.5][i],f:i*1.7,s:s,x,g:0}));
const LX=[[0,0],[8,0],[22,-.6],[40,.9],[58,3.4],[74,-1.6],[90,-3.6],[106,.6],[120,2.6],[140,4.4],[165,3.2],[200,0]],lin=(L,s)=>{let i=0;while(i<L.length-2&&s>L[i+1][0])i++;const a=L[i],b=L[i+1],t=ss(a[0],b[0],s);return a[1]+(b[1]-a[1])*t};
const est=(c,i,t)=>{const u=Math.max(0,t-T0-(i?[0,.12,.05,.15,.1,.04,.12,.02][i]:0)),ta=c.vm/c.ac*1.6,d=u<ta?c.vm*(u*u/ta/2):c.vm*(u-ta/2),s=c.s0+d,V=u<ta?c.vm*u/ta:c.vm;const x=i?c.x0*(1-.35*ss(20,60,s))+Math.sin(s*.045+c.f)*1.9*ss(20,45,s)+2*ss(118,150,s):lin(LX,s);return{s,x:cl(x,-6.9,6.9),V}};
// los rivales se simulan una vez a 60 pasos por segundo: buscan su línea y se abren con tiempo para no encimarse
const PA=60,TR=[];{const X=v.map(c=>c.x0),W=v.map(()=>0),ca=[0,-4.6,4.4,-3.4,2.8,-4.4,5.8,.4];for(let n=0;n<12*PA;n++){const e=v.map((c,i)=>est(c,i,n/PA));X[0]=e[0].x;for(let i=1;i<8;i++){const c=v[i],q=ss(16,50,e[i].s);let ax=((c.x0*(1-q)+ca[i]*q+Math.sin(e[i].s*.05+c.f)*.9*q)-X[i])*3;for(let j=0;j<8;j++)if(j!==i){const ds=Math.abs(e[i].s-e[j].s),dx=X[i]-X[j];if(ds<10&&Math.abs(dx)<3)ax+=(dx>=0?1:-1)*(3-Math.abs(dx))*ss(10,3,ds)*(j?14:34)}ax-=ss(5.6,7.2,Math.abs(X[i]))*Math.sign(X[i])*30;W[i]=cl(W[i]+(ax-W[i]*5)/PA,-5,5);if(e[i].V>2)X[i]=cl(X[i]+W[i]/PA,-7.1,7.1)}TR.push([...X])}}
const todos=t=>v.map((c,i)=>{const a=est(c,i,t);if(i){const n=cl(t*PA,0,TR.length-1.01),k=n|0;a.x=TR[k][i]+(TR[k+1][i]-TR[k][i])*(n-k)}return a});
const choques=()=>{const m=[];for(let n=60;n<600;n+=3){const e=todos(n/PA);for(let i=0;i<8;i++)for(let j=0;j<i;j++)if(Math.abs(e[i].s-e[j].s)<2.4&&Math.abs(e[i].x-e[j].x)<1.75)m.push([n/PA,i,j,+Math.abs(e[i].x-e[j].x).toFixed(1)])}return m};

function cuadro(t,dt){t0=t;const e=todos(t),e2=todos(t+.05);const p=e[0];
 // cámara de persecución: baja, cerca y con lente más cerrado para que la pista llene el cuadro
 const r=ss(T0,T0+1.6,t),d=4.9+.75*r,f=pi.f(p.s-d),o=f.p.clone().addScaledVector(f.r,p.x*.93);const gi=(e2[0].x-e[0].x)/.05;o.y+=2.28+Math.sin(t*31)*.010*r;const mi=pi.en(p.s+10,p.x*.72,1.02);cam.position.copy(o);cam.up.set(0,1,0);cam.lookAt(mi);cam.rotateZ(cl(-gi*.006,-.05,.05));cam.fov=58+5*r;cam.updateProjectionMatrix();cam.updateMatrixWorld();
 e.forEach((a,i)=>{const b=e2[i],vx=(b.x-a.x)/.05,cu=(pi.f(a.s+6).h-pi.f(a.s).h);const giro=a.V>.5?Math.atan2(vx,a.V)*1.35+cu*(i?.5:1.15):0;m.ve[i].vel=a.V;m.coche(i,a.s,a.x,giro,a.V>1?Math.sin(t*23+i*2)*.007:0,dt);
  // cada llanta mira qué pisa: charco levanta agua, tierra levanta polvo, piedra húmeda deja neblina fina
  if(dt&&a.V>3&&Math.abs(a.s-p.s)<45){const F=pi.f(a.s),tie=a.s>114,R=()=>Math.random()-.5;for(const l of[-.62,.62]){const w=D.charcos.some(c=>((a.x+l-c[1])/c[2])**2+((a.s-.6-c[0])/c[3])**2<1),P=F.p.clone().addScaledVector(F.r,a.x+l).addScaledVector(F.a,-.62);P.y+=.03;const n=dt*60;
   if(w){if(Math.random()<.42*n)m.chispa(P,new T.Vector3(R()*.8,.35,R()*.8).addScaledVector(F.a,a.V*.62).addScaledVector(F.r,l*2.6),1.0+Math.random()*.7,0,.34);if(Math.random()<.4*n)m.chispa(P,new T.Vector3(0,.7,0).addScaledVector(F.a,a.V*.45).addScaledVector(F.r,l*1.6),.8+Math.random()*.5,2,.5)}
   else if(tie){if(Math.random()<.34*n){P.y+=.1;m.chispa(P,new T.Vector3(R(),.55+Math.random()*.5,R()).addScaledVector(F.a,a.V*.30).addScaledVector(F.r,l*.8),1.0+Math.random()*.7,1,.8)}}
   else if(Math.random()<.08*n)m.chispa(P,new T.Vector3(R()*.4,.3,R()*.4).addScaledVector(F.a,a.V*.6),.4+Math.random()*.25,2,.32)}}});
 m.acS(dt||0);m.luces.forEach((l,i)=>l.material.uniforms.k.value=t>T0-.05?1.5:0);
 return m.pinta(t,cl(p.V/21,0,1),pi.en(p.s,p.x,.85),p.s)}
return{m,cuadro,choques,dura:10}}
