/* 🎆 Año Nuevo 2027. Una sola pieza de fuegos artificiales para toda la app.
   Se enciende y se apaga sola con la hora de Honduras (UTC-6, sin horario de verano): 31 dic 2026 00:00 a 6 ene 2027 23:59.
   Cuidados: nunca más de 3 estallidos por segundo en toda la app, ningún destello de pantalla completa, quieto con «reducir movimiento»,
   detenido en pausa y en segundo plano. No toca premios, tokens ni el servidor. */
(()=>{if(window.HSFiesta)return;
const INI=Date.UTC(2026,11,31,6),MED=Date.UTC(2027,0,1,6),FIN=Date.UTC(2027,0,7,6),SEP=380;
let des=0;const ya=()=>Date.now()+des,on=()=>{const t=ya();return t>=INI&&t<FIN},nuevo=()=>ya()>=MED;
const mq=matchMedia('(prefers-reduced-motion:reduce)'),quieto=()=>mq.matches,H=()=>window.HS||{},T=(e,n)=>H().LANG==='en'?n:e,$=i=>document.getElementById(i);
/* ---------- sonido: solo después de un toque y si la app tiene sonido ---------- */
let toco=false;addEventListener('pointerdown',()=>{toco=true},{capture:true,passive:true});addEventListener('keydown',()=>{toco=true},true);
const AU={};let ultS=0;function suena(n,v){if(!toco||document.hidden||H().sndOn&&!H().sndOn())return null;const t=performance.now();if(n==='fuegos_1'&&t-ultS<900)return null;ultS=t;
 try{const a=(AU[n]=AU[n]||new Audio(`snd/fiesta/${n}.mp3`)).cloneNode();a.volume=v;a.playbackRate=n==='fuegos_1'?.92+Math.random()*.16:1;a.play().catch(()=>{});return a}catch(e){return null}}
/* ---------- fuegos ---------- */
const COL=['#ffd35c','#ff5f57','#4fc3ff','#6fe38a','#ff7fc8','#ffa53d','#b48cff'],SP={};
function luz(c){if(SP[c])return SP[c];const k=document.createElement('canvas');k.width=k.height=32;const x=k.getContext('2d'),g=x.createRadialGradient(16,16,0,16,16,16);
 g.addColorStop(0,'#fff');g.addColorStop(.22,c);g.addColorStop(.5,c+'55');g.addColorStop(1,c+'00');x.fillStyle=g;x.fillRect(0,0,32,32);return SP[c]=k}
let ultB=0;/* último estallido en toda la app */
const al=(a,b)=>a+Math.random()*(b-a);
class Show{
 /* W,H del cielo · r: tamaño normal de un fuego · zona [x0,x1,y0,y1] en fracciones · cada: segundos entre uno y otro [min,max] · a: opacidad */
 constructor(o){this.o=Object.assign({r:60,zona:[.12,.88,.16,.5],cada:[1.1,2.4],a:1,n:46,desde:1,son:null},o);this.c=[];this.b=[];this.t=0;this.sig=.25;this.uc=-1;this.auto=true}
 lanza(W,H,x,y,k=1,tipo){const z=this.o.zona;this.c.push({x:x==null?W*al(z[0],z[1]):x,y:y==null?H*al(z[2],z[3]):y,x0:0,h:H*this.o.desde,t:0,d:al(.85,1.05),k,tipo});const c=this.c[this.c.length-1];c.x0=c.x+al(-.06,.06)*W;return c}
 estalla(c){let i;do i=Math.random()*COL.length|0;while(i===this.uc);this.uc=i;const sauce=c.tipo==='sauce'||!c.tipo&&Math.random()<.22,dos=Math.random()<.4,n=Math.round(this.o.n*(c.k>1?1.5:1)),p=[];
  for(let j=0;j<n;j++){/* esfera vista de frente: más parejo que un círculo al azar */const u=1-2*(j+.5)/n,s=Math.sqrt(1-u*u),f=j*2.39996+al(-.08,.08),v=al(.9,1.04)*(dos&&j%3===0?.5:1);p.push([Math.cos(f)*s*v,u*v,dos&&j%3===0])}
  const col=sauce?'#ffc65a':COL[i];this.b.push({x:c.x,y:c.y,t:0,L:sauce?2.7:1.75,r:this.o.r*c.k*al(.85,1.15),p,col,col2:dos?COL[(i+3)%COL.length]:col,sauce})}
 paso(dt,W,H){this.t+=dt;if(this.auto&&!quieto()){this.sig-=dt;if(this.sig<=0){this.lanza(W,H);this.sig=al(this.o.cada[0],this.o.cada[1])}}
  for(const c of this.c){c.t+=dt;if(this.o.son&&!c.s&&c.t>c.d-.66){c.s=1;this.o.son(c)}}
  this.c=this.c.filter(c=>{if(c.t<c.d)return true;const n=performance.now();if(n-ultB<SEP)return c.t<c.d+2;/* espera su turno */ultB=n;this.estalla(c);this.alEstallar&&this.alEstallar();return false});
  for(const b of this.b)b.t+=dt;this.b=this.b.filter(b=>b.t<b.L)}
 pinta(x){if(!this.c.length&&!this.b.length)return;const A=this.o.a;x.save();x.globalCompositeOperation='lighter';x.lineCap='round';
  for(const c of this.c){if(c.t>c.d)continue;const f=k=>{const q=Math.max(0,Math.min(1,k)),e=1-(1-q)**2;return [c.x0+(c.x-c.x0)*e,c.h+(c.y-c.h)*e]},[a,b]=f(c.t/c.d),[a2,b2]=f(c.t/c.d-.14);
   x.globalAlpha=.5*A*(1-.6*c.t/c.d);x.strokeStyle='#ffd9a0';x.lineWidth=1.6;x.beginPath();x.moveTo(a2,b2);x.lineTo(a,b);x.stroke();x.globalAlpha=.8*A;x.drawImage(luz('#ffd35c'),a-4,b-4,8,8)}
  for(const b of this.b){const K=b.sauce?1.7:2.6,g=b.r*(b.sauce?.34:.2),pos=(p,t)=>{const e=(1-Math.exp(-K*t));return [b.x+p[0]*b.r*e,b.y+p[1]*b.r*e+g*t*t]},v=b.t/b.L,vid=A*Math.max(0,v<.45?1:1-((v-.45)/.55)**1.3);
   if(b.t<.55){const q=b.r*1.1;x.globalAlpha=.3*A*(1-b.t/.55);x.drawImage(luz(b.col),b.x-q,b.y-q,q*2,q*2)}
   for(const seg of [[b.sauce?.42:.2,.28,1.1],[b.sauce?.16:.08,.75,1.7]])for(const dos of [false,true]){x.strokeStyle=dos?b.col2:b.col;x.globalAlpha=vid*seg[1];x.lineWidth=seg[2]*Math.max(.8,b.r/80);x.beginPath();let hay=false;
    for(const p of b.p){if(p[2]!==dos)continue;hay=true;const e=pos(p,b.t),i=pos(p,Math.max(0,b.t-seg[0]));x.moveTo(i[0],i[1]);x.lineTo(e[0],e[1])}if(hay)x.stroke()}
   const s=Math.max(4,b.r*.085)*(1-.45*v);x.globalAlpha=vid;for(const p of b.p){const e=pos(p,b.t);x.drawImage(luz(p[2]?b.col2:b.col),e[0]-s/2,e[1]-s/2,s,s)}}
  x.restore()}}
/* lienzo propio: se detiene solo si no se ve, si la app queda atrás o si lo quitan */
function lienzo(cv,o){const x=cv.getContext('2d'),s=new Show(o);let W=0,Hh=0,raf=0,ul=0,ve=true,fin=false,dur=o.dur||0;
 const mide=()=>{const w=cv.clientWidth,h=cv.clientHeight,d=Math.min(1.5,devicePixelRatio||1);if(!w||w===W&&h===Hh)return;W=w;Hh=h;cv.width=Math.round(w*d);cv.height=Math.round(h*d);x.setTransform(d,0,0,d,0,0)};
 const io=window.IntersectionObserver?new IntersectionObserver(e=>{ve=e[e.length-1].isIntersecting;ve&&va()}):null;io&&io.observe(cv);
 const vis=()=>{if(!document.hidden)va()};document.addEventListener('visibilitychange',vis);
 const quita=()=>{fin=true;cancelAnimationFrame(raf);io&&io.disconnect();document.removeEventListener('visibilitychange',vis)};
 const cuadro=t=>{raf=0;if(fin)return;if(!cv.isConnected)return quita();if(document.hidden||!ve||o.para&&o.para()){ul=0;if(!document.hidden&&ve)setTimeout(va,400);return}
  if(ul&&t-ul<(o.fps?1000/o.fps-4:0)){raf=requestAnimationFrame(cuadro);return}const dt=Math.min(.05,ul?(t-ul)/1000:0);ul=t;mide();s.paso(dt,W,Hh);
  if(s.t>dur&&dur)s.auto=false;x.clearRect(0,0,W,Hh);s.pinta(x);if(dur&&s.t>dur&&!s.b.length&&!s.c.length){quita();o.alFinal&&o.alFinal();return}raf=requestAnimationFrame(cuadro)};
 const va=()=>{if(!fin&&!raf&&!quieto())raf=requestAnimationFrame(cuadro)};va();
 return {s,quita,va,lanza:(px,py,k,ti)=>{if(quieto())return;mide();s.lanza(W,Hh,px,py,k,ti);va()},get W(){return W},get H(){return Hh}}}
/* al ganar o hacer récord: unos pocos fuegos detrás del resultado */
function gana(el,o){if(!on()||!el||quieto())return;o=o||{};el.querySelectorAll(':scope>.fi-cv').forEach(e=>e.remove());const c=document.createElement('canvas');c.className='fi-cv';c.setAttribute('aria-hidden','true');if(o.z!=null)c.style.zIndex=o.z;
 if(o.arriba)el.appendChild(c);else el.prepend(c);const w=el.clientWidth||360;lienzo(c,{r:Math.min(120,w*.24),zona:o.zona||[.1,.9,.08,.34],cada:[.45,.9],dur:o.dur||4.2,alFinal:()=>c.remove()});setTimeout(()=>suena('fuegos_1',.4),200)}
/* cielo de Vuelo: lejanos y suaves, siempre detrás de los obstáculos */
function cielo(u){const s=new Show({r:44*u,n:26,a:.5,zona:[.08,.95,.08,.36],cada:[2.6,4.6],desde:.86});return {paso:(dt,W,H)=>s.paso(dt,W,H),pinta:x=>s.pinta(x),grande:(W,H)=>{if(quieto())return;const c=s.lanza(W,H,W*al(.35,.75),H*al(.2,.3),2.5);c.d=.7},_:s}}
/* ---------- textos ---------- */
const p2=n=>String(n).padStart(2,'0');
function falta(){const s=Math.max(0,Math.ceil((MED-ya())/1000));return {s,h:p2(s/3600|0),m:p2((s%3600)/60|0),x:p2(s%60)}}
/* ---------- inicio: un pedazo de cielo sobre los juegos ---------- */
let IN=null,PO=null,seg=null;
function inicio(){const box=$('homePlay');if(!box||$('fiCielo'))return;const b=document.createElement('button');b.type='button';b.id='fiCielo';b.className='fi-cielo notr';b.innerHTML='<canvas aria-hidden="true"></canvas><span class="fi-tx"></span><small></small>';box.before(b);
 IN=lienzo(b.querySelector('canvas'),{r:56,zona:[.1,.9,.2,.5],cada:[1.3,2.8],desde:.84,n:40,fps:40,para:()=>ocupado()});IN.b=b;
 b.onclick=e=>{const r=b.getBoundingClientRect(),x=e.clientX?e.clientX-r.left:null,y=e.clientY?Math.min(r.height*.55,Math.max(24,e.clientY-r.top)):null;if(IN.s.c.length<3){IN.lanza(x,y,1.25);suena('fuegos_1',.45)}};pinta()}
/* ---------- portada ---------- */
function portada(){const i=$('intro');if(!i||PO||getComputedStyle(i).display==='none')return;i.classList.add('fi');const im=i.querySelector('.poster');if(im&&!/fiesta/.test(im.src))im.src='img/fiesta/portada.webp';
 const c=document.createElement('canvas');c.className='fi-po';c.setAttribute('aria-hidden','true');im?im.after(c):i.prepend(c);const l=document.createElement('p');l.id='fiPi';l.className='fi-pi notr';i.appendChild(l);
 PO=lienzo(c,{r:Math.min(95,innerWidth*.2),zona:[.06,.94,.09,.3],cada:[1,2.2],desde:.5,fps:45,para:()=>i.classList.contains('playing')||i.classList.contains('rev')||getComputedStyle(i).display==='none'})}
/* ---------- saludo ---------- */
const VI='hs_feliz27',visto=()=>{try{return localStorage.getItem(VI)}catch(e){return 1}};
const ocupado=()=>/\b(gmOn|petOn|tourOn|refOn|regOn)\b/.test(document.body.className)||!!document.querySelector('.sheet.on,.cc-sheet.on,#ccSheet.on,#ccRoot.on,#lvRoot.on,.lv-up.on,#boFotos.on,.bo-sheet.on,.bo-cel.on,#tour.on,.hr:not(.sale),#fiFeliz.on')||[...document.querySelectorAll('video,audio')].some(v=>!v.paused&&!v.muted);
const portadaAbierta=()=>{const i=$('intro');return !!i&&getComputedStyle(i).display!=='none'};
function feliz(gran){if($('fiFeliz'))return;try{localStorage.setItem(VI,1)}catch(e){}const antes=document.activeElement,d=document.createElement('div');d.id='fiFeliz';d.className='notr on';d.setAttribute('role','dialog');d.setAttribute('aria-modal','true');d.setAttribute('aria-labelledby','fiT');
 d.innerHTML=`<div class="fi-fo"><canvas aria-hidden="true"></canvas></div><button type="button" class="fi-x" aria-label="${T('Cerrar','Close')}">×</button><div class="fi-me"><h2 id="fiT">${T('¡Feliz 2027!','Happy 2027!')}</h2><p>${T('Que este año descubrás muchos secretos de Honduras. ¡Gracias por volar conmigo!','May you discover many secrets of Honduras this year. Thanks for flying with me!')}</p></div><button type="button" class="fi-ok btn sun">${T('¡Vamos a jugar!','Let’s play!')}</button>`;
 document.body.appendChild(d);const L=lienzo(d.querySelector('canvas'),{r:Math.min(150,Math.min(innerWidth*.3,innerHeight*.2)),n:64,zona:[.1,.9,.1,.36],cada:gran?[.4,.62]:[.7,1.3],desde:.62});
 let s=null;const cie=()=>{if(!d.isConnected)return;L.quita();if(s)try{s.pause()}catch(e){}d.classList.remove('on');d.classList.add('va');setTimeout(()=>d.remove(),quieto()?0:260);try{antes&&antes.focus&&antes.focus({preventScroll:true})}catch(e){}};API.cierra=cie;
 s=suena('fuegos_final',.6);d.querySelector('.fi-x').onclick=cie;d.querySelector('.fi-ok').onclick=()=>{cie();const j=document.querySelector('#homePlay');if(j&&location.hash&&location.hash!=='#turismo')location.hash='turismo';j&&setTimeout(()=>j.scrollIntoView({behavior:quieto()?'auto':'smooth',block:'start'}),80)};
 d.addEventListener('keydown',e=>{if(e.key==='Escape'){e.stopPropagation();cie()}if(e.key==='Tab'){const f=[...d.querySelectorAll('button')],k=f.indexOf(document.activeElement);e.preventDefault();f[(k+(e.shiftKey?-1:1)+f.length)%f.length].focus()}});
 d.querySelector('.fi-ok').focus({preventScroll:true});try{H().track&&H().track('feliz2027',gran?'medianoche':'despues')}catch(e){}}
/* ---------- reloj ---------- */
let prev=null,calma=0,ultTx='';
function pinta(){const n=nuevo(),f=falta(),fin=!n&&f.s<=10;
 if(IN){const b=IN.b,k=(n?'f':'c')+T('e','n');if(b.dataset.k!==k){b.dataset.k=k;b.querySelector('small').textContent=T('Tocá el cielo','Tap the sky');b.setAttribute('aria-label',n?T('¡Feliz 2027! Tocá para lanzar un fuego artificial','Happy 2027! Tap to launch a firework'):T('Cuenta regresiva para el 2027. Tocá para lanzar un fuego artificial','Countdown to 2027. Tap to launch a firework'));
   b.querySelector('.fi-tx').innerHTML=n?`<b class="g">${T('¡Feliz 2027!','Happy 2027!')}</b><i>${T('De parte de Colmillín y Honduras Secreta','From Colmillín and Honduras Secreta')}</i>`:`<i>${T('Faltan para el 2027','Countdown to 2027')}</i><b class="r"><u></u><s>:</s><u></u><s>:</s><u></u></b>`}
  if(!n){const u=b.querySelectorAll('u');[f.h,f.m,f.x].forEach((v,j)=>{if(u[j].textContent!==v)u[j].textContent=v})}b.classList.toggle('ya',fin)}
 const l=$('fiPi');if(l){const t=n?T('¡Feliz 2027!','Happy 2027!'):fin?String(f.s):T(`Faltan ${f.h}:${f.m}:${f.x} para el 2027`,`${f.h}:${f.m}:${f.x} to 2027`);if(t!==ultTx){ultTx=t;l.textContent=t}l.classList.toggle('g',n||fin)}}
function limpia(){document.body.classList.remove('fiesta');['fiCielo','fiPi'].forEach(i=>{const e=$(i);e&&e.remove()});if(IN)IN.quita();if(PO)PO.quita();document.querySelectorAll('.fi-cv,.fi-po').forEach(e=>e.remove());IN=PO=null;const i=$('intro');if(i&&i.classList.contains('fi')){i.classList.remove('fi');const p=i.querySelector('.poster');if(p)p.src='img/intro_poster.jpg'}}
let rutaFin=false;
function tic(){if(!on()){if(prev)limpia();prev=null;return}
 const n=nuevo();document.body.classList.add('fiesta');inicio();if(portadaAbierta())portada();else if(PO){PO.quita();PO=null;const e=$('fiPi');e&&e.remove();document.querySelectorAll('.fi-po').forEach(e=>e.remove())}
 pinta();
 /* justo a la medianoche: lluvia de fuegos. En la portada va detrás de los botones; en un juego no se interrumpe y el saludo espera */
 const cruce=prev===false&&n;if(cruce&&PO){Object.assign(PO.s.o,{cada:[.4,.6]});suena('fuegos_final',.6);setTimeout(()=>{if(PO)PO.s.o.cada=[.9,1.9]},25000)}
 if(n&&!visto()&&!portadaAbierta()&&!document.hidden&&Date.now()>(window.HS_introEnd||0)){if(!ocupado()){const g=ya()-MED<60000;if(cruce||++calma>=3||g)feliz(g)}else calma=0}
 /* Ruta Catracha: al llegar a la meta */
 const e=document.querySelector('.r2-end:not([hidden])');if(e&&!rutaFin&&e.childElementCount)gana(e,{dur:5,zona:[.1,.9,.08,.26]});rutaFin=!!e;
 prev=n}
const API=window.HSFiesta={on,nuevo,gana,cielo,suena,cierra(){},_:{Show,ya,falta,tic,get IN(){return IN},get PO(){return PO},feliz}};
/* el reloj del teléfono puede estar mal: se compara con la hora que manda la página */
fetch('manifest.webmanifest',{method:'HEAD',cache:'no-store'}).then(r=>{const d=Date.parse(r.headers.get('date')||'');if(d&&Math.abs(d-Date.now())>3000)des=d-Date.now()}).catch(()=>{});
document.addEventListener('visibilitychange',()=>{if(!document.hidden)tic()});
/* se alinea con el segundo para que la cuenta no se salte números */
(function gira(){try{tic()}catch(e){console.warn('fiesta',e)}setTimeout(gira,ya()>=FIN+6e4?6e4:1005-ya()%1000)})()})();
