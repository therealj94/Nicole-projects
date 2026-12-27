/* Honduras Secreta · Tour guiado por Colmillín (tutorial animado con voz)
   - Tour principal: se muestra solo la primera vez y se repite desde Más → ¿Cómo funciona?
   - Mini tour del cuarto de Colmillín: la primera vez que se abre (body.petOn).
   - Voz: snd/tour/<paso>_<es|en>.mp3 · botón para silenciar (hs_tourMute). */
(function(){'use strict';
const TX={"hola":["¡Hola! Soy Colmillín, tu guía secreto de Honduras. En un ratito te enseño cómo funciona todo. ¿Vamos?","Hi! I'm Colmillín, your secret guide to Honduras. Let me quickly show you how everything works. Ready?"],"turismo":["En Turismo están los destinos de los episodios y los operadores aliados: hoteles, tours, restaurantes y transporte.","In Travel you'll find the places from the episodes and our partner operators: hotels, tours, restaurants and transport."],"chat":["¡Aquí armas tu viaje conmigo! Escríbeme o toca el micrófono y háblame. Te armo el viaje día por día.","Here you plan your trip with me! Type, or tap the microphone and talk to me. I'll plan your trip day by day."],"episodios":["En Episodios ves nuestras aventuras. Cada minuto que veas te da una moneda, y al terminar el episodio ganas un bono.","In Episodes you watch our adventures. Every minute you watch earns a coin, and you get a bonus when the episode ends."],"puntos":["En Puntos está tu Pasaporte Secreto. Cuando visites a un aliado, escanea su código QR, colecciona sellos y gana puntos.","Points has your Secret Passport. When you visit a partner, scan their QR code, collect stamps and earn points."],"tienda":["Con tus puntos sacas cupones de descuento, y en la Tienda los usas para llevarte a los personajes a casa.","Trade your points for discount coupons, and use them in the Shop to take the characters home."],"mascota":["¡Y este botón es mi cuarto! Dame de comer, báñame, tócame y háblame. Hay tienda, vestidor, caja misteriosa, misiones con foto y niveles con premios de verdad.","And this button is my room! Feed me, bathe me, pet me and talk to me. There's a shop, a wardrobe, a mystery box, photo missions and levels with real prizes."],"avisos":["En la campanita activas los avisos, así te aviso cuando tenga hambre o salga un episodio nuevo. Y en Más puedes instalar la app.","Tap the bell to turn on alerts, so I can tell you when I'm hungry or a new episode is out. And in More you can install the app."],"fin":["¡Listo, explorador! Si quieres ver este tour otra vez, búscalo en Más. ¡A explorar Honduras!","All set, explorer! To see this tour again, find it in More. Let's explore Honduras!"],"r_bars":["Estas barras son mi comida, mi baño, mi ánimo y mi energía. Si bajan, me pongo triste.","These bars are my food, bath, mood and energy. If they drop, I get sad."],"r_dock":["Con estos botones me das de comer, me bañas, me duermes, jugamos, me hablas o me imitas en modo loro.","With these buttons you feed me, bathe me, put me to sleep, play, talk to me, or use parrot mode."],"r_pet":["Tócame y acaríciame, ¡me encanta! Pero si me tocas demasiado, me enojo.","Tap me and pet me, I love it! But if you poke me too much, I get grumpy."],"r_shop":["En la Tienda y el Vestidor compras comida, sombreros, ropa y hasta un carro o una lancha.","In the Shop and Wardrobe you buy food, hats, clothes, and even a car or a boat."],"r_miss":["En Misiones cumples retos, algunos con foto, y ganas monedas para subir de nivel.","In Missions you complete challenges, some with a photo, and earn coins to level up."],"r_box":["Y la caja misteriosa: ¡puede salir algo barato o algo carísimo! ¡Suerte!","And the mystery box: you might get something cheap or something super fancy! Good luck!"]};
const IMG='img/pet/',SND='snd/tour/';
const MAIN=[
 {k:'hola',pose:'wave'},
 {k:'turismo',v:'turismo',sel:['#dests'],pose:'point'},
 {k:'chat',v:'turismo',sel:['#fab'],pose:'talk'},
 {k:'episodios',v:'episodios',sel:['#feat'],pose:'happy'},
 {k:'puntos',v:'puntos',sel:['#pass .ph'],pose:'point'},
 {k:'tienda',v:'tienda',sel:['#shop > :first-child','#tabs a[href="#tienda"]'],pose:'happy'},
 {k:'mascota',v:'turismo',sel:['.ctab .cring','.ctab .clbl'],pose:'surprised'},
 {k:'avisos',v:'turismo',sel:['#bellBtn'],pose:'point'},
 {k:'fin',pose:'happy',end:1}];
const ROOM=[
 {k:'r_bars',sel:['#pwBars'],pose:'point'},
 {k:'r_dock',sel:['#pwDock'],pose:'talk'},
 {k:'r_pet',sel:['#pwPet .bd','#pwPet'],pose:'happy',pad:4},
 {k:'r_shop',sel:['#pet [data-p=shop]','#pet [data-p=ward]'],pose:'point'},
 {k:'r_miss',sel:['#pet [data-p=miss]'],pose:'happy'},
 {k:'r_box',sel:['#pet [data-p=box]'],pose:'surprised',end:1}];
const UI={es:{next:'Siguiente',done:'¡A explorar!',ok:'¡Entendido!',skip:'Saltar',mute:'Silenciar voz',unmute:'Activar voz',of:'de',tap:'Toca para seguir',room:'Tu cuarto'},
 en:{next:'Next',done:"Let's explore!",ok:'Got it!',skip:'Skip',mute:'Mute voice',unmute:'Turn voice on',of:'of',tap:'Tap to continue',room:'Your room'}};
const H=()=>window.HS||{};
const ls={get(k,d){try{const v=localStorage.getItem('hs_'+k);return v?JSON.parse(v):d}catch(e){return d}},set(k,v){try{localStorage.setItem('hs_'+k,JSON.stringify(v))}catch(e){}}};
const L=()=>{const l=H().LANG||document.documentElement.lang;return l==='en'?'en':'es'};
const reduce=()=>matchMedia('(prefers-reduced-motion: reduce)').matches;
const $=s=>document.querySelector(s);
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const sfx=n=>{try{H().play&&H().play(n)}catch(e){}};
let muted=ls.get('tourMute',null);if(muted===null)muted=false;

/* ---------- DOM ---------- */
let tick=0,root,hole,card,spr,txt,dots,bNext,bSkip,bMute,stepN,audio,talkT,list=null,idx=0,busy=false,mode='';
function build(){if(root)return;
 root=document.createElement('div');root.id='tour';root.className='notr';root.setAttribute('role','dialog');root.setAttribute('aria-modal','true');root.setAttribute('aria-live','polite');
 root.innerHTML=`<i class="tr-safe" aria-hidden="true"></i><div class="tr-hole" aria-hidden="true"><i class="tr-pulse"></i></div>
 <div class="tr-card"><div class="tr-col"><span class="tr-glow"></span><img class="tr-spr" alt="Colmillín"><span class="tr-wave" aria-hidden="true"><i></i><i></i><i></i></span></div>
  <div class="tr-bub"><div class="tr-top"><b class="tr-n"></b><button class="tr-mute" type="button"></button><button class="tr-skip" type="button"></button></div>
   <p class="tr-txt"></p><div class="tr-bot"><span class="tr-dots"></span><button class="tr-next" type="button"></button></div></div></div>`;
 document.body.appendChild(root);
 hole=root.querySelector('.tr-hole');card=root.querySelector('.tr-card');spr=root.querySelector('.tr-spr');txt=root.querySelector('.tr-txt');
 dots=root.querySelector('.tr-dots');bNext=root.querySelector('.tr-next');bSkip=root.querySelector('.tr-skip');bMute=root.querySelector('.tr-mute');stepN=root.querySelector('.tr-n');
 bNext.onclick=e=>{e.stopPropagation();next()};
 bSkip.onclick=e=>{e.stopPropagation();end(true)};
 bMute.onclick=e=>{e.stopPropagation();muted=!muted;ls.set('tourMute',muted);drawMute();if(muted)stopVoice();else voice(list[idx].k)};
 spr.onclick=e=>{e.stopPropagation();spr.classList.remove('hop');void spr.offsetWidth;spr.classList.add('hop');sfx('tap');if(!muted)voice(list[idx].k)};
 card.onclick=e=>e.stopPropagation();
 root.onclick=()=>next();
 addEventListener('keydown',e=>{if(!list)return;if(e.key==='Escape')end(true);else if(e.key==='ArrowRight'||e.key==='Enter'){e.preventDefault();next()}else if(e.key==='ArrowLeft'&&idx>0){go(idx-1)}});
 addEventListener('resize',()=>list&&place());
 addEventListener('scroll',()=>list&&place(),{passive:true});
 if(window.visualViewport)visualViewport.addEventListener('resize',()=>list&&place());
 const pre=new Set([...MAIN,...ROOM].map(s=>s.pose).concat('talk','base'));pre.forEach(p=>{const i=new Image();i.src=IMG+'c_'+p+'_h.webp'});
}
function drawMute(){bMute.textContent=muted?'🔇':'🔊';const u=UI[L()];bMute.setAttribute('aria-label',muted?u.unmute:u.mute);bMute.title=bMute.getAttribute('aria-label')}

/* ---------- voz + pico ---------- */
function stopVoice(){if(audio){audio.onended=null;try{audio.pause()}catch(e){}audio=null}stopTalk()}
function stopTalk(){clearInterval(talkT);talkT=null;card&&card.classList.remove('talking');if(spr&&list)spr.src=IMG+'c_'+list[idx].pose+'_h.webp'}
function voice(k){stopVoice();if(muted)return;
 const a=new Audio(SND+k+'_'+L()+'.mp3');a.preload='auto';audio=a;
 a.onplaying=()=>{if(audio!==a)return;card.classList.add('talking');let o=0;const base=IMG+'c_'+list[idx].pose+'_h.webp',tk=IMG+'c_talk_h.webp';
  clearInterval(talkT);talkT=setInterval(()=>{o=!o;spr.src=o?tk:base},reduce()?400:150)};
 a.onended=a.onerror=a.onpause=()=>{if(audio===a)stopTalk()};
 const p=a.play();if(p&&p.catch)p.catch(()=>stopTalk())}

/* ---------- foco ---------- */
function rectOf(st){if(!st.sel)return null;let r=null;
 for(const s of st.sel){const el=document.querySelector(s);if(!el)continue;const b=el.getBoundingClientRect();if(!b.width&&!b.height)continue;
  r=r?{l:Math.min(r.l,b.left),t:Math.min(r.t,b.top),r:Math.max(r.r,b.right),b:Math.max(r.b,b.bottom)}:{l:b.left,t:b.top,r:b.right,b:b.bottom}}
 if(!r)return null;const p=st.pad==null?8:st.pad,W=innerWidth,Hh=innerHeight;
 r={l:Math.max(4,r.l-p),t:Math.max(4,r.t-p),r:Math.min(W-4,r.r+p),b:Math.min(Hh-4,r.b+p)};if(r.r-r.l<8||r.b-r.t<8)return null;return r}
function place(){const st=list[idx],r=rectOf(st),W=innerWidth,Hh=innerHeight;
 if(r){const w=r.r-r.l,h=r.b-r.t;Object.assign(hole.style,{left:r.l+'px',top:r.t+'px',width:w+'px',height:h+'px',borderRadius:Math.min(24,Math.min(w,h)/2)+'px'});hole.classList.remove('none')}
 else{Object.assign(hole.style,{left:W/2+'px',top:Hh*.42+'px',width:'0px',height:'0px',borderRadius:'50%'});hole.classList.add('none')}
 // tarjeta: arriba o abajo del foco según el espacio libre (respetando la zona segura del iPhone)
 const sf=getComputedStyle(root.querySelector('.tr-safe')),sT=parseFloat(sf.paddingTop)||0,sB=parseFloat(sf.paddingBottom)||0;
 const ch=card.offsetHeight||180,lo=sT+10,hi=Math.max(lo,Hh-sB-ch-10);let pos='mid',y;
 if(r){const up=r.t-lo,dn=hi+ch-r.b;pos=dn>=ch+14||dn>up?'bot':'top';y=pos==='bot'?r.b+14:r.t-ch-14}
 else y=(Hh-ch)/2;
 card.style.top=Math.round(Math.min(hi,Math.max(lo,y)))+'px';
 card.dataset.pos=pos}
async function show(i){const st=list[i];idx=i;
 card.classList.add('swap');stopVoice();
 if(st.v&&location.hash.slice(1)!==st.v){location.hash=st.v;await sleep(380)}
 if(st.sel){const el=document.querySelector(st.sel[0]);if(el&&getComputedStyle(el).position!=='fixed'&&!el.closest('#pet,.tabs,header,.fab')){el.scrollIntoView({block:'center',behavior:reduce()?'auto':'smooth'});await sleep(reduce()?60:420)}}
 const u=UI[L()];txt.textContent=TX[st.k][L()==='en'?1:0];
 spr.src=IMG+'c_'+st.pose+'_h.webp';
 stepN.textContent=mode==='room'?`${u.room} · ${i+1} ${u.of} ${list.length}`:`${i+1} ${u.of} ${list.length}`;
 bNext.textContent=st.end?(mode==='room'?u.ok:u.done):u.next;bSkip.textContent=u.skip;bSkip.hidden=!!st.end;drawMute();
 dots.innerHTML=list.map((_,k)=>`<i class="${k===i?'on':k<i?'past':''}"></i>`).join('');
 root.classList.toggle('noFocus',!st.sel);
 place();requestAnimationFrame(()=>{place();card.classList.remove('swap');spr.classList.remove('hop');void spr.offsetWidth;spr.classList.add('hop')});
 sfx(i?'whoosh':'tap');voice(st.k);
 try{H().track&&H().track('tour_step',mode+':'+st.k)}catch(e){}
 bNext.focus({preventScroll:true})}
async function go(i){if(busy)return;busy=true;try{await show(i)}finally{busy=false}}
function next(){if(!list||busy)return;if(idx>=list.length-1)return end(false);go(idx+1)}

function start(which){build();if(list)return;
 if(which!=='room'){try{H().closeAll&&H().closeAll()}catch(e){}if(document.body.classList.contains('petOn')&&window.HSPet&&HSPet.close)try{HSPet.close()}catch(e){}}
 mode=which==='room'?'room':'main';list=mode==='room'?ROOM:MAIN;idx=0;
 root.classList.remove('out');root.classList.add('on');clearInterval(tick);tick=setInterval(()=>{if(list&&!busy)place()},200);document.body.classList.add('tourOn');
 try{H().track&&H().track('tour_start',mode)}catch(e){}
 go(0)}
function end(skipped){if(!list)return;const st=list[idx],m=mode;stopVoice();
 clearInterval(tick);ls.set(m==='room'?'tourRoom':'tourDone',Date.now());
 try{H().track&&H().track(skipped?'tour_skip':'tour_end',m+':'+st.k)}catch(e){}
 root.classList.add('out');document.body.classList.remove('tourOn');
 if(!skipped&&st.end){sfx('fanfare');try{H().confetti&&H().confetti();const c=document.querySelectorAll('.confetti');if(c.length)c[c.length-1].style.zIndex=95}catch(e){}}
 list=null;setTimeout(()=>{if(!list)root.classList.remove('on','out')},reduce()?10:420);
 if(m==='main'&&!skipped&&location.hash.slice(1)!=='turismo')location.hash='turismo';
 if(m==='main')setTimeout(maybeRoom,600)}

/* ---------- arranque automático ---------- */
const introGone=()=>{const i=document.getElementById('intro');return !i||getComputedStyle(i).display==='none'};
const sheetOpen=()=>!!document.querySelector('.sheet.on');
function maybeMain(){if(ls.get('tourDone',0)||list)return;let calm=0;
 const t=setInterval(()=>{if(list||ls.get('tourDone',0))return clearInterval(t);
  if(introGone()&&!sheetOpen()&&!document.body.classList.contains('petOn')&&!document.hidden){if(++calm>=2){clearInterval(t);start('main')}}else calm=0},700)}
function maybeRoom(){if(list||ls.get('tourRoom',0)||!document.body.classList.contains('petOn'))return;
 setTimeout(()=>{if(!list&&document.body.classList.contains('petOn')&&!ls.get('tourRoom',0)&&document.getElementById('pwDock'))start('room')},1100)}
new MutationObserver(()=>{if(document.body.classList.contains('petOn'))maybeRoom()}).observe(document.body,{attributes:true,attributeFilter:['class']});

function bind(){const b=document.getElementById('tourBtn');if(b&&!b.dataset.tb){b.dataset.tb=1;b.addEventListener('click',()=>{sfx('tap');start('main')})}}
window.HSTour={start:()=>start('main'),room:()=>start('room'),reset(){ls.set('tourDone',0);ls.set('tourRoom',0)},get on(){return !!list}};
const boot=()=>{bind();if(!/[?&]notour\b/.test(location.search))maybeMain();if(document.body.classList.contains('petOn'))maybeRoom()};
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',boot);else boot();
})();
