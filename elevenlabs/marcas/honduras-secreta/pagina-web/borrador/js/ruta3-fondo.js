/* Honduras Secreta · «Colmillín: Ruta Catracha» · el lugar real en video (dibujo de Lugares, ruta/REAL_FORMATO.md).
   Pinta un tramo grabado con su profundidad, mete a Colmillín y a la Chatarra con la luz, el agua y las sombras del lugar,
   y sabe dónde hay agua libre. No tiene reglas: las pone js/ruta3.js. */
import * as T3 from './vendor/three-r188-full.min.js';
export {T3};
const lerp=(a,b,t)=>a+(b-a)*t,cl=(v,a,b)=>v<a?a:v>b?b:v,ss=(a,b,x)=>{x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x)};
const bits=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0));
async function baja(u,prog){const r=await fetch(u);if(!r.ok)throw 0;const n=+r.headers.get('content-length')||1,rd=r.body.getReader(),P=[];let g=0;const t=performance.now();for(;;){const{done,value}=await rd.read();if(done)break;P.push(value);g+=value.length;const s=(performance.now()-t)/1000;if(prog(g/n,g/s,n-g)===false){rd.cancel();return null}}return new Blob(P,{type:'video/mp4'})}
/* o: base de datos, manual (pruebas cuadro a cuadro), q calidad 0-2, prog */
export async function creaFondo(host,o){const J=document.createElement('div');J.style.cssText='position:absolute;inset:0;margin:auto;overflow:hidden;background:#0b100d';host.appendChild(J);
const v=o.v||'1',espera=(v,e)=>new Promise(r=>v.addEventListener(e,r,{once:true}));let q=o.q==null?((navigator.hardwareConcurrency||4)<=4?1:2):o.q,muerto=false;
const con=navigator.connection||{};let cal=o.cal||(con.saveData||/2g|3g/.test(con.effectiveType||'')?'b':'a');const M={salto:[],mb:0,cal,t0:performance.now()};
/* tramo en uso: datos, dos copias del video (una corre, la otra espera en el punto de control) y sus medidas en alturas de pantalla */
let D=null,X=null,N=0,FPS=24,HC=1,WV=1,FF=1,va=0;const TR={};
const celda=(A,k,x,z)=>{const i=Math.floor((x-D.g.x0)/D.g.dx),j=Math.floor((z-D.g.z0)/D.g.dz);if(i<0||i>=D.g.nx)return 1;if(j<0||j>=D.g.nz)return 0;const b=((k*D.g.nz+j)*D.g.nx+i);return A[b>>3]>>(b&7)&1};
const agua=(t,x,z)=>celda(D.GA,cl(Math.round(t*D.g.hz),0,D.g.nt-1),x,z),aire=(t,x,z)=>celda(D.GV,cl(Math.round(t*D.g.hz),0,D.g.nt-1),x,z);
/* ---------- escena ---------- */
const R=new T3.WebGLRenderer({antialias:false,powerPreference:'high-performance',preserveDrawingBuffer:!!o.manual});R.autoClear=false;R.outputColorSpace=T3.LinearSRGBColorSpace;J.prepend(R.domElement);
const S=new T3.Scene(),SW=new T3.Scene(),cam=new T3.PerspectiveCamera(60,1,.5,90),mundo=new T3.Group(),mundoW=new T3.Group();S.add(mundo);SW.add(mundoW);cam.matrixAutoUpdate=true;
const HF={type:T3.HalfFloatType,depthBuffer:true};let tH,tR,tW;
function rts(w,h){[tH,tR,tW].forEach(t=>t&&t.dispose());tH=new T3.WebGLRenderTarget(w,h,{...HF,samples:4});tH.depthTexture=new T3.DepthTexture(w,h);tR=new T3.WebGLRenderTarget(w>>1,h>>1,HF);tW=new T3.WebGLRenderTarget(w,h,{...HF,depthBuffer:false})}
const hemi=new T3.HemisphereLight(0xffffff,0x334433,1),sol=new T3.DirectionalLight(0xffffff,1),contra=new T3.DirectionalLight(0xffffff,1);sol.position.set(1,4,3);contra.position.set(-1.5,4,-5);S.add(hemi,sol,contra);
{ // ambiente suave de cielo nublado para los brillos
 const e=new T3.Scene(),c=document.createElement('canvas');c.width=8;c.height=64;const x=c.getContext('2d'),g=x.createLinearGradient(0,0,0,64);g.addColorStop(0,'#dfe6e2');g.addColorStop(.35,'#8fa096');g.addColorStop(.52,'#39463a');g.addColorStop(1,'#1a1c14');x.fillStyle=g;x.fillRect(0,0,8,64);const t=new T3.CanvasTexture(c);t.mapping=T3.EquirectangularReflectionMapping;t.colorSpace=T3.SRGBColorSpace;const p=new T3.PMREMGenerator(R);S.environment=p.fromEquirectangular(t).texture;t.dispose()}

const RU=`float h2(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}float fb(vec2 p){return vn(p)*.5+vn(p*2.13+7.1)*.28+vn(p*4.37+3.3)*.15+vn(p*9.1)*.07;}`;
const C=new T3.ShaderMaterial({depthTest:false,depthWrite:false,uniforms:{tV:{value:null},WV:{value:1},FF:{value:1},HC:{value:1},VC:{value:1},PU:{value:1},PV:{value:1},tH:{value:null},tHd:{value:null},tR:{value:null},tW:{value:null},o:{value:new T3.Vector2()},cx:{value:0},yh:{value:.5},an:{value:1},T:{value:0},zr:{value:6.5},niebla:{value:new T3.Color()},osc:{value:0},seco:{value:0},gris:{value:0},onda:{value:0},res:{value:new T3.Vector2()},luz:{value:new T3.Color()},tono:{value:new T3.Color(1,1,1)},ver:{value:0},P:{value:new T3.Vector4()}},
vertexShader:'varying vec2 s;void main(){s=uv;gl_Position=vec4(position.xy,0.,1.);}',
fragmentShader:`precision highp float;varying vec2 s;uniform sampler2D tV,tH,tHd,tR,tW;uniform vec2 o,res;uniform float cx,yh,an,T,zr,osc,ver,gris,onda,seco;uniform vec3 niebla,luz,tono;uniform vec4 P;
uniform float WV,FF,HC,VC,PU,PV;
${RU}
float prof(vec2 p){p=clamp(p,vec2(-WV*.5+.002,.001),vec2(WV*.5-.002,.999));vec2 u=vec2(p.y*PU,1.-(VC+(1.-(p.x/WV+.5))*(1.-VC)*PV));return max(texture2D(tV,u).g,.004)/3.;}
vec3 col(vec2 p){return texture2D(tV,vec2(clamp(p.x/WV+.5,.001,.999),1.-clamp(p.y,.0005,.9985)*VC)).rgb;}
vec3 lin(vec3 c){return pow(max(c,0.),vec3(2.2));}
void main(){vec2 p=vec2((s.x*2.-1.)*an*.5-o.x,1.-s.y);
 float bo=smoothstep(.0,.075,WV*.5-abs(p.x))*FF*cx;/* el corrimiento se apaga en la orilla y arriba, donde las hojas rompen la profundidad */
 vec2 b=p;float q=.2*prof(p)+.2*(prof(p+vec2(.012,0.))+prof(p-vec2(.012,0.))+prof(p+vec2(0.,.012))+prof(p-vec2(0.,.012)));b.x=p.x+bo*(min(q,.26)-1./zr)*mix(.35,1.,smoothstep(.25,.5,p.y));q=prof(b);
 float al=HC-(b.y-yh)/FF/q;float w=(1.-smoothstep(.12,.42,al))*smoothstep(.015,.05,b.y-yh);
 float ws=w;w*=1.-seco;/* sobre madera o tierra no hay reflejo ni espuma, solo sombra */
 vec4 k=texture2D(tW,s);float zw=HC*FF/max(b.y-yh,.004);vec2 wp=vec2(b.x*zw/FF,zw)+P.xy;
 vec2 rz=(vec2(vn(wp*vec2(2.2,.9)+T*.8),vn(wp*vec2(2.6,1.1)-T*.7+9.))-.5);
 vec2 dn=k.xy*w;vec3 c=lin(col(b+dn*vec2(.055,.075)));

 /* pueblo sin color: la foto pierde el color; la onda lo devuelve en metros reales, con la profundidad del video. Personajes y jade no pierden el suyo */
 if(gris>.001){float ds=length(vec2(b.x/FF,1.))/q+(vn(b*9.)-.5)*3.;float ap=gris*smoothstep(onda-1.5,onda+1.5,ds);float L=dot(c,vec3(.21,.72,.07));vec3 gr=vec3(L)*vec3(.93,.98,1.04)*.82+.004;c=mix(c,gr,ap);c+=vec3(1.,.72,.3)*exp(-pow((ds-onda)/1.1,2.))*gris*.22*step(.05,onda)*(.35+L*3.);}
 c*=1.-clamp(k.a,0.,.8)*ws*seco;
 if(w>.01){vec4 r=texture2D(tR,s+rz*vec2(.012,.022)*(3./zw+.3)+dn*.05);float fr=.86;c=mix(c,r.rgb*tono*.8,clamp(r.a,0.,1.)*fr*w);c*=1.-clamp(k.a,0.,.86)*w;
  float fo=clamp(k.b,0.,1.)*w;float fa=1.-exp(-fo*2.3);c=mix(c,mix(luz*.62+c*.5,luz*(.72+.7*fo),fa),fa*.93);}
 vec2 px1=.85/res;vec4 h=texture2D(tH,s)*.44+.14*(texture2D(tH,s+vec2(px1.x,0.))+texture2D(tH,s-vec2(px1.x,0.))+texture2D(tH,s+vec2(0.,px1.y))+texture2D(tH,s-vec2(0.,px1.y)));float d=texture2D(tHd,s).x;float zo=.5*90./(90.-d*(90.-.5));float qo=1./zo;
 if(h.a>.003||h.g>.003){float lj=max(0.,zo-8.);float oc=smoothstep(1.06+lj*.09,1.24+lj*.13,q/qo)*smoothstep(.02+lj*.05,.22+lj*.07,al)*step(d,.99999);if(d>.9999)oc=0.;float a=clamp(h.a,0.,1.),nb=1.-exp(-max(zo-6.,0.)*.013);vec3 hb=h.rgb*tono;hb=max(mix(vec3(dot(hb,vec3(.21,.72,.07))),hb,1.08),0.)+niebla*a*.035;vec3 hc=mix(hb,niebla*a,nb*step(d,.9999));c=c*(1.-a*(1.-oc))+hc*(1.-oc);}
 c=pow(max(c,0.),vec3(1./2.2));
 vec2 vv=s-.5;c*=1.-dot(vv,vv)*.42;c+=(h2(floor(gl_FragCoord.xy*.75)+fract(T*7.13)*61.)-.5)*.034*(1.-.4*c.g);
 c*=1.-osc;if(ver>.5&&ver<1.5)c=vec3(q*3.,w,0.);if(ver>1.5)c=vec3(k.b,k.a,w);gl_FragColor=vec4(c,1.);}`});
const FS=new T3.Mesh(new T3.PlaneGeometry(2,2),C),SF=new T3.Scene();FS.frustumCulled=false;SF.add(FS);const oc=new T3.Camera();

/* ---------- posición de la cámara del video y mundo fijo ---------- */
const at=(A,f)=>{f=cl(f,0,N-1);const i=Math.min(N-2,f|0);return A[i]+(A[i+1]-A[i])*(f-i)};let fr=0;
const pose=f=>({x:at(D.px,f),z:at(D.pz,f),a:at(D.pa,f)});
const aMundo=(p,x,z)=>{const c=Math.cos(p.a),s=Math.sin(p.a);return[p.x+c*x+s*z,p.z-s*x+c*z]},aCam=(p,X,Z)=>{const c=Math.cos(p.a),s=Math.sin(p.a),a=X-p.x,b=Z-p.z;return[c*a-s*b,s*a+c*b]};
function matriz(g,p){const c=Math.cos(p.a),s=Math.sin(p.a);/* mundo (X,y,-Z) a cámara (x,y,-z) */g.matrixAutoUpdate=false;g.matrix.set(c,0,s,-c*p.x+s*p.z, 0,1,0,0, -s,0,c,s*p.x+c*p.z, 0,0,0,1);g.matrixWorldNeedsUpdate=true}

/* ---------- Colmillín ---------- */
let nm=0;const gl=new T3.GLTFLoader();gl.setMeshoptDecoder(T3.MeshoptDecoder);const trae=u=>new Promise((o,e)=>gl.load(u,o,undefined,e));
const [gc,gt,gh,gg]=await Promise.all(['colmillin','tabla_jade','chatarra','guazalo'].map(n=>trae('m3d/ruta/'+n+'.glb').then(g=>{o.prog&&o.prog(.05*++nm);return g})));
const mate=(o,r)=>o.traverse(m=>{if(m.isMesh){m.frustumCulled=false;[].concat(m.material).forEach(k=>{if(k.map)k.map.anisotropy=4;if(r!=null)k.roughness=r})}});
const H=new T3.Group(),HI=new T3.Group();S.add(H);H.add(HI);HI.add(gc.scene);H.scale.setScalar(.76);mate(gc.scene);const tab=gt.scene;mate(tab,.35);gc.scene.getObjectByName('board').add(tab);
const mx=new T3.AnimationMixer(gc.scene),AC={};gc.animations.forEach(a=>{AC[a.name]=mx.clipAction(a)});['jump','land','take_off','fall_water','win'].forEach(n=>{AC[n].setLoop(T3.LoopOnce);AC[n].clampWhenFinished=true});let act=null;
/* personaje intercambiable: si o.heroe trae una secuencia fotorrealista, reemplaza al modelo; si falla, queda el modelo */
let foto=null;const ponHeroe=async u=>{try{const h=await import('./ruta3-heroe.js?v='+v).then(m=>m.creaHeroe(T3,u,v));foto&&(H.remove(foto.o),foto.suelta());foto=h;h.o.scale.setScalar(1/.76);H.add(h.o);HI.visible=false;return true}catch(e){console.warn('personaje',e);return false}};
const anim=(n,f=.25,v=1)=>{foto&&foto.anim(n);const a=AC[n];if(!a||act===a)return;a.reset().setEffectiveTimeScale(v).setEffectiveWeight(1).play();if(act)act.crossFadeTo(a,f);act=a};anim('surf_idle',0);
const CH=new T3.Group(),chI=gh.scene;mate(chI);S.add(CH);CH.add(chI);chI.getObjectByName('asiento').add(gg.scene);mate(gg.scene);const mc=new T3.AnimationMixer(chI),mg=new T3.AnimationMixer(gg.scene);mc.clipAction(gh.animations[0]).play();const gA=n=>mg.clipAction(gg.animations.find(a=>a.name===n));gA('drive').play();
/* luz verde que guía: va en la popa de la Chatarra */
const punto=(c,s,a)=>{const k=document.createElement('canvas');k.width=k.height=64;const x=k.getContext('2d'),g=x.createRadialGradient(32,32,0,32,32,32);g.addColorStop(0,c);g.addColorStop(a||.25,c.replace(/[\d.]+\)$/,'.3)'));g.addColorStop(.5,c.replace(/[\d.]+\)$/,'.07)'));g.addColorStop(1,c.replace(/[\d.]+\)$/,'0)'));x.fillStyle=g;x.fillRect(0,0,64,64);const t=new T3.CanvasTexture(k);t.colorSpace=T3.SRGBColorSpace;return new T3.Sprite(new T3.SpriteMaterial({map:t,blending:T3.CustomBlending,blendSrc:T3.SrcAlphaFactor,blendDst:T3.OneFactor,blendSrcAlpha:T3.ZeroFactor,blendDstAlpha:T3.OneFactor,depthWrite:false,transparent:true}))};
const faro=punto('rgba(110,255,150,1)',1,.12);faro.scale.setScalar(1.5);faro.position.set(0,2.45,.6);CH.add(faro);

/* ---------- agua: estela, sombra y olas en su propia pasada (normal xy, espuma, sombra) ---------- */
const ADD={transparent:true,depthTest:false,depthWrite:false,blending:T3.CustomBlending,blendSrc:T3.OneFactor,blendDst:T3.OneFactor,blendSrcAlpha:T3.OneFactor,blendDstAlpha:T3.OneFactor,side:T3.DoubleSide};
const espuma=await new T3.TextureLoader().loadAsync('img/ruta/real_espuma.webp');espuma.colorSpace=T3.NoColorSpace;espuma.wrapS=T3.ClampToEdgeWrapping;espuma.wrapT=T3.MirroredRepeatWrapping;espuma.anisotropy=4;
const NT=70;class Estela{constructor(anc,fu){this.p=[];this.anc=anc;this.g=new T3.BufferGeometry();this.a=new Float32Array(NT*2*3);this.b=new Float32Array(NT*2*4);this.c=new Float32Array(NT*2);this.lg=0;this.g.setAttribute('e',new T3.BufferAttribute(this.c,1).setUsage(T3.DynamicDrawUsage));this.g.setAttribute('position',new T3.BufferAttribute(this.a,3).setUsage(T3.DynamicDrawUsage));this.g.setAttribute('d',new T3.BufferAttribute(this.b,4).setUsage(T3.DynamicDrawUsage));const I=[];for(let i=0;i<NT-1;i++)I.push(i*2,i*2+1,i*2+2,i*2+1,i*2+3,i*2+2);this.g.setIndex(I);
 this.m=new T3.ShaderMaterial({...ADD,uniforms:{T:{value:0},fu:{value:fu},foto:{value:espuma}},vertexShader:'attribute vec4 d;attribute float e;varying float l;varying vec4 v;varying vec2 w;void main(){v=d;l=e;w=position.xz;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
 fragmentShader:`precision highp float;varying vec4 v;varying vec2 w;varying float l;uniform sampler2D foto;uniform float T,fu;${RU}void main(){float u=v.x,ed=v.y,k=min(v.z*fu,1.2),an=v.w,x=abs(u)*an;/* x: metros desde el centro */
  float vida=exp(-ed*.62);
  vec2 q=vec2(.5+x*sign(u)/(1.25+ed*1.15)*.62,0.);float a=texture2D(foto,vec2(q.x,l*.17),.9).r,b2=texture2D(foto,vec2(1.-q.x*.96,l*.263+.37),1.1).r,n=a;float t=max(a,b2*.8);
  float lad=(1.-smoothstep(.62,1.,abs(q.x-.5)*2.4))*smoothstep(0.,.16,ed+.05*n-.05*x);float um=.2+.42*(1.-exp(-ed*1.3))+.16*smoothstep(.2,1.,abs(q.x-.5)*2.4);float esp=smoothstep(um,um+.62,t+.3*exp(-ed*3.4)*exp(-pow(x/.42,2.)*2.))*lad*(.2+.8*vida)*(.38+.6*b2+.22*a);
  float bz=.3+ed*1.0,cr=exp(-pow((x-bz)/(.1+ed*.1),2.));esp=max(esp,cr*exp(-ed*1.0)*smoothstep(.1,.45,b2+a*.5));float cen=lad;
  float on=sin((x-ed*1.)*9.)*exp(-ed*.75)*smoothstep(an,an*.6,x)*.55+cr*1.2*exp(-ed*.7);
  gl_FragColor=vec4(sign(u)*on*k*.5,(n-.5)*cen*vida*k*1.6+on*k*.18,clamp(esp,0.,1.)*k,(cen*.22*vida+cr*.1)*k);}`});this.o=new T3.Mesh(this.g,this.m);this.o.frustumCulled=false;mundoW.add(this.o)}
 pon(X,Z,t,k,dir){const l=this.p[0];if(!l||Math.hypot(l.X-X,l.Z-Z)>.22||l.k!==k){if(l)this.lg+=Math.min(1,Math.hypot(l.X-X,l.Z-Z));this.p.unshift({X,Z,t,k,dir,lg:this.lg})}else if(this.p.length>1){l.X=X;l.Z=Z;l.t=t;l.dir=dir}if(this.p.length>NT)this.p.pop()}
 limpia(){this.p.length=0}
 act(t){this.m.uniforms.T.value=t;const n=this.p.length;for(let i=0;i<NT;i++){const q=this.p[Math.min(i,n-1)]||{X:0,Z:0,t:-99,k:0,dir:0},ed=t-q.t,an=(this.anc+ed*1.35),k=(i>=n-1||ed>3.2?0:q.k)*(1-ss(2.2,3.2,ed)),c=Math.cos(q.dir),s=Math.sin(q.dir);for(let j=0;j<2;j++){const u=j?1:-1,o=i*2+j;this.a[o*3]=q.X+c*an*u;this.a[o*3+1]=0;this.a[o*3+2]=-(q.Z-s*an*u);this.b[o*4]=u;this.b[o*4+1]=ed;this.b[o*4+2]=k;this.b[o*4+3]=an;this.c[o]=(q.lg||0)%2000}}this.g.attributes.e.needsUpdate=this.g.attributes.position.needsUpdate=this.g.attributes.d.needsUpdate=true}}
const es=new Estela(.36,1),ec=new Estela(1.15,.9);
const sm=new T3.ShaderMaterial({...ADD,uniforms:{k:{value:1},e:{value:1},T:{value:0}},vertexShader:'varying vec2 u;void main(){u=position.xy;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:`precision highp float;varying vec2 u;uniform float k,e,T;${RU}void main(){float r=length(u*vec2(1.,.52)),s=(exp(-r*r*5.5)*.6+exp(-dot(u*vec2(2.7,.82),u*vec2(2.7,.82)))*.7)*k,a=length(u*vec2(1.,.42)-vec2(0.,.05));float n=fb(u*5.+vec2(0.,T*7.));float f=exp(-pow((a-.34)/.13,2.))*smoothstep(.32,.62,n)*e;gl_FragColor=vec4(normalize(u+1e-4)*f*.3,f*.95,s);}`});
const som=new T3.Mesh(new T3.PlaneGeometry(4,5),sm);som.rotation.x=-Math.PI/2;som.position.y=.001;SW.add(som);const somC=new T3.Mesh(som.geometry,sm.clone());somC.rotation.x=-Math.PI/2;somC.scale.setScalar(1.9);SW.add(somC);
/* ondas en anillo de los chapuzones */
const an=[];for(let i=0;i<5;i++){const m=new T3.ShaderMaterial({...ADD,uniforms:{e:{value:9}},vertexShader:'varying vec2 u;void main(){u=position.xy;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:`precision highp float;varying vec2 u;uniform float e;${RU}void main(){float r=length(u),q=.3+e*1.5,g=exp(-pow((r-q)/(.12+e*.16),2.))*exp(-e*1.6);float n=fb(u*4.);gl_FragColor=vec4(normalize(u+1e-4)*g*sin((r-q)*14.)*1.1,g*smoothstep(.35,.65,n)*.9+exp(-r*r*2.5)*exp(-e*2.6)*smoothstep(.3,.6,n),g*.25);}`});const o=new T3.Mesh(new T3.PlaneGeometry(7,7),m);o.rotation.x=-Math.PI/2;o.e=9;mundoW.add(o);an.push(o)}let ia=0;const anillo=(X,Z,k)=>{const o=an[ia++%5];o.position.set(X,0,-Z);o.scale.setScalar(k);o.e=0};

/* ---------- gotas ---------- */
const NG=170,gm=(()=>{const c=document.createElement('canvas');c.width=128;c.height=64;const x=c.getContext('2d');let r=7;const al=()=>(r=(r*16807)%2147483647)/2147483647;for(let k=0;k<2;k++){for(let i=0;i<(k?46:10);i++){const a=al()*6.28,d=Math.pow(al(),.7)*(k?25:18),s=(k?.5+al()*1.7:2+al()*5)*(1-d/34);const X=32+64*k+Math.cos(a)*d,Y=32+Math.sin(a)*d,g=x.createRadialGradient(X,Y,0,X,Y,Math.max(.6,s)*1.5);g.addColorStop(0,'rgba(255,255,255,'+(k?.95:.5)+')');g.addColorStop(1,'rgba(255,255,255,0)');x.fillStyle=g;x.fillRect(X-12,Y-12,24,24)}}return new T3.CanvasTexture(c)})();
const gM=new T3.ShaderMaterial({transparent:true,depthWrite:false,uniforms:{m:{value:gm},c:{value:new T3.Color(1,1,1)}},vertexShader:'attribute vec4 a;varying vec2 u;varying float o;void main(){u=vec2((uv.x+a.z)*.5,uv.y);o=a.y;vec4 p=modelViewMatrix*instanceMatrix*vec4(0.,0.,0.,1.);float c=cos(a.w),s=sin(a.w);p.xy+=mat2(c,s,-s,c)*position.xy*a.x;gl_Position=projectionMatrix*p;}',fragmentShader:'varying vec2 u;varying float o;uniform sampler2D m;uniform vec3 c;void main(){float k=texture2D(m,u).a*o;gl_FragColor=vec4(c*k,k);}',blending:T3.CustomBlending,blendSrc:T3.OneFactor,blendDst:T3.OneMinusSrcAlphaFactor});
const gG=new T3.PlaneGeometry(1,1),gA4=new T3.InstancedBufferAttribute(new Float32Array(NG*4),4);gG.setAttribute('a',gA4);const gI=new T3.InstancedMesh(gG,gM,NG);gI.frustumCulled=false;S.add(gI);const go=Array.from({length:NG},()=>({v:0}));let ig=0;const _m=new T3.Matrix4();
const gota=(x,y,z,vx,vy,vz,s,v,k)=>{Object.assign(go[ig++%NG],{x,y,z,vx,vy,vz,s,v,v0:v,k:k?1:0,a:Math.random()*6.28})};
const rn=(a,b)=>a+Math.random()*(b-a);
function salpica(x,z,n,f){for(let i=0;i<n;i++){const a=rn(0,6.28),r=rn(.1,.5);gota(x+Math.cos(a)*r,.05,z+Math.sin(a)*r,Math.cos(a)*rn(.3,1.6)*f,rn(1.2,4.2)*f,Math.sin(a)*rn(.3,1.2)*f,rn(.18,.55)*f,rn(.5,1),i%3)}}

const _lh=new T3.Color();const p0={x:0,z:6.4,y:0,vx:0,vz:0,vy:0,inc:0,cab:0};let an_=1,al_=1,cxs=0,pan=0,rol=0,trem=0,velo=0,T=0,_tw=0,_tl=0;const chm={x:0,z:15.5},mR=mg;const tw=()=>_tw;
const xm=z=>Math.min(WV*.5-.035,Math.abs(an_)*.5+Math.max(0,WV*.5-an_*.5))*z/FF-.45;
function mide(){let w=host.clientWidth||innerWidth,h=host.clientHeight||innerHeight;/* pantallas un poco más anchas que la foto: se agranda y se recorta arriba; las muy anchas llevan márgenes */const h0=h,w0=w;if(w/h>WV){if(w/h<WV*1.2)h=Math.ceil(w/WV);else w=Math.round(h*WV)}Object.assign(J.style,{margin:'0',right:'auto',bottom:'auto',width:w+'px',height:h+'px',left:(w0-w)/2+'px',top:-(h-h0)*.65+'px'});an_=w/h;const pr=Math.min(devicePixelRatio||1,Math.max(1,1000/h*[.75,1.1,1.35][q]));R.setPixelRatio(1);const W=Math.round(w*pr),Hh=Math.round(h*pr);R.setSize(W,Hh,false);rts(W,Hh);C.uniforms.res.value.set(W,Hh)}
let _kl=1;const _lz={},_c=new T3.Color();/* la luz cambia en medio segundo, también al pasar de un tramo a otro */const luz=(j,t)=>{const L=D.luz,u=cl(t*L.hz,0,L.n-1.001),i=u|0,k=u-i,A=L[j];_c.setRGB(lerp(A[i][0],A[i+1][0],k),lerp(A[i][1],A[i+1][1],k),lerp(A[i][2],A[i+1][2],k));const k0=_lz[j];return k0?k0.lerp(_c,_kl):(_lz[j]=_c.clone())};
function pinta(){R.setClearColor(0,0);
 R.setRenderTarget(tW);R.clear();R.render(SW,cam);
 gI.visible=false;S.scale.y=-1;S.updateMatrixWorld();R.setRenderTarget(tR);R.clear();R.render(S,cam);S.scale.y=1;gI.visible=true;S.updateMatrixWorld();
 R.setRenderTarget(tH);R.clear();R.render(S,cam);R.setRenderTarget(null);C.uniforms.tH.value=tH.texture;C.uniforms.tHd.value=tH.depthTexture;C.uniforms.tR.value=tR.texture;C.uniforms.tW.value=tW.texture;R.render(SF,oc)}
/* ---------- video ---------- */
const crea=()=>{const v=document.createElement('video');v.muted=v.defaultMuted=true;v.playsInline=true;v.setAttribute('playsinline','');v.setAttribute('muted','');v.preload='auto';v.disablePictureInPicture=true;v.disableRemotePlayback=true;v.style.cssText='position:absolute;width:2px;height:2px;opacity:.01;pointer-events:none;left:0;top:0';J.prepend(v);v.vf=0;if(v.requestVideoFrameCallback){const f=(n,m)=>{v.vf=m.mediaTime;v.nf=(v.nf||0)+1;v.requestVideoFrameCallback(f)};v.requestVideoFrameCallback(f)}return v};
const listo=async(x,i,t)=>{const v=x.V[i],a=performance.now();if(Math.abs(v.currentTime-t)>.005){v.currentTime=t;await Promise.race([espera(v,'seeked'),new Promise(r=>setTimeout(r,2500))])}v.li=t;v.vf=t;x.tx[i].needsUpdate=true;M.salto.push(Math.round(performance.now()-a))};
/* datos de todos los tramos al abrir (son livianos); los videos bajan de a uno. Se guarda el archivo y solo se abren copias
   del tramo en uso y del que sigue, para no llenar el decodificador del teléfono */
const datos={};function info(id){return datos[id]||(datos[id]=(async()=>{const I=(o.indice||[]).find(t=>t.id===id)||{},d=await fetch(I.json+'?v='+v).then(r=>r.ok?r.json():Promise.reject(new Error('datos '+id)));d.id=id;d.peso=I.peso||{};d.GA=bits(d.agua);d.GV=bits(d.vuelo);if(!d.fps)d.fps=24;return d})())}
let vivo=false;
async function copia(x){const v=crea(),t=new T3.VideoTexture(v);t.colorSpace=T3.NoColorSpace;t.generateMipmaps=false;t.minFilter=t.magFilter=T3.LinearFilter;const i=x.V.push(v)-1;x.tx.push(t);v.src=x.url;v.load();if(v.readyState<2)await Promise.race([espera(v,'loadeddata'),new Promise((r,n)=>setTimeout(()=>v.readyState?r():n(new Error('video')),9000))]);await listo(x,i,0);return x}
const abre=(x,n)=>{x.V=x.V||[];x.tx=x.tx||[];const L=[];while(x.V.length<n)L.push(copia(x));x.ab=Promise.all([x.ab,...L]).then(()=>x);return x.ab};
const cierra=x=>{(x.V||[]).forEach(v=>{v.pause();v.removeAttribute('src');v.load();v.remove()});(x.tx||[]).forEach(t=>t.dispose());x.V=x.tx=x.ab=null};
const bota=x=>{cierra(x);x.url&&URL.revokeObjectURL(x.url);x.url=null;x.nuevo&&bota(x.nuevo);x.nuevo=null};
const deTramo=async(id,c,D,prog)=>{const b=await baja(D.video[c]+'?v='+v,prog);if(!b||muerto)return null;M.mb+=b.size/1e6;return {id,D,cal:c,url:URL.createObjectURL(b),tam:b.size}};
/* el primero: el peso liviano, para entrar pronto, y el fino aparte para la próxima carrera. Los demás (seg = segundos que faltan): el fino si alcanza a bajar */
function prepara(id,prog,seg){if(TR[id]&&TR[id].ok)return TR[id].ok.then(x=>x.V?x.ab:abre(x,1));const x=TR[id]={id};x.ok=(async()=>{const D=x.D=await info(id),t0=performance.now(),pa=D.peso.a||1e7,c=o.cal||(seg&&cal==='a'&&M.vel&&pa/M.vel<seg*.55?'a':'b'),y=await deTramo(id,c,D,c=>{prog&&prog(c)});if(!y)return x;const dt=performance.now()-t0;M.vel=dt>250?y.tam/dt*1e3:Math.max(M.vel||0,4e6);Object.assign(x,y);await abre(x,seg?1:2);
 if(!o.cal&&!seg&&cal==='a'&&pa/M.vel<45)x.fino=deTramo(id,'a',D,()=>!muerto).then(async y=>{if(!y)return;if(TR[id]!==x){bota(y);return}x.nuevo=y}).catch(()=>{});return x})();x.ok.catch(()=>{if(TR[id]===x)delete TR[id]});return x.ok}
/* cambia al video fino si ya está; solo entre carreras */
async function mejora(id){const x=TR[id],y=x&&x.nuevo;if(!y)return;x.nuevo=null;await abre(y,2);if(muerto||TR[id]!==x){bota(y);return}y.ok=Promise.resolve(y);TR[id]=y;if(X===x)entra(id,0);bota(x)}
/* deja abiertas solo las copias de los tramos que se usan */
function solo(ids){for(const k in TR)if(TR[k]!==X&&!ids.includes(k)&&TR[k].V&&TR[k].url)cierra(TR[k])}
/* con el primer toque (y en iPhone con cada toque) se despiertan las copias que nunca han corrido */
const iOS=/iP(hone|ad|od)/.test(navigator.userAgent)||(/Mac/.test(navigator.platform||'')&&navigator.maxTouchPoints>1);let tocado=false;
function destraba(){if(tocado&&!iOS)return;tocado=true;for(const k in TR){const x=TR[k];(x.V||[]).forEach((v,i)=>{if(v.desp||v===(X&&X.V&&X.V[va]))return;v.desp=1;const t=v.li||0,p=v.play();p&&p.then(()=>{if(X===x&&X.V[va]===v)return;v.pause();if(Math.abs(v.currentTime-t)>.01){v.li=null;listo(x,i,t)}}).catch(()=>{v.desp=0})})}}
function suelta(id){const x=TR[id];if(!x||x===X)return;delete TR[id];bota(x)}
/* cambia de tramo sin cortar: el último cuadro de uno es el primero del otro; la estela pasa al mundo nuevo */
const pasaMundo=(P0,P1)=>{for(const e of[es,ec])for(const q of e.p){const[a,b]=aCam(P0,q.X,q.Z),[c,d]=aMundo(P1,a,b);q.X=c;q.Z=d;q.dir+=P1.a-P0.a}an.forEach(o=>{const[a,b]=aCam(P0,o.position.x,-o.position.z),[c,d]=aMundo(P1,a,b);o.position.set(c,0,-d)})};
function entra(id,t){const x=TR[id];if(!x||!x.V||!x.V[0]||x.V[0].readyState<2)return false;const y=X,P0=D&&y!==x?pose(fr):null;X=x;D=x.D;N=D.n;FPS=D.fps;WV=D.W/D.Hp;FF=D.f/D.Hp;va=0;M.cal=x.cal;const U=C.uniforms;U.WV.value=WV;U.FF.value=FF;U.VC.value=D.vc;U.PU.value=D.pu;U.PV.value=D.pv;U.tV.value=x.tx[0];x.tx[0].needsUpdate=true;x.V[0].li=null;fr=(t||0)*FPS;HC=D.Hz?at(D.Hz,fr):D.H;if(y&&y!==x){(y.V||[]).forEach(v=>v.pause());if(P0)pasaMundo(P0,pose(fr))}else if(!y)mide();return true}
/* tramo en círculo: el último cuadro empalma con el primero y entra la copia que esperaba en 0 */
function lazo(){if(!X.V[va^1])return false;const P0=pose(fr),i0=va;va^=1;const v=vid();if(v.li!==0)v.currentTime=0;v.vf=0;v.playbackRate=X.V[i0].playbackRate;X.tx[va].needsUpdate=true;C.uniforms.tV.value=X.tx[va];X.V[i0].pause();v.li=null;fr=0;pasaMundo(P0,pose(0));listo(X,i0,0);toca();return true}
const vid=()=>X.V[va],ahora=()=>{const v=vid();return o.manual||!v.requestVideoFrameCallback?v.currentTime:v.vf};
const toca=()=>{if(o.manual)return;const p=vid().play();p&&p.catch(()=>{})};
/* salto al instante: entra la copia que ya esperaba en t; la que corría se va a esperar al mismo punto */
function vuelve(t){const v0=vid(),i0=va;es.limpia();ec.limpia();velo=1;trem=0;if(!X.V[1]){v0.pause();listo(X,0,t);guarda(t);return}va^=1;const v=vid();if(v.li!==t){v.currentTime=t}v.vf=t;X.tx[va].needsUpdate=true;C.uniforms.tV.value=X.tx[va];v0.pause();v.playbackRate=1;v.li=null;listo(X,i0,t)}
const guarda=t=>{const x=X;if(!vid())return;x.gu=t;if(!x.V[1]){abre(x,2).then(()=>{if(X===x&&x.V&&x.V[va^1]&&x.V[va^1].li!==x.gu)listo(x,va^1,x.gu)}).catch(()=>{});return}if(x.V[va^1].li!==t)listo(x,va^1,t)},preparado=t=>{const v=X.V[va^1];return !!v&&v.li===t&&!v.seeking&&v.readyState>1};
/* un cuadro: e={est:'juega'|'cae'|'menu'|'fin', p, rival:{x,z,ver,giro}, co, onda, vel} */
function dibuja(dt,e){T+=dt;const t=ahora();{let d=t-_tl;if(d<0||d>.5)d=0;_tl=t;_tw+=d}fr=t*FPS;HC=D.Hz?at(D.Hz,fr):D.H;C.uniforms.HC.value=HC;_kl=1-Math.exp(-dt*8);const P=pose(fr),U=C.uniforms,c0=luz('lados',t),br0=.21*c0.r+.72*c0.g+.07*c0.b,p=e.p||p0,vel=e.vel||1;velo=Math.max(0,velo-dt*4.5);U.osc.value=Math.max(velo*.3,e.osc||0);U.gris.value=e.co==null?0:1-e.co;U.onda.value=e.onda||0;U.seco.value=e.seco||0;const mojado=(e.seco||0)<.5;
 /* cámara: sigue un poco a Colmillín */
 cxs=lerp(cxs,p.x*.14,1-Math.exp(-dt*3.2));const mg=Math.max(0,WV-an_)*.5;pan=lerp(pan,cl(p.x*FF/p.z*.55,-mg,mg),1-Math.exp(-dt*3));rol=lerp(rol,cl(-p.vx*.0045,-.018,.018),1-Math.exp(-dt*4));trem=Math.max(0,trem-dt*2.2);
 const tb=trem*trem*.006,yh=at(D.yh,fr);e.trem=trem;const ox=-pan+Math.sin(T*61)*tb,oy=Math.cos(T*53)*tb;R.domElement.style.transform=`rotate(${rol.toFixed(4)}rad) scale(${(1.004+Math.abs(rol)*1.15).toFixed(4)}) translateY(${(oy*100).toFixed(2)}%)`;
 cam.position.set(cxs,HC,0);cam.updateMatrixWorld();const E=cam.projectionMatrix.elements,n=.5,f=90,zr=6.5;const offx=(ox+FF*cxs/zr)*2/an_;E.fill(0);E[0]=2*FF/an_;E[5]=2*FF;E[8]=-offx;E[9]=-(1-2*yh);E[10]=-(f+n)/(f-n);E[11]=-1;E[14]=-2*f*n/(f-n);cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
 U.o.value.set(ox,0);U.cx.value=cxs;U.yh.value=yh;U.an.value=an_;U.T.value=T%50;U.P.value.set(P.x%500,P.z%500,0,0);
 /* luz del lugar, sacada del propio video */
 const cie=luz('cielo',t).clone(),sue=luz('suelo',t).clone(),fon=luz('fondo',t).clone(),la=luz('lados',t).clone();const br=.2126*cie.r+.7152*cie.g+.0722*cie.b;const osq=1-ss(.02,.17,br0);/* en lo oscuro, luz de relleno y contraluz para que el personaje se lea */hemi.color.copy(cie).lerp(la,.35).multiplyScalar(2.9).addScalar(.055+.15*osq);hemi.groundColor.copy(sue).multiplyScalar(2.2).addScalar(.015);hemi.intensity=1.15;sol.color.copy(cie).multiplyScalar(3.2);sol.intensity=1;contra.color.copy(fon).multiplyScalar(4.5).addScalar(.5*osq);contra.intensity=1;S.environmentIntensity=.12+br*.75;U.niebla.value.copy(fon).multiplyScalar(.75);const es_=cie.clone().lerp(fon,.4).multiplyScalar(1.5).addScalar(.05);U.luz.value.copy(es_).lerp(new T3.Color(1,1,1).multiplyScalar(es_.r*.33+es_.g*.34+es_.b*.33),.6);gM.uniforms.c.value.copy(es_).multiplyScalar(1.1);
 {const m=la.clone().multiplyScalar(.45).add(cie.clone().multiplyScalar(.3)).add(sue.clone().multiplyScalar(.25)),l=.21*m.r+.72*m.g+.07*m.b+1e-4;m.multiplyScalar(1/l);U.tono.value.setRGB(lerp(1,m.r,.38),lerp(1,m.g,.38),lerp(1,m.b,.38)).multiplyScalar(1.24+1.05*osq)}
 /* héroe */
 const ol=p.y>.03?0:Math.sin(T*3.1)*.022+Math.sin(T*5.3+1)*.012;H.position.set(p.x,p.y+ol,-p.z);p.inc=lerp(p.inc,cl(-p.vx*.105,-.5,.5),1-Math.exp(-dt*9));p.cab=lerp(p.cab,cl(-p.vx*.1,-.42,.42),1-Math.exp(-dt*7));HI.rotation.set(p.y>.03?cl(p.vy*.05,-.16,.2):.03+Math.sin(T*3.1+.8)*.018,p.cab-Math.atan2(p.x,p.z)*.55,p.inc+(e.giro||0));
 if(e.est==='juega'&&p.y<=.03&&(act===AC.surf_idle||act===AC.surf_left||act===AC.surf_right))anim(p.vx<-1.1?'surf_left':p.vx>1.1?'surf_right':'surf_idle',.22);
 if(foto){foto.o.rotation.z=p.inc*.25+(e.giro||0);foto.dibuja(dt,p.inc,_lh.copy(hemi.color).multiplyScalar(.62).addScalar(.06))}else mx.update(dt);H.visible=e.est!=='menu'||!!e.heroe;
 /* la Chatarra de Don Guazalo adelante */
 chm.x=e.rival.x;chm.z=e.rival.z;CH.position.set(chm.x,Math.sin(T*2.6)*.05-.08+(e.rival.y||0),-chm.z);CH.rotation.set(Math.sin(T*2.1)*.02,e.rival.giro||0,Math.sin(T*1.7)*.035);CH.visible=!!e.rival.ver;mc.update(dt);mR.update(dt);faro.material.opacity=.7+.25*Math.sin(T*5);
 matriz(mundo,P);matriz(mundoW,P);
 {const[X,Z]=aMundo(P,p.x,p.z-.7);es.pon(X,Z,tw(),e.est==='juega'&&p.y<=.03&&mojado?.75+vel*.25:0,P.a+Math.atan2(p.vx,8));const[a,b]=aMundo(P,chm.x,chm.z-1.6);ec.pon(a,b,tw(),e.rival.ver?1:0,P.a)}es.act(tw());ec.act(tw());
 som.position.set(p.x,.001,-p.z);const ks=1/(1+p.y*1.1);som.scale.setScalar(.5*(1+p.y*.35));sm.uniforms.k.value=ks*(e.est==='cae'?0:1);sm.uniforms.e.value=e.est==='juega'&&p.y<=.03&&mojado?.8+Math.abs(p.vx)*.12:0;sm.uniforms.T.value=T%20;somC.position.set(chm.x,.001,-chm.z);somC.material.uniforms.e.value=.8;somC.material.uniforms.T.value=T%20;somC.visible=CH.visible;an.forEach(o=>{o.e+=dt;o.visible=o.e<2.2;o.material.uniforms.e.value=o.e});
 /* gotas: rocío de la tabla */
 if(mojado&&e.est==='juega'&&p.y<=.03&&Math.random()<dt*(16+Math.abs(p.vx)*13)){const l=Math.abs(p.vx)>.8?Math.sign(p.vx):Math.random()<.5?1:-1;gota(p.x-l*.05+l*.28,.05,p.z+rn(-.8,.7),l*rn(.6,1.7)+p.vx*.35,rn(.7,1.9)*(1+Math.abs(p.vx)*.12),-rn(1,3),rn(.13,.36),rn(.3,.6),Math.random()<.7)}
 go.forEach((g,i)=>{if(g.v>0){g.v-=dt;g.vy-=9.8*dt;g.x+=g.vx*dt;g.y+=g.vy*dt;g.z+=(g.vz-(g.y>.02?1.2:5))*dt;if(g.y<0){g.y=0;g.vy=0;g.vx*=.8}g.s*=1+dt*1.3}gA4.setXYZW(i,g.s||0,g.v>0?Math.min(1,g.v/g.v0*1.7)*.85:0,g.k||0,g.a||0);_m.makeTranslation(g.x||0,g.y||0,-(g.z||5));gI.setMatrixAt(i,_m)});gA4.needsUpdate=true;gI.instanceMatrix.needsUpdate=true;
 pinta()}
const alto=()=>{q=Math.max(0,q-1);mide()};addEventListener('resize',mide);
function para(){muerto=true;removeEventListener('resize',mide);const y=X;X=null;for(const k in TR){const x=TR[k];suelta(k)}S.traverse(m=>{if(m.isMesh||m.isSprite){m.geometry&&m.geometry.dispose&&m.geometry.dispose();[].concat(m.material||[]).forEach(k=>{for(const n in k)if(k[n]&&k[n].isTexture)k[n].dispose();k.dispose&&k.dispose()})}});SW.traverse(m=>{if(m.isMesh){m.geometry.dispose();m.material.dispose()}});[tH,tR,tW].forEach(t=>t&&t.dispose());foto&&foto.suelta();C.dispose();espuma.dispose();R.dispose();R.forceContextLoss();J.remove()}
if(o.heroe)await ponHeroe(o.heroe);
return {ponHeroe,info,solo,lazo,abre,destraba,glb:trae,limpia(){es.limpia();ec.limpia();velo=1},get HC(){return HC},get X(){return X},cv:R.domElement,J,R,S,SW,mundo,mundoW,ADD,RU,H,CH,chI,gg,M,TR,prepara,mejora,suelta,entra,vuelve,guarda,preparado,ahora,vid,toca,agua,aire,aMundo,aCam,pose:t=>pose(t*FPS),xm,mide,salpica,anillo,gota,anim,dibuja,para,punto,faro,baja:alto,get D(){return D},get FF(){return FF},get q(){return q},set trem(v){trem=Math.max(trem,v)},get act(){return act},AC}}
