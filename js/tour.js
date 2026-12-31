/* Honduras Secreta · Tour guiado por Colmillín (tutorial animado con voz)
   - Tour principal: se muestra solo la primera vez y se repite desde Más → ¿Cómo funciona?
   - Mini tour del cuarto de Colmillín: la primera vez que se abre (body.petOn).
   - Voz: snd/tour/<paso>_<es|en>.mp3 · botón para silenciar (hs_tourMute).
   - v2: giveaway, Mi Colmillín, misiones, niveles y Sala de juegos. Claves hs_tourDone_v2 / hs_tourRoom_v2.
   - Si el elemento de un paso no existe o está oculto, el paso se salta solo. */
(function(){'use strict';
const TX={"boletos": ["¡Nuevo! Ahora ganas boletos para Roatán subiendo fotos de comida y lugares de Honduras 📸, y encontrando boletos dorados escondidos en los juegos y en la caja misteriosa 🎟️.", "New! Now you can win Roatán tickets by uploading photos of Honduran food and places 📸, and by finding golden tickets hidden in the games and in the mystery box 🎟️."], "wal": ["Esta es tu billetera. Tokens: para jugar y para tu Colmillín. Cacao: para premios de verdad. Juntas tokens, los cambias por cacao y con 3000 cacao sacas un boleto para el sorteo del viaje a Roatán.", "This is your wallet. Tokens: to play and for your Colmillín. Cacao: for real prizes. Collect tokens, exchange them for cacao, and with 3000 cacao you get a ticket for the Roatán trip draw."], "cacao": ["¡Nuevo! En ¡Cruzá, Colmillín! juegas con tokens y ganas cacao, como en las máquinas de tickets. El cacao es para premios de verdad y nunca se arriesga.", "New! In Colmillín Crossing you play with tokens and earn cacao, like the ticket machines at the arcade. Cacao is for real prizes and is never at risk."], "turismo": ["En Turismo están los destinos de los episodios y los operadores aliados: hoteles, tours, restaurantes y transporte.", "In Travel you'll find the places from the episodes and our partner operators: hotels, tours, restaurants and transport."], "episodios": ["En Episodios ves nuestras aventuras. Cada minuto que veas te da un token, y al terminar el episodio ganas un bono.", "In Episodes you watch our adventures. Every minute you watch earns a token, and you get a bonus when the episode ends."], "r_bars": ["Estas barras son mi comida, mi baño, mi ánimo y mi energía. Si bajan, me pongo triste.", "These bars are my food, bath, mood and energy. If they drop, I get sad."], "r_dock": ["Con estos botones me das de comer, me bañas, me duermes, jugamos, me hablas o me imitas en modo loro.", "With these buttons you feed me, bathe me, put me to sleep, play, talk to me, or use parrot mode."], "r_pet": ["¡Hazme cosquillas en las plumas y juega conmigo! Pero si exageras, me pongo gruñón.", "Tickle my feathers and play with me! But if you overdo it, I get grumpy."], "r_shop": ["En la Tienda y el Vestidor compras comida, sombreros, ropa y hasta un carro o una lancha.", "In the Shop and Wardrobe you buy food, hats, clothes, and even a car or a boat."], "r_box": ["Y la caja misteriosa: ¡puede salir algo barato o algo carísimo! ¡Suerte!", "And the mystery box: you might get something cheap or something super fancy! Good luck!"], "hola2": ["¡Hola! Soy Colmillín, tu guía secreto. ¡La app tiene muchas cosas nuevas! Te las enseño en un ratito. ¿Vamos?", "Hi! I'm Colmillín, your secret guide. The app has lots of new stuff! Let me show you real quick. Ready?"], "give": ["¡Gran Giveaway! Gana 3 días en Roatán: lleva a tu Colmillín al nivel 15 antes del 30 de enero. ¡Es gratis!", "Big Giveaway! Win 3 days in Roatán: get your Colmillín to level 15 before January 30. It's free!"], "mascota2": ["Este botón es mi cuarto. Cuídame: dame de comer, báñame y juega conmigo. Gana tokens, vísteme y abre la caja misteriosa.", "This button is my room. Take care of me: feed me, bathe me and play with me. Earn tokens, dress me up and open the mystery box."], "misiones": ["En Misiones cumples retos diarios, compartes en redes y subes fotos. Así subo de nivel y ganas premios de verdad.", "In Missions you do daily challenges, share on social media and upload photos. That's how I level up and you win real prizes."], "juegos": ["¡La Sala de juegos! Vuelo, Trivia, Memoria y Atrapa. Gana tokens y rompe el récord mundial de Honduras Secreta.", "The Game Room! Flight, Trivia, Memory and Catch. Earn tokens and beat the Honduras Secreta world record."], "chat2": ["¡Háblame cuando quieras! Toca aquí, escríbeme o usa el micrófono. Te contesto con mi voz y te armo el viaje.", "Talk to me anytime! Tap here, type or use the microphone. I'll answer with my voice and plan your trip."], "puntos2": ["Tu Pasaporte Secreto: escanea el QR de los aliados, junta sellos y puntos, y cámbialos por cupones en la Tienda.", "Your Secret Passport: scan partners' QR codes, collect stamps and points, and trade them for coupons in the Shop."], "fin2": ["Arriba cambias el idioma y activas los avisos. En Más instalas la app y repites este tour. ¡A explorar Honduras!", "Up here you switch language and turn on alerts. In More you can install the app and replay this tour. Let's explore Honduras!"], "r_lvl": ["Este es mi nivel. Cuídame, juega y cumple misiones para ganar experiencia. Tócalo para ver los premios.", "This is my level. Take care of me, play and do missions to earn experience. Tap it to see the prizes."], "r_miss2": ["En Misiones hay retos diarios, con foto y para compartir en redes. ¡Cada una te da tokens!", "Missions has daily challenges, photo challenges and ones to share on social media. Each one gives you tokens!"], "r_games": ["Aquí está la Sala de juegos. ¡Juega, gana tokens y bate tu récord!", "Here's the Game Room. Play, earn tokens and beat your record!"]};
const IMG='img/pet/',SND='snd/tour/';
/* v3 (orden 27): sigue el orden nuevo de la app: Colmillín → Juega → Premios → Turismo → Episodios → chat.
   "wal" ya tiene voz grabada (wal_es/wal_en). */
const MAIN=[
 {k:'hola2',pose:'wave'},
 {k:'mascota2',v:'turismo',sel:['.ctab .cring','.ctab .clbl'],pose:'happy'},
 {k:'juegos',v:'turismo',sel:['#gmHome2'],pose:'happy'},
 {k:'cacao',v:'turismo',sel:['#ccHome'],pose:'surprised'},
 {k:'give',v:'turismo',sel:['#gvw'],pose:'surprised'},
 {k:'boletos',v:'turismo',sel:['#boHome'],pose:'happy'},
 {k:'wal',v:'turismo',sel:['#ptsBtn'],pose:'point'},
 {k:'turismo',v:'turismo',sel:['#dests'],pose:'point'},
 {k:'episodios',v:'episodios',sel:['#feat'],pose:'happy'},
 {k:'chat2',v:'turismo',sel:['#fab'],pose:'talk'},
 {k:'fin2',sel:['#langBtn','#bellBtn'],pose:'happy',end:1,opt:1}];
/* cuarto: primero lo de Colmillín, luego la columna derecha (jugar y vestir) y al final la izquierda (premios) */
const ROOM=[
 {k:'r_bars',sel:['#pwBars'],pose:'point'},
 {k:'r_dock',sel:['#pwDock'],pose:'talk'},
 {k:'r_pet',sel:['#pwPet .bd','#pwPet'],pose:'happy',pad:4},
 {k:'r_lvl',sel:['#lvChip','#lvBtn'],pose:'surprised'},
 {k:'r_games',sel:['#gmBtn'],pose:'happy'},
 {k:'r_shop',sel:['#pet [data-p=shop]','#pet [data-p=ward]'],pose:'point'},
 {k:'r_miss2',sel:['#pet [data-p=miss]'],pose:'happy'},
 {k:'r_box',sel:['#pet [data-p=box]'],pose:'surprised',end:1,opt:1}];
/* claves con versión: quien vio el tour viejo ve el nuevo una vez */
const K_MAIN='tourDone_v3',K_ROOM='tourRoom_v2';
/* novedades (dic. 2026): quien ya vio el tour principal ve una sola vez el paso de fotos y boletos dorados */
const NEWS=[{k:'boletos',v:'turismo',sel:['#boHome'],pose:'happy',end:1}],K_NEWS='tourNews_bol1';
const UI={es:{next:'Siguiente',done:'¡A explorar!',ok:'¡Entendido!',skip:'Saltar',mute:'Silenciar voz',unmute:'Activar voz',of:'de',tap:'Toca para seguir',room:'Tu cuarto',news:'✨ Novedad'},
 en:{next:'Next',done:"Let's explore!",ok:'Got it!',skip:'Skip',mute:'Mute voice',unmute:'Turn voice on',of:'of',tap:'Tap to continue',room:'Your room',news:'✨ New'}};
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
 addEventListener('keydown',e=>{if(!list)return;if(e.key==='Escape')end(true);else if(e.key==='ArrowRight'||e.key==='Enter'){e.preventDefault();next()}else if(e.key==='ArrowLeft'&&idx>0){go(idx-1,-1)}});
 addEventListener('resize',()=>list&&place());
 addEventListener('scroll',()=>list&&place(),{passive:true});
 if(window.visualViewport)visualViewport.addEventListener('resize',()=>list&&place());
 const pre=new Set([...MAIN,...ROOM].map(s=>s.pose).concat('talk','base'));pre.forEach(p=>{const i=new Image();i.src=IMG+'c_'+p+'_h.webp'});
}
function drawMute(){bMute.textContent=muted?'🔇':'🔊';const u=UI[L()];bMute.setAttribute('aria-label',muted?u.unmute:u.mute);bMute.title=bMute.getAttribute('aria-label')}

/* ---------- voz + pico ---------- */
function stopVoice(){if(audio){audio.onended=null;try{audio.pause()}catch(e){}audio=null}stopTalk()}
function stopTalk(){clearInterval(talkT);talkT=null;card&&card.classList.remove('talking');if(spr&&list)spr.src=IMG+'c_'+list[idx].pose+'_h.webp'}
function voice(k){stopVoice();if(muted||(list&&list[idx]&&list[idx].nv))return;
 const a=new Audio(SND+k+'_'+L()+'.mp3'+(k==='wal'?'?v=3':''));a.preload='auto';audio=a;
 a.onplaying=()=>{if(audio!==a)return;card.classList.add('talking');let o=0;const base=IMG+'c_'+list[idx].pose+'_h.webp',tk=IMG+'c_talk_h.webp';
  clearInterval(talkT);talkT=setInterval(()=>{o=!o;spr.src=o?tk:base},reduce()?400:150)};
 a.onended=a.onerror=a.onpause=()=>{if(audio===a)stopTalk()};
 const p=a.play();if(p&&p.catch)p.catch(()=>stopTalk())}

/* ---------- foco ---------- */
function rectOf(st){if(!st.sel)return null;let r=null;
 for(const s of st.sel){const el=document.querySelector(s);if(!el)continue;let b=el.getBoundingClientRect();if(!b.width&&!b.height)continue;
  // tamaño sin transformar (el aro de la pestaña Colmillín gira y su caja crece)
  const ow=el.offsetWidth,oh=el.offsetHeight;if(ow&&oh&&(Math.abs(ow-b.width)>2||Math.abs(oh-b.height)>2)){const cx=(b.left+b.right)/2,cy=(b.top+b.bottom)/2;b={left:cx-ow/2,right:cx+ow/2,top:cy-oh/2,bottom:cy+oh/2}}
  r=r?{l:Math.min(r.l,b.left),t:Math.min(r.t,b.top),r:Math.max(r.r,b.right),b:Math.max(r.b,b.bottom)}:{l:b.left,t:b.top,r:b.right,b:b.bottom}}
 if(!r)return null;const p=st.pad==null?8:st.pad,W=innerWidth,Hh=innerHeight;
 r={l:Math.max(4,r.l-p),t:Math.max(4,r.t-p),r:Math.min(W-4,r.r+p),b:Math.min(Hh-4,r.b+p)};if(r.r-r.l<8||r.b-r.t<8)return null;return r}
function place(){const st=list[idx],W=innerWidth,Hh=innerHeight;let r=rectOf(st);
 // tarjeta: arriba o abajo del foco según el espacio libre (respetando la zona segura del iPhone)
 const sf=getComputedStyle(root.querySelector('.tr-safe')),sT=parseFloat(sf.paddingTop)||0,sB=parseFloat(sf.paddingBottom)||0;
 const ch=card.offsetHeight||180,lo=sT+10,hi=Math.max(lo,Hh-sB-ch-10);let pos='mid',y;
 if(r){const up=r.t-lo,dn=hi+ch-r.b;pos=dn>=ch+14||dn>up?'bot':'top';y=pos==='bot'?r.b+14:r.t-ch-14}
 else y=(Hh-ch)/2;
 y=Math.round(Math.min(hi,Math.max(lo,y)));card.style.top=y+'px';card.dataset.pos=pos;
 // si el foco es tan alto que la burbuja no cabe ni arriba ni abajo, el recuadro se recorta a la parte que queda a la vista
 if(r){const h0=r.b-r.t;if(pos==='top'&&y+ch+8>r.t&&r.b-(y+ch+8)>=h0*.5)r={...r,t:y+ch+8};else if(pos==='bot'&&y-8<r.b&&(y-8)-r.t>=h0*.5)r={...r,b:y-8}}
 if(r){const w=r.r-r.l,h=r.b-r.t;Object.assign(hole.style,{left:r.l+'px',top:r.t+'px',width:w+'px',height:h+'px',borderRadius:Math.min(24,Math.min(w,h)/2)+'px'});hole.classList.remove('none')}
 else{Object.assign(hole.style,{left:W/2+'px',top:Hh*.42+'px',width:'0px',height:'0px',borderRadius:'50%'});hole.classList.add('none')}}
async function show(i,dir){const st=list[i];idx=i;dir=dir||1;
 card.classList.add('swap');stopVoice();
 if(st.v&&location.hash.slice(1)!==st.v){location.hash=st.v;await sleep(380)}
 if(st.sel){const el=st.sel.map(q=>document.querySelector(q)).find(Boolean);if(el&&getComputedStyle(el).position!=='fixed'&&!el.closest('#pet,.tabs,header,.fab')){
  // el elemento y la burbuja se centran juntos bajo el encabezado, así la burbuja cabe debajo sin taparlo
  const bs=st.sel.map(q=>document.querySelector(q)).filter(Boolean).map(e=>e.getBoundingClientRect()).filter(r=>r.width||r.height),b={top:Math.min(...bs.map(r=>r.top)),height:Math.max(...bs.map(r=>r.bottom))-Math.min(...bs.map(r=>r.top))},hd=document.querySelector('header'),tb=document.querySelector('.tabs'),tbr=tb&&tb.getBoundingClientRect(),top=Math.max(hd?hd.getBoundingClientRect().bottom:0,tbr&&tbr.height&&tbr.top<innerHeight/2?tbr.bottom:0)+14,ch=card.offsetHeight||220;
  const dy=b.top-(top+Math.max(0,(innerHeight-top-b.height-ch-28)/2));
  if(bs.length&&Math.abs(dy)>4){scrollBy({top:dy,behavior:reduce()?'auto':'smooth'});await sleep(reduce()?60:450)}}}
 // si el elemento no existe o está oculto (p. ej. el giveaway ya terminó), el paso se salta solo
 if(st.sel&&!st.opt&&!rectOf(st)&&list.length>1){list.splice(i,1);return show(dir<0?Math.max(0,i-1):Math.min(i,list.length-1),dir)}
 const u=UI[L()];txt.textContent=TX[st.k][L()==='en'?1:0];
 spr.src=IMG+'c_'+st.pose+'_h.webp';
 stepN.textContent=mode==='room'?`${u.room} · ${i+1}/${list.length}`:mode==='news'?u.news:`${i+1} ${u.of} ${list.length}`;
 bNext.textContent=st.end?(mode!=='main'?u.ok:u.done):u.next;bSkip.textContent=u.skip;bSkip.hidden=!!st.end;drawMute();
 dots.innerHTML=list.map((_,k)=>`<i class="${k===i?'on':k<i?'past':''}"></i>`).join('');
 root.classList.toggle('noFocus',!st.sel);
 place();requestAnimationFrame(()=>{place();card.classList.remove('swap');spr.classList.remove('hop');void spr.offsetWidth;spr.classList.add('hop')});
 sfx(i?'whoosh':'tap');voice(st.k);
 try{H().track&&H().track('tour_step',mode+':'+st.k)}catch(e){}
 bNext.focus({preventScroll:true})}
async function go(i,dir){if(busy)return;busy=true;try{await show(i,dir)}finally{busy=false}}
function next(){if(!list||busy)return;if(idx>=list.length-1)return end(false);go(idx+1)}

function start(which){build();if(list)return;
 if(which!=='room'){try{H().closeAll&&H().closeAll()}catch(e){}if(document.body.classList.contains('petOn')&&window.HSPet&&HSPet.close)try{HSPet.close()}catch(e){}}
 mode=which==='room'?'room':which==='news'?'news':'main';list=(mode==='room'?ROOM:mode==='news'?NEWS:MAIN).filter(st=>!st.sel||st.opt||st.sel.some(q=>document.querySelector(q)));idx=0;
 root.classList.remove('out');root.classList.add('on');clearInterval(tick);tick=setInterval(()=>{if(list&&!busy)place()},200);document.body.classList.add('tourOn');
 try{H().track&&H().track('tour_start',mode)}catch(e){}
 go(0)}
function end(skipped){if(!list)return;const st=list[idx],m=mode;stopVoice();
 clearInterval(tick);ls.set(m==='room'?K_ROOM:m==='news'?K_NEWS:K_MAIN,Date.now());if(m==='main')ls.set(K_NEWS,Date.now());
 try{H().track&&H().track(skipped?'tour_skip':'tour_end',m+':'+st.k)}catch(e){}
 root.classList.add('out');document.body.classList.remove('tourOn');
 if(!skipped&&st.end){sfx('fanfare');try{H().confetti&&H().confetti();const c=document.querySelectorAll('.confetti');if(c.length)c[c.length-1].style.zIndex=95}catch(e){}}
 list=null;setTimeout(()=>{if(!list)root.classList.remove('on','out')},reduce()?10:420);
 if(m==='main'&&!skipped&&location.hash.slice(1)!=='turismo')location.hash='turismo';
 if(m==='main')setTimeout(maybeRoom,600)}

/* ---------- arranque automático ---------- */
const introGone=()=>{const i=document.getElementById('intro');return !i||getComputedStyle(i).display==='none'};
const sheetOpen=()=>!!document.querySelector('.sheet.on,.cc-sheet.on,#ccRoot.on,#lvRoot.on,#boFotos.on,.bo-sheet.on,#fiFeliz.on,.hr:not(.sale)')||document.body.classList.contains('gmOn');
function maybeNews(){if(list||!ls.get(K_MAIN,0)||ls.get(K_NEWS,0))return;let calm=0;
 const t=setInterval(()=>{if(list||ls.get(K_NEWS,0))return clearInterval(t);if(!document.getElementById('boHome'))return;
  if(introGone()&&Date.now()>(window.HS_introEnd||0)&&!sheetOpen()&&!document.body.classList.contains('refOn')&&!document.body.classList.contains('petOn')&&!document.hidden&&location.hash.replace('#','')in{'':1,turismo:1}){if(++calm>=3){clearInterval(t);start('news')}}else calm=0},900)}
function maybeMain(){if(ls.get(K_MAIN,0)||list)return;let calm=0;
 const t=setInterval(()=>{if(list||ls.get(K_MAIN,0))return clearInterval(t);
  if(introGone()&&Date.now()>(window.HS_introEnd||0)&&!sheetOpen()&&!document.body.classList.contains('refOn')&&!document.body.classList.contains('petOn')&&!document.hidden){if(++calm>=2){clearInterval(t);start('main')}}else calm=0},700)}
function maybeRoom(){if(list||ls.get(K_ROOM,0)||!document.body.classList.contains('petOn'))return;
 setTimeout(()=>{if(!list&&document.body.classList.contains('petOn')&&!ls.get(K_ROOM,0)&&document.getElementById('pwDock'))start('room')},1100)}
new MutationObserver(()=>{if(document.body.classList.contains('petOn'))maybeRoom()}).observe(document.body,{attributes:true,attributeFilter:['class']});

function bind(){const b=document.getElementById('tourBtn');if(b&&!b.dataset.tb){b.dataset.tb=1;b.addEventListener('click',()=>{sfx('tap');start('main')})}}
window.HSTour={end:()=>end(true),start:()=>start('main'),news:()=>start('news'),room:()=>start('room'),reset(){ls.set(K_MAIN,0);ls.set(K_ROOM,0)},get on(){return !!list}};
const boot=()=>{bind();if(!/[?&]notour\b/.test(location.search)){maybeMain();maybeNews()}if(document.body.classList.contains('petOn'))maybeRoom()};
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',boot);else boot();
})();
