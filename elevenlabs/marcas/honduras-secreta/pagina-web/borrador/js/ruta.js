/* Honduras Secreta · «Colmillín: Ruta Catracha» (juego 3D por capítulos + modo infinito).
   Este módulo se descarga SOLO al abrir el juego (lo llama js/juegos.js).
   Dibujo: three.js local (js/vendor) + sombreadores propios. Cada capítulo es un archivo de datos aparte (js/ruta-cap1.js):
   lugares, obstáculos, misiones, momentos y escenas. Para publicar otro: su archivo + una línea en CAPS (aquí abajo).
   Estrellas, tokens, récords y boleto dorado los decide el servidor (ruta_* y game_*); aquí solo se juega. */
import * as T3 from './vendor/three-r188.min.js';
const VER='1',IMG='img/ruta/',SND='snd/ruta/',VID='vid/ruta/';
const CAPS=[{n:1,es:'La noche que se rompió el cielo',en:'The Night the Sky Broke',pl:['Roatán → La Mosquitia','Roatán → La Mosquitia'],mod:'./ruta-cap1.js?v='+VER},
 {n:2,es:'Pico Bonito',en:'Pico Bonito'},{n:3,es:'Copán',en:'Copán'},{n:4,es:'Lago de Yojoa',en:'Lake Yojoa'},{n:5,es:'Tegucigalpa',en:'Tegucigalpa'},{n:6,es:'Isla del Tigre',en:'Tiger Island'}];
const clamp=(v,a,b)=>v<a?a:v>b?b:v,lerp=(a,b,t)=>a+(b-a)*t,rnd=(a,b)=>a+Math.random()*(b-a),pick=a=>a[Math.floor(Math.random()*a.length)];
const damp=(a,b,l,dt)=>lerp(a,b,1-Math.exp(-l*dt)),sstep=(a,b,x)=>{x=clamp((x-a)/(b-a),0,1);return x*x*(3-2*x)};
const LW=1.55,NCOIN=90,NDYN=70,NPER=46,NFX=170;

export function supported(){try{const c=document.createElement('canvas');const g=c.getContext('webgl2');if(!g)return false;const e=g.getExtension('WEBGL_lose_context');e&&e.loseContext();return true}catch(e){return false}}

/* ================= sombreadores ================= */
const COMMON=`
uniform float uDist,uTime,uWhite,uFogN,uMist;uniform vec2 uBend;uniform vec3 uFog,uFogHi,uTint,uCam;uniform vec2 uCS;
vec3 bend(vec3 p){float k=p.z*p.z*step(p.z,0.);p.x+=uBend.x*k;p.y+=uBend.y*k;return p;}
vec3 grade(vec3 c){float l=dot(c,vec3(.3,.59,.11));c=mix(vec3(l),c,uCS.y);c=(c-.5)*uCS.x+.5;return max(c*uTint,0.);}
vec3 fogit(vec3 c,vec3 w,float d){float f=1.-exp(-pow(d*uFogN,1.6));float h=clamp(w.y*.05,0.,1.);
 f=max(f,uMist*exp(-max(w.y,0.)*.32)*smoothstep(8.,70.,d));vec3 g=mix(uFog,uFogHi,h);c=mix(c,g,clamp(f,0.,1.));return mix(c,vec3(1.,.995,.98),uWhite);}`;
const QV=`
attribute vec3 iP;attribute vec2 iS;attribute vec4 iUV;attribute vec4 iM;
uniform float uMir,uL,uSway;varying vec2 vU;varying vec3 vW;varying float vD,vT,vA;varying vec2 vL;
${COMMON}
void main(){vec2 q=position.xy;vL=vec2(q.x+.5,q.y);vU=iUV.xy+vec2(q.x+.5,q.y)*iUV.zw;vec3 p;
#ifdef SCN
 float z=-(mod(iP.z-uDist,uL)-14.);float sw=sin(uTime*1.25+iP.z*.7+q.y*1.6)*iM.x*q.y*q.y*iS.y*.035;
 if(iM.z<.5)p=vec3(iP.x+q.x*iS.x+sw,iP.y+q.y*iS.y,z);else p=vec3(iP.x,iP.y+q.y*iS.y,z+q.x*iS.x);
 vT=iM.y;vA=1.;
#else
 float c=cos(iM.x),s=sin(iM.x);vec2 o=vec2(q.x*iS.x+iM.w*q.y*iS.y,q.y*iS.y);
 #ifdef CENTER
 o.y-=iS.y*.5;
 #endif
 p=vec3(iP.x+o.x*c-o.y*s,iP.y+o.x*s+o.y*c,iP.z);vT=iM.y;vA=iM.z;
#endif
 p.y*=uMir;vW=p;vec3 b=bend(p);vec4 v=viewMatrix*vec4(b,1.);vD=-v.z;gl_Position=projectionMatrix*v;}`;
const QF=`
uniform sampler2D uMap;uniform float uMir,uCut,uAO;varying vec2 vU;varying vec3 vW;varying float vD,vT,vA;varying vec2 vL;
${COMMON}
void main(){vec2 u=vU;
#ifdef MIRROR
 u.x+=sin(vW.y*5.+uTime*2.6+vW.x*2.)*.0035+sin(vW.y*13.-uTime*3.7)*.0018;
#endif
 vec4 t=texture2D(uMap,u);
#ifdef SCN
 if(vD<1.2)discard;
#endif
#ifdef SOFT
 float a=t.a*vA;if(a<.01)discard;vec3 c=t.rgb*vT;
 #ifdef ADD
 float hu=floor(vT/10.);vec3 tc=hu<.5?vec3(1.):hu<1.5?vec3(1.,.78,.25):hu<2.5?vec3(1.,.30,.34):hu<3.5?vec3(.35,1.,.55):hu<4.5?vec3(.40,.66,1.):vec3(.86,.45,1.);vec3 bs=hu<.5?t.rgb:mix(vec3(max(t.r,max(t.g,t.b))),t.rgb,.25);c=bs*tc*(vT-hu*10.)*a*(1.-uWhite);gl_FragColor=vec4(c,a);return;
 #endif
 c=mix(c,vec3(1.,.995,.98),uWhite);gl_FragColor=vec4(c,a);
#else
 float w=max(fwidth(t.a),.0001);float a=clamp((t.a-uCut)/w+.5,0.,1.)*vA;if(a<.05)discard;
 vec3 c=grade(t.rgb*vT);
 #ifdef SCN
 c*=mix(uAO,1.,smoothstep(0.,.32,vL.y));
 #endif
 #ifdef MIRROR
 c=fogit(c*.62,vW,vD);gl_FragColor=vec4(c,a*.62*exp(vW.y*.1)*(1.-uWhite));
 #else
 c=fogit(c,vW,vD);gl_FragColor=vec4(c,a);
 #endif
#endif
}`;
const GV=`
attribute float aT;uniform float uSide,uHalf,uAmp,uH0,uH1,uHill;varying vec3 vW;varying float vD,vS,vH,vE;
${COMMON}
float wob(float s){return sin(s*.21)+.5*sin(s*.53+1.3+uSide)+.28*sin(s*1.37+uSide*2.);}
void main(){float z=position.z,s=uDist-z;float t=aT;float n=wob(s)*uAmp;
 float h=mix(uH0,uH1,smoothstep(0.,1.1,t))+uHill*smoothstep(1.,14.,t)+(sin(s*.37+t)*.12+sin(s*.9+t*2.)*.06)*smoothstep(.6,3.,t)*min(1.,uH1+.4);
 vec3 p=vec3(uSide*(uHalf+n+t),h,z);vW=p;vS=s;vH=h;vE=t;vec4 v=viewMatrix*vec4(bend(p),1.);vD=-v.z;gl_Position=projectionMatrix*v;}`;
const GF=`
uniform sampler2D uMap;uniform float uScale,uVert,uH0,uWet;varying vec3 vW;varying float vD,vS,vH,vE;
${COMMON}
void main(){vec2 u=vec2(mix(vW.x,vH,uVert),vS)*uScale;vec3 c=texture2D(uMap,u.yx).rgb;vec3 c2=texture2D(uMap,u.yx*.27+.3).rgb;c=mix(c,c*(.55+c2*1.1),.6);
 c*=mix(.42,1.,smoothstep(0.,uWet,vE));c=grade(c);gl_FragColor=vec4(fogit(c,vW,vD),1.);}`;
const RV=`varying vec3 vW;varying float vD,vS;
${COMMON}
void main(){vec3 p=position;vW=p;vS=uDist-p.z;vec4 v=viewMatrix*vec4(bend(p),1.);vD=-v.z;gl_Position=projectionMatrix*v;}`;
const RF=`
uniform sampler2D uMap,uMap2;uniform float uScale,uHalf,uLine;varying vec3 vW;varying float vD,vS;
${COMMON}
void main(){vec2 u=vec2(vS,vW.x)*uScale;vec3 c=texture2D(uMap,u).rgb;vec3 c2=texture2D(uMap,u*.23+.4).rgb;c=mix(c,c*(.6+c2*1.),.5);
 float e=abs(vW.x)/uHalf;c*=mix(1.,.55,smoothstep(.72,1.,e));c*=1.+.1*smoothstep(.5,.0,e);
 c=grade(c);gl_FragColor=vec4(fogit(c,vW,vD),1.);}`;
const WF=`
uniform sampler2D uN,uSky;uniform vec3 uDeep,uShal,uSun;uniform vec4 uSkyR;uniform float uHalf,uAmp,uFlow,uFoam,uRef,uSpark,uCaus,uLvl,uShore;uniform vec4 uBoat;varying vec3 vW;varying float vD,vS;
${COMMON}
float wob(float s,float d){return sin(s*.21)+.5*sin(s*.53+1.3+d)+.28*sin(s*1.37+d*2.);}
void main(){vec2 p=vec2(vW.x,vS);float t=uTime;
 vec3 a=texture2D(uN,p*.055+vec2(t*.012,-t*uFlow*.05)).rgb,b=texture2D(uN,p*vec2(.17,.13)+vec2(-t*.02,-t*uFlow*.11)).rgb,d=texture2D(uN,p*vec2(.5,.36)+vec2(t*.03,-t*uFlow*.21)).rgb;
 vec2 n=((a.xy-.5)*1.1+(b.xy-.5)*.9+(d.xy-.5)*.55*exp(-vD*.03));
 vec3 q=bend(vW);vec3 e=normalize(q-uCam);vec3 r=normalize(vec3(e.x+n.x*uRef*.8,-e.y+abs(n.y)*uRef*.5,e.z));
 vec2 sk=(r.xy*(300./max(.15,-r.z)));vec2 su=vec2((sk.x-uSkyR.x)/uSkyR.z+.5,.5+(sk.y-uSkyR.y)/uSkyR.w);
 vec3 sky=texture2D(uSky,clamp(su,vec2(-3.,.505),vec2(3.,.995))).rgb;
 float fr=mix(.22,1.,pow(1.-clamp(-e.y+n.y*.25,0.,1.),2.6));
 float sh=smoothstep(-.1,.5,(a.z-.5)*1.6+(texture2D(uN,p*.016).z-.5)*2.2);vec3 base=mix(uDeep,uShal,sh);
 float ca=pow(clamp(1.-abs(b.z-d.z)*2.6,0.,1.),4.);base+=ca*.42*uCaus*uShal*exp(-vD*.04);
 vec3 c=mix(base,sky,fr*.9);
 float gl=pow(clamp(b.z*.6+d.z*.62-.08,0.,1.),18.);c+=uSun*gl*uSpark*(.35+fr);
 float ed=min(uHalf+uAmp*wob(vS,-1.)+vW.x,uHalf+uAmp*wob(vS,1.)-vW.x);
 float fm=uFoam*smoothstep(1.1,.0,ed+(b.z-.5)*2.4)*smoothstep(.35,.62,d.z+.12*sin(t*1.5+vS));
 if(uShore>0.){float es=vW.x-uShore-.35*wob(vS,0.);float br=.9+.8*sin(t*.7+vS*.05);fm=.95*smoothstep(1.,.0,abs(es-br))*smoothstep(.3,.6,d.z+.1)+.8*smoothstep(.35,0.,es);fm+=.8*smoothstep(.9,.0,abs(es-br-4.5-1.5*sin(t*.4)))*smoothstep(.45,.7,d.z);}
 if(uBoat.w>0.){float bz=vW.z-uBoat.y;float dx=abs(vW.x-uBoat.x);float w=.34+max(bz,0.)*.30;float v=smoothstep(.34,.0,abs(dx-w))*smoothstep(-.9,.3,bz)*exp(-max(bz,0.)*.16);
  float in_=smoothstep(w,.0,dx)*smoothstep(-.2,.8,bz)*exp(-max(bz,0.)*.35);fm+=uBoat.w*(v*.72*smoothstep(.3,.7,d.z+.25)+in_*.55*smoothstep(.42,.75,d.z+.15));}
 c=mix(c,vec3(.93,.96,.95),clamp(fm,0.,.92));c=grade(c);gl_FragColor=vec4(fogit(c,vec3(vW.x,vW.y-uLvl,vW.z),vD),1.);}`;
const CV=`
attribute vec3 iP;attribute float iA;varying vec3 vN;varying vec3 vW;varying vec2 vUv2;varying float vD,vC;
${COMMON}
void main(){float a=uTime*3.4+iA;float c=cos(a),s=sin(a);vec3 p=position;vec3 n=normal;p=vec3(p.x*c+p.z*s,p.y,-p.x*s+p.z*c);n=vec3(n.x*c+n.z*s,n.y,-n.x*s+n.z*c);
 vC=abs(normal.z);vUv2=position.xy/.72+.5;vN=n;p+=iP;vW=p;vec4 v=viewMatrix*vec4(bend(p),1.);vD=-v.z;gl_Position=projectionMatrix*v;}`;
const CF=`
uniform sampler2D uMap;varying vec3 vN,vW;varying vec2 vUv2;varying float vD,vC;
${COMMON}
void main(){vec3 n=normalize(vN);float l=clamp(n.y*.45+n.z*.55+.35,0.,1.3);vec3 g=mix(vec3(.55,.30,.03),vec3(1.,.80,.25),l);
 float sp=pow(clamp(dot(n,normalize(vec3(.35,.55,.75))),0.,1.),14.);
 if(vC>.5){vec4 t=texture2D(uMap,vUv2);g=mix(g,t.rgb*(.7+l*.45),t.a);}
 g+=sp*vec3(1.,.95,.7)*.8;gl_FragColor=vec4(fogit(g,vW,vD*.55),1.);}`;
const PV=`varying vec2 vU;varying vec3 vW;varying float vD;uniform vec4 uF;uniform float uMir;
${COMMON}
void main(){vU=uF.xy+uv*uF.zw;vec4 w=modelMatrix*vec4(position,1.);w.y*=uMir;vW=w.xyz;vec4 v=viewMatrix*w;vD=-v.z;gl_Position=projectionMatrix*v;}`;
const PF=`uniform sampler2D uMap;uniform float uHit,uMir,uCutY,uGlow;varying vec2 vU;varying vec3 vW;varying float vD;
${COMMON}
void main(){vec4 t=texture2D(uMap,vU+(uMir<0.?vec2(sin(vW.y*9.+uTime*4.)*.004,0.):vec2(0.)));float a=t.a;if(a<.02)discard;
 vec3 c=mix(t.rgb,grade(t.rgb),.55);c=mix(c,vec3(1.,.25,.2),uHit*.55);c+=uGlow*vec3(1.,.78,.25);
 if(uMir<0.){gl_FragColor=vec4(c*.55,a*.5*exp(vW.y*.5)*(1.-uWhite));return;}
 if(vW.y<uCutY)discard;gl_FragColor=vec4(mix(c,vec3(1.,.995,.98),uWhite*.35),a);}`;
const SV=`varying vec2 vU;uniform vec4 uSkyR;void main(){vU=.5+position.xy*vec2(3.,2.2);vec3 p=vec3(position.x*uSkyR.z*3.+uSkyR.x,position.y*2.2*uSkyR.w+uSkyR.y,-300.)+cameraPosition;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`;
const SF=`uniform sampler2D uMap;varying vec2 vU;${COMMON}
void main(){vec3 c=grade(texture2D(uMap,vU).rgb);float h=(vU.y-.5);c=mix(c,uFog,uMist*.75*exp(-max(h,0.)*26.));gl_FragColor=vec4(mix(c,vec3(1.,.995,.98),uWhite),1.);}`;
const BXV=`attribute vec4 aUV;varying vec2 vU;varying vec3 vW;varying float vD,vS;varying vec3 vNn;${COMMON}
void main(){vU=uv;vNn=normalize(mat3(modelMatrix)*normal);vec4 w=modelMatrix*vec4(position,1.);vW=w.xyz;vec4 v=viewMatrix*vec4(bend(w.xyz),1.);vD=-v.z;gl_Position=projectionMatrix*v;}`;
const BXF=`uniform sampler2D uMap;uniform float uSc;varying vec2 vU;varying vec3 vW,vNn;varying float vD,vS;${COMMON}
void main(){vec3 c=texture2D(uMap,vU*uSc).rgb*(.62+.5*clamp(vNn.y*.7+vNn.z*.5,0.,1.));c=grade(c);gl_FragColor=vec4(fogit(c,vW,vD),1.);}`;

/* ================= motor de dibujo ================= */
class Eng{
 constructor(box,q){
  this.box=box;this.q=q;const c=this.c=document.createElement('canvas');c.className='rt-cv';box.appendChild(c);
  this.r=new T3.WebGLRenderer({canvas:c,antialias:q>0,alpha:false,powerPreference:'high-performance',stencil:false});
  this.r.outputColorSpace=T3.LinearSRGBColorSpace;this.r.toneMapping=T3.NoToneMapping;this.r.autoClear=true;this.r.sortObjects=true;this.r.setClearColor(0xdfe6e2,1);
  this.sc=new T3.Scene();this.cam=new T3.PerspectiveCamera(64,.5,.3,420);this.tx={};this.ld={};this.disp=[];
  const V2=T3.Vector2,V3=T3.Vector3,V4=T3.Vector4;
  this.U={uDist:{value:0},uTime:{value:0},uWhite:{value:0},uFogN:{value:.012},uMist:{value:.4},uBend:{value:new V2()},uFog:{value:new V3(1,1,1)},uFogHi:{value:new V3(1,1,1)},uTint:{value:new V3(1,1,1)},uCam:{value:new V3()},uCS:{value:new V2(1.05,1.05)}};
  this.sky=new V4(0,0,380,380);this.boat=new V4(0,.4,0,1);
  this.qg=this.quad();this.fit=()=>this.resize();this.ro=new ResizeObserver(this.fit);this.ro.observe(box);
  this.mats=[];this.build();this.resize()}
 mat(vs,fs,un,o){o=o||{};const m=new T3.ShaderMaterial(Object.assign({vertexShader:vs,fragmentShader:fs,uniforms:Object.assign({},this.U,un||{}),toneMapped:false,fog:false},o));this.disp.push(m);return m}
 quad(){const g=new T3.PlaneGeometry(1,1,1,1);g.translate(0,.5,0);return g}
 inst(n,dyn){const g=new T3.InstancedBufferGeometry();g.index=this.qg.index;g.attributes.position=this.qg.attributes.position;const A={};
  for(const [k,s] of [['iP',3],['iS',2],['iUV',4],['iM',4]]){A[k]=new T3.InstancedBufferAttribute(new Float32Array(n*s),s);if(dyn)A[k].setUsage(T3.DynamicDrawUsage);g.setAttribute(k,A[k])}
  g.instanceCount=0;this.disp.push(g);return g}
 mesh(g,m,o){const x=new T3.Mesh(g,m);x.frustumCulled=false;x.renderOrder=o||0;this.sc.add(x);return x}
 /* texturas: se piden una vez, se suben a la GPU antes de usarlas y se liberan al salir del lugar */
 tex(name,rep){if(this.tx[name])return Promise.resolve(this.tx[name]);if(this.ld[name])return this.ld[name];
  return this.ld[name]=new Promise((ok,ko)=>{const i=new Image();i.decoding='async';i.onload=()=>{const f=()=>{if(this.dead)return ko('x');const t=new T3.Texture(i);t.colorSpace=T3.NoColorSpace;t.generateMipmaps=true;t.minFilter=T3.LinearMipmapLinearFilter;t.anisotropy=this.q>1?4:1;
     if(rep==='m')t.wrapS=t.wrapT=T3.MirroredRepeatWrapping;else if(rep)t.wrapS=t.wrapT=T3.RepeatWrapping;t.needsUpdate=true;this.r.initTexture(t);this.tx[name]=t;delete this.ld[name];ok(t)};
     i.decode?i.decode().then(f,f):f()};i.onerror=()=>{delete this.ld[name];ko(new Error('img '+name))};i.src=/\//.test(name)?name:IMG+name+'.webp?v='+VER})}
 drop(keep){for(const k in this.tx)if(!keep.has(k)){this.tx[k].dispose();delete this.tx[k]}}
 build(){const U=v=>({value:v}),S=T3.DoubleSide;
  /* cielo */
  const sg=new T3.PlaneGeometry(1,1);this.mSky=this.mat(SV,SF,{uMap:U(null),uSkyR:U(this.sky)},{depthTest:false,depthWrite:false});this.skyM=this.mesh(sg,this.mSky,-10);
  /* agua */
  const zs=[7,4,1,-2,-5,-9,-14,-20,-28,-38,-52,-70,-95,-130,-175,-230];const gx=[-90,-40,-18,-9,-5,-2.5,0,2.5,5,9,18,40,90];
  const grid=(xs,zs,at)=>{const g=new T3.BufferGeometry(),p=[],t=[],ix=[];zs.forEach(z=>xs.forEach(x=>{p.push(at?0:x,0,z);t.push(x)}));const w=xs.length;for(let j=0;j<zs.length-1;j++)for(let i=0;i<w-1;i++){const a=j*w+i;ix.push(a,a+1,a+w,a+1,a+w+1,a+w)}
   g.setAttribute('position',new T3.BufferAttribute(new Float32Array(p),3));if(at)g.setAttribute('aT',new T3.BufferAttribute(new Float32Array(t),1));g.setIndex(ix);this.disp.push(g);return g};
  this.mWat=this.mat(RV,WF,{uN:U(null),uSky:U(null),uSkyR:U(this.sky),uDeep:U(new T3.Vector3()),uShal:U(new T3.Vector3()),uSun:U(new T3.Vector3(1,1,1)),uHalf:U(5),uAmp:U(.5),uFlow:U(1),uFoam:U(1),uRef:U(.3),uSpark:U(1),uCaus:U(0),uLvl:U(0),uShore:U(0),uBoat:U(this.boat)},{depthWrite:false,side:S});
  this.wat=this.mesh(grid(gx,zs),this.mWat,-8);
  /* orillas y camino */
  const zz=[];for(let z=9;z>-235;z-=z>-30?1.3:z>-90?3:8)zz.push(z);const tt=[0,.25,.6,1.1,1.8,3,5,8,14,26,60];const gg=grid(tt,zz,true);
  this.side=[-1,1].map(d=>{const m=this.mat(GV,GF,{uMap:U(null),uSide:U(d),uHalf:U(5),uAmp:U(.5),uH0:U(-.3),uH1:U(.5),uHill:U(2),uScale:U(.14),uVert:U(0),uWet:U(1)},{side:S});return this.mesh(gg,m,-4)});
  this.mRoad=this.mat(RV,RF,{uMap:U(null),uScale:U(.2),uHalf:U(3),uLine:U(0)},{side:S});this.roadG=grid([-1,-.5,0,.5,1],zs);this.road=this.mesh(this.roadG,this.mRoad,-3);
  /* paisaje: dos lotes (cerca y landmarks) con su reflejo */
  this.mScn=this.mat(QV,QF,{uMap:U(null),uMir:U(1),uL:U(180),uCut:U(.45),uAO:U(.5)},{defines:{SCN:1},side:S,alphaToCoverage:this.q>0});
  this.mScnM=this.mat(QV,QF,{uMap:this.mScn.uniforms.uMap,uMir:U(-1),uL:U(180),uCut:U(.45),uAO:U(.5)},{defines:{SCN:1,MIRROR:1},side:S,transparent:true});
  this.gS=this.inst(420);this.scn=this.mesh(this.gS,this.mScn,-2);this.scnM=this.mesh(this.gS,this.mScnM,-6);
  this.mRay=this.mat(QV,QF,{uMap:U(null),uMir:U(1),uL:U(180),uCut:U(.4),uAO:U(1)},{defines:{SCN:1,SOFT:1,ADD:1},side:S,transparent:true,depthWrite:false,blending:T3.CustomBlending,blendSrc:T3.OneFactor,blendDst:T3.OneFactor});
  this.gR=this.inst(30);this.ray=this.mesh(this.gR,this.mRay,8);
  /* objetos móviles: obstáculos del lugar, comunes, efectos */
  this.gO=this.inst(NDYN,1);this.mObj=this.mat(QV,QF,{uMap:U(null),uMir:U(1),uCut:U(.4)},{side:S,alphaToCoverage:this.q>0});this.obj=this.mesh(this.gO,this.mObj,1);
  this.mObjM=this.mat(QV,QF,{uMap:this.mObj.uniforms.uMap,uMir:U(-1),uCut:U(.4)},{defines:{MIRROR:1},side:S,transparent:true,depthWrite:false});this.objM=this.mesh(this.gO,this.mObjM,-5);
  this.gP=this.inst(NPER,1);this.mPer=this.mat(QV,QF,{uMap:U(null),uMir:U(1),uCut:U(.4)},{side:S,alphaToCoverage:this.q>0});this.per=this.mesh(this.gP,this.mPer,1);
  this.mPerM=this.mat(QV,QF,{uMap:this.mPer.uniforms.uMap,uMir:U(-1),uCut:U(.4)},{defines:{MIRROR:1},side:S,transparent:true,depthWrite:false});this.perM=this.mesh(this.gP,this.mPerM,-5);
  {const g=new T3.PlaneGeometry(1,1,30,18);this.disp.push(g);this.mWv=this.mat(`uniform vec4 uW;varying vec2 vU;varying float vD;varying vec3 vW;${COMMON} void main(){vU=uv;float t=uv.y,x=position.x;float h=uW.x*(1.-.35*pow(abs(x)*2.,2.))*(.9+.1*sin(x*22.+uTime*2.));
    float a=t*2.15;vec3 p=vec3(x*uW.z,h*sin(min(a,1.75))*(a>1.75?1.-(a-1.75)*.35:1.),uW.y-h*.55*(1.-cos(a*.9))*.6+h*.75*pow(t,3.));vW=p;vec4 v=viewMatrix*vec4(bend(p),1.);vD=-v.z;gl_Position=projectionMatrix*v;}`,
   `uniform sampler2D uN;uniform vec4 uW;varying vec2 vU;varying float vD;varying vec3 vW;${COMMON} void main(){vec2 p=vec2(vU.x*uW.z*.09,vU.y*1.6-uTime*.5);vec3 a=texture2D(uN,p).rgb,b=texture2D(uN,p*vec2(2.7,1.9)+vec2(0.,-uTime*.35)).rgb;
    float t=vU.y;vec3 c=mix(vec3(.02,.20,.27),vec3(.20,.72,.70),smoothstep(.05,.85,t));c+=vec3(.45,.55,.35)*smoothstep(.45,.95,t)*(.35+.65*b.z);c*=.72+.6*a.z;
    float f=smoothstep(.86,1.,t+(b.z-.5)*.35)+smoothstep(.62,.8,a.z*.6+b.z*.5)*smoothstep(.35,.9,t)*.75+smoothstep(.16,.0,t+(b.z-.5)*.14);c=mix(c,vec3(.97,.98,.97),clamp(f,0.,.95));c=grade(c);gl_FragColor=vec4(fogit(c,vW,vD),smoothstep(0.,.05,uW.w)*(1.-uWhite*.2));}`,{uN:U(null),uW:U(new T3.Vector4(6,-30,50,0))},{side:S,transparent:true});
   this.wv=this.mesh(g,this.mWv,2);this.wv.visible=false}
  this.gC=this.inst(40,1);this.mCom=this.mat(QV,QF,{uMap:U(null),uMir:U(1)},{defines:{SOFT:1,CENTER:1},side:S,transparent:true,depthWrite:false});this.com=this.mesh(this.gC,this.mCom,4);
  this.gF=this.inst(NFX,1);this.mFx=this.mat(QV,QF,{uMap:U(null),uMir:U(1)},{defines:{SOFT:1,CENTER:1},side:S,transparent:true,depthWrite:false});this.fx=this.mesh(this.gF,this.mFx,7);
  this.gA=this.inst(NFX,1);this.mAdd=this.mat(QV,QF,{uMap:this.mFx.uniforms.uMap,uMir:U(1)},{defines:{SOFT:1,CENTER:1,ADD:1},side:S,transparent:true,depthWrite:false,blending:T3.CustomBlending,blendSrc:T3.OneFactor,blendDst:T3.OneFactor});this.add=this.mesh(this.gA,this.mAdd,9);
  this.gB=this.inst(1,1);this.big=this.mesh(this.gB,this.mat(QV,QF,{uMap:U(null),uMir:U(1),uCut:U(.4)},{side:S,alphaToCoverage:this.q>0}),1);this.big.visible=false;
  /* sombras de contacto */
  const sh=new T3.PlaneGeometry(1,1);sh.rotateX(-Math.PI/2);this.gSh=new T3.InstancedBufferGeometry();this.gSh.index=sh.index;this.gSh.attributes.position=sh.attributes.position;this.gSh.attributes.uv=sh.attributes.uv;
  this.aSh=new T3.InstancedBufferAttribute(new Float32Array(NDYN*4),4);this.aSh2=new T3.InstancedBufferAttribute(new Float32Array(NDYN*2),2);this.aSh.setUsage(T3.DynamicDrawUsage);this.aSh2.setUsage(T3.DynamicDrawUsage);this.gSh.setAttribute('iA',this.aSh);this.gSh.setAttribute('iB',this.aSh2);this.disp.push(this.gSh,sh);
  this.mSh=this.mat(`attribute vec4 iA;attribute vec2 iB;varying vec2 vU;varying float vA;${COMMON} void main(){vU=uv-.5;vA=iB.y;vec3 p=vec3(iA.x+position.x*iA.w,iB.x,iA.z+position.z*iA.w*.55);p.y+=iA.y;gl_Position=projectionMatrix*viewMatrix*vec4(bend(p),1.);}`,
   `varying vec2 vU;varying float vA;${COMMON} void main(){float d=length(vU)*2.;if(vA>2.){float b=smoothstep(1.,.93,d)*smoothstep(.66,.78,d)+.45*smoothstep(.62,.0,d)*(.6+.4*sin(uTime*14.));bool pad=vA>4.;gl_FragColor=vec4(pad?vec3(.02,.62,.58):vec3(1.,.36,.12),b*(vA-(pad?4.:2.)));return;}float a=smoothstep(1.,.15,d)*vA*(1.-uWhite);gl_FragColor=vec4(.02,.03,.03,a);}`,{},{transparent:true,depthWrite:false});
  this.shd=this.mesh(this.gSh,this.mSh,0);
  /* monedas 3D */
  const cg=new T3.CylinderGeometry(.36,.36,.075,this.q>0?22:12);cg.rotateX(Math.PI/2);this.gK=new T3.InstancedBufferGeometry();this.gK.index=cg.index;for(const k of['position','normal'])this.gK.attributes[k]=cg.attributes[k];
  this.aK=new T3.InstancedBufferAttribute(new Float32Array(NCOIN*3),3);this.aK.setUsage(T3.DynamicDrawUsage);const ph=new Float32Array(NCOIN);this.aKp=new T3.InstancedBufferAttribute(ph,1);this.aKp.setUsage(T3.DynamicDrawUsage);this.gK.setAttribute('iP',this.aK);this.gK.setAttribute('iA',this.aKp);this.gK.instanceCount=0;this.disp.push(this.gK,cg);
  this.mK=this.mat(CV,CF,{uMap:U(null)});this.coin=this.mesh(this.gK,this.mK,2);
  /* Colmillín */
  const pg=new T3.PlaneGeometry(1,1);this.disp.push(pg);this.mPl=this.mat(PV,PF,{uMap:U(null),uF:U(new T3.Vector4(0,0,1,1)),uHit:U(0),uMir:U(1),uCutY:U(-99),uGlow:U(0)},{transparent:true,side:S});
  this.mPlM=this.mat(PV,PF,{uMap:this.mPl.uniforms.uMap,uF:this.mPl.uniforms.uF,uHit:U(0),uMir:U(-1),uCutY:U(-99),uGlow:U(0)},{transparent:true,side:S,depthWrite:false});
  this.pl=this.mesh(pg,this.mPl,3);this.plM=this.mesh(pg,this.mPlM,-5);
  /* rampas de madera */
  const w=new T3.BufferGeometry(),h=.95,L=3.2,x=.8;const P=[[-x,0,0],[x,0,0],[x,h,-L],[-x,h,-L],[-x,0,-L],[x,0,-L]];const f=[[0,1,2,3,[0,0,1,0,1,3,0,3]],[4,0,3,3,[0,0,3,0,3,1,3,1]],[1,5,2,2,[3,0,0,0,0,1,0,1]]];const ps=[],uv=[],id=[];
  f.forEach(q=>{const b=ps.length/3;for(let i=0;i<4;i++){ps.push(...P[q[i]]);uv.push(q[4][i*2],q[4][i*2+1])}id.push(b,b+1,b+2,b,b+2,b+3)});w.setAttribute('position',new T3.BufferAttribute(new Float32Array(ps),3));w.setAttribute('uv',new T3.BufferAttribute(new Float32Array(uv),2));w.setIndex(id);w.computeVertexNormals();this.disp.push(w);
  this.mRamp=this.mat(BXV,BXF,{uMap:U(null),uSc:U(.6)},{side:S});this.ramp=[0,1].map(()=>{const m=this.mesh(w,this.mRamp,1);m.visible=false;return m})}
 async base(at){this.at=at;const L=await Promise.all([this.tex('a_comun'),this.tex('n_agua',1),this.tex('t_tabla',1),this.tex('img/coin.png'),this.tex('a_per')].concat(Object.values(at.anim).map(a=>this.tex(a.t))));
  this.mCom.uniforms.uMap.value=this.mFx.uniforms.uMap.value=this.mRay.uniforms.uMap.value=L[0];this.mWat.uniforms.uN.value=L[1];this.mRamp.uniforms.uMap.value=L[2];this.mK.uniforms.uMap.value=L[3];this.mWv.uniforms.uN.value=L[1];this.mPer.uniforms.uMap.value=L[4]}
 need(p){return [p.sky,p.atlas,p.obs].concat(p.side?[p.side.t]:[],p.road?[p.road.t]:[],p.walls?[p.walls.t]:[])}
 load(p){return Promise.all([this.tex(p.sky,'m'),this.tex(p.atlas),this.tex(p.obs)].concat(p.side?[this.tex(p.side.t,1)]:[],p.road?[this.tex(p.road.t,1)]:[]))}
 /* arma un lugar (se llama con la pantalla en blanco) */
 place(p){const U=this.U,v=(u,a)=>u.value.set(a[0],a[1],a[2]);this.p=p;v(U.uFog,p.fog);v(U.uFogHi,p.fogHi||p.fog);U.uFogN.value=p.fogN;U.uMist.value=p.mist;v(U.uTint,p.tint||[1,1,1]);U.uCS.value.set(p.con||1.06,p.sat||1.06);
  const sk=this.tx[p.sky];this.mSky.uniforms.uMap.value=sk;this.mWat.uniforms.uSky.value=sk;this.sky.w=this.sky.z=p.skyS||400;this.skyY=(.5-(p.hor||.5))*this.sky.w;
  const w=p.water;this.wat.visible=!!w;if(w){const u=this.mWat.uniforms;v(u.uDeep,w.deep);v(u.uShal,w.shal);v(u.uSun,w.sun||[1,1,1]);u.uHalf.value=w.half||60;u.uAmp.value=w.amp||0;u.uFlow.value=w.flow||1;u.uFoam.value=w.foam==null?1:w.foam;u.uRef.value=w.ref||.35;u.uSpark.value=w.spark||.6;u.uCaus.value=w.caus||0;this.wat.position.y=0;u.uLvl.value=w.y||0;u.uShore.value=w.shore||0;this.watY=w.y||0}
  const g=this.wat.geometry.attributes.position;if(w){for(let i=0;i<g.count;i++)g.setY(i,this.watY);g.needsUpdate=true}
  this.side.forEach((m,i)=>{m.visible=!!p.side&&(!p.sd||!!p.sd[i]);if(!m.visible)return;const u=m.material.uniforms,s=p.side;u.uMap.value=this.tx[s.t];u.uHalf.value=s.half;u.uAmp.value=s.amp;u.uH0.value=s.h0;u.uH1.value=s.h1;u.uHill.value=s.hill;u.uScale.value=s.sc||.14;u.uVert.value=s.vert||0;u.uWet.value=s.wet||1});
  this.road.visible=!!p.road;if(p.road){this.mRoad.uniforms.uMap.value=this.tx[p.road.t];this.mRoad.uniforms.uScale.value=p.road.sc;this.mRoad.uniforms.uHalf.value=p.road.half;const a=this.roadG.attributes.position;const X=p.road.skirt?[-1,-1,0,1,1]:[-1,-.5,0,.5,1];for(let i=0;i<a.count;i++){a.setX(i,X[i%5]*(p.road.half+.05));a.setY(i,p.road.skirt&&(i%5===0||i%5===4)?-p.road.skirt:0)}a.needsUpdate=true}
  this.mScn.uniforms.uMap.value=this.tx[p.atlas];this.mObj.uniforms.uMap.value=this.tx[p.obs];this.scenery(p);this.mir=!!w&&!w.y&&this.q>0;this.scnM.visible=this.objM.visible=this.perM.visible=this.mir}
 scenery(p){const A=this.at[p.atlas],g=this.gS,a=g.attributes;const L=p.L||180;this.mScn.uniforms.uL.value=this.mScnM.uniforms.uL.value=this.mRay.uniforms.uL.value=L;const dens=[.55,.8,1][this.q];let n=0;const list=[];
  let sd=7;const R=()=>{sd=(sd*16807)%2147483647;return sd/2147483647},rr=(a,b)=>a+R()*(b-a);
  for(const s of p.scn){const cnt=Math.max(1,Math.round(s.n*(s.fix?1:dens))),names=[].concat(s.k);for(const d of (s.side===0?[0]:s.side?[s.side]:[-1,1]))for(let i=0;i<cnt;i++){
    const nm=names.length>1?names[Math.floor(R()*names.length)]:names[0],uv=A[nm];if(!uv){console.warn('falta',nm);continue}const h=rr(s.h[0],s.h[1]),w=h*uv[4]*(s.wx||1);const at=(i+(s.fix?.5:R())+(s.off||0))*L/cnt;const fl=s.noflip?0:R()<.5;
    const x=(d||1)*rr(s.x[0],s.x[1]);list.push([x,(s.y||0)+(s.yr?rr(0,s.yr):0),at,w,h,fl?uv[0]+uv[2]:uv[0],uv[1],fl?-uv[2]:uv[2],uv[3],s.sway==null?1:s.sway,rr(s.tone?s.tone[0]:.86,s.tone?s.tone[1]:1.08),s.rot?1:0])}}
  if(list.length>420)console.warn('paisaje',list.length);for(const e of list.slice(0,420)){a.iP.setXYZ(n,e[0],e[1],e[2]);a.iS.setXY(n,e[3],e[4]);a.iUV.setXYZW(n,e[5],e[6],e[7],e[8]);a.iM.setXYZW(n,e[9],e[10],e[11],0);n++}
  g.instanceCount=n;for(const k in a)if(k!=='position')a[k].needsUpdate=true;
  const r=p.rays,G=this.gR,b=G.attributes;let m=0;if(r&&(this.q>0||r.k)){const uv=this.at.a_comun[r.k||'rayo'],as=r.k?1:.6;for(let i=0;i<r.n;i++){const h=rr(r.h[0],r.h[1]);b.iP.setXYZ(m,r.x1?(R()<.5?-1:1)*rr(r.x,r.x1):rr(-r.x,r.x),r.y||0,(i+R())*L/r.n);b.iS.setXY(m,h*as,h);b.iUV.setXYZW(m,uv[0],uv[1],uv[2],uv[3]);b.iM.setXYZW(m,0,r.a,0,0);m++}for(const k in b)if(k!=='position')b[k].needsUpdate=true}
  G.instanceCount=m;this.ray.visible=m>0}
 put(g,i,x,y,z,w,h,uv,rot,tone,al,skew,flip){const a=g.attributes;a.iP.setXYZ(i,x,y,z);a.iS.setXY(i,w,h);if(flip)a.iUV.setXYZW(i,uv[0]+uv[2],uv[1],-uv[2],uv[3]);else a.iUV.setXYZW(i,uv[0],uv[1],uv[2],uv[3]);a.iM.setXYZW(i,rot||0,tone==null?1:tone,al==null?1:al,skew||0)}
 flush(g,n){g.instanceCount=n;const a=g.attributes;for(const k of['iP','iS','iUV','iM']){a[k].clearUpdateRanges();a[k].addUpdateRange(0,n*a[k].itemSize);a[k].needsUpdate=true}}
 resize(){const b=this.box.getBoundingClientRect();if(!b.width||!b.height)return;this.W=b.width;this.H=b.height;const d=Math.min([1,1.5,2][this.q],devicePixelRatio||1);this.r.setPixelRatio(d);this.r.setSize(b.width,b.height,false);this.asp=b.width/b.height;this.cam.aspect=this.asp;this.cam.updateProjectionMatrix()}
 setQ(q){if(q===this.q)return;this.q=q;this.mir=this.mir&&q>0;this.scnM.visible=this.objM.visible=this.perM.visible=this.mir;this.resize();this.scenery(this.p)}
 draw(){this.U.uCam.value.copy(this.cam.position);this.r.render(this.sc,this.cam)}
 info(){const i=this.r.info;return {calls:i.render.calls,tris:i.render.triangles,geo:i.memory.geometries,tex:i.memory.textures,prog:i.programs?i.programs.length:0}}
 stop(){this.dead=true;this.ro.disconnect();for(const k in this.tx)this.tx[k].dispose();this.disp.forEach(d=>d.dispose());this.qg.dispose();this.sc.clear();this.r.dispose();try{this.r.forceContextLoss()}catch(e){}this.c.remove()}
}

/* ================= gesto: un deslizamiento = una acción =================
   Después de actuar queda bloqueado hasta levantar el dedo. En el mismo toque solo vuelve a actuar si el dedo
   se detiene (~130 ms casi quieto) y arranca otra vez, si regresa claramente, o si dobla con decisión hacia arriba/abajo. */
class Gesto{constructor(th){this.th=th||20;this.on=false}
 down(x,y,t){this.on=true;this.t0=t;this.x0=this.ax=x;this.y0=this.ay=y;this.dir=null;this.far=0;this.h=[[x,y,t]];this.did=false}
 fire(d,x,y){this.dir=d;this.did=true;this.ax=this.ex=x;this.ay=this.ey=y;return d}
 move(x,y,t){if(!this.on)return null;const h=this.h,th=this.th;
  /* ¿estaba quieto? lo recorrido en los últimos 130 ms, o ningún aviso en ese rato */
  let i=h.length-1;while(i>0&&t-h[i][2]<130)i--;const l=h[h.length-1],full=t-h[0][2]>=130;
  const quiet=this.dir&&((t-l[2]>=130)||(full&&h.slice(i).every(q=>Math.hypot(l[0]-q[0],l[1]-q[1])<4)));
  h.push([x,y,t]);while(h.length>2&&t-h[1][2]>200)h.shift();
  if(quiet){this.dir=null;this.ax=l[0];this.ay=l[1];h.splice(0,h.length-1);h.unshift(l)}
  const dx=x-this.ax,dy=y-this.ay,X=Math.abs(dx),Y=Math.abs(dy);
  if(!this.dir){const m=Math.max(X,Y),n=Math.min(X,Y);if(m<(this.did?th*1.3:th)||(m<n*1.3&&m<th*2))return null;return this.fire(X>=Y?(dx<0?'left':'right'):(dy<0?'up':'down'),x,y)}
  /* ya actuó: se sigue el punto más lejano en esa dirección y se mide el regreso desde ahí */
  const hz=this.dir==='left'||this.dir==='right',s=this.dir==='left'||this.dir==='up'?-1:1;
  const px=(x-l[0])*s,py=(y-l[1])*s;if(hz){if((x-this.ex)*s>0){this.ex=x;if(px>Math.abs(py)*.5)this.ey=y}}else if((y-this.ey)*s>0){this.ey=y;if(py>Math.abs(px)*.5)this.ex=x}
  const bx=x-this.ex,by=y-this.ey,back=hz?-bx*s:-by*s,side=hz?Math.abs(by):Math.abs(bx);
  if(back>th*1.6&&back>side*1.3)return this.fire({left:'right',right:'left',up:'down',down:'up'}[this.dir],x,y);
  if(side>th*2.4&&side>Math.abs(back)*2.4)return this.fire(hz?(by<0?'up':'down'):(bx<0?'left':'right'),x,y);
  return null}
 /* al soltar: 'tap' si no se movió; un golpecito corto y rápido también cuenta como deslizamiento */
 up(x,y,t){if(!this.on)return null;this.on=false;if(this.did)return null;const dx=x-this.x0,dy=y-this.y0,X=Math.abs(dx),Y=Math.abs(dy),m=Math.max(X,Y),q=t-this.t0;if(m<8)return q<280?'tap':null;
  return m>=10&&q<260&&m>Math.min(X,Y)*1.3?(X>=Y?(dx<0?'left':'right'):(dy<0?'up':'down')):null}
 cancel(){this.on=false}}
/*GAME*/
/* ================= sonido: efectos, voces y música en Web Audio =================
   snd/ruta/fx/<id>.mp3 · snd/ruta/<voz>_<es|en>.mp3 · snd/ruta/mus/<id>.mp3 (bucles exactos en mus/loops.json). Si falta un archivo, sigue sin él. */
class Snd{constructor(api){this.api=api;this.b={};this.loops={};this.mus={};this.no={};this.duckT=0;this.L=null;fetch(SND+'mus/loops.json?v='+VER).then(r=>r.ok?r.json():{}).then(j=>{this.L=j}).catch(()=>{this.L={}})}
 load(k){const C=this.api.ac();if(!C||this.no[k])return Promise.resolve(null);const b=this.b[k];if(b)return b.then?b:Promise.resolve(b);
  return this.b[k]=fetch(SND+k+'.mp3?v='+VER).then(r=>r.ok?r.arrayBuffer():Promise.reject(r.status)).then(a=>new Promise((ok,ko)=>C.decodeAudioData(a,ok,ko))).then(d=>this.b[k]=d).catch(()=>{delete this.b[k];this.no[k]=1;return null})}
 fx(k,v,rate){k='fx/'+k;try{const C=this.api.ac(),b=this.b[k];if(!C||!this.api.sndOk()||C.state!=='running')return 0;if(!b||b.then){this.load(k);return 0}const s=C.createBufferSource(),g=C.createGain();s.buffer=b;s.playbackRate.value=rate||1;g.gain.value=v==null?.8:v;s.connect(g);g.connect(C.destination);s.start();return b.duration}catch(e){return 0}}
 stopVoice(){if(this.vs){try{this.vs.stop()}catch(e){}this.vs=null}}
 voice(k,done){const C=this.api.ac();if(!C||!this.api.sndOk()||C.state!=='running')return 0;const b=this.b[k];if(!b||b.then){this.load(k);return 0}this.stopVoice();try{const s=C.createBufferSource(),g=C.createGain();s.buffer=b;g.gain.value=1.15;s.connect(g);g.connect(C.destination);s.start();this.vs=s;this.duck(b.duration);return b.duration}catch(e){return 0}}
 duck(d){const C=this.api.ac();if(!C)return;for(const k in this.mus){const m=this.mus[k];try{const t=C.currentTime,p=m.g.gain;p.cancelScheduledValues(t);p.setValueAtTime(p.value,t);p.linearRampToValueAtTime(m.v*.35,t+.12);p.setValueAtTime(m.v*.35,t+.12+d);p.linearRampToValueAtTime(m.v,t+.6+d)}catch(e){}}}
 loop(k,v,rate){const C=this.api.ac();if(!C)return;for(const n in this.loops)if(n!==k){const l=this.loops[n];delete this.loops[n];try{l.g.gain.setTargetAtTime(0,C.currentTime,.12);l.s.stop(C.currentTime+.6)}catch(e){}}
  if(!k)return;const b=this.b['fx/'+k];if(!b||b.then){this.load('fx/'+k);return}let l=this.loops[k];if(!l){if(!this.api.sndOk()||C.state!=='running')return;const s=C.createBufferSource(),g=C.createGain();s.buffer=b;s.loop=true;g.gain.value=0;s.connect(g);g.connect(C.destination);s.start();l=this.loops[k]={s,g}}
  l.g.gain.setTargetAtTime(this.api.sndOk()?v:0,C.currentTime,.12);l.s.playbackRate.setTargetAtTime(rate||1,C.currentTime,.12)}
 /* música: una pista, o varias capas que arrancan a la vez y suben por fase */
 music(ks,vols){ks=ks?[].concat(ks):[];this.want=ks.join();const C=this.api.ac();if(!C)return;
  const off=()=>{for(const n in this.mus)if(!ks.includes(n)){const m=this.mus[n];delete this.mus[n];try{m.g.gain.cancelScheduledValues(C.currentTime);m.g.gain.setTargetAtTime(0,C.currentTime,.35);m.s.stop(C.currentTime+1.8)}catch(e){}delete this.b['mus/'+n]}};
  if(!this.api.musOk()){ks=[];off();return}
  const need=ks.filter(k=>!this.mus[k]);if(!need.length){off();ks.forEach((k,i)=>{const m=this.mus[k],v=(vols?vols[i]:1)*.34;if(Math.abs(m.v-v)>.01){m.v=v;m.g.gain.setTargetAtTime(v,C.currentTime,.7)}});return}
  const w=this.want;Promise.all(need.map(k=>this.load('mus/'+k))).then(B=>{if(this.want!==w||!this.api.musOk()||C.state!=='running')return;off();const t=C.currentTime+.06;need.forEach((k,i)=>{if(!B[i]||this.mus[k])return;const s=C.createBufferSource(),g=C.createGain(),l=(this.L||{})[k];s.buffer=B[i];s.loop=true;if(l){s.loopStart=l.loop_start;s.loopEnd=l.loop_end}const v=(vols?vols[ks.indexOf(k)]:1)*.34;g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(v,t+.9);s.connect(g);g.connect(C.destination);s.start(t,l?l.loop_start:0);this.mus[k]={s,g,v}})})}
 quiet(){this.loop(null);this.stopVoice();const w=this.want;this.music(null);this.want='';return w}
 stop(){this.quiet()}}

/* ================= el juego ================= */
export async function start(p,G,api){
 const EN=api.EN,T=api.T,RM=api.rm,CALM=api.reduce,id=Math.random();let dead=false,raf=0,E=null;const L2=a=>a?(EN()?a[1]:a[0]):'';
 const h=document.createElement('div');h.className='rt notr';h.addEventListener('scroll',()=>{h.scrollTop=h.scrollLeft=0});h.innerHTML=`<div class="rt-load"><img src="img/pet/c_happy_h.webp" alt=""><b>Ruta Catracha</b><i><u></u></i><span>${T('Preparando el viaje…','Getting the trip ready…')}</span></div>
 <div class="rt-bars" aria-hidden="true"><i></i><i></i></div><div class="rt-dark" aria-hidden="true"></div>
 <div class="rt-hud" hidden><button type="button" class="rt-pz" aria-label="${T('Pausa','Pause')}">❚❚</button><div class="rt-mid"><div class="rt-bar"><u></u></div><div class="rt-goal"></div></div><div class="rt-side"><div class="rt-lv"></div><div class="rt-sc">0</div></div><div class="rt-pw"></div></div>
 <div class="rt-ban"><small></small><b></b><span></span></div><div class="rt-pop"></div><div class="rt-tut"><i></i><b></b></div><div class="rt-sub" aria-live="polite"><img alt=""><p><b></b><span></span></p></div>
 <div class="rt-skip">${T('Tocá para saltar','Tap to skip')} ›</div><div class="rt-ui"></div>
 <div class="rt-pause" hidden><div><b>${T('Pausa','Paused')}</b><button type="button" class="gm-cta big" data-r>▶ ${T('Seguir','Resume')}</button><button type="button" class="gm-link" data-re>↻ ${T('Reiniciar','Restart')}</button><button type="button" class="gm-link" data-s>‹ ${T('Salir','Leave')}</button></div></div>`;p.appendChild(h);
 const $=s=>h.querySelector(s),bar=$('.rt-load u'),out={id,stop,pause,key,back,_state:()=>st,_eng:()=>E};let st=null;
 function stop(){if(dead)return;if(run&&m&&!m.inf)endStory(false,true);dead=true;cancelAnimationFrame(raf);sceneStop();S.stop();if(E){E.stop();E=null}h.remove();document.removeEventListener('visibilitychange',vis);removeEventListener('keyup',ku);for(const k in vidB)URL.revokeObjectURL(vidB[k])}
 const S=new Snd(api);let VZ={},SUBS={};
 const J=(u)=>fetch(u).then(r=>r.ok?r.json():{}).catch(()=>({}));
 const [at,cap,vz,sb]=await Promise.all([fetch(IMG+'atlas.json?v='+VER).then(r=>r.json()),import(CAPS[0].mod),J(SND+'voces.json?v='+VER),J(VID+'cines.json?v='+VER)]);if(dead)return out;VZ=vz;SUBS=sb;
 let CAP=cap.CAP,{PLACES,KINDS,CINES,MISSIONS,INF}=CAP;
 let q=localStorage.getItem('hsg_ruta_q');q=q==null?((navigator.deviceMemory&&navigator.deviceMemory<=3)||(navigator.hardwareConcurrency||8)<=4?1:2):clamp(+q,0,2);const fixQ=localStorage.getItem('hsg_ruta_qfix')==='1';
 try{E=new Eng(h,q)}catch(e){h.remove();throw e}h.prepend(E.c);E.c.addEventListener('webglcontextlost',e=>{e.preventDefault();if(!dead)api.fail()});
 let pb=0;const tick=()=>{pb++;if(bar)bar.style.width=Math.min(100,pb/3*100)+'%'};
 const AN=at.anim,CO=at.a_comun,PE=at.a_per,LANG=()=>EN()?'en':'es';
 const base=E.base(at).then(tick),firstP=RM?INF.start:CAP.first;await Promise.all([base,E.load(PLACES[firstP]).then(tick)]);if(dead)return out;
 ['salto','aterriza','desliza','choque','roce','poder','moneda','jade','remo','aleteo'].forEach(k=>S.load('fx/'+k));
 const scE=$('.rt-sc'),lvE=$('.rt-lv'),pwE=$('.rt-pw'),goE=$('.rt-goal'),barE=$('.rt-bar u'),popE=$('.rt-pop'),ban=$('.rt-ban'),tut=$('.rt-tut'),hud=$('.rt-hud'),ui=$('.rt-ui'),sub=$('.rt-sub'),dark=$('.rt-dark'),skipE=$('.rt-skip');
 let state='menu',last=0,paused=false,auto=null,tdone={},m=null,run=null,curP=null;try{tdone=JSON.parse(localStorage.getItem('hsg_ruta_tut')||'{}')}catch(e){}

 /* ---------- progreso: lo guarda el servidor; sin cuenta, en este teléfono ---------- */
 const LK='hsg_ruta';let PR={stars:{},seen:[],mask:{},best:{}},SV=null;try{PR=Object.assign(PR,JSON.parse(localStorage.getItem(LK)||'{}'))}catch(e){}
 const savePR=()=>{try{localStorage.setItem(LK,JSON.stringify(PR))}catch(e){}};
 const server=()=>!!(SV&&!SV.guest);
 async function loadState(){try{SV=await api.rpc('ruta_state')}catch(e){SV=null}return SV}
 const starsOf=i=>server()?(SV.stars||{})[i]||0:PR.stars[i]||0,seen=c=>PR.seen.includes(c)||!!(server()&&(SV.seen||[]).includes(c));
 function markSeen(c){if(!PR.seen.includes(c)){PR.seen.push(c);savePR()}if(server()&&!(SV.seen||[]).includes(c)){(SV.seen=SV.seen||[]).push(c);api.rpc('ruta_seen',{id:c}).catch(()=>{})}}
 const openM=i=>i===0||starsOf(MISSIONS[i-1].id)>0||starsOf(MISSIONS[i].id)>0;
 async function endStory(won,leaving){const r=run;run=null;if(!r)return null;const s3=won?m.stars(g):[],n=s3.filter(Boolean).length,sc=Math.min(Math.floor(st.score),Math.floor(24*(performance.now()-r.t0)/1000));
  if(won){PR.mask[m.id]=(PR.mask[m.id]||0)|(s3[0]?1:0)|(s3[1]?2:0)|(s3[2]?4:0);if(!server())PR.stars[m.id]=Math.max(PR.stars[m.id]||0,n);PR.best[m.id]=Math.max(PR.best[m.id]||0,sc);savePR()}
  const a={ok:!!won,win:!!won,stars:n,stars_now:n,s3,tokens:0,score:sc};if(!server())return Object.assign(a,{guest:true});
  try{const x=await (r.p||Promise.resolve(null));if(!x||!x.run)return Object.assign(a,{ok:false,off:true});const y=await api.rpc('ruta_end',{run:x.run,ok:!!won,stars:n,score:sc,stats:{t:Math.round(st.pt),hits:st.hitsN,jade:st.jade,coins:st.coins,near:st.near,combo:st.maxCombo,tries:st.tries}});if(y.state)SV=y.state;if(y.state&&y.state.tokens!=null)api.setPts(y.state.tokens);if(y.tokens||y.cacao)api.refresh();return Object.assign(a,y,{s3,win:won})}catch(e){if(!leaving)console.warn(e);return Object.assign(a,{ok:false,off:true})}}

 /* ---------- estado de la partida ---------- */
 function blank(){return {t:0,pt:0,dist:0,prog:0,v:0,score:0,coins:0,jade:0,dm:0,lives:3,x:0,y:0,vy:0,tx:0,ty:2.4,lane:0,jump:false,air:0,duck:0,spin:0,spinD:1,roll:0,hurt:0,inv:0,combo:0,comboT:0,maxCombo:0,rows:[],obs:[],ks:[],its:[],fx:[],act:[],next:28,plane:0,pcx:0,pcy:1,pw:{iman:0,turbo:0,cafe:0},shield:0,shake:0,fov:64,cx:0,cy:0,af:0,lastPow:4,lastRamp:0,lastSec:0,bonus:0,near:0,rings:0,spins:0,hitsN:0,rowsN:0,squash:0,spinCd:0,say:0,bx:0,gold:false,phase:'run',tr:0,visited:1,sec:0,tries:1,fl:0,flT:0,hist:[],mom:null,ram:0,ty0:0}}
 const g={EN,T,get st(){return st},get E(){return E},api,riv:null,dt:0,first:false};
 const P=()=>PLACES[curP],AIR=()=>st.mode==='aire';
 function useP(i){const pl=PLACES[i];if(curP!==i){curP=i;E.place(pl);E.drop(new Set(['a_comun','n_agua','t_tabla','img/coin.png','a_per',...Object.values(AN).map(a=>a.t),...E.need(pl)]));for(const k of kindsOf(pl)){const s=KINDS[k].snd;s&&S.load('fx/'+s)}pl.mus2&&S.load('fx/'+pl.mus2)}st.mode=pl.mode}
 const kindsOf=pl=>[...new Set([].concat(...Object.values(pl.ob||{}).filter(Boolean)))].filter(k=>KINDS[k]);
 function lives(){lvE.innerHTML=[1,2,3].map(i=>`<i class="${st.lives>=i?'':'x'}">❤</i>`).join('')+(st.shield?'<i class="s">🥥</i>':'')}
 const KEEP=['dist','pt','score','coins','jade','near','rings','spins','hitsN','maxCombo','gem','left','tort','lost','bestSteps','ph','ways','boom','b1','mast','sh','visited','place','tries'];
 function check(quiet){const c={};KEEP.forEach(k=>{if(st[k]!==undefined)c[k]=Array.isArray(st[k])?st[k].slice():st[k]});c.place=curP;st.cpData=c;if(!quiet){pop(T('Punto de control','Checkpoint'),'k');S.fx('corazon',.6);flag()}}
 g.check=()=>check();
 function flag(){hud.classList.remove('cp');void hud.offsetWidth;hud.classList.add('cp')}
 function reset(cp){const old=st;st=blank();if(old)st.tries=old.tries;const pi=cp?cp.place:m?m.place:CAP.first;if(cp){Object.assign(st,JSON.parse(JSON.stringify(cp)));st.cpData=cp;st.hitsN=old.hitsN;st.tries=(old.tries||1)+1}
  st.next=st.dist+(m&&!m.inf&&!cp?34:30);useP(pi);st.y=AIR()?2.4:0;st.ty=2.4;st.tstart=st.pt;g.first=!!m&&!tdone.all;
  g.riv=m&&m.riv?{k:m.riv,x:0,z:-15.5,y:0,tx:0,scare:0,thr:0,far:0,t:0}:null;
  if(m){if(m.init)m.init(g);if(m.jade){const n=m.jade-(m.jadeEnd||0);st.jq=Array.from({length:n},(_,i)=>m.len*(.09+.84*i/n)).filter(d=>d>st.dist+30)}st.cps=(m.cps||[]).map(f=>f*m.len).filter(d=>d>st.dist+5);if(!st.cpData)check(true)}
  scE.textContent=Math.floor(st.score);lives();goE.innerHTML='';hudK='';dark.style.opacity=0;h.classList.remove('cine');skipE.classList.remove('on');E.wv.visible=false;E.U.uWhite.value=0}
 function musicFor(){if(!m){S.music('mapa');return}if(m.boss){S.music(['persecucion_1','persecucion_2','persecucion_3'],[1,st.ph>0?1:0,st.ph>1?1:0]);return}S.music(m.inf?'infinito':m.mus)}

 /* ---------- voces con subtítulo ---------- */
 function vId(k){if(VZ[k])return k;const o=[1,2,3].filter(i=>VZ[k+'_'+i]);return o.length?k+'_'+pick(o):null}
 function say(k,force){if(!force&&st.t<st.say)return;const i=vId(k);if(!i)return;const l=VZ[i],d=S.voice(i+'_'+LANG())||l['dur_'+LANG()]||2;st.say=st.t+d+(force?.6:4.5);caption(l,d)}
 let capT=0;function caption(l,d){sub.querySelector('img').src=l.who==='G'?IMG+'r_guazalo.webp?v='+VER:'img/pet/c_happy_h.webp';sub.querySelector('b').textContent=l.who==='G'?'Don Guazalo':'Colmillín';sub.querySelector('span').textContent=l[LANG()]||l.es;sub.className='rt-sub on '+(l.who||'C');clearTimeout(capT);capT=setTimeout(()=>sub.classList.remove('on'),d*1000+500)}
 g.say=k=>say(k,1);
 function warmVoice(ks){ks.filter(Boolean).forEach(k=>{if(VZ[k])S.load(k+'_'+LANG());[1,2,3].forEach(i=>VZ[k+'_'+i]&&S.load(k+'_'+i+'_'+LANG()))})}
 function banner(a,b,c){ban.querySelector('small').textContent=a||'';ban.querySelector('b').textContent=b;ban.querySelector('span').textContent=c||'';ban.classList.remove('on');void ban.offsetWidth;ban.classList.add('on')}
 const WAY={agua:['Por agua','By water'],aire:['Por aire','By air'],tierra:['Por tierra','By land']};
 function placeBanner(){const pl=P();banner(L2(WAY[pl.mode]),EN()?pl.en:pl.es,EN()?pl.fen:pl.fes)}
 function pop(txt,cls,x,y){const d=document.createElement('b');d.className=cls||'';d.textContent=txt;const s=scr(x==null?st.x:x,y==null?st.y+2:y,0);d.style.left=clamp(s[0],80,E.W-80)+'px';d.style.top=clamp(s[1],130,E.H-90)+'px';popE.appendChild(d);setTimeout(()=>d.remove(),950);while(popE.children.length>5)popE.firstChild.remove()}
 const _v=new T3.Vector3();function scr(x,y,z){_v.set(x,y,z).project(E.cam);return [(_v.x*.5+.5)*E.W,(-_v.y*.5+.5)*E.H]}

 /* ---------- efectos ---------- */
 function fx(o){if(st.fx.length>=NFX-6)st.fx.shift();st.fx.push(Object.assign({x:0,y:0,z:0,vx:0,vy:0,vz:0,g:0,l:.5,s:.3,gs:0,r:0,vr:0,k:'chispa',a:1,add:true,tone:1,sx:1},o,{L:o.l||.5}))}
 function burst(n,x,y,z,o){n=Math.ceil(n*[.5,.8,1][E.q]);for(let i=0;i<n;i++){const a=Math.random()*6.28,s=rnd(.4,1)*(o.sp||3);fx(Object.assign({},o,{x:x+rnd(-.1,.1),y:y+rnd(-.1,.1),z,vx:Math.cos(a)*s+(o.vx||0),vy:Math.sin(a)*s*.8+(o.up||0),vz:rnd(-1,1)+(o.vz||0),l:rnd(.6,1)*(o.l||.5),s:rnd(.6,1.2)*(o.s||.2),r:Math.random()*6.28,vr:rnd(-4,4)}))}}
 const splash=(x,y,n,f)=>{burst(n||10,x,y+.1,.2,{k:'gota',add:false,g:11,up:3.2*(f||1),sp:2.4,l:.6,s:.2,a:.95});burst(3,x,y+.15,.3,{k:'humo',add:false,g:0,up:.8,sp:1,l:.5,s:.9,gs:1.6,a:.35})};
 const dust=(x,n)=>burst(n||6,x,.12,.2,{k:'humo',add:false,g:-.6,up:.7,sp:1.1,vz:2,l:.55,s:.55,gs:1.3,a:.4,tone:P().dust||.8});
 const spark=(x,y,n)=>burst(n||7,x,y,.1,{k:'chispa',sp:3,l:.38,s:.34,a:1});
 function splashBig(x,z){fx({k:'columna',add:false,x,y:1.6,z,s:4.6,gs:2.4,vy:.6,l:1,a:.95});for(let i=0;i<12;i++)fx({k:'gota',add:false,x:x+rnd(-.8,.8),y:.5,z:z+rnd(-.5,.5),vx:rnd(-2.4,2.4),vy:rnd(3,8),g:8,l:1.2,s:rnd(.12,.34),a:.95});fx({k:'onda',x,y:.12,z,s:3,gs:6,l:.8,a:.5,add:true,sy:.3})}
 function firework(n){for(let i=0;i<(n||1);i++){const x=rnd(-15,15),y=rnd(8,15),z=rnd(-44,-30),hu=1+Math.floor(Math.random()*5);fx({k:'cohete',x,y,z,s:3,gs:9,l:1.5,a:1,tone:hu*10+1.25,vy:-.5});fx({k:'halo',x,y,z:z-.2,s:9,gs:6,l:.5,a:.6,tone:hu*10+.8});if(Math.random()<.8)S.fx('cohete_revienta',.28,rnd(.85,1.15))}}
 function flash(v){if(st.t-st.flT<.5)return;st.flT=st.t;st.fl=CALM?Math.min(.18,v*.3):v*.8}
 function shake(v){if(!CALM)st.shake=Math.max(st.shake,v)}
 Object.assign(g,{fx,firework,flash,shake,splashBig,pop,buzz:a=>api.buzz(a),fxs:(k,v,r)=>S.fx(k,v,r),coin:(x,y,s)=>coin(x,y,s),item:(k,x,y,s)=>{st.its.push({k,x,y,s})},
  actor:o=>{st.act.push(Object.assign({x:0,y:0,z:0,w:2,rot:0,t:0,l:3,al:1},o))},wave:H=>{st.wv0={H,t:0}},waveOff(){st.wv0=null;E.wv.visible=false;st.tort0=st.tort},
  clear(sec){const d=st.dist+3,e=st.dist+Math.max(11,st.v)*sec;st.obs=st.obs.filter(o=>o.s<d);st.rows=st.rows.filter(r=>r.s<d);st.its=st.its.filter(o=>o.s<d);st.ks=st.ks.filter(o=>o.s<d);st.next=Math.max(st.next,e);if(st.jq)st.jq=st.jq.filter(x=>x>e)},
  thunder(){const x=rnd(-20,20);fx({k:'rayo2',x:Math.sign(x)*(8+Math.abs(x)),y:11,z:-60,s:26,l:.4,a:.9,sx:.62});flash(.16);S.fx('trueno',.55,rnd(.85,1.1))},
  fin(l){st.finL=l+1},finHide(){st.finL=0},moment});

 /* ---------- momentos de cine dentro del juego ---------- */
 function moment(o){if(st.mom)endMom();st.mom=Object.assign({k:0,i:0,c:0},o,{e:0});st.duck=0;st.spin=0;h.classList.add('cine');tutHide();if(o.start)o.start();skipE.classList.add('on');if(st.lane!=null&&!AIR()){st.inv=Math.max(st.inv,.2)}}
 function endMom(){const o=st.mom;if(!o)return;st.mom=null;h.classList.remove('cine');skipE.classList.remove('on');st.act=st.act.filter(a=>a.t<a.l-.05&&!o.cut);st.inv=Math.max(st.inv,1);if(o.end)o.end()}
 function momStep(dt){const o=st.mom;if(!o)return;o.e+=dt;if(o.say&&!o.sd&&o.e>=(o.at||0)){o.sd=1;say(o.say,1)}while(o.ev&&o.i<o.ev.length&&o.ev[o.i][0]<=o.e){o.ev[o.i][1]();o.i++;if(!st.mom)return}o.c=sstep(0,.4,o.e)*(1-sstep(o.t-.45,o.t,o.e));if(o.e>=o.t)endMom()}
 function skipMom(){const o=st.mom;if(!o||o.e<.5)return;while(o.ev&&o.i<o.ev.length){o.ev[o.i++][1]()}o.cut=1;st.act=[];E.wv.visible=false;st.wv0=null;endMom()}

 /* ---------- generación: siempre hay una salida ---------- */
 const Tj=()=>st.mode==='agua'?[7.1,18]:[8.1,22];
 function speed(){if(!m)return 6;let b=m.inf?12.4+Math.min(10.5,(st.pt-st.tstart)*.054)+(RM?(RM.sp||0):0):lerp(m.spd[0],m.spd[1],st.prog);return b*(m.inf?AIR()?1.06:st.mode==='agua'?.96:1:1)}
 const hard=()=>m.inf?clamp(st.pt/150+(RM?.3:0),0,1):lerp(m.hard[0],m.hard[1],st.prog);
 function obst(k,x,s,o){const K=KINDS[k];if(!K){console.warn('falta',k);return}const b=Object.assign({k,K,x,s,y:K.y||0,ph:Math.random()*6.28,re:0,hit:false,done:false,flip:!K.noflip&&Math.random()<.5,x0:x},o||{});st.obs.push(b);return b}
 const coin=(x,y,s)=>{if(st.ks.length<NCOIN)st.ks.push({x,y,s,ph:s*.35})};
 function gen(){const v=Math.max(11,speed()),hd=hard();let gap=v*lerp(1.68,.8,hd);if(m.boss)gap=v*lerp(1.45,.84,hd);if(m.id==='1-4')gap=v*.625*(st.prog>.42?2:3)*1;const s=st.next;
  if(st.fkS)return false;if(st.bonus>0){bonusRow(s,v);st.next=s+v*.9;return true}
  if(m.len&&s>m.len*.985){st.next=1e9;return false}
  st.rowsN++;let done=m.row?m.row(g,s,v,gap):false;if(!done){if(AIR())air(s,v,gap,{ring:.36});else lane(s,v,gap)}
  if(st.jq&&st.jq.length&&s>st.jq[0]){st.jq.shift();const js=s-gap*.5;if(AIR())st.its.push({k:'jade',x:clamp(CX[st.pcx+1]+(Math.random()<.5?-1:1)*1.5,-1.9,1.9),y:clamp(CY[st.pcy]+rnd(-.8,.8),1.2,3.8),s:js});else{const l=pick([-1,0,1].filter(z=>Math.abs(z-st.pprev)===1));st.its.push({k:'jade',x:l*LW,y:st.jq.length%3===1?1.9:.8,s:js})}}
  st.next=s+gap*(st.wide||1);st.wide=1;return true}
 function trail(s0,s1,x0,x1,y0,y1){const n=Math.min(7,Math.floor((s1-s0)/1.75));for(let i=0;i<n;i++){const t=(i+.5)/n;coin(lerp(x0,x1,sstep(.1,.75,t)),lerp(y0,y1,sstep(.1,.75,t)),lerp(s0,s1,t))}}
 function extra(x,y,s){if(st.gold&&!st.goldOut){st.goldOut=true;st.its.push({k:'gold',x,y:y+.35,s});return true}
  if(st.pt-st.lastPow>14&&Math.random()<.55){st.lastPow=st.pt;st.its.push({k:pick(st.lives<3&&Math.random()<.5?['coco']:['iman','iman','turbo','coco','cafe']),x,y:y+.3,s});return true}return false}
 function lane(s,v,gap,typ,o){o=o||{};const O=P().ob,L=[-1,0,1],pr=st.plane,hd=hard();const near=L.filter(l=>Math.abs(l-pr)<=(gap/v>1.15?2:1)),t=st.pt;st.pprev=pr;const row={s,lane:pr,act:null};st.rows.push(row);const ex={};['thr','leap'].forEach(k=>{if(o[k])ex[k]=1});
  if(!typ){const r=Math.random();if(t-st.lastRamp>17&&Math.random()<.4)typ='ramp';else if(m.inf&&t-st.lastSec>55&&t>40&&Math.random()<.3)typ='secret';else typ=r<lerp(.3,.1,hd)?'b1':r<.5?'b2':r<.66?'low':r<.8?'high':r<.92?'mix':'cross'}
  if(typ==='cross'&&!O.cross)typ='b2';if(typ==='high'&&!O.high&&!o.k)typ='low';
  const s0=s-gap*.82,[vj,gr]=Tj(),bk=()=>o.k||pick(O.block);
  if(typ==='ramp'){const l=pick(near);row.lane=l;row.act='ramp';st.lastRamp=t;st.obs.push({ramp:true,x:l*LW,s,K:{},ph:0});const vy=10.6,T0=2*vy/gr,d=v*T0;for(let i=1;i<10;i++){const u=i/10;coin(l*LW,Math.max(.5,.95+vy*u*T0-.5*gr*u*T0*u*T0+.7),s+3.2+d*u)}st.its.push({k:'ring',x:l*LW,y:.95+vy*T0/4+.9,s:s+3.2+d*.5});trail(s0,s-3,pr*LW,l*LW,.7,.7);st.wide=1+d/gap;st.plane=l;return}
  if(typ==='secret'){const l=pick(L.filter(z=>z!==0));st.lastSec=t;row.lane=pr===l?0:pr;row.sec=l;st.its.push({k:'secret',x:l*LW,y:0,s});for(let i=0;i<4;i++)coin(l*LW,.7,s-7+i*1.7);st.plane=row.lane;return}
  let safe=pick(near);
  if(typ==='b1'){obst(bk(),pick(L.filter(l=>l!==safe&&(!g.first||st.rowsN>1||l===0||safe===0)))*LW,s,ex);if(g.first&&st.rowsN===1){st.obs.pop();safe=pick([-1,1]);obst(bk(),pr*LW,s,ex)}}
  else if(typ==='b2')L.filter(l=>l!==safe).forEach((l,i)=>obst(bk(),l*LW,s+(i?rnd(0,1.2):0),ex));
  else if(typ==='low'||typ==='high'){safe=pr;row.act=typ==='low'?'jump':'duck';const k=o.k||pick(O[typ]);if(KINDS[k].full)obst(k,0,s,ex);else L.forEach(l=>obst(o.k||pick(O[typ].filter(z=>!KINDS[z].full)),l*LW,s,ex))}
  else if(typ==='mix'){row.act='jump';const b=pick(L.filter(l=>l!==safe)),lk=O.low.filter(z=>!KINDS[z].full);if(!lk.length){L.filter(l=>l!==safe).forEach(l=>obst(bk(),l*LW,s,ex));row.act=null}else{obst(bk(),b*LW,s,ex);L.filter(l=>l!==b).forEach(l=>obst(pick(lk),l*LW,s))}}
  else if(typ==='cross'){const b=pick(L.filter(l=>l!==safe));obst(pick(O.cross),b*LW,s,{cr:b<safe?-1:1})}
  row.lane=safe;st.plane=safe;const T1=2*vj/gr;
  if(row.act==='jump'){const d=v*T1;trail(s0,s-d*.62,pr*LW,safe*LW,.7,.7);for(let i=0;i<5;i++){const u=(i+.5)/5;coin(safe*LW,.75+vj*u*T1-.5*gr*u*T1*u*T1,s-d*.5+d*u)}}
  else if(row.act==='duck'){trail(s0,s-1,pr*LW,safe*LW,.62,.5);coin(safe*LW,.45,s+.8)}
  else{const e=!m.boss&&extra(safe*LW,.7,s-gap*.42);if(Math.random()<.85)trail(s0+(e?gap*.5:0),s+1.4,e?safe*LW:pr*LW,safe*LW,.7,.7)}}
 g.lane=lane;
 const CX=[-1.75,0,1.75],CY=[1.15,2.5,3.85];
 function air(s,v,gap,o){o=o||{};const O=P().ob,hd=hard(),pcx=st.pcx,pcy=st.pcy,cand=[];for(let a=-1;a<=1;a++)for(let b=0;b<3;b++){const d=Math.abs(a-pcx)+Math.abs(b-pcy);if(d<=(hd<.4?1:2)&&(d>0||Math.random()<.3))cand.push([a,b])}const [a,b]=pick(cand);st.pcx=a;st.pcy=b;const X=CX[a+1],Y=CY[b];st.rows.push({s,x:X,y:Y,air:true});
  const n=o.thr||(st.rowsN<3?1:hd<.3?1+(Math.random()<.5):hd<.65?2:2+(Math.random()<.5)),used=new Set();
  for(let i=0;i<n;i++){const r=Math.random();
   if(!o.thr&&r<.4&&O.col&&!used.has('c')){const c=pick([-1,0,1].filter(z=>z!==a&&!used.has('x'+z)));if(c==null)continue;used.add('x'+c);obst(pick(O.col),CX[c+1],s);if(hd<.5)used.add('c')}
   else if(O.bird||o.thr){const free=[];for(let c=-1;c<=1;c++)for(let d=0;d<3;d++)if((c!==a||d!==b)&&!used.has('x'+c)&&!used.has(c+','+d)&&!(d===b&&Math.abs(c-a)<1))free.push([c,d]);if(o.thr&&i===0){const k=free.findIndex(f=>f[0]===pcx&&f[1]===pcy);if(k>=0)free.splice(0,free.length,free[k])}const f=pick(free);if(f){used.add(f[0]+','+f[1]);const k=o.thr?pick(['olla','llanta']):pick(O.bird);obst(k,CX[f[0]+1],s,{y:CY[f[1]]-(KINDS[k].h||1)*.5,thr:!!o.thr})}}}
  if(Math.random()<(o.ring==null?.34:o.ring))st.its.push({k:'ring',x:X,y:Y,s});const px=CX[pcx+1],py=CY[pcy];const e=!m.boss&&extra(lerp(px,X,.5),lerp(py,Y,.5)-.3,s-gap*.45);if(Math.random()<.9)trail(s-gap*(e?.36:.82),s-1.2,e?lerp(px,X,.6):px,X,e?lerp(py,Y,.6):py,Y)}
 g.air=air;
 function bonusRow(s,v){const w=Math.sin(s*.12);st.rows.push(AIR()?{s,x:w*1.6,y:2.3+Math.cos(s*.17),air:true}:{s,lane:Math.round(w),act:null});for(let i=0;i<5;i++){const z=s+i*v*.17;if(AIR())coin(Math.sin(z*.12)*1.6,2.3+Math.cos(z*.17)*1.2,z);else{coin(Math.round(Math.sin(z*.12))*LW,.7,z);if(i%2)coin(clamp(Math.round(Math.sin(z*.12))+(w>0?-1:1),-1,1)*LW,.7,z)}}}
 /* chispas en orden: las tres juntas, solo sirve la que sigue */
 g.gems=(s,need)=>{const o=[1,2,3].sort(()=>Math.random()-.5);const ln=o.indexOf(need)-1;o.forEach((n,i)=>st.its.push({k:'gem',n,x:(i-1)*LW,y:.95,s}));st.rows.push({s,lane:ln,act:null});st.plane=ln;st.wide=1.25};
 /* el tiburón apunta al carril donde vas (y a otro más); primero se ve la aleta y la marca */
 g.shark=(s,v,gap,n)=>{const L=[-1,0,1],a=st.plane,near=L.filter(l=>l!==a&&Math.abs(l-a)<=1),safe=pick(near);const bl=[a];if(n>1)bl.push(L.find(l=>l!==a&&l!==safe));bl.forEach(l=>obst('tibu',l*LW,s,{em:1}));st.rows.push({s,lane:safe,act:null});st.plane=safe;trail(s-gap*.5,s+2,safe*LW,safe*LW,.7,.7)};
 /* ritmo de La Mosquitia: una huella por pulso de la música (96 bpm) */
 g.beat=(s,v,gap)=>{const B=v*.625,N=Math.round(gap/B),pr=st.plane;const r=st.rowsN,hd=hard(),t=Math.random();const typ=r<4?['b1','low','b1'][r-1]:t<.22?'b1':t<.55?'b2':t<.75?'low':t<.88?'high':'mix';const k0=st.ks.length;lane(s,v,gap,typ);st.ks.length=k0;const row=st.rows[st.rows.length-1],l=row.lane;
  for(let j=1;j<N;j++){const u=j/N,x=u<.34&&N>2?pr:l;st.its.push({k:'huella',x:x*LW,y:0,s:s-gap+j*B})}if(row.act!=='jump'&&row.act!=='ramp')st.its.push({k:'huella',x:l*LW,y:0,s});else if(row.act==='jump')for(let i=0;i<3;i++)coin(l*LW,1.5+Math.sin((i+.5)/3*3.14)*.6,s-1.5+i*1.5)};
 g.turtleItem=s=>st.its.push({k:'tort',x:st.plane*LW,y:.1,s:s+4});
 g.ram=(s,v,gap)=>{if(AIR()){const a=pick([-1,0,1]),b=pick([0,1,2]);st.pcx=a;st.pcy=b;st.its.push({k:'ram',x:CX[a+1],y:CY[b],s});st.rows.push({s,x:CX[a+1],y:CY[b],air:true});trail(s-gap*.7,s-2,CX[a+1],CX[a+1],CY[b],CY[b]);return}const l=pick([-1,0,1].filter(z=>Math.abs(z-st.plane)<=1));st.its.push({k:'ram',x:l*LW,y:.95,s});st.rows.push({s,lane:l,act:null});st.plane=l;trail(s-gap*.7,s-2,l*LW,l*LW,.7,.7);st.wide=1.5};
 g.fork=(s,modes)=>{st.fkS=s;st.its.push({k:'fork',modes,s,x:0,y:0});const w=auto&&auto.way?modes.indexOf(auto.way(st)):Math.floor(Math.random()*3);st.rows.push(AIR()?{s,x:(Math.max(0,w)-1)*2.1,y:2.4,air:true}:{s,lane:Math.max(0,w)-1,act:null});banner(T('Vos decidís','You decide'),T('¿Agua, aire o tierra?','Water, air or land?'),T('Ponete frente al letrero','Line up with a sign'))};

 /* ---------- controles: respuesta inmediata, con salto en espera ---------- */
 let pd=null;const G1=new Gesto();
 function act(d){if(state!=='play'||paused)return;if(st.mom&&!st.mom.ctl&&d!=='left'&&d!=='right')return;if(st.phase!=='run')return;tutDone(d);
  if(AIR()){if(d==='tap')spin();return}
  if(d==='left'||d==='right'){const n=clamp(st.lane+(d==='left'?-1:1),-1,1);if(n!==st.lane){st.lane=n;st.tx=n*LW;S.fx(st.mode==='agua'?'remo':'aleteo',.3,1.2);if(st.mode==='agua')splash(st.x,0,4,.6);else if(st.y<.05)dust(st.x,3)}else st.roll+=(d==='left'?.12:-.12)}
  else if(d==='up'){if(st.y<=.02||st.air<.09)jump();else if(st.vy<0&&st.y<1.15)st.buf=st.t;else if(!st.jumpSpun)spin()}
  else if(d==='down'){if(st.y>.05){st.vy=Math.min(st.vy,-13);st.dq=true}else duck()}}
 function jump(){st.vy=Tj()[0];st.y=Math.max(st.y,.02);st.jump=true;st.duck=0;st.squash=.25;st.jumpSpun=false;st.buf=null;S.fx('salto',.5);if(st.mode==='agua')splash(st.x,0,10);else dust(st.x,6)}
 function duck(){st.duck=st.mode==='agua'?.74:.66;st.squash=-.2;S.fx('desliza',.45);if(st.mode!=='agua')dust(st.x,5);else splash(st.x,0,5,.6)}
 function spin(){if(st.mom||st.spin>0||st.spinCd>0)return;st.spin=.55;st.spinD=-st.spinD;st.spinCd=AIR()?2.2:.7;st.jumpSpun=true;st.spins++;pts(1);S.fx('aleteo',.6);if(st.spins%4===1)pop(T('¡Giro!','Spin!'),'g')}
 const down=e=>{if(e.target.closest('button,.rt-ui>*,.gm-res,.rt-scene'))return;e.preventDefault();if(paused)return;if(st&&st.mom&&!st.mom.ctl){pd={x:e.clientX,y:e.clientY,t:performance.now(),m:false,id:e.pointerId,mom:1};return}pd={x:e.clientX,y:e.clientY,t:performance.now(),m:false,id:e.pointerId};G1.th=clamp(E.W*.05,17,26);G1.down(e.clientX,e.clientY,e.timeStamp)};
 const move=e=>{if(!pd||e.pointerId!==pd.id||state!=='play')return;const dx=e.clientX-pd.x,dy=e.clientY-pd.y;
  if(AIR()){const k=2*7*Math.tan(E.cam.fov*Math.PI/360)/E.H*1.45;if(Math.abs(dx)+Math.abs(dy)>6||pd.m){pd.m=true;st.tx=clamp(st.tx+dx*k,-2.35,2.35);st.ty=clamp(st.ty-dy*k,.75,4.35);pd.x=e.clientX;pd.y=e.clientY;tutDone('drag')}return}
  if(pd.mom&&!(st.mom&&st.mom.ctl))return;const d=G1.move(e.clientX,e.clientY,e.timeStamp);if(d){pd.m=true;act(d)}};
 const up=e=>{if(!pd||e.pointerId!==pd.id)return;const g=pd.mom?null:G1.up(e.clientX,e.clientY,e.timeStamp);if(!pd.m&&st&&state==='play'){if(st.mom){if(performance.now()-pd.t<280)skipMom()}else if(AIR()){if(g==='tap')act('tap')}else if(g)act(g==='tap'?'up':g)}pd=null};
 h.addEventListener('pointerdown',down);h.addEventListener('pointermove',move);h.addEventListener('pointerup',up);h.addEventListener('pointercancel',()=>{pd=null;G1.cancel()});
 const held={};addEventListener('keyup',ku);function ku(e){held[e.key]=false}
 function key(e){const k=e.key;if(h.querySelector('.rt-scene')){if(k==='Enter'||k===' '){e.preventDefault();sceneSkip()}return}const o=p.querySelector('.gm-res.on')||(ui.firstChild&&ui);if(o){if(k==='Enter'&&document.activeElement.tagName!=='BUTTON'){const b=o.querySelector('[data-again],.gm-cta');b&&b.click()}return}const D={ArrowLeft:'left',a:'left',ArrowRight:'right',d:'right',ArrowUp:'up',w:'up',' ':'up',ArrowDown:'down',s:'down'}[k];
  if(k==='p'){paused?resume():pause();return}if(!D||state!=='play')return;e.preventDefault();held[k]=true;if(e.repeat)return;if(st.mom&&k===' ')return skipMom();if(AIR()){if(k===' ')act('tap')}else act(D)}
 let musW='';function pause(){if(vid&&!vid.paused){vid.pause()}if(state!=='play'||paused)return;paused=true;S.quiet();$('.rt-pause').hidden=false}
 function resume(){paused=false;last=0;$('.rt-pause').hidden=true;musicFor()}
 const vis=()=>{if(document.hidden){if(state==='play')pause();else{S.quiet();vid&&vid.pause()}}else if(state!=='play'){if(vid)vid.play().catch(()=>{});else if(!scn)musicFor()}};document.addEventListener('visibilitychange',vis);
 $('.rt-pz').onclick=e=>{e.stopPropagation();pause()};h.querySelector('[data-r]').onclick=e=>{e.stopPropagation();resume()};
 h.querySelector('[data-re]').onclick=e=>{e.stopPropagation();$('.rt-pause').hidden=true;paused=false;if(m.inf){leaveInf().then(()=>goInf())}else{endStory(false,true);launch(m)}};
 h.querySelector('[data-s]').onclick=e=>{e.stopPropagation();$('.rt-pause').hidden=true;paused=false;quit()};
 async function leaveInf(){const sc=infScore();state='x';await api.endRun('ruta',sc,Math.min(11,st.visited)).catch(()=>{})}
 function quit(){if(m&&m.inf){leaveInf();if(RM)return api.lobby();menu()}else{endStory(false,true);map()}}
 function back(){if(scn){sceneSkip();return true}if(state==='play'){paused?quit():pause();if(paused===false&&state!=='play')$('.rt-pause').hidden=true;return true}if(ui.dataset.v&&ui.dataset.v!=='menu'&&!RM){menu();return true}return false}

 /* ---------- se aprende jugando: una flecha y una palabra, solo la primera vez ---------- */
 let tk=null;const TU={left:T('Deslizá a la izquierda','Swipe left'),right:T('Deslizá a la derecha','Swipe right'),up:T('Deslizá arriba: saltá','Swipe up to jump'),down:T('Deslizá abajo: agachate','Swipe down to duck'),drag:T('Arrastrá el dedo para volar','Drag your finger to fly')};
 function tutShow(k){if(tk===k)return;tk=k;tut.className='rt-tut on '+k;tut.querySelector('b').textContent=TU[k]}
 function tutHide(){if(tk){tk=null;tut.className='rt-tut'}}
 function tutDone(d){if(!tk)return;const a=tk;if(a==='drag'?d==='drag':(a==='left'||a==='right')?(d==='left'||d==='right'):d===a){tdone[a==='right'?'left':a]=1;if(tdone.left&&tdone.up&&tdone.down)tdone.all=1;try{localStorage.setItem('hsg_ruta_tut',JSON.stringify(tdone))}catch(e){}tutHide()}}
 function tutTick(){if(auto||st.phase!=='run'||st.mom){tutHide();return 1}if(AIR()){if(!tdone.drag&&st.sec<6&&st.sec>.6)tutShow('drag');else if(tk==='drag')tutHide();return 1}
  const r=st.rows.find(r=>r.s>st.dist+.5);if(!r){tutHide();return 1}const eta=(r.s-st.dist)/Math.max(6,st.v);let k=null;
  if(eta<1.15&&eta>.12){if(r.act==='jump'&&st.y<.05)k='up';else if(r.act==='duck'&&st.duck<=0)k='down';else if(!r.act&&r.lane!==st.lane&&st.obs.some(o=>!o.ramp&&Math.abs(o.s-r.s)<2&&Math.abs(o.x-st.lane*LW)<.8))k=r.lane<st.lane?'left':'right'}
  if(k&&!tdone[k==='right'?'left':k]){tutShow(k);return eta<.66?.16:.7}tutHide();return 1}

 /* ---------- puntos, choques y premios ---------- */
 const infScore=()=>Math.min(Math.floor(st.score),Math.floor(13.2*st.rt));
 function pts(n){st.score+=n;scE.textContent=Math.floor(st.score)}
 function comboUp(){st.combo++;st.comboT=1.6;if(st.combo>st.maxCombo)st.maxCombo=st.combo;if(st.combo%15===0){pts(5);pop(T(`¡Combo ×${st.combo}!`,`Combo ×${st.combo}!`),'c');S.fx('combo_'+Math.min(5,st.combo/15),.6);if(st.combo%45===0)say('combo')}}
 function hurt(o){if(auto&&auto.log&&!(st.inv>0||st.pw.turbo>0||st.ram>0))auto.log.push([m.id,o.k,+st.pt.toFixed(1),+(o.s-st.dist).toFixed(1),+o.x.toFixed(1),+st.x.toFixed(2),+st.tx.toFixed(2),+st.y.toFixed(2),st.lane,st.mode,JSON.stringify(st.rows.slice(0,2).map(r=>[+(r.s-st.dist).toFixed(1),r.lane,r.act,r.x&&+r.x.toFixed(1),r.y&&+r.y.toFixed(1)]))]);if(st.inv>0||st.pw.turbo>0||st.ram>0){o.hit=true;o.re=1;if(st.pw.turbo>0||st.ram>0){o.fly=1;pts(2);S.fx('roce',.5);burst(8,o.x,.8,0,{k:'humo',add:false,l:.5,s:.7,gs:1,a:.5,sp:3})}return}
  o.hit=true;o.re=1;const K=o.K;S.fx('choque',.8);if(K.snd)setTimeout(()=>S.fx(K.snd,.95),120);shake(1);api.buzz([35,25,50]);pop(K.txt?L2(K.txt):T('¡Uy!','Oops!'),'h',clamp(o.x,-1.6,1.6),2.4);
  burst(9,st.x,st.y+1,.3,{k:'estrella',sp:4,l:.7,s:.4,add:false});if(st.mode==='agua')splash(st.x,0,12);else if(st.mode==='tierra')dust(st.x,8);else burst(6,st.x,st.y+.8,.2,{k:'pluma',add:false,g:1.2,sp:2,l:1.1,s:.3});
  st.combo=0;if(st.shield){st.shield=0;st.inv=1.3;lives();pop(T('¡El coco te salvó!','Saved by the coconut!'),'g');return}
  st.hitsN++;st.lives--;lives();lvE.classList.remove('sk');void lvE.offsetWidth;lvE.classList.add('sk');st.hurt=.95;st.inv=2;st.v*=.5;if(m.hit)m.hit(g);if(st.lives<=0)return lose();if(Math.random()<.6)setTimeout(()=>!dead&&state==='play'&&say('choque'),450)}
 function take(it){const k=it.k;if(k==='gem'){if(it.n===(st.gem||0)+1){it.got=true;st.its.forEach(o=>{if(o.k==='gem')o.got=true});spark(it.x,it.y,22);S.fx('jade',1);S.fx('estrella',.6);shake(.35);pts(10);api.buzz([20,30,20]);st.slowT=.45;m.gem(g,it.n)}else{it.got=true;S.fx('derrota',.4);st.combo=0;st.its.forEach(o=>{if(o.k==='gem')o.got=true});pop(T(`Primero la ${(st.gem||0)+1}`,`Number ${(st.gem||0)+1} first`),'h')}return}
  if(k==='ram'){it.got=true;st.ram=.01;st.ramT=0;S.fx('poder',1);S.fx('slowmo_out',.5);spark(it.x,it.y,20);pop(T('¡Mango turbo!','Turbo mango!'),'p');api.buzz(30);return}
  it.got=true;
  if(k==='huella'){st.steps=(st.steps||0)+1;st.bestSteps=Math.max(st.bestSteps||0,st.steps);pts(st.steps%8===0?3:1);comboUp();S.fx('combo_'+(1+(st.steps-1)%5),.3);fx({k:'halo',x:it.x,y:.25,z:0,s:1.2,gs:2,l:.35,a:.8});if(st.steps%16===0)pop(T(`¡${st.steps} huellas!`,`${st.steps} steps!`),'c');return}
  if(k==='tort'){st.tort=Math.min(12,st.tort+1);S.fx('jade',.7);spark(it.x,.5,8);pop('+1 🐢','g');return}
  spark(it.x,it.y,12);api.buzz(14);
  if(k==='jade'){st.jade++;pts(5);S.fx('jade',.9,1+st.jade*.03);pop(m.jade?`${st.jade}/${m.jade}`:'+5','j');if(m.jade&&st.jade===m.jade)pop(T('¡Todo el jade!','All the jade!'),'c');return}
  if(k==='ring'){st.rings++;pts(3);S.fx('combo_'+(1+(st.rings-1)%5),.55);const s=m.ring?m.ring(g):'+3';pop(s,'g');st.v+=.8;fx({k:'anillo',x:it.x,y:it.y,z:0,s:2.5,gs:7,l:.35,a:.9});return}
  if(k==='gold'){api.goldGot();api.sx('reveal_epico',.6);return}
  if(k==='secret'){st.bonus=7.5;st.obs=st.obs.filter(o=>o.s<st.dist+2);st.rows=st.rows.filter(r=>r.s<st.dist);st.next=st.dist+10;S.fx('corazon',.8);pop(T('¡Desvío secreto!','Secret detour!'),'c');return}
  S.fx('poder',.8);if(k==='coco'){st.shield=1;lives();pop(T('¡Coco escudo!','Coconut shield!'),'p')}
  else{st.pw[k]={iman:8,turbo:4.2,cafe:5.5}[k];pop({iman:T('¡Baleada imán!','Baleada magnet!'),turbo:T('¡Mango turbo!','Mango turbo!'),cafe:T('¡Cafecito… despacio!','Coffee… slow down!')}[k],'p')}say({iman:'iman',turbo:'turbo',coco:'escudo',cafe:'lento'}[k])}

 /* ---------- terminar, perder, reintentar ---------- */
 async function lose(msg){if(state!=='play')return;state='dead';st.endT=0;st.mom=null;h.classList.remove('cine');skipE.classList.remove('on');tutHide();S.loop(null);S.fx('derrota',.7);
  if(m.inf){S.music(null);const sc=infScore(),t0=performance.now(),mode=P();if(!RM&&sc>api.best('ruta')&&api.best('ruta')>0)setTimeout(()=>say('record',1),500);const res=await api.endRun('ruta',sc,Math.min(11,st.visited));if(dead)return;setTimeout(()=>{if(dead)return;hud.hidden=true;api.result(G,res,()=>goInf(),`<div class="gm-lvinfo">📍 ${EN()?mode.en:mode.es} · ${T(`${st.visited} ${st.visited===1?'zona':'zonas'} · ${st.coins} monedas · combo ×${st.maxCombo}`,`${st.visited} ${st.visited===1?'zone':'zones'} · ${st.coins} coins · combo ×${st.maxCombo}`)}</div>`)},Math.max(0,1100-(performance.now()-t0)));return}
  setTimeout(()=>{if(dead||state!=='dead')return;say('perder',1);hud.hidden=true;const pc=Math.round(st.prog*100),c=st.cpData&&st.cpData.dist>5||st.cpData&&st.cpData.ph>0;
   show('lose',`<div class="rt-card lose"><img src="img/pet/c_dizzy_h.webp" alt=""><h3>${msg||T('¡Casi!','So close!')}</h3><div class="rt-pg"><u style="width:${pc}%"></u></div><p>${T(`Llegaste al ${pc}%`,`You got to ${pc}%`)}</p><button type="button" class="gm-cta big" data-a>↻ ${c?T('Seguir desde el punto de control','Continue from checkpoint'):T('Otra vez','Try again')}</button><button type="button" class="gm-link" data-b>‹ ${T('Mapa','Map')}</button></div>`);
   ui.querySelector('[data-a]').onclick=()=>{hide();reset(st.cpData);begin(true)};ui.querySelector('[data-b]').onclick=()=>{endStory(false,true);map()}},750)}
 g.lose=lose;
 async function win(){if(state!=='play')return;state='won';st.endT=0;tutHide();h.classList.remove('cine');skipE.classList.remove('on');S.loop(null);S.fx('victoria',.9);api.confetti();api.buzz([30,50,30,50,80]);const l=VZ[m.fin];if(l)say(m.fin,1);const me=m,t0=performance.now(),i=MISSIONS.indexOf(m);const res=await endStory(true);if(dead)return;const wait=Math.max(1500,((l&&l['dur_'+LANG()])||1.4)*1000+350)-(performance.now()-t0);await new Promise(r=>setTimeout(r,Math.max(0,wait)));if(dead||m!==me)return;hud.hidden=true;
  if(m.cout&&!seen(m.cout))await scene(m.cout);if(dead||m!==me)return;musicFor();winCard(res,i)}
 g.win=win;
 function winCard(r,i){const nx=MISSIONS[i+1],fin=!nx;const n=r.s3.filter(Boolean).length;
  show('win',`<div class="rt-card win${fin?' fin':''}"><small>${fin?T('Capítulo 1 completo','Chapter 1 complete'):T(`Misión ${m.id} superada`,`Mission ${m.id} complete`)}</small><h3>${fin?T('¡El primer pedazo!','The first piece!'):EN()?m.en:m.es}</h3><div class="rt-stars">${[0,1,2].map(k=>`<i class="${k<n?'on':''}" style="--d:${.25+k*.35}s">★</i>`).join('')}</div>
   <ul>${m.st.map((s,k)=>`<li class="${r.s3[k]?'ok':''}">${r.s3[k]?'✓':'○'} ${L2(s)}</li>`).join('')}</ul>${r.tokens||r.cacao?`<div class="rt-pay">${r.tokens?`<span><img src="img/coin.png" alt="">+${r.tokens}</span>`:''}${r.cacao?`<span>🍫 +${r.cacao}</span>`:''}</div>`:''}
   ${r.guest?`<p>${T('Creá tu cuenta para guardar tus estrellas y ganar tokens.','Create your account to keep your stars and earn tokens.')}</p>`:r.off?`<p>${T('No se pudo guardar en línea. Jugala otra vez cuando tengás conexión.','It could not be saved online. Play it again when you are connected.')}</p>`:''}
   ${fin?`<p class="nx">${T('Faltan cinco pedazos… y una sombra anda suelta. Próxima parada: Pico Bonito.','Five pieces to go… and a shadow is on the loose. Next stop: Pico Bonito.')}</p>`:''}
   <button type="button" class="gm-cta big" data-a>${nx?`${T('Siguiente','Next')}: ${EN()?nx.en:nx.es} ›`:T('Volver al mapa','Back to the map')}</button><div class="rt-row"><button type="button" class="gm-link" data-c>↻ ${T('Repetir','Replay')}</button><button type="button" class="gm-link" data-b>‹ ${T('Mapa','Map')}</button></div></div>`);
  for(let k=0;k<n;k++)setTimeout(()=>!dead&&S.fx('estrella',.7,1+k*.12),300+k*350);if(n===3)setTimeout(()=>!dead&&state==='won'&&say('estrella',1),1400);
  ui.querySelector('[data-a]').onclick=()=>nx?brief(i+1):map();ui.querySelector('[data-c]').onclick=()=>launch(m);ui.querySelector('[data-b]').onclick=()=>map()}

 /* ---------- lanzar una misión ---------- */
 const PRE={};function prefetch(u){if(PRE[u])return;PRE[u]=1;fetch(u).then(r=>r.ok&&r.blob()).catch(()=>{})}
 function busy(on){let l=$('.rt-wait');if(on&&!l){l=document.createElement('div');l.className='rt-wait';l.innerHTML='<img src="img/pet/c_happy_h.webp" alt=""><i></i>';h.appendChild(l)}else if(!on&&l){l.classList.add('off');setTimeout(()=>l.remove(),350)}}
 async function launch(x){const tkn=launch.n=(launch.n||0)+1;m=x;S.quiet();state='x';hide();hud.hidden=true;busy(!m.cin||seen(m.cin));const ld=E.load(PLACES[m.place]);(m.fx||[]).forEach(k=>S.load('fx/'+k));warmVoice([m.ini,m.fin,...(m.vo||[]),'choque','pelito','perder','combo','iman','turbo','escudo','lento']);
  if(m.cin&&!seen(m.cin))await scene(m.cin);if(dead||launch.n!==tkn)return;busy(true);try{await ld}catch(e){busy(false);api.toast(T('No se pudo cargar. Revisá tu conexión.','Could not load. Check your connection.'));return map()}if(dead||launch.n!==tkn)return;
  st=null;reset();busy(false);run={t0:performance.now(),p:server()?api.rpc('ruta_start',{m:m.id}).catch(e=>{console.warn(e);return null}):null};begin(false);
  const nx=MISSIONS[MISSIONS.indexOf(m)+1];setTimeout(()=>{if(dead)return;[m.cout,nx&&nx.cin].forEach(c=>c&&!seen(c)&&preVid(c))},4000)}
 function begin(re){state='play';hud.hidden=false;last=0;st.v=re?8:m.inf?7:9;if(m.boss)S.load('fx/chatarra_loop');musicFor();api.track(m.id||'inf');if(!re){say(m.ini,1);setTimeout(()=>!dead&&state==='play'&&!st.mom&&placeBanner(),m.inf?300:3300)}st.inv=re?1.6:0}
 async function goInf(){const tkn=launch.n=(launch.n||0)+1;m={id:'inf',inf:true,place:INF.start,len:0,row:infRow,tick:infTick,fork:(g,md)=>{const c=INF.by[md].filter(x=>x!==curP);return pick(c.length?c:INF.by[md])},hud:()=>RM?`🎯 ${RM.goal}`:''};S.quiet();hide();state='x';busy(true);warmVoice(['choque','pelito','perder','record','combo','iman','turbo','escudo','lento','tiburon']);['tiburon_salta','chapuzon','trueno','rayo','bum_grave','latido','slowmo_in','slowmo_out','cohete_revienta'].forEach(k=>S.load('fx/'+k));
  try{await E.load(PLACES[m.place])}catch(e){busy(false);api.toast(T('No se pudo cargar. Revisá tu conexión.','Could not load. Check your connection.'));return RM?api.lobby():menu()}if(dead||launch.n!==tkn)return;st=null;reset();st.rt=0;st.fkT=27;st.lpC=34;busy(false);api.startRun('ruta');begin(false)}
 function infRow(g,s,v,gap){if(curP==='mar'&&st.rowsN%4===0&&st.pt>10){if(Math.random()<.6)g.shark(s,v,gap,hard()>.5?2:1);else lane(s,v,gap,'high',{k:'tibsalto',leap:1});return true}return false}
 function infTick(){if(st.phase!=='run'||st.fkS||st.mom)return;st.fkT-=g.dt;st.lpC-=g.dt;if(curP==='feria'&&Math.random()<g.dt*.5)firework();if(curP==='torm'){st.thT=(st.thT||3)-g.dt;if(st.thT<=0){st.thT=rnd(5,9);g.thunder()}}
  if(curP==='mar'&&st.lpC<=0&&st.fkT>7){st.lpC=80;INF.leap(g);st.leapt=false}
  if(st.fkT<=0&&st.bonus<=0){st.fkT=30;const s=Math.max(st.next,st.dist+st.v*2.2);g.fork(s,['agua','aire','tierra'])}}

 /* ---------- pantallas ---------- */
 function show(v,html){ui.dataset.v=v;ui.innerHTML=html;ui.className='rt-ui on '+v}
 function hide(){ui.dataset.v='';ui.innerHTML='';ui.className='rt-ui'}
 function idle(){m=null;state='menu';paused=false;hud.hidden=true;st=null;if(!E.tx[PLACES[CAP.first].atlas]){E.load(PLACES[CAP.first]).then(()=>{if(!dead&&state==='menu'){curP=null;reset()}}).catch(()=>{});const k=curP;curP=k;st=blank();st.mode=PLACES[k].mode;if(st.mode==='aire')st.y=2.4}else{curP=null;reset()}musicFor()}
 function total(){return MISSIONS.reduce((a,x)=>a+starsOf(x.id),0)}
 function menu(){if(state!=='menu')idle();const b=api.best('ruta'),n=MISSIONS.findIndex((x,i)=>openM(i)&&!starsOf(x.id));
  show('menu',`<div class="rt-tb"><button type="button" data-x aria-label="${T('Salir a la sala','Back to game room')}">‹</button><button type="button" data-mu aria-label="${T('Música','Music')}">${api.musOk()?'🔊':'🔇'}</button></div><div class="rt-title"><small>Colmillín</small><h1>Ruta<br>Catracha</h1><p>${T('Un corazón roto en seis pedazos. Un país por recorrer.','A heart in six pieces. A whole country to cross.')}</p></div><div class="rt-menu"><button type="button" class="rt-big" data-h><b>${T('Historia','Story')}</b><span>${T('Capítulo 1','Chapter 1')} · ★ ${total()}/${MISSIONS.length*3}</span></button><button type="button" class="rt-big b" data-i><b>${T('Infinito','Endless')}</b><span>${b?T('Tu récord','Your record')+': '+b:T('¿Hasta dónde llegás?','How far can you go?')}</span></button><div class="rt-row"><button type="button" class="gm-link" data-e>🎬 ${T('Escenas','Scenes')}</button><button type="button" class="gm-link" data-r>📊 ${T('Ranking','Ranking')}</button></div></div>`);
  ui.querySelector('[data-h]').onclick=()=>{api.warm();S.fx('poder',.5);n===0&&!PR.seen.length?brief(0):map()};ui.querySelector('[data-i]').onclick=()=>{api.warm();goInf()};ui.querySelector('[data-e]').onclick=()=>gallery();ui.querySelector('[data-r]').onclick=()=>api.ranking('ruta');ui.querySelector('[data-x]').onclick=()=>api.lobby();ui.querySelector('[data-mu]').onclick=()=>{api.mute();menu();musicFor()}}
 /* siluetas de los capítulos que vienen */
 const SIL={2:'M0 60 L0 44 Q18 40 30 26 L46 8 L58 24 L72 14 L92 36 Q106 44 120 42 L120 60Z',3:'M0 60 V50 H22 V44 H30 V37 H38 V30 H46 V22 H52 V12 H68 V22 H74 V30 H82 V37 H90 V44 H98 V50 H120 V60Z',4:'M0 60 V38 Q20 22 40 34 Q58 12 80 30 Q100 20 120 36 V60Z M10 50 H46 V52 H10Z',5:'M0 60 V44 H14 V34 H26 V44 H36 V26 L42 18 L48 26 V36 H60 V22 L66 12 L72 22 V44 H84 V36 H98 V46 H120 V60Z',6:'M0 60 V54 Q22 52 40 34 L56 14 Q60 10 64 14 L80 34 Q98 52 120 54 V60Z'};
 function map(){if(state!=='menu')idle();const cur=MISSIONS.findIndex((x,i)=>openM(i)&&!starsOf(x.id));
  show('map',`<div class="rt-mapw"><div class="rt-hd"><button type="button" class="gm-link" data-b>‹</button><b>${T('El viaje de Colmillín','Colmillín’s journey')}</b><span>★ ${total()}/${MISSIONS.length*3}</span></div><section class="rt-ch on"><header><small>${T('Capítulo','Chapter')} 1 · ${L2(CAPS[0].pl)}</small><h2>${EN()?CAPS[0].en:CAPS[0].es}</h2></header><div class="rt-path">${MISSIONS.map((x,i)=>{const o=openM(i),n=starsOf(x.id);return `<button type="button" class="rt-node${i===cur?' cur':''}${o?'':' lock'}" data-m="${i}" ${o?'':'disabled'} style="--i:${i}"><span class="ic" style="background-image:url('${IMG}n_${x.place}.webp?v=${VER}')"><u>${o?x.ic:'🔒'}</u></span><span><b>${i+1}. ${EN()?x.en:x.es}</b><i class="ss">${[1,2,3].map(k=>`<u class="${n>=k?'on':''}">★</u>`).join('')}</i></span></button>`}).join('')}</div></section>
   ${CAPS.slice(1).map(c=>`<section class="rt-ch off"><svg viewBox="0 0 120 60" preserveAspectRatio="none" aria-hidden="true"><path d="${SIL[c.n]||SIL[2]}"/></svg><small>${T('Capítulo','Chapter')} ${c.n}</small><h2>${EN()?c.en:c.es}</h2><span>${T('Próximamente','Coming soon')}</span></section>`).join('')}</div>`);
  ui.querySelector('[data-b]').onclick=()=>menu();ui.querySelectorAll('[data-m]').forEach(b=>b.onclick=()=>{api.warm();S.fx('moneda',.5);brief(+b.dataset.m)});const c=ui.querySelector('.cur');c&&c.scrollIntoView({block:'center'})}
 function brief(i){const x=MISSIONS[i],k=PR.mask[x.id]||0,n=starsOf(x.id);if(state!=='menu')idle();show('brief',`<div class="rt-card"><small>${T('Misión','Mission')} ${x.id}</small><h3>${x.ic} ${EN()?x.en:x.es}</h3><p class="gl">${L2(x.goal)}</p><ul>${x.st.map((s,j)=>`<li class="${(k>>j&1)||(j===0&&n)?'ok':''}">★ ${L2(s)}</li>`).join('')}</ul><button type="button" class="gm-cta big" data-a>▶ ${T('Jugar','Play')}</button><button type="button" class="gm-link" data-b>‹ ${T('Mapa','Map')}</button></div>`);
  E.load(PLACES[x.place]).catch(()=>{});if(x.cin&&!seen(x.cin))preVid(x.cin);ui.querySelector('[data-a]').onclick=()=>{api.warm();launch(x)};ui.querySelector('[data-b]').onclick=()=>map()}
 function gallery(){show('gal',`<div class="rt-mapw"><div class="rt-hd"><button type="button" class="gm-link" data-b>‹</button><b>🎬 ${T('Escenas','Scenes')}</b><span></span></div><div class="rt-gal">${Object.entries(CINES).map(([c,x])=>{const o=seen(c);return `<button type="button" data-c="${c}" ${o?'':'disabled'} style="${o?`background-image:url('${VID+c}.jpg?v=${VER}')`:''}"><b>${o?(EN()?x.en:x.es):'🔒'}</b></button>`}).join('')}</div></div>`);
  ui.querySelector('[data-b]').onclick=()=>menu();ui.querySelectorAll('[data-c]').forEach(b=>b.onclick=async()=>{api.warm();S.quiet();await scene(b.dataset.c);if(!dead)musicFor()})}

 /* ---------- escenas de cine: video si se puede; si no, cuadro fijo con movimiento y voz ---------- */
 const vidB={},saver=()=>{const c=navigator.connection;return !!(c&&(c.saveData||/2g/.test(c.effectiveType||'')))};let vid=null,scn=null;
 function preVid(c){const k=c+'_'+LANG();if(vidB[k]||saver()||PRE['v'+k])return;PRE['v'+k]=1;fetch(VID+k+'.mp4?v='+VER).then(r=>r.ok?r.blob():null).then(b=>{if(b&&!dead)vidB[k]=URL.createObjectURL(b)}).catch(()=>{});const i=new Image();i.src=VID+c+'.jpg?v='+VER}
 function sceneStop(){if(!scn)return;const s=scn;scn=null;cancelAnimationFrame(s.raf);clearTimeout(s.to);if(vid){vid.pause();vid.removeAttribute('src');vid.load();vid=null}S.stopVoice();s.el.classList.add('off');setTimeout(()=>s.el.remove(),380);s.ok()}
 function sceneSkip(){sceneStop()}
 function scene(c){return new Promise(ok=>{markSeen(c);const el=document.createElement('div');el.className='rt-scene';el.innerHTML=`<div class="still" style="background-image:url('${VID+c}.jpg?v=${VER}')"></div><p></p><button type="button">${T('Saltar','Skip')} ›</button>`;h.appendChild(el);const s=scn={el,ok,raf:0};el.querySelector('button').onclick=e=>{e.stopPropagation();sceneStop()};
   const cap=el.querySelector('p'),k=c+'_'+LANG(),D=SUBS[c]||{};let playing=false;
   const still=()=>{if(playing||scn!==s)return;playing=true;el.classList.add('kb');const v=(CINES[c]||{}).v||[];Promise.all(v.map(x=>S.load(x+'_'+LANG()))).then(()=>{let i=0;const nx=()=>{if(scn!==s)return;if(i>=v.length)return sceneStop();const l=VZ[v[i]]||{},d=S.voice(v[i]+'_'+LANG())||l['dur_'+LANG()]||2.5;cap.textContent=l[LANG()]||'';cap.className='on '+(l.who||'');i++;s.to=setTimeout(nx,d*1000+650)};s.to=setTimeout(nx,900)})};
   if(saver()){still();return}
   const V=vid=document.createElement('video');V.playsInline=true;V.setAttribute('playsinline','');V.preload='auto';V.poster=VID+c+'.jpg?v='+VER;V.muted=!api.sndOk();V.src=vidB[k]||VID+k+'.mp4?v='+VER;V.onended=()=>scn===s&&sceneStop();const bad=()=>{if(scn!==s||playing)return;if(vid===V)vid=null;V.remove();still()};V.onerror=bad;V.onplaying=()=>{playing=true;clearTimeout(s.to);el.classList.add('pl')};
   el.prepend(V);s.to=setTimeout(()=>{if(!playing)bad()},7000);V.play().catch(e=>{if(e&&e.name==='NotAllowedError'){V.muted=true;V.play().catch(bad)}else if(e&&e.name!=='AbortError')bad()});
   const subs=D.subs||[];const f=()=>{if(scn!==s)return;s.raf=requestAnimationFrame(f);if(!playing||vid!==V)return;const t=V.currentTime,l=subs.find(x=>t>=x.t0&&t<=x.t1);const x=l?l[LANG()]||l.es:'';if(cap.textContent!==x){cap.textContent=x;cap.className=x?'on':''}};f()})}

 /* ---------- cambio de lugar: sube entre nubes y baja en el siguiente ---------- */
 let cloudT=0;function goTo(pl){st.phase='up';st.tr=0;st.np=pl;st.nr=0;st.duck=0;tutHide();S.fx('aleteo',.9);S.fx('viento_loop',.35);E.load(PLACES[pl]).then(()=>{st.nr=1}).catch(()=>{st.nr=-1});for(let i=0;i<14;i++)coin(Math.sin(i*.8)*1.2,2+i*.42+Math.cos(i*.8)*.5,st.dist+9+i*2.1)}
 function trans(dt){st.tr+=dt;const t=st.tr,Q=m.boss?1.5:1;
  if(st.phase==='up'){st.ty=2.2+sstep(0,1.5,t*Q)*7;st.wh=sstep(.75,1.7,t*Q);if(t*Q>1.9&&st.nr){if(st.nr<0){st.phase='down';st.tr=0;return}useP(st.np);st.obs=[];st.rows=[];st.ks=[];st.its=[];st.sec=0;st.lane=0;st.tx=0;st.plane=0;st.pcx=0;st.pcy=1;st.visited++;st.phase='down';st.tr=0;st.y=8;st.next=st.dist+speed()*(1.7/Q+2.1);if(m.boss){musicFor();check(true);flag()}}}
  else{const t2=t*Q;st.wh=1-sstep(.1,1.25,t2);const b=AIR()?2.4:0;st.ty=lerp(8,b,sstep(0,1.55,t2));if(!st.bn&&t2>.35){st.bn=true;placeBanner()}if(t2>1.6){st.bn=false;st.phase='run';st.wh=0;st.y=b;st.vy=0;st.ty=2.4;st.tx=0;st.lane=0;if(st.mode==='agua'){splash(st.x,0,16,1.3);S.fx('chapuzon',.5)}else if(st.mode==='tierra'){dust(st.x,12);S.fx('aterriza',.7)}st.squash=-.25;if(!AIR())shake(.35)}}
  cloudT-=dt;if(cloudT<0&&(st.phase==='up'?t>.2:t<.7)){cloudT=.035;const a=Math.random()*6.28,r=rnd(1,4.5);fx({k:pick(['nube','nube2']),add:false,x:st.x+Math.cos(a)*r,y:st.y+1.5+Math.sin(a)*r*1.2,z:-26,vz:34,l:.95,s:rnd(3,6),gs:2,a:.85,r:0,vr:rnd(-.2,.2)})}
  st.x=damp(st.x,Math.sin(t*2.2)*.8,3,dt);st.y=damp(st.y,st.ty,9,dt)}
 /* ---------- piloto automático (pruebas y video): juega con las mismas reglas que una persona ---------- */
 function pilot(){if(st.phase!=='run'||st.mom&&!st.mom.ctl)return;const r=st.rows.find(r=>r.s>st.dist-(r.air?1.1:.2));if(!r)return;const d=r.s-st.dist,v=Math.max(6,st.v);if(auto.err&&r.er==null)r.er=Math.random()<auto.err;if(r.er)return;
  if(AIR()){if(!r.air)return;const j=auto.jade&&st.its.find(i=>i.k==='jade'&&i.s>st.dist&&i.s<r.s);st.tx=j?j.x:r.x;st.ty=j?j.y-.65:r.y-.65;if(auto.spin&&Math.random()<.004)act('tap');return}
  if(auto.sec&&r.sec&&d<v*1.2){if(st.lane!==r.sec)act(st.lane<r.sec?'right':'left');return}
  const jd=auto.jade&&st.its.find(i=>(i.k==='jade'||i.k==='tort')&&i.s>st.dist-.2&&i.s<r.s-1.5);const L=jd?Math.round(jd.x/LW):r.lane;
  const o=st.obs.find(o=>!o.ramp&&!o.K.full&&o.s>st.dist-1.4&&o.s<st.dist+1.6&&Math.abs(o.x-L*LW)<1.2);if(st.lane!==L&&!o&&(d<v*1.15||jd)&&st.y<1.6){act(st.lane<L?'right':'left');return}
  if(jd&&jd.y>1.5&&st.lane===L&&st.y<.02&&jd.s-st.dist<v*.3)act('up');
  const [vj,gr]=Tj();if(r.act==='jump'&&st.y<.02&&d<v*vj/gr*1.02)act('up');if(r.act==='duck'&&st.duck<=0&&d<v*.33)act('down');if(st.y>1.9&&auto.spin&&!st.jumpSpun&&st.vy>0)spin()}

 /* ---------- simulación ---------- */
 function step(dt){st.t+=dt;g.dt=dt;E.U.uTime.value=st.t;if(st.shake>0)st.shake=Math.max(0,st.shake-dt*2.6);if(st.fl>0)st.fl=Math.max(0,st.fl-dt*2.4);
  if(state==='menu'||state==='x'){st.dist+=5*dt;st.v=5;st.y=AIR()?2.4+Math.sin(st.t*2)*.12:0;st.ty=2.4;return}
  if(state==='dead'){st.endT+=dt;st.v=damp(st.v,0,3.2,dt);st.dist+=st.v*dt;if(AIR())st.y=Math.max(.9,st.y-dt*1.3);else st.y=Math.max(0,st.y-dt*6);return}
  if(state==='won'){st.endT+=dt;st.v=damp(st.v,7,1.5,dt);st.dist+=st.v*dt;st.x=damp(st.x,0,3,dt);st.y=damp(st.y,AIR()?2.6+Math.sin(st.t*2)*.2:0,4,dt);if(!AIR()&&st.endT%1.1<dt&&st.endT<4)st.spin=.55;if(st.spin>0)st.spin-=dt;return}
  st.pt+=dt;st.sec+=dt;const w=st.pw;for(const k in w)if(w[k]>0){w[k]-=dt;if(w[k]<=0){w[k]=0;if(k==='turbo')st.inv=Math.max(st.inv,1)}}
  if(st.inv>0)st.inv-=dt;if(st.hurt>0)st.hurt-=dt;if(st.spin>0)st.spin-=dt;if(st.spinCd>0)st.spinCd-=dt;if(st.comboT>0){st.comboT-=dt;if(st.comboT<=0)st.combo=0}if(st.duck>0)st.duck-=dt;
  const vt=speed()*(w.turbo>0?1.5:1)*(st.phase!=='run'?1.25:1)*(st.ram>0?1.7:1);st.v=damp(st.v,vt,st.hurt>0?1.2:2.6,dt);const d0=st.dist;st.dist+=st.v*dt;const dd=st.dist-d0;
  st.dm+=dd;if(st.dm>10){st.dm-=10;pts(1)}if(m.inf&&api.goldDue(st.rt))st.gold=true;
  st.prog=m.inf?0:m.prog?m.prog(g):clamp(st.dist/m.len,0,1);
  if(st.phase!=='run')trans(dt);else{if(st.bonus>0){st.bonus-=dt;if(st.bonus<=0){st.bonus=0;st.next=Math.max(st.next,st.dist+st.v*1.6)}}
   if(auto)pilot();let n=0;while(st.next<st.dist+Math.max(62,st.v*3.6)&&st.ks.length<NCOIN-16&&n++<6)if(!gen())break;
   if(st.cps&&st.cps.length&&st.dist>st.cps[0]){st.cps.shift();check()}
   if(m.tick&&!st.mom)m.tick(g);if(state!=='play')return;if(m.len&&st.prog>=1&&!st.mom)return win();move2(dt)}
  ramStep(dt);rivStep(dt);collide(dd);
  st.hist.unshift({d:st.dist,x:st.x,y:st.y});if(st.hist.length>90)st.hist.pop()}
 function ramStep(dt){if(!st.ram)return;st.ramT+=dt;const r=g.riv;if(!r)return st.ram=0;const u=st.ramT/.55;r.z=lerp(-15.5,-1.9,sstep(0,1,u));if(!AIR())st.tx=lerp(st.tx,r.x,.2);if(u>=1){st.ram=0;st.lane=clamp(Math.round(st.x/LW),-1,1);st.tx=st.lane*LW;st.inv=1.2;st.slowT=.5;r.scare=1.6;r.back=1;shake(1);S.fx('explosion',.7);S.fx('olla',.9);api.buzz([50,30,80]);pts(15);pop(T('¡ZAS!','BAM!'),'c',r.x,2.6);burst(12,r.x,1.4,-1.6,{k:'chispa',sp:6,l:.6,s:.8});burst(6,r.x,1.2,-1.6,{k:'humo',add:false,sp:3,l:.8,s:1.4,gs:2,a:.55});['piezas','olla'].forEach((k,i)=>g.actor({k,per:1,l:1.2,upd(a,t){a.x=r.x+(i?3.5:-3)*t;a.y=r.y+1.6+5*t-8*t*t;a.z=-1.6+t*2;a.w=i?.9:1.7;a.rot=t*(i?6:-5)}}));m.ram(g)}}
 function rivStep(dt){const r=g.riv;if(!r)return;r.t+=dt;if(r.scare>0)r.scare-=dt;if(r.thr>0)r.thr-=dt;const nx=st.obs.find(o=>o.thr&&o.s-st.dist>st.v*1.35);if(nx){const tt=(nx.s-st.dist)/Math.max(8,st.v);r.tx=nx.K.full?0:nx.x;if(tt<1.75){if(!nx.tw){nx.tw=1;r.thr=.6;if(Math.random()<.16)say('burla')}}}else if(Math.random()<dt*.7)r.tx=pick([-1,0,1])*LW;
  r.x=damp(r.x,r.tx,4,dt);if(!st.ram)r.z=damp(r.z,r.far?-30:-15.5,r.back?1.7:1.4,dt);r.y=damp(r.y,AIR()||st.phase!=='run'?(AIR()?1.3+Math.sin(r.t*1.6)*.7:4):0,3,dt)}
 function move2(dt){if(AIR()){if(st.spinAll>0){st.spinAll-=dt;st.tx=Math.sin(st.t*4.2)*1.5;st.ty=2.4+Math.cos(st.t*4.2)*1.1}if(held.ArrowLeft||held.a)st.tx-=6.5*dt;if(held.ArrowRight||held.d)st.tx+=6.5*dt;if(held.ArrowUp||held.w)st.ty+=6*dt;if(held.ArrowDown||held.s)st.ty-=6*dt;st.tx=clamp(st.tx,-2.35,2.35);st.ty=clamp(st.ty,.55,4.35);const ox=st.x;st.x=damp(st.x,st.tx,15,dt);st.y=damp(st.y,st.ty,14,dt);st.roll=damp(st.roll,clamp((ox-st.x)/dt*.09,-.7,.7),10,dt);return}
  const ox=st.x;st.x=damp(st.x,st.tx,st.mode==='agua'?13:17,dt);st.roll=damp(st.roll,clamp((ox-st.x)/dt*(st.mode==='agua'?.045:.035),-.45,.45),12,dt);
  if(st.y>0||st.vy>0){st.air+=dt;const gr=Tj()[1];st.vy-=gr*dt;st.y+=st.vy*dt;if(st.y<=0){const f=st.vy;st.y=0;st.vy=0;st.jump=false;st.air=0;st.squash=-.28;if(st.mode==='agua'){splash(st.x,0,12,1.1);S.fx('chapuzon',.3,1.3)}else{dust(st.x,8);S.fx('aterriza',.5)}if(f<-12)shake(.25);if(st.dq){st.dq=false;duck()}else if(st.buf!=null&&st.t-st.buf<.2)jump();st.buf=null}}else st.air=0;
  st.squash=damp(st.squash,0,9,dt)}
 function collide(dd){const X=st.x,ai=AIR(),H=st.duck>0&&!ai?.78:1.5,pw=st.spin>0&&!ai?.36:.3,safe=st.phase!=='run'||st.mom;
  for(const o of st.obs){const rel=o.s-st.dist,K=o.K;
   if(!o.re&&!o.ramp&&K.uv&&K.uv.length>1&&rel<st.v*(K.look||.32)&&rel>0){o.re=.5;if(K.snd&&!o.snd&&Math.random()<.75){o.snd=1;S.fx(K.snd,.5)}}if(o.re)o.rt=(o.rt||0)+g.dt;if(o.fly)o.ft=(o.ft||0)+g.dt;
   if(o.em&&!o.sp&&rel<st.v*.72){o.sp=1;splash(o.x,0,8);fx({k:'columna',add:false,x:o.x,y:1,z:-rel,vz:st.v,s:2.6,gs:2,l:.6,a:.8});S.fx('chapuzon',.55,1.15)}
   if(o.thr&&!o.lz&&rel<st.v*.62){o.lz=1;if(!ai&&!K.full){S.fx(K.snd||'aterriza',.35);if(st.mode==='agua')fx({k:'columna',add:false,x:o.x,y:.6,z:-rel,vz:st.v,s:1.6,gs:2,l:.5,a:.8});else fx({k:'humo',add:false,x:o.x,y:.3,z:-rel,vz:st.v,s:1,gs:3,l:.5,a:.5})}}
   if(K.an==='rayo'&&!o.st&&rel<st.v*.5){o.st=1;S.fx('rayo',.6);flash(.14)}
   if(o.ramp){if(!o.done&&rel<1.6&&rel>-2.2&&Math.abs(o.x-X)<.85&&st.y<.9&&!ai){o.done=true;st.vy=10.6;st.y=Math.max(st.y,.6);st.jump=true;st.jumpSpun=false;st.duck=0;S.fx('salto',.8,.85);pop(T('¡Rampa!','Ramp!'),'g');if(auto)setTimeout(()=>state==='play'&&spin(),350);if(st.mode==='agua')splash(X,0,14,1.4)}continue}
   if(o.hit||o.done)continue;const reach=(K.d||.42);
   if(rel<reach&&rel+dd>-reach){const ox=ob_x(o),w=(K.cw||K.w*.36),y0=o.y+(K.c0||0),y1=(K.c0?o.y+K.c1:K.c1!=null&&!ai?K.c1:o.y+(K.h||K.c1||1)*.85),lo=K.full&&K.c0?K.c0:y0;
    const dx=Math.abs(ox-X)-w-pw,p0=ai?st.y+.32:st.y+.05,p1=ai?st.y+1:st.y+H,dy=Math.max(lo-p1,p0-y1);
    if(dx<0&&dy<0){const esc=!ai&&dx>-.26&&Math.sign(st.tx-X)===Math.sign(X-ox)&&Math.abs(st.tx-X)>.1;if(esc)o.mn=0;else if(!safe)hurt(o);if(state!=='play')return}else o.mn=Math.min(o.mn==null?9:o.mn,Math.max(dx,dy))}
   else if(rel<-reach){o.done=true;if(o.mn!=null&&o.mn<.36&&!st.bonus&&!safe&&!K.full){st.near++;pts(2);S.fx('roce',.6);pop(T('¡Por un pelito!','That was close!'),'n');api.buzz(10);if(!CALM)st.slowT=Math.max(st.slowT||0,.12);if(st.near%3===1)say('pelito')}}}
  const cy=st.y+(ai?.65:st.duck>0?.5:.8);
  for(const c of st.ks){const rel=c.s-st.dist;if(st.pw.iman>0||st.phase!=='run'){if(rel<(st.phase!=='run'?9:13)&&rel>-1){c.m=(c.m||0)+.02;const k=Math.min(1,.10+c.m);c.x=lerp(c.x,X,k);c.y=lerp(c.y,cy,k);c.s=lerp(c.s,st.dist,k*.6)}}
   if(rel<.7&&rel>-.8&&Math.abs(c.x-X)<.95&&Math.abs(c.y-cy)<1.05){c.got=true;st.coins++;pts(1);comboUp();S.fx('moneda',.34,1+Math.min(12,st.combo)*.035);spark(c.x,c.y,4)}}
  st.ks=st.ks.filter(c=>!c.got&&c.s>st.dist-3);
  for(const i of st.its){if(i.got)continue;const rel=i.s-st.dist;
   if(i.k==='fork'){if(rel<=0){i.got=true;st.fkS=0;const w=ai?(X<-.95?0:X>.95?2:1):st.lane+1,md=i.modes[w];S.fx('corazon',.7);pop(L2(WAY[md])+'!','c');goTo(m.fork(g,md));return}continue}
   if(i.k==='secret'){if(rel<.6&&rel>-.6&&Math.abs(i.x-X)<.85)take(i);continue}
   if(i.k==='huella'){if(rel<.5&&rel>-.6&&Math.abs(i.x-X)<.8&&st.y<.9)take(i);else if(rel<-.6&&!i.ms){i.ms=1;st.steps=0}continue}
   const r=i.k==='ring'?1.05:i.k==='gem'?.75:.98;if(rel<.6&&rel>-.7&&Math.abs(i.x-X)<r&&Math.abs(i.y-cy)<(i.k==='ring'?1.05:1.2))take(i);if(state!=='play')return}
  st.its=st.its.filter(i=>{if(i.got&&i.k!=='secret')return false;if(i.s>st.dist-6)return true;if(i.k==='tort')st.lost=(st.lost||0)+1;return false});st.obs=st.obs.filter(o=>o.s>st.dist-(o.ramp?6:7));st.rows=st.rows.filter(r=>r.s>st.dist-4)}
 function ob_x(o){const rel=o.s-st.dist;if(o.cr)return o.x0+o.cr*clamp(rel*.16,-1.5,5);if(o.leap)return clamp(rel*.62,-9,9);return o.x}

 /* ---------- dibujo ---------- */
 const fr=(n,i)=>{const a=AN[n];i=((Math.floor(i)%a.n)+a.n)%a.n;const c=i%a.c,r=Math.floor(i/a.c);E.mPl.uniforms.uMap.value=E.tx[a.t];const px=.5/(a.c*a.px),py=.5/(a.r*a.px);E.mPl.uniforms.uF.value.set(c/a.c+px,1-(r+1)/a.r+py,1/a.c-2*px,1/a.r-2*py);return a.fys?a.fys[i]:a.fy};
 function view(dt){const md=st.mode,ai=md==='aire'||st.phase!=='run'&&!(st.phase==='down'&&st.tr*(m&&m.boss?1.5:1)>1.3);const X=st.x,t=st.t,sp=st.v/14;
  st.af+=dt*(ai?(st.pw.turbo>0||st.ram?34:st.ty>st.y+.1?27:21):md==='agua'?17*Math.min(1.5,sp):40*Math.min(1.6,sp));
  let f,an,sz=2.35,ly=0,rot=st.roll,cut=-99;const v=P().veh;const F=(n,i)=>{an=AN[n];f=fr(n,i)};
  if(state==='dead'){F('pose',2);sz=2.1;ly=Math.sin(t*6)*.02;rot=Math.sin(t*5)*.08}
  else if(ai){F('vuela',st.af);sz=2.5;ly=Math.sin(st.af*.39)*.07}
  else if(md==='agua'){if(st.duck>0)F('pose',v==='tabla'?4:3);else F(v==='tabla'?'tabla':'rema',st.af);sz=v==='tabla'?2.35:2.5;ly=(st.y>0?0:Math.sin(t*3.1)*.05-.06);if(st.y<=.02)cut=.02+Math.sin(X*4+t*6)*.015;rot+=Math.sin(t*2.3)*.035}
  else if(st.y>.12){F('pose',0)}
  else if(st.duck>0){F('pose',1);sz=1.75}
  else F('corre',st.af);
  const sy=1+st.squash,sx=1-st.squash*.7;if(st.spin>0)rot+=st.spinD*(1-st.spin/.55)*Math.PI*2;if(st.spinAll>0)rot+=t*7;if(st.hurt>0)rot+=Math.sin(st.hurt*26)*.22*st.hurt;
  const blink=st.inv>0&&st.pw.turbo<=0&&!st.ram&&!st.mom&&Math.sin(t*22)>.45&&state==='play';E.pl.visible=!blink;E.mPl.uniforms.uHit.value=st.hurt>.7?(st.hurt-.7)*3:0;E.mPl.uniforms.uGlow.value=st.pw.turbo>0||st.ram?.14+.06*Math.sin(t*12):0;E.mPl.uniforms.uCutY.value=cut;
  const cw=sz*an.s,cyO=(.5-f)*cw,by=st.y+ly+(ai?.05:0),pv=ai?.62:.7;
  for(const M of [E.pl,E.plM]){M.scale.set(cw*sx,cw*sy,1);M.rotation.z=rot;M.position.set(X-Math.sin(rot)*(cyO*sy-pv),by+pv+Math.cos(rot)*(cyO*sy-pv),0)}
  E.plM.visible=E.mir&&E.pl.visible&&st.y<3;E.boat.set(X,.35,0,md==='agua'&&st.y<.25&&st.phase==='run'?clamp(sp,.4,1.2):0);
  /* cámara con inercia y movimientos de cine */
  const mo=st.mom,mc=mo&&mo.cam&&!CALM?mo.c:0,C=mo&&mo.cam||{};const wide=E.asp>1,mn=state==='menu'||state==='x';
  st.fov=damp(st.fov,(wide?52:64)+(st.pw.turbo>0||st.ram?13:0)+clamp((st.v-14)*.55,0,6)+(st.phase!=='run'?6:0),4,dt);const fv=st.fov+(C.fov||0)*mc;if(Math.abs(E.cam.fov-fv)>.02){E.cam.fov=fv;E.cam.updateProjectionMatrix()}
  const cy=st.phase!=='run'?st.y+1.9:ai?1.35+st.y*.72:2.95+st.y*.38+(m&&m.id==='1-4'?.35:0);st.cx=damp(st.cx,X*(ai?.68:.66),9,dt);st.cy=st.cy?damp(st.cy,cy,st.phase!=='run'?7:8,dt):cy;
  const sk=st.shake*st.shake*.22;E.cam.position.set(st.cx+(C.x||0)*mc+Math.sin(t*61)*sk+(mn?Math.sin(t*.25)*.5:0),Math.max(.75,st.cy+(C.y||0)*mc)+Math.sin(t*47)*sk-(mn?.55:0),6.9+(C.z||0)*mc-(mn?.9:0));
  const ly2=(st.phase!=='run'?st.y+.9:ai?st.y*.62+1:.95+st.y*.22)+(C.ly||0)*mc+(mn?.35:0);E.cam.up.set(Math.sin(st.roll*.1),1,0);E.cam.lookAt(st.cx*.8+X*.12+(mn?-.25:0),ly2,-5.5);
  const tb=(Math.sin(st.dist*.0058)*.7+Math.sin(st.dist*.0021+1)*.5)*.00155*(P().bend||1);st.bx=damp(st.bx,tb,1.2,dt);E.U.uBend.value.set(st.bx,P().by==null?-.00042:P().by);E.U.uDist.value=st.dist;E.sky.x=st.bx*15500+st.cx*-6;E.sky.y=E.skyY-2;
  const bo=st.bonus>0?clamp(Math.min(st.bonus,7.5-st.bonus)*2.2,0,1):0,pt=nightT(),dk=m&&m.dark?m.dark(g)*.32:0;E.U.uTint.value.set(lerp(pt[0],1.18,bo)*(1-dk),lerp(pt[1],.86,bo)*(1-dk),lerp(pt[2],.52,bo)*(1-dk*.8));E.U.uCS.value.y=(P().sat||1.06)+bo*.25;E.U.uWhite.value=Math.max(st.wh||0,st.fl||0);
  /* ---- obstáculos ---- */
  const O=E.gO,PP=E.gP,AT=at[P().obs],SC=at[P().atlas],CG=E.gC,A=E.gA,FX=E.gF;let n=0,pn=0,ns=0,i=0,ad=0,ff=0;const watr=!!P().water&&!P().road;const shp=(x,y,z,w,al)=>{if(ns<NDYN){E.aSh.setXYZW(ns,x,y,z,w);E.aSh2.setXY(ns,.03,al);ns++}};
  const PUT=(z,x,y,w,hh,u,r,to,sk,fl,per)=>{if(per){if(pn<NPER)E.put(PP,pn++,x,y,z,w,hh,u,r,to,1,sk,fl)}else if(n<NDYN)E.put(O,n++,x,y,z,w,hh,u,r,to,1,sk,fl)};
  let rp=0;E.ramp.forEach(r=>r.visible=false);const vv=Math.max(8,st.v);
  for(const o of st.obs.slice().sort((a,b)=>b.s-a.s)){const rel=o.s-st.dist;let z=-rel;if(o.ramp){if(rp<2&&rel<90){const r=E.ramp[rp++];r.visible=true;r.position.set(o.x,st.mode==='agua'?Math.sin(t*2)*.04-.05:0,z+1.6);r.rotation.z=st.mode==='agua'?Math.sin(t*1.7)*.03:0}continue}
   if(rel>150)continue;const K=o.K,re=o.re&&!K.per?1:0,tt=rel/vv;let x=ob_x(o),y=o.y,r=0,skw=0,sxx=1,syy=1,al=1;const ph=o.ph;let u,w=K.w,hh;
   if(K.soft){u=CO[K.soft];hh=w/u[4]}else{const S0=K.per?PE:AT,b0=S0[K.uv[0]];if(!b0)continue;u=S0[K.uv[re&&K.uv[1]?1:0]]||b0;hh=K.w/b0[4];if(u!==b0){hh*=u[3]/b0[3];w=hh*u[4]}}
   if(o.thr){if(tt>1.5)continue;const q=clamp((1.5-tt)/.88,0,1),R=g.riv||{x:0,z:-16,y:0};x=lerp(R.x,x,q);z=lerp(Math.min(R.z,-rel),z,q);y=lerp(R.y+1.7,y,q)+(ai?0:4*q*(1-q)*1.9);r+=(1-q)*7*(ph>3?1:-1);if(q<1||tt>.55)shp(K.full?0:o.x,ai?-9:0,-rel,K.full?5.4:1.7,2.95);if(ai&&ad<NFX-20)E.put(A,ad++,o.x,o.y+.5,-rel,1.9,1.9,CO.anillo,t*3,21,.8)}
   if(o.em){if(tt>1.7)continue;if(tt>.72){shp(o.x,0,z,2.1,2.9);const a=AT.aleta;PUT(z+.4,x+Math.sin(t*5+ph)*.12,-.12,1.15,1.15/a[4],a,0,1,0,Math.sin(t*2)>0);continue}y=lerp(y,-2.3,sstep(.42,.72,tt))}
   if(o.leap){if(tt>1.3){if(tt<2.1)shp(0,0,z,5,2.7);continue}y+=Math.sin(clamp(1-(rel*.62)/9,-.2,1.2)*1.57)*.25-Math.max(0,Math.abs(rel)-6)*.35;r=clamp(-rel*.05,-.6,.6);if(!o.sn){o.sn=1;S.fx('tiburon_salta',.6);splashBig(8,z)}}
   switch(K.an){case'boya':y+=Math.sin(t*2.2+ph)*.06;r+=Math.sin(t*1.6+ph)*.035;break;case'resp':{const b=Math.sin(t*2.4+ph)*.018;syy=1+b;sxx=1-b*.6;break}case'mece':r+=Math.sin(t*1.8+ph)*.14;break;case'camina':y+=Math.abs(Math.sin(t*9+ph))*.07;r+=Math.sin(t*9+ph)*.05;break;
    case'vuela':syy=1+Math.sin(t*9+ph)*.13;y+=Math.sin(t*2+ph)*.12;r+=Math.sin(t*1.7+ph)*.08;break;case'gira':r+=Math.sin(t*.9+ph)*.5;y+=Math.sin(t*1.8+ph)*.15;break;case'viento':skw=Math.sin(t*2.3+ph)*.06;break;case'viento0':skw=Math.sin(t*1.6+ph)*.03;break;case'fila':x+=Math.sin(t*1.2+ph)*.12;y+=Math.abs(Math.sin(t*12+ph))*.03;break;case'rueda':if(o.thr&&!K.c0)r+=t*4;break;
    case'chispa':syy=.9+.2*Math.sin(t*23+ph);sxx=1+.12*Math.sin(t*31);r+=Math.sin(t*17+ph)*.3;y+=.05;break;case'espuma':sxx=1+Math.sin(t*4)*.02;break;case'tromba':sxx=Math.floor(t*8+ph)%2?-1:1;break;case'rayo':al=tt>.5?0:clamp(1.3-(.5-tt)*1.2,.75,1.2);break}
   if(re&&o.rt<.45&&!o.thr){const j=Math.sin(o.rt/.45*Math.PI);if(!K.stat){y+=j*(o.hit?.38:.16);syy*=1+j*.12}else r+=Math.sin(o.rt*38)*.03*(1-o.rt/.45)}
   if(o.fly||o.hit&&o.thr&&!K.full){const q=o.ft||(o.ft=.01);if(o.hit&&!o.fly)o.ft+=dt;x+=(Math.sign(o.x-X)||1)*q*9;y+=q*6-q*q*7;r+=q*8}
   if(K.soft){if(K.an==='rayo'){if(tt<1.5){E.put(A,ad++,x,4,z,1.5+.3*Math.sin(t*18),11,CO.raya,0,50+(tt>.5?.5+.4*Math.sin(t*20):1),.8);if(al>0)E.put(A,ad++,x,y+hh/2,z,w,hh,u,0,1.3,al)}}else if(K.an==='chispa')E.put(A,ad++,x,y+hh/2,z,w,hh*syy,u,r,1.15,1);else if(i<38)E.put(CG,i++,x,y+hh/2*syy,z,w*sxx,hh*syy,u,r,1,K.an==='tromba'?.92:1);
    if(K.an==='espuma'&&Math.random()<dt*20&&rel<40)fx({k:'gota',add:false,x:rnd(-3,3),y:.4,z,vz:st.v,vy:2.5,g:9,l:.5,s:.14});continue}
   if(o.hit&&K.thr&&!K.full&&o.ft>1)continue;
   PUT(z,x,y,w*sxx,hh*syy,u,r,(K.tone||1)*(P().obTone||1),skw,o.cr?o.cr>0:o.flip,K.per);
   if(!K.nosh&&!ai&&y<1.4)shp(x,0,z+.12,w*1.05,(watr?.34:.5)*(1-clamp(y,0,1)*.6))}
  /* rival */
  const R=g.riv;if(R&&!R.boom&&state!=='menu'){const c=R.k==='c',k=c?(R.scare>0?'c2':R.thr>0?'c1':'c0'):R.scare>0?'g3':R.thr>0?'g2':(Math.floor(t*7)%2?'g0':'g1'),u=PE[k],w=c?3.1:R.scare>0||R.thr>0?2.15:1.75,bob=c?Math.sin(t*13)*.03+(st.mode==='agua'?Math.sin(t*2.6)*.08-.18:0):Math.abs(Math.sin(t*11))*.16;
   PUT(R.z,R.x,R.y+bob,w,w/u[4],u,(R.scare>0?Math.sin(t*22)*.05:0)+(R.tx-R.x)*-.05,1,0,false,1);if(!ai)shp(R.x,0,R.z+.1,w*1.05,.45);if(c&&R.z<-3&&Math.random()<dt*(R.scare>0?16:5))fx({k:'humo',add:false,x:R.x+.9,y:R.y+1.4,z:R.z+.3,vy:1.2,vz:2,s:.5,gs:1.6,l:.9,a:.45,tone:R.scare>0?.5:.85});if(c&&st.mode==='agua'&&R.y<.4&&Math.random()<dt*26)fx({k:'gota',add:false,x:R.x+rnd(-1.2,1.2),y:.1,z:R.z+.4,vy:rnd(1.5,3.4),vz:3,g:8,l:.6,s:rnd(.12,.3)})}
  /* tortuguitas que siguen la huella */
  if(m&&m.id==='1-4'&&st.tort>0&&state!=='menu'){for(let k=0;k<st.tort;k++){const row=k>>1,sd=k%2?1:-1;let bd=.95+row*.52+(k%2)*.16;const hs=st.hist.find(q=>st.dist-q.d>=bd)||st.hist[st.hist.length-1]||{x:X,y:0};let x=hs.x+sd*.36,z=bd,y=Math.max(0,hs.y*.4);if(st.torGo){st.tgT=(st.tgT||0)+dt/12;const q=clamp(st.tgT*2.4-k*.13,0,9);z=bd-q*q*1.4;x+=sd*q*.25;if(z<-13)continue}const u=Math.floor(t*6+k*.7)%2?PE.tort0:PE.tort1;PUT(z,x,y+.02,.62,.62/u[4]*.72,u,Math.sin(t*9+k)*.08,1.15,0,false,1);shp(x,0,z-.12,.7,.35)}}
  if(st.finL&&state==='play'&&!st.mom&&st.mode==='agua'&&AT.aleta){const a=AT.aleta,z=-20+Math.sin(t*.35)*5+(st.finL||0)*2,x=Math.sin(t*.6)*4.2;PUT(z,x,-.1,1.7,1.7/a[4],a,0,1,0,Math.cos(t*.6)<0)}
  /* actores de los momentos */
  for(const a of st.act){if(a.vz)a.z+=a.vz*dt*(st.slowK||1);if(a.k||a.sc){const u=a.per?PE[a.k]:a.sc?SC[a.sc]:AT[a.k]||SC[a.k];if(!u)continue;if(a.glow){E.put(A,ad++,a.x,a.y+.6,a.z-.25,4.4,4.4,CO.halo,t*.6,31,.9);E.put(A,ad++,a.x,a.y+.6,a.z-.2,2.6,2.6,CO.anillo,-t,31,.7)}
     if(a.sc&&SC===at.a_sc_feria||a.per||!a.sc){if(a.sc){sceneSprite(a,u);continue}PUT(a.z,a.x,a.y,a.w,a.w/u[4],u,a.rot,1,0,a.flip,a.per)}}
   else if(a.soft){const u=CO[a.soft];if(i<39)E.put(CG,i++,a.x,a.y+a.w/u[4]/2,a.z,a.flip?-a.w:a.w,a.w/u[4],u,a.rot,1.05,a.al)}}
  if(!st.act.some(a=>a.sc))E.big.visible=false;
  if(st.wv0){const q=st.wv0;q.t+=dt;const u=clamp(q.t/3.1,0,1);E.wv.visible=true;E.mWv.uniforms.uW.value.set(q.H*(.45+.75*sstep(0,.7,u)),lerp(-52,-6,Math.pow(u,1.25)),64,1);if(q.t>4.6){st.wv0=null;E.wv.visible=false}}
  if(md!=='aire'||!watr){const k=1-clamp(st.y/5,0,.75);shp(X,0,.05,(ai?1.9:md==='agua'?0:1.25)*k+.2,(watr?.22:.5)*k)}
  /* monedas */
  let c=0;for(const k of st.ks){if(c>=NCOIN)break;E.aK.setXYZ(c,k.x,k.y+Math.sin(t*3+k.ph)*.05,-(k.s-st.dist));E.aKp.setX(c,k.ph);c++}E.gK.instanceCount=c;E.aK.needsUpdate=E.aKp.needsUpdate=true;E.coin.visible=c>0;
  /* poderes, anillos, letreros, chispas, huellas */
  for(const o of st.its.slice().sort((a,b)=>b.s-a.s)){const z=-(o.s-st.dist);if(z<-120||o.got)continue;
   if(o.k==='huella'){if(z>-46)shp(o.x,0,z,1.15,4.9);continue}if(i>34)continue;
   if(o.k==='ring'){E.put(A,ad++,o.x,o.y,z,2.5,2.5,CO.anillo,t*1.6,1,.95);E.put(A,ad++,o.x,o.y,z,2.2,2.2,CO.anillo,-t*2.3,m&&m.ring?31:.8,.85);continue}
   if(o.k==='fork'){o.modes.forEach((q,j)=>{const u=PE['l_'+q],x=(j-1)*(ai?2.35:2.15),y=ai?1.9:-.1;PUT(z,x,y,2,2/u[4],u,Math.sin(t*2+j)*.03,1.1,0,false,1);E.put(A,ad++,x,y+1.45,z-.1,4,4,CO.halo,t*.5,[41,11,31][j],.55)});continue}
   if(o.k==='secret'){E.put(CG,i++,o.x,2.1,z,2.3,4.4,CO.cortina,Math.sin(t*2)*.02,1.05,1);E.put(A,ad++,o.x,1.7,z+.1,4,4.4,CO.halo,0,.8+.2*Math.sin(t*5),.8);continue}
   if(o.k==='tort'){const u=Math.floor(t*5)%2?PE.tort0:PE.tort1;E.put(A,ad++,o.x,.5,z,2,2,CO.halo,t,31,.8);PUT(z,o.x,.05,.85,.85/u[4]*.75,u,Math.sin(t*8)*.1,1.15,0,false,1);continue}
   const y=o.y+Math.sin(t*3+o.s)*.08;
   if(o.k==='gem'){const nx=o.n===(st.gem||0)+1,hu=[0,3,1,4][o.n]*10;E.put(A,ad++,o.x,y+.1,z,nx?3:2.1,nx?3:2.1,CO.halo,t*.8,hu+(nx?1:.5),nx?1:.6);E.put(CG,i++,o.x,y+.15,z,.98,.98/CO.cristal[4],CO.cristal,Math.sin(t*2)*.1,1.1,1);if(o.n>1)E.put(A,ad++,o.x,y+.15,z+.02,1.05,1.05/CO.cristal[4],CO.cristal,Math.sin(t*2)*.1,hu+1.1,1);for(let q=0;q<o.n;q++)E.put(CG,i++,o.x+(q-(o.n-1)/2)*.36,y+1.45,z,.36,.36,CO.estrella,0,1.1,1);continue}
   if(o.k==='jade'){E.put(A,ad++,o.x,y,z,1.7,1.7,CO.halo,t,31,.85);E.put(CG,i++,o.x,y,z,.46,.46/CO.cristal[4],CO.cristal,Math.sin(t*2+o.s)*.25,1.2,1);continue}
   if(o.k==='ram'){E.put(A,ad++,o.x,y,z,3.6,3.6,CO.halo,t*1.2,11.1,1);E.put(A,ad++,o.x,y,z,2.5+.2*Math.sin(t*9),2.5,CO.anillo,t*3,11.2,1);E.put(CG,i++,o.x,y,z,1.35,1.4,CO.turbo,Math.sin(t*5)*.15,1.1,1);continue}
   if(o.k==='gold'){E.put(A,ad++,o.x,y,z,2.6,2.6,CO.halo,t,1.1,.9);E.put(CG,i++,o.x,y,z,1.5,1,CO.boleto,Math.sin(t*3)*.12,1,1);continue}
   if(CO[o.k]){E.put(A,ad++,o.x,y,z,2.1,2.1,CO.halo,t*.8,.8,.75);E.put(CG,i++,o.x,y,z,.95,.95,CO[o.k],Math.sin(t*2.4)*.14,1.05,1)}}
  if(st.shield)E.put(A,ad++,X,st.y+1,.15,2.15,2.15,CO.burbuja,t*.5,.9,.75);if(st.pw.iman>0)E.put(A,ad++,X,st.y+.8,.1,3.2+Math.sin(t*8)*.25,3.2,CO.anillo,-t*3,.55,.6);
  for(const q of st.fx){const k=q.l/q.L,al=q.a*Math.min(1,k*2.2)*Math.min(1,(q.L-q.l)*12+.2);if(al<=0)continue;const u=CO[q.k];if(!u)continue;const w=q.s*(q.k==='humo'||q.k==='halo'||q.k==='chispa'?1:u[4]>1?1:u[4]),hh=q.s*(q.sy||(q.k.slice(0,4)==='nube'?.5:u[4]>1?1/u[4]:1));if(q.add){if(ad<NFX)E.put(A,ad++,q.x,q.y,q.z,w,hh,u,q.r,q.tone,al)}else if(ff<NFX)E.put(FX,ff++,q.x,q.y,q.z,w,hh,u,q.r,q.tone,al)}
  E.flush(O,n);E.flush(PP,pn);E.flush(CG,i);E.flush(A,ad);E.flush(FX,ff);E.obj.visible=n>0;E.objM.visible=E.mir&&n>0;E.per.visible=pn>0;E.perM.visible=E.mir&&pn>0;E.gSh.instanceCount=ns;E.aSh.needsUpdate=E.aSh2.needsUpdate=true;E.add.visible=ad>0;E.fx.visible=ff>0;E.com.visible=i>0}
 function sceneSprite(a,u){const b=E.big;b.visible=true;b.material.uniforms.uMap.value=E.tx[P().atlas];E.put(E.gB,0,a.x,a.y,a.z,a.w,a.w/u[4],u,a.rot,1,1,0,false);E.flush(E.gB,1)}
 /* la tarde se hace noche mientras se juega (feria) */
 function nightT(){const p=P(),n=m&&m.night?m.night(g):0,pt=p.tint||[1,1,1];st.nt=n;if(!p.night)return pt;const q=p.night,f=(a,b,i)=>lerp(a[i],b[i],n);E.U.uFog.value.set(f(p.fog,q.fog,0),f(p.fog,q.fog,1),f(p.fog,q.fog,2));E.U.uFogHi.value.set(f(p.fogHi,q.fogHi,0),f(p.fogHi,q.fogHi,1),f(p.fogHi,q.fogHi,2));return [0,1,2].map(i=>lerp(pt[i],q.tint[i],n))}
 function fxStep(dt){for(const q of st.fx){q.l-=dt;q.vy-=q.g*dt;q.x+=q.vx*dt;q.y+=q.vy*dt;q.z+=q.vz*dt;q.s+=q.gs*dt;q.r+=q.vr*dt}st.fx=st.fx.filter(q=>q.l>0&&q.z<6);
  if(paused)return;const r=Math.random();if(state==='play'||state==='won'){if(st.mode==='agua'&&st.y<.05&&r<dt*26)fx({k:'gota',add:false,x:st.x+rnd(-.6,.6),y:.05,z:rnd(.2,.8),vx:rnd(-.9,.9),vy:rnd(1,2.2),vz:3,g:9,l:.4,s:rnd(.08,.17),a:.9});if(st.mode==='tierra'&&st.y<.05&&r<dt*13)fx({k:'humo',add:false,x:st.x+rnd(-.25,.25),y:.12,z:.4,vy:.5,vz:st.v*.4,l:.45,s:.35,gs:1.2,a:.3,tone:P().dust||.8});if((st.pw.turbo>0||st.ram)&&r<dt*50)fx({k:'raya',x:st.x+rnd(-3,3),y:rnd(.4,4.5),z:-14,vz:40,l:.42,s:rnd(1.5,3),a:.6})}
  const am=P().amb;if(am){let k=dt*am.n*[.4,.75,1][E.q];while(Math.random()<k){k--;fx({k:am.k,add:!!am.add,x:st.x+rnd(-5,5),y:rnd(.5,6),z:rnd(-20,-4),vx:rnd(-.5,.5),vy:am.vy||0,vz:st.v*.92,l:am.vy<-4?.45:1.6,s:am.vy<-4?rnd(.9,1.6):rnd(am.s[0],am.s[1]),a:am.a||.8,tone:am.tone||1})}}}
 /* ---------- marcador ---------- */
 let pwK='',hudK='';function hudDraw(){const w=st.pw;let s='';for(const k in w)if(w[k]>0)s+=k;if(s!==pwK){pwK=s;pwE.innerHTML=Object.keys(w).filter(k=>w[k]>0).map(k=>`<span data-k="${k}"><img src="${{iman:'img/pet/f_baleada.webp',turbo:'img/pet/f_mango.webp',cafe:'img/ruta/cafe.webp'}[k]}" alt=""><i><u></u></i></span>`).join('')}
  for(const e of pwE.children){const k=e.dataset.k;e.querySelector('u').style.width=clamp(w[k]/{iman:8,turbo:4.2,cafe:5.5}[k],0,1)*100+'%'}barE.style.width=st.prog*100+'%';hud.classList.toggle('inf',!!m.inf);const q=m.hud?m.hud(g):'';if(q!==hudK){hudK=q;goE.innerHTML=q}dark.style.opacity=m.dark?m.dark(g)*.8:0}
 /* ---------- bucle y calidad automática ---------- */
 let ft=0,fn=0,slow=0,hud0=0;
 function loop(ts){raf=requestAnimationFrame(loop);if(paused||dead||scn)return void(last=0);let dt=(ts-(last||ts))/1000;last=ts;if(dt>0&&dt<.3&&state==='play'&&!fixQ){ft+=dt;fn++;if(ft>2.2){const f=fn/ft;ft=fn=0;if(f<43&&E.q>0){slow++;if(slow>=2||f<28){slow=0;E.setQ(E.q-1);localStorage.setItem('hsg_ruta_q',E.q)}}else slow=0}}frame(Math.min(dt,.05))}
 function frame(dt){if(!st||!(dt>0))return;const pl=state==='play';if(pl&&st.rt!=null)st.rt+=dt;if(st.slowT>0)st.slowT-=dt;momStep(dt);const k=pl?(st.pw.cafe>0?.6:1)*tutTick()*(st.mom?st.mom.slow||1:1)*(st.slowT>0?.4:1):1;st.slowK=damp(st.slowK||1,k,st.mom||st.slowT>0?16:10,dt);const d=dt*st.slowK;let n=Math.max(1,Math.ceil(d/.02));for(let i=0;i<n;i++)step(d/n);
  for(const a of st.act){a.t+=dt;if(a.upd)a.upd(a,a.t)}st.act=st.act.filter(a=>a.t<a.l);fxStep(st.mom?Math.max(d,dt*.6):d);view(d);E.draw();
  hud0+=dt;if(hud0>.12){hud0=0;if(pl){hudDraw();const p2=P().mus2;S.loop(m.boss&&g.riv&&!g.riv.boom?'chatarra_loop':p2,m.boss?.22:.26,clamp(st.v/14,.8,1.4))}}}
 Object.assign(out,{_S:S,_frame:frame,_auto:o=>{auto=o===false?null:Object.assign({spin:true},o||{});return auto},_go:i=>launch(MISSIONS[i]),_inf:goInf,_g:g,_set:f=>f(st,{g,PLACES,KINDS,MISSIONS,goTo,check,lose,win,reset,useP}),_halt:()=>{cancelAnimationFrame(raf)},_run:()=>{last=0;raf=requestAnimationFrame(loop)},_act:act,_rs:()=>state,_m:()=>m,_ui:{menu,map,brief,gallery,winCard},_scene:scene,_skip:skipMom,_pr:()=>PR,_sv:()=>SV});
 reset();view(.016);tick();E.draw();$('.rt-load').classList.add('off');setTimeout(()=>{const l=$('.rt-load');l&&l.remove()},450);raf=requestAnimationFrame(loop);
 if(RM){goInf()}else{menu();loadState().then(()=>{if(!dead&&ui.dataset.v==='menu')menu()})}
 return out}
