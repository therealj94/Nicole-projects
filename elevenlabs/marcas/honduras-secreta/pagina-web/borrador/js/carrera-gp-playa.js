/* Honduras Secreta · Gran Premio Catracho (oculto) · la playa: mar con olas, lenguas de agua sobre la pista, palmeras, casas de palafito y cuerda con banderitas.
   Solo dibujo. Las fotos salen de carrera/v2/lugares.py (hoja playa). */
import {T3 as T} from './carrera-kit.js?v=13';
import {azar} from './carrera-pistas.js?v=13';
import {tubo,nueva,cierra,matFoto} from './carrera-gp-lugares.js?v=13';
const V3=T.Vector3,ss=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x)},mez=(a,b,t)=>a+(b-a)*t;
export const MAR=-.5;
const RUI=`float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
/* ola: d = metros mar adentro, s = a lo largo de la orilla. x alto, y qué tan en la cresta */
vec2 ola(float d,float s,float t){float q=(n(vec2(s*.035,3.))*1.1+n(vec2(s*.11,8.))*.25),f=d/11.5+t*.17+q,c=fract(f),u=pow(c,3.2)*smoothstep(1.,.93,c);float a=smoothstep(1.5,9.,d)*mix(1.,.42,smoothstep(26.,60.,d))*(.55+.45*n(vec2(s*.045+floor(f)*7.,floor(f)*3.1)));return vec2(u*a,a);}
float nivel(float s,float t){return .11*sin(t*.85+n(vec2(s*.05,1.))*6.);}\n`;
function matMar(v,len){return new T.ShaderMaterial({transparent:true,depthWrite:false,side:T.DoubleSide,defines:len?{LENGUA:1}:{},uniforms:v.U,polygonOffset:!!len,polygonOffsetFactor:-2,polygonOffsetUnits:-2,
 vertexShader:`attribute float prof;attribute vec2 fue;varying vec2 u,vF;varying float vP;varying vec3 vW;uniform float uT;\n${RUI}void main(){u=uv;vF=fue;vec3 p=position;
#ifdef LENGUA
 vP=prof+.035*sin(uT*1.1+uv.y*.3);
#else
 float l=nivel(uv.y,uT)*smoothstep(40.,8.,uv.x),o=ola(uv.x,uv.y,uT).x*.85;p.y+=l+o;vP=prof+l+o*.5;
#endif
 vW=p;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`,
 fragmentShader:v.BR+`varying vec2 u,vF;varying float vP;varying vec3 vW;uniform float uT;uniform vec3 uLz,uCi;\n${RUI}
void main(){if(vP<=0.)discard;float l=length(vW-cameraPosition),cer=smoothstep(140.,12.,l);vec2 q=vec2(u.x,u.y);
 float a=n(q*vec2(.62,.36)+vec2(uT*.55,uT*.12)),b=n(q*vec2(1.7,1.1)+vec2(uT*.8,-uT*.35)),c=n(q*vec2(4.6,3.4)+vec2(uT*1.2,uT*.5));
 float a2=n(q*vec2(.62,.36)+vec2(uT*.55+.3,uT*.12)),b2=n(q*vec2(1.7,1.1)+vec2(uT*.8+.3,-uT*.35)),dx=(a2-a)*1.1+(b2-b)*.75*cer+(c-.5)*.16*cer,dy=(a-.5)*.22+(b-.5)*.20*cer;
#ifdef LENGUA
 float ol=0.,am=0.,gr=0.;
#else
 vec2 O=ola(u.x,u.y,uT);float ol=O.x,am=O.y,gr=(ola(u.x+.35,u.y,uT).x-ol)/.35*.62;
#endif
 vec2 f=normalize(vF);vec3 N=normalize(vec3(-f.x*(gr+dx*.55)+f.y*dy,1.,-f.y*(gr+dx*.55)-f.x*dy)),V=normalize(cameraPosition-vW);if(dot(N,V)<.04)N=normalize(N+V*(.08-dot(N,V)));
 float fr=.03+.97*pow(1.-max(dot(N,V),0.),5.);
 /* color por hondura: arena que se transparenta, turquesa, azul */vec3 ba=mix(vec3(.16,.42,.36),vec3(.018,.235,.265),smoothstep(.15,2.0,vP));ba=mix(ba,vec3(.010,.085,.150),smoothstep(26.,120.,u.x));ba*=.80+.40*a;ba+=vec3(.02,.20,.17)*ol*1.3;
 vec3 R=reflect(-V,N),ci=mix(vec3(.62,.72,.76),vec3(.24,.44,.66),smoothstep(0.,.55,R.y))*uCi;vec3 col=mix(ba*uLz,ci,clamp(fr*.85,0.,.8));
 float bri=pow(max(dot(R,normalize(uSol)),0.),mix(60.,240.,cer));
#ifdef LENGUA
 bri*=.30;
#endif
 col+=vec3(1.,.84,.58)*uLz*min(bri,1.)*1.5;
 /* espuma: encaje de la orilla, cresta que revienta y lo que queda atrás */float en=n(q*vec2(2.1,1.6)+vec2(uT*.35,0.)+b*1.4),fi=n(q*vec2(7.,5.5)+vec2(uT*.7,c)),lace=smoothstep(.10,.0,abs(en-.5)-.02-.05*fi);
#ifdef LENGUA
 float es=smoothstep(.10,.015,vP)*(.55+.45*fi)+lace*.34*smoothstep(.30,.08,vP);col=mix(vec3(.12,.25,.23)*uLz*(.8+.4*a),ci,clamp(fr*.75+.06,0.,.62))+vec3(1.,.84,.58)*uLz*min(bri,1.)*.8;float al=mix(.30,.60,smoothstep(.0,.30,vP));al=max(al,min(.8,fr*.9));
#else
 float ori=smoothstep(.34,.03,vP),rom=smoothstep(.36,.74,ol+.18*(fi-.5))*smoothstep(46.,24.,u.x)*smoothstep(.55,.74,am),est=smoothstep(.0,.5,fract(u.x/11.5+uT*.17+(n(vec2(u.y*.035,3.))*1.1+n(vec2(u.y*.11,8.))*.25)));
 float es=ori*(.45+.75*lace+.2*fi)+rom*(.6+.7*fi)+lace*(1.-est)*.55*smoothstep(30.,6.,u.x)*am;float al=smoothstep(.0,.55,vP)*.5+smoothstep(.3,1.5,vP)*.5;al=max(al,fr);
#endif
 es=clamp(es,0.,1.);col=mix(col,vec3(.92,.95,.93)*uLz*(.80+.30*fi),es);al=max(al,es*.95);
 gl_FragColor=vec4(bruma(col,vW),al);}`})}
export function mar(v){const P=v.P,M=v.M,D=[];for(let d=.4;d<34;d+=1.55)D.push(d);for(let d=36,e=3;d<560;d+=e,e*=1.32)D.push(d);
 const g=nueva(),pr=[],fu=[],q={},n=D.length;let j=0;for(let s=742;s<=1040;s+=2.6,j++){const o=P.orillas(s)[0];for(const d of D){P.punto(s,o-d,q);const y=d<13?M.alt(s,o-d,{...q}):M.H(q.x,q.z);g.p.push(q.x,MAR,q.z);g.u.push(d,s);g.c.push(1,1,1);const a=P.punto(s,0,{}).a;fu.push(-Math.cos(a),-Math.sin(a));pr.push(d>60?2.6:MAR-y)}if(j)for(let i=0;i<n-1;i++){const a=(j-1)*n+i;g.x.push(a,a+1,a+n,a+1,a+n+1,a+n)}}
 const arma=(g,pr,fu,m)=>{const b=cierra(g);b.setAttribute('prof',new T.Float32BufferAttribute(pr,1));b.setAttribute('fue',new T.Float32BufferAttribute(fu,2));return v.pon(b,m,{renderOrder:1})};v.maM=arma(g,pr,fu,matMar(v,0));
 /* mar abierto hasta el horizonte, debajo */{const g=nueva(),R=1500,pr=[],fu=[],p=P.punto(890,-60,{});for(let i=0;i<=24;i++)for(let k=0;k<=24;k++){const x=(i/12-1)*R,z=(k/12-1)*R;g.p.push(p.x+x,MAR-.32,p.z+z);g.u.push(150+(x*-.59+z*.81),x*.81+z*.59);g.c.push(1,1,1);pr.push(2.6);fu.push(-.59,.81);if(i&&k){const a=(i-1)*25+k-1;g.x.push(a,a+1,a+25,a+1,a+26,a+25)}}arma(g,pr,fu,matMar(v,0)).renderOrder=0}
 /* lenguas: el mar pasa por encima de la pista */for(const a of P.aguas){const g=nueva(),pr=[],fu=[],q={};let j=0;const N=22,ra=a.x+a.an/2+1;for(let s=a.s0-2.5;s<=a.s1+2.5;s+=1,j++){const o=P.orillas(s),x1=Math.min(ra,o[1]+(a.an>14?2.5:0)),x0=o[0]-7;for(let i=0;i<=N;i++){const x=mez(x0,x1,i/N),u=(s-(a.s0+a.s1)/2)/((a.s1-a.s0)/2+.5),w=Math.max(0,(x-a.x)/(a.an/2)),r=Math.hypot(u*(1+.10*Math.sin(x*1.1)),w*(1+.08*Math.sin(s*.9)))+.05*Math.sin(s*1.7+x*.8);P.punto(s,x,q);const y=x<o[0]?M.alt(s,x,q):q.y;g.p.push(q.x,y+.04,q.z);g.u.push(-x,s);g.c.push(1,1,1);fu.push(-.6,.8);pr.push(.36*(1-r*r))}if(j)for(let i=0;i<N;i++){const b=(j-1)*(N+1)+i;g.x.push(b,b+1,b+N+1,b+1,b+N+2,b+N+1)}}arma(g,pr,fu,matMar(v,1)).renderOrder=1}}
/* ---- cerca de postes con mecate y banderitas ---- */
export function cerca(v,a,b){const P=v.P,R=azar(52),wo=nueva(),cu=nueva(),ba={p:[],c:[],m:[],x:[]},en=(s,x,y)=>{const p=P.punto(s,x,{});return new V3(p.x,p.y+y,p.z)},K=['#2f9ac4','#e2483a','#f2b632','#57a845','#e8792e'].map(c=>new T.Color(c));let k=0;
 for(const l of[0,1]){const g=l?1:-1,X_=s=>P.orillas(s)[l]+g*.45,T_=[];for(let s=a;s<=b+.1;s+=3.4){const h=1.15+R()*.16,x=X_(s),i=(R()-.5)*.08;T_.push([en(s,x,h-.16),en(s,x,h-.62)]);tubo(wo,[en(s,x,-.9),en(s+i,x+i,h)],.13+R()*.025,.85+R()*.3,8,1.6);for(const y of[h-.16,h-.62])tubo(cu,[en(s,x,y-.05),en(s,x,y+.05)],.17,.9,8,.3,0)}
  for(let i=1;i<T_.length;i++)for(const r of[0,1]){const A=T_[i-1][r],B=T_[i][r],L=[],co=r?.34:.26;for(let j=0;j<=6;j++){const t=j/6,p=A.clone().lerp(B,t);p.y-=co*4*t*(1-t);L.push(p)}tubo(cu,L,.036,1,5,.5,0);if(!r)for(let j=0;j<6;j++){const t0=(j+.12)/6,t1=(j+.88)/6,p=t=>{const q=A.clone().lerp(B,t);q.y-=co*4*t*(1-t)+.02;return q},c=K[k++%5],o=ba.p.length/3,m=p((t0+t1)/2);m.y-=.40;for(const [q,w] of[[p(t0),0],[p(t1),0],[m,1]]){ba.p.push(q.x,q.y,q.z);ba.c.push(c.r,c.g,c.b);ba.m.push(w,k*1.7,.8+R()*.3)}ba.x.push(o,o+1,o+2)}}}
 const mM=matFoto(v,v.X.mad,v.X.tabN,{},.5);mM.color.setScalar(2.2);v.pon(cierra(wo),mM,{castShadow:true,receiveShadow:true});v.pon(cierra(cu),v.con(new T.MeshStandardMaterial({color:0xc9a468,roughness:1})),{castShadow:true});
 const G=new T.BufferGeometry();G.setAttribute('position',new T.Float32BufferAttribute(ba.p,3));G.setAttribute('color',new T.Float32BufferAttribute(ba.c,3));G.setAttribute('m',new T.Float32BufferAttribute(ba.m,3));G.setIndex(ba.x);v.pon(G,new T.ShaderMaterial({side:T.DoubleSide,uniforms:v.U,vertexShader:'attribute vec3 color,m;varying vec3 vC,vW;uniform float uT;void main(){float f=sin(uT*5.5+m.y);vC=color*m.z*(1.+.22*f*m.x);vec3 p=position;p.x+=m.x*.13*f;p.z+=m.x*.10*cos(uT*4.7+m.y);vW=p;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}',fragmentShader:v.BR+'varying vec3 vC,vW;uniform vec3 uLz;void main(){gl_FragColor=vec4(bruma(vC*1.05*uLz,vW),1.);}'}))}
/* ---- palmeras, casas y cosas de playa ---- */
export function siembraPlaya(v){const P=v.P,M=v.M,R=azar(63),q=(t,s,l,d,h,o)=>{const x=v.af(s,l,d);if(v.libre(s,x,o&&o.li||4))v.re(t,s,x,h,{man:.4,esp:R()<.5,...o})},el=(...L)=>L[R()*L.length|0],pa=()=>el('cocoladea','cocorecto','cocotres','cocoladea');
 /* a la izquierda, el mar: pocas palmeras inclinadas hacia el agua, que no lo tapen */for(const [s,d,h,t] of[[779,3.2,13,'cocoladea'],[806,2.6,14,'cocoladea'],[838,2.7,12.5,'cocoladea'],[868,2.9,14.5,'cocotres'],[896,2.7,13,'cocoladea'],[917,3.1,12,'cocorecto'],[951,2.8,14.5,'cocoladea'],[972,3.3,12.5,'cocotres']])q(t,s,-1,d,h,{esp:1,man:.22,mec:.12});
 for(const [s,d,h] of[[797,1.8,1.5],[815,2.6,1.6],[859,1.7,1.4],[884,1.8,1.7],[909,1.7,1.4],[960,1.9,1.6]])q('uvaplaya',s,-1,d,h,{mec:.3});
 for(const [t,s,d,h] of[['cayuco',846,3.6,1.5],['deriva',878,2.8,1.5],['cayuco',903,3.9,1.5],['cocos',827,1.7,.95],['deriva',957,3,1.4]])q(t,s,-1,d,h);
 /* piedras con espuma mar adentro */const ro=(s,d,h)=>{const p=P.punto(s,P.orillas(s)[0]-d,{}),a=v.at.rocas;v.cor[a[0]].push({p:new V3(p.x,MAR-.12,p.z),a,alto:h,yaw:9,esp:R()<.5?-1:1,tin:.85+R()*.2,mec:0})};for(const [s,d,h] of[[822,30,2.2],[858,22,1.6],[861,27,2.4],[930,34,2.6],[935,28,1.7],[985,30,2.6],[1002,40,3.4],[1010,33,2.4]])ro(s,d,h);
 /* a la derecha, el pueblito: palmeras, casas de madera, champas y monte verde detrás */for(let s=780;s<986;s+=8.6+R()*3)q(pa(),s,1,2.6+R()*1.8,12+R()*4,{mec:.12,man:.22,esp:1});for(let s=784;s<990;s+=6.2+R()*3)q(pa(),s,1,11+R()*7,12+R()*4,{mec:.1,man:.2});for(let s=782;s<990;s+=6+R()*3)q(pa(),s,1,22+R()*16,12+R()*5,{mec:.1,man:0});
 for(const [s,d,h] of[[801,11.5,6.6],[833,10.5,6.4],[866,12,7],[895,10.8,6.4],[931,11.5,6.8],[962,11,6.4]])q('palafito',s,1,d,h,{man:.5,esp:0});for(const [s,d,h] of[[818,6.6,4.2],[881,6.4,4.2],[946,6.6,4.2]])q('champa',s,1,d,h,{man:.45,esp:0});
 for(const [s,d] of[[809,4],[848,4.4],[857,5.2],[908,4.2],[916,5],[973,4.2]])q('parasol',s,1,d,2.9,{man:.4});for(const [t,s,d,h] of[['cayuco',826,3.4,1.5],['cocos',840,1.8,1.1],['deriva',873,2.6,1.6],['cayuco',889,3.2,1.5],['cocos',922,1.9,1.1],['deriva',940,2.5,1.5],['cocos',966,1.8,1.1]])q(t,s,1,d,h);
 for(let s=781;s<988;s+=4.6+R()*2.4)q('uvaplaya',s,1,1.5+R()*1.4+(R()<.4?2.5:0),1.3+R()*.7,{mec:.3});for(let s=780;s<992;s+=4.4)q(el('uvaplaya','uvaplaya','hojota'),s+R(),1,14+R()*4,2.3+R(),{mec:.25,man:0});for(let s=778;s<994;s+=5)q(el('espesura','espesura','arbolalto','helechon'),s+R()*2,1,27+R()*8,el(5,6,8),{mec:.1,man:0})}
