/* Honduras Secreta · Sala de juegos de Mi Colmillín.
   Vuelo de Colmillín (juego estrella), Atrapa la baleada, Memoria catracha, Trivia Honduras y Ruleta diaria.
   Todos tienen niveles (el siguiente se desbloquea al superar el anterior) y música ambiente con Web Audio.
   Los tokens, medallas, boletos y rankings los decide el servidor (game_*). Este archivo solo dibuja y juega. */
(()=>{
if(window.HSGames)return;
const $=id=>document.getElementById(id);
const H=()=>window.HS;
const EN=()=>H()&&H().LANG==='en';
const t=s=>EN()?((window.HS_EN||{})[s]||s):s;
const T=(es,en)=>EN()?en:es;
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
const P='img/pet/';
const GAMES=[
 {id:'vuelo',ic:'🦜',name:'Vuelo de Colmillín',sub:'Vuela por los lugares de Honduras',col:'#2f9a4a',img:'img/d_copan.jpg',star:1},
 {id:'atrapa',ic:'🫓',name:'Atrapa la baleada',sub:'Atrapa comida catracha, esquiva las piedras',col:'#ff8a00',img:'img/pet/f_baleada.webp'},
 {id:'memoria',ic:'🃏',name:'Memoria catracha',sub:'Encuentra las parejas y aprende datos',col:'#2f7fd1',img:'img/d_roatan.jpg'},
 {id:'trivia',ic:'❓',name:'Trivia Honduras',sub:'Preguntas verificadas por niveles, sin repetir',col:'#cb194e',img:'img/d_yojoa.jpg'}];
/* 🗺️ Colmillín: Ruta Catracha (js/ruta.js, 3D; se descarga solo al abrirlo). Oculto: aparece con ?ruta=1, o para todos cuando el servidor diga on
   (panel → Ruta Catracha → encendido). Ese es el único interruptor. */
const RUTAV='3',RUTA2V='20',RUTA3V='29',RUTAQ=/[?&]ruta=([1-5]|todo)\b/.test(location.search);let RUS=null,LUG=/[?&]ruta=4\b/.test(location.search)?'copan':/[?&]ruta=5\b/.test(location.search)?'mosquitia':'oak';
/* el juego que se abre para todos es el de fondo real (js/ruta3.js: Oak Ridge y Copán). La primera versión (js/ruta.js) solo queda en ?ruta=1 y mientras el interruptor esté apagado */
const rutaVieja=()=>/[?&]ruta=1\b/.test(location.search)&&!(RUS&&RUS.on);
const RUTA={id:'ruta',ic:'🗺️',name:'Colmillín: Ruta Catracha',sub:'Aire, agua y tierra: una aventura por Honduras',col:'#0f635f',img:'img/ruta/portada.webp?v='+RUTAV,star:1};
const rutaOn=()=>GAMES.includes(RUTA);if(RUTAQ)GAMES.unshift(RUTA);
async function loadRuta(){try{RUS=await rpc('ruta_state');if(RUS&&RUS.on&&!rutaOn())GAMES.unshift(RUTA)}catch(e){}return RUS}
const rutaStars=()=>{let s=RUS&&!RUS.guest?RUS.stars||{}:{};if(!RUS||RUS.guest)try{s=JSON.parse(localStorage.getItem('hsg_ruta')||'{}').stars||{}}catch(e){}return Object.values(s).reduce((a,b)=>a+b,0)};
const gById=id=>GAMES.find(g=>g.id===id);
let ST=null,REC=null,root=null,cur=null,run=null,runP=null,busy=false;
/* Modo Reto (js/cacao.js): RM = meta y dificultad fijadas por el servidor; RETO = partida abierta en reto_start */
let RM=null,RETO=null,RMNEXT=null;/* 🏁 Gran Premio Catracho: vive en su propia página (carrera.html) y vuelve a la Sala al salir. Tokens y ranking: js/carrera-red.js; no da boletos */
const carRec=()=>{try{return (JSON.parse(localStorage.getItem('hsg_gp')||'{}').rec)||0}catch(e){return 0}},irCarrera=()=>{try{H().track('game_play','carrera')}catch(e){}music(null);setTimeout(()=>{location.href='carrera.html?carrera=1&v2=1&de=sala'+(EN()?'&lang=en':'')},750)};
/* «Crear cuenta» desde la carrera */
setTimeout(()=>{try{if(sessionStorage.getItem('hs_aCuenta')){sessionStorage.removeItem('hs_aCuenta');if(!logged())H().openAcc()}}catch(e){}},900);
addEventListener('pageshow',e=>{if(e.persisted&&root&&root.classList.contains('on')&&!cur)lobby()});
const RETOS=['vuelo','atrapa','memoria','trivia'];
/* 🎟️ Boleto dorado (js/boletos.js, 23_fotos_boletos_dorados.sql): el servidor decide al empezar la partida si aparece; GOLD = lo que dijo */
let GOLD=null;
const BO=()=>window.HSBol;
function goldRoll(g,rid){GOLD=null;if(!rid||!BO()||!logged())return;const my={run:rid,g,got:false,spawned:false};BO().roll(rid,g).then(d=>{if(d&&d.hit&&run&&run.run===rid){Object.assign(my,d);GOLD=my;try{const p=$('gmPlay');BO().hint(p)}catch(e){}}}).catch(()=>{})}
const goldFor=rid=>GOLD&&GOLD.run===rid?GOLD:null;
function goldDue(g,secs){return GOLD&&GOLD.g===g&&!GOLD.spawned&&GOLD.at!=null&&secs>=GOLD.at}
function goldGot(){if(!GOLD||GOLD.got)return;GOLD.got=true;try{BO().caught()}catch(e){}bubble(T('¡Un boleto dorado! Termina la partida para ganarlo 🎟️','A golden ticket! Finish the game to win it 🎟️'))}
/* al terminar una partida validada se reclama y se celebra */
function goldClaim(rid){const G0=goldFor(rid);GOLD=null;if(!G0||!G0.got||!BO())return;BO().claim(rid).then(d=>setTimeout(()=>BO().celebrate(d),900)).catch(e=>setTimeout(()=>H().toast(BO().err(e)),900))}

/* ---------- sonido y voz (manifiestos existentes) ---------- */
let SM=null,VZ=null;const POOL={};
fetch('snd/pet/manifest.json').then(r=>r.ok?r.json():null).then(m=>{SM=m;['wing','coin','ball_hit','tail_ouch'].forEach(k=>{if(m&&m[k])POOL[k]=m[k].files.map(f=>{const a=new Audio(f);a.preload='auto';return a})})}).catch(()=>{});
fetch('snd/pet/voz/manifest.json').then(r=>r.ok?r.json():null).then(m=>{VZ=m}).catch(()=>{});
const sndOk=()=>H()&&(!H().sndOn||H().sndOn());
/* Web Audio: en iPhone crear/clonar <audio> en cada aleteo traba el cuadro; los búferes decodificados se reproducen sin costo */
let ACX=null;const BUF={},LOADING={};
function acx(){if(!ACX){try{ACX=new (window.AudioContext||window.webkitAudioContext)()}catch(e){ACX=null}}if(ACX&&ACX.state!=='running'){try{ACX.resume()}catch(e){}}return ACX}
function loadBuf(f){if(BUF[f]||LOADING[f]||!acx())return;LOADING[f]=1;fetch(f).then(r=>r.arrayBuffer()).then(b=>new Promise((ok,ko)=>ACX.decodeAudioData(b,ok,ko))).then(d=>{BUF[f]=d}).catch(()=>{delete LOADING[f]})}
function warmSnd(){if(GV&&acx()){vWarm(LVWARM);vWarm(Object.keys(GV).filter(k=>k[0]==='z'))}if(!SM||!acx())return;['wing','coin','ball_hit','tail_ouch','sparkle','streak_up','reveal_epico','pop'].forEach(k=>SM[k]&&SM[k].files.forEach(loadBuf))}
addEventListener('pointerdown',()=>{if(root&&root.classList.contains('on'))warmSnd()},{passive:true,capture:true});
function sx(k,v){try{if(!sndOk()||!SM||!SM[k])return;const fs=SM[k].files,f=fs[Math.floor(Math.random()*fs.length)],C=ACX;
 if(C&&C.state==='running'&&BUF[f]){const src=C.createBufferSource(),g=C.createGain();src.buffer=BUF[f];g.gain.value=Math.min(1,(SM[k].vol||.8)*(v||1));src.connect(g);g.connect(C.destination);src.start();return}
 if(C)loadBuf(f);if(document.querySelector('.gm-play.on .gm-cv'))return; /* en partida de lienzo nunca usar <audio>: si el búfer aún no carga, se omite */
 let a;const p=POOL[k];
 if(p){a=p[Math.floor(Math.random()*p.length)];if(!a.paused){a=a.cloneNode()}a.currentTime=0}else{const f=SM[k].files;a=new Audio(f[Math.floor(Math.random()*f.length)])}
 a.volume=Math.min(1,(SM[k].vol||.8)*(v||1));a.play().catch(()=>{})}catch(e){}}
/* ---------- música ambiente: pistas cortas en bucle (Web Audio), fundido cruzado, volumen bajo los efectos ---------- */
const MUSV=.26;let MON=localStorage.getItem('hsg_music')!=='0',mWant=null,mCur=null,mNext=null;const MBUF={},MLOAD={};
const musOk=()=>MON&&sndOk()&&!document.hidden;
function mTrim(){const keep=new Set([mWant,mNext,mCur&&mCur.k]);const ks=Object.keys(MBUF);if(ks.length<=3)return;ks.forEach(k=>{if(!keep.has(k)){delete MBUF[k];delete MLOAD[k]}})}
function mLoad(k){if(MBUF[k])return Promise.resolve(MBUF[k]);if(MLOAD[k])return MLOAD[k];if(!acx())return Promise.resolve(null);
 return MLOAD[k]=fetch('snd/juegos/m_'+k+'.mp3').then(r=>r.ok?r.arrayBuffer():Promise.reject(r.status)).then(b=>new Promise((ok,ko)=>ACX.decodeAudioData(b,ok,ko))).then(d=>{MBUF[k]=d;mTrim();return d}).catch(()=>{delete MLOAD[k];return null})}
function mRamp(n,to,s){const C=ACX,g=n.g.gain,t0=C.currentTime;g.cancelScheduledValues(t0);g.setValueAtTime(g.value,t0);g.linearRampToValueAtTime(to,t0+s)}
function mOff(s){const n=mCur;mCur=null;if(!n||!ACX)return;s=s||.5;try{mRamp(n,0,s);n.src.stop(ACX.currentTime+s+.05)}catch(e){}}
function music(k){mWant=k;if(!k||!musOk()){mOff();return}if(mCur&&mCur.k===k)return;
 mLoad(k).then(buf=>{if(!buf||mWant!==k||!musOk()||(mCur&&mCur.k===k))return;const C=ACX,src=C.createBufferSource(),g=C.createGain();
  src.buffer=buf;src.loop=true;g.gain.value=0;src.connect(g);g.connect(C.destination);src.start();mOff(1.4);mCur={k,src,g};mRamp(mCur,MUSV,1.4)})}
function mPre(k){mNext=k||null;if(k&&MON&&sndOk())mLoad(k)}
function drawMus(){const b=$('gmMus');if(!b)return;const on=MON&&sndOk();b.textContent=on?'🔊':'🔇';b.setAttribute('aria-pressed',String(on));b.setAttribute('aria-label',on?T('Silenciar música','Mute music'):T('Activar música','Turn music on'))}
function musToggle(){if(!sndOk()){H().toast&&H().toast(T('El sonido de la app está apagado','App sound is off'));drawMus();return}MON=!MON;localStorage.setItem('hsg_music',MON?'1':'0');drawMus();if(MON)music(mWant);else mOff(.3)}
document.addEventListener('visibilitychange',()=>{if(document.hidden)mOff(.15);else if(root&&root.classList.contains('on'))music(mWant)});

/* ---------- voz corta de Colmillín en el juego (lugares y niveles): búfer precargado, baja la música mientras habla ---------- */
let GV=null;fetch('snd/juegos/voz/manifest.json').then(r=>r.ok?r.json():null).then(m=>{GV=m}).catch(()=>{});
const vFile=k=>GV&&GV[k]?GV[k][EN()?'en':'es']:null;
function vWarm(keys){if(!acx())return;keys.forEach(k=>{const f=vFile(k);f&&loadBuf(f)})}
const lvKey=n=>n>=2&&n<=10?'l'+n:'lv';
function gsay(k,w){try{if(!GV||!GV[k])return;const wt=jxUntil-performance.now();if(wt>0&&!w&&wt<3500){setTimeout(()=>gsay(k,1),wt+80);return}const l=GV[k],f=vFile(k);/* los lugares de Vuelo ya salen escritos en su cartel */if(!/^z\d/.test(k))bubble(EN()?l.en_txt:l.es_txt);if(!sndOk())return;const C=ACX;
 if(!(C&&C.state==='running'&&BUF[f])){loadBuf(f);return}
 const src=C.createBufferSource(),g=C.createGain();src.buffer=BUF[f];g.gain.value=1;src.connect(g);g.connect(C.destination);src.start();
 jxUntil=Math.max(jxUntil,performance.now()+BUF[f].duration*1000+200);
 const n=mCur;if(n){mRamp(n,MUSV*.35,.15);setTimeout(()=>{if(mCur===n)mRamp(n,MUSV,.6)},BUF[f].duration*1000+150)}}catch(e){}}
/* ---------- frases chistosas de Colmillín (snd/juegos/voz/x): al azar sin repetir la anterior, se cargan bajo demanda (solo la próxima de cada tipo),
   nunca encima de otra voz y con pausa mínima entre frases. Cada frase trae español (f/t) e inglés (fe/te): suena la del idioma actual;
   si al cambiar de idioma había una cargada, se elige otra en el idioma nuevo. Si a una frase le faltara el inglés, en inglés no se usa. ---------- */
let JX=null,jxUntil=0,jxLast=0;const JXN={},JXL={};fetch('snd/juegos/voz/x/manifest.json').then(r=>r.ok?r.json():null).then(m=>{JX=m}).catch(()=>{});
const LG=()=>EN()?'en':'es';
function jxNext(k){const en=EN(),L=(JX&&JX[k]||[]).filter(x=>en?x.fe:x.f);if(!L.length){delete JXN[k];return null}const c=L.length>1?L.filter(x=>x.f!==JXL[k]):L;const y=c[Math.floor(Math.random()*c.length)],x={id:y.f,f:en?y.fe:y.f,t:(en?y.te:y.t)||'',lg:LG()};JXN[k]=x;if(sndOk())loadBuf(x.f);return x}
const jxCur=k=>JXN[k]&&JXN[k].lg===LG()?JXN[k]:null;
function jxWarm(ks){if(!JX||!acx())return;ks.forEach(k=>{if(!jxCur(k))jxNext(k)})}
const jxBusy=()=>performance.now()<jxUntil||!!(voice&&!voice.paused&&!voice.ended);
function jx(k,o){o=o||{};try{if(!JX||!JX[k])return false;const t=performance.now();if(jxBusy()||t-jxLast<(o.gap==null?2500:o.gap))return false;if(o.p!=null&&Math.random()>o.p)return false;
 const x=jxCur(k)||jxNext(k);if(!x)return false;
 const done=()=>{JXL[k]=x.id;jxLast=t;jxNext(k)};
 if(!sndOk()){bubble(x.t);done();return true}
 const C=ACX;if(!(C&&C.state==='running'&&BUF[x.f])){loadBuf(x.f);return false}
 const b=BUF[x.f],src=C.createBufferSource(),g=C.createGain();src.buffer=b;g.gain.value=1;src.connect(g);g.connect(C.destination);src.start();
 src.onended=()=>{try{src.disconnect();g.disconnect()}catch(e){}if(!Object.values(JXN).some(y=>y&&y.f===x.f)){delete BUF[x.f];delete LOADING[x.f]}}; /* libera memoria en iPhone */
 jxUntil=t+b.duration*1000+250;bubble(x.t);done();
 const n=mCur;if(n){mRamp(n,MUSV*.35,.15);setTimeout(()=>{if(mCur===n)mRamp(n,MUSV,.6)},b.duration*1000+150)}return true}catch(e){return false}}
/* si está sonando otra frase, espera a que termine (máx. 3.5 s); si no, la omite */
function jxQ(k){const w=jxUntil-performance.now();if(w>0){if(w<3500)setTimeout(()=>jx(k,{gap:0}),w+120);return true}return jx(k,{gap:0})}
const JXG=['gStart','gRec','gAlmost','gEnd','gLose','gLvUp'];
const LVWARM=['l2','l3','l4','l5','l6','l7','l8','l9','l10','lv'];

/* ---------- niveles ---------- */
const LVMAX={vuelo:10,atrapa:10,memoria:8,trivia:30,ruta:11};
const localLvl=g=>+(localStorage.getItem('hsg_lvl_'+g)||0);
const myLvl=g=>Math.max(localLvl(g),ST&&ST.stats&&ST.stats[g]?ST.stats[g].lvl||0:0);
function lvlUp(big,small,vk){const p=$('gmPlay');if(!p||RM)return;const o=document.createElement('div');o.className='gm-lvup';o.innerHTML=`<b>${esc(big)}</b>${small?`<span>${esc(small)}</span>`:''}`;p.appendChild(o);
 confetti();sx('streak_up',.8);buzz([30,40,30]);if(vk)setTimeout(()=>{if(!(Math.random()<.5&&jx('gLvUp',{gap:0})))gsay(vk)},350);setTimeout(()=>o.remove(),2600)}
/* selector de nivel: los bloqueados muestran candado */
function pickLevel(p,g,descr,onGo){if(RM){setTimeout(()=>onGo(RM.lv||1),0);return null}const max=LVMAX[g],top=Math.min(max,myLvl(g)+1),show=Math.min(max,Math.max(g==='trivia'?10:max,top+3));
 const w=document.createElement('div');w.className='gm-lvp';
 w.innerHTML=`<div class="gm-lvc"><img src="${P}c_wave_h.webp" alt=""><b>${T('Elige tu nivel','Choose your level')}</b><span>${T('Supera un nivel para desbloquear el siguiente','Beat a level to unlock the next one')}</span>
  <div class="gm-lvg">${Array.from({length:show},(_,i)=>i+1).map(l=>`<button type="button" data-l="${l}"${l>top?' disabled':''} class="${l===top?'nx':l<top?'ok':''}"><b>${l>top?'🔒':l}</b><small>${l<=top?esc(descr(l)):''}</small></button>`).join('')}</div><button type="button" class="gm-link hr-ac" data-rk>🏆 ${T('Ranking','Ranking')}</button></div>`;
 p.appendChild(w);w.querySelector('[data-rk]').onclick=e=>{e.stopPropagation();pop();ranking(g)};w.onclick=e=>{const b=e.target.closest('[data-l]');if(!b||b.disabled)return;e.stopPropagation();pop();w.classList.add('off');setTimeout(()=>w.remove(),250);onGo(+b.dataset.l)};
 setTimeout(()=>{const b=w.querySelector('.nx');b&&b.focus({preventScroll:true})},60);return w}

let voice=null;function say(k){try{if(!VZ||!VZ[k])return;const en=EN(),L=VZ[k].filter(x=>en?x.en_txt:x.es_txt);if(!L.length)return;const l=L[Math.floor(Math.random()*L.length)],f=en?l.en:l.es;
 bubble(en?l.en_txt:l.es_txt);if(!f||!sndOk()||jxBusy())return;if(voice)voice.pause();voice=new Audio(f);voice.volume=.95;voice.play().catch(()=>{})}catch(e){}}
/* al empezar otra partida se quita el globo de la anterior */const sinGlobo=()=>{clearTimeout(bubble.t);const b=root&&root.querySelector('.gm-say');b&&b.classList.remove('on')};
function bubble(txt){const b=root&&root.querySelector('.gm-say');if(!b)return;b.textContent=txt;b.classList.remove('on');void b.offsetWidth;b.classList.add('on');clearTimeout(bubble.t);bubble.t=setTimeout(()=>b.classList.remove('on'),3200)}
const buzz=p=>{try{navigator.vibrate&&navigator.vibrate(p)}catch(e){}};
const pop=()=>sx('ui_pop',.6);

/* ---------- imágenes ---------- */
const IM={};function img(src){if(!IM[src]){const i=new Image();i.decoding='async';i.src=src;IM[src]=i}return IM[src]}
['c_happy_h','c_surprised_h','c_dizzy_h','c_wave_h','f_baleada','f_mango','f_tajadas','f_semita','f_coco','f_tipico'].forEach(n=>img(P+n+'.webp'));
['img/coin.png','img/pet/bg_arbol.webp','img/pet/bg_copan.webp','img/pet/bg_roatan.webp'].forEach(img);
const ok=i=>i&&i.complete&&i.naturalWidth>0;

/* ---------- servidor ---------- */
const SB=()=>H()&&H().SB;const logged=()=>!!(H()&&H().user);
async function rpc(fn,args){const {data,error}=await SB().rpc(fn,args||{});if(error)throw error;return data}
async function loadState(){try{ST=await rpc('game_state')}catch(e){ST=ST||null}return ST}
async function loadRec(){try{REC=await rpc('game_record',{g:'vuelo'})}catch(e){}drawRecCards();return REC}
const localBest=g=>+(localStorage.getItem('hsg_best_'+g)||0);
const myBest=g=>Math.max(localBest(g),ST&&ST.stats&&ST.stats[g]?ST.stats[g].best:0);
function startRun(g){run=null;GOLD=null;if(RETO){run={run:RETO.run};runP=Promise.resolve(run);goldRoll(g,RETO.run);return}if(!logged()){if(g==='vuelo'&&window.HSEnt)HSEnt.ini();runP=Promise.resolve(null);return}
 runP=(g==='ruta'?rpc('ruta_start',{m:'inf'}):rpc('game_start',{g})).then(r=>{run=r;if(r&&r.run)goldRoll(g,r.run);return r}).catch(e=>{console.warn(e);return null})}
async function endRun(g,score,lvl){const best0=myBest(g);
 if(RETO){const R=RETO;RETO=null;try{const x=await rpc('reto_end',{run:R.run,score,lvl:g==='ruta'?0:lvl||0});document.dispatchEvent(new CustomEvent('hs-reto',{detail:x}));if(x.ok&&g!=='trivia')goldClaim(R.run);else GOLD=null;return {ok:x.ok,score:x.score,best0,tokens:0,reto:x,_vk:x.win?'gRec':'gLose'}}catch(e){return {ok:false,score,best0,tokens:0,reto:{error:String(e.message||e)}}}}lvl=lvl||0;if(score>localBest(g))localStorage.setItem('hsg_best_'+g,score);if(lvl>localLvl(g))localStorage.setItem('hsg_lvl_'+g,lvl);
 if(!logged())return {ok:true,guest:true,score,tokens:0,best:Math.max(best0,score),new_record:score>best0&&best0>0,best0,inv:g==='vuelo'&&window.HSEnt?HSEnt.fin(score,lvl):null};
 const r=await runP;if(!r)return {ok:false,score,best0,offline:true};
 try{const x=await (g==='ruta'?rpc('ruta_end',{run:r.run,ok:false,stars:0,score,stats:{lvl}}):rpc('game_end',{run:r.run,score,lvl}));x.best0=best0;if(x.ok&&g!=='trivia')goldClaim(r.run);else if(g!=='trivia')GOLD=null;try{document.dispatchEvent(new CustomEvent('hs-game',{detail:{g,ok:!!x.ok,score:x.score}}))}catch(e){}if(x.points!=null)H().setPts(x.points);loadState();if(g==='vuelo')loadRec();return x}
 catch(e){return {ok:false,score,best0,err:String(e.message||e)}}}

/* ---------- entrada: botón en el cuarto, tarjeta en la pantalla principal ---------- */
function injectRoom(){const pet=$('pet');if(!pet)return;const side=pet.querySelector('.pw-side')||pet.querySelector('.pw-left');
 if(side&&!$('gmBtn')){const b=document.createElement('button');b.type='button';b.id='gmBtn';b.className='pw-btn gm-pbtn';b.style.setProperty('--k','#2f9a4a');
  b.innerHTML='<span class="ic">🎮</span><span>Juegos</span><b class="dot" id="gmDot" hidden></b>';b.onclick=e=>{e.stopPropagation();pop();open()};side.prepend(b)}
 /* el récord ya se ve en la Sala y en el inicio: el cuarto queda más limpio */
 drawRecCards()}
function injectHome(){const box=$('homePlay'),first=document.querySelector('.pcard[data-pet]');if((!box&&!first)||$('gmHome2'))return;
 /* una sola tarjeta: Sala de juegos con el récord adentro (antes eran dos tarjetas) */
 const g=document.createElement('button');g.type='button';g.id='gmHome2';g.className='pcard gm-home g2';
 g.innerHTML=`<span class="pim gm-hico">🎮</span><span><b>Sala de juegos</b><span>Vuelo, Trivia, Memoria, Atrapa y ruleta</span><span class="gm-rec" id="gmHome" hidden><span class="gm-htt">🏆</span></span></span><span class="go">›</span>`;
 g.onclick=()=>{try{H().play&&H().play('tap')}catch(e){}open()};if(box)box.prepend(g);else first.after(g);drawRecCards()}
function drawRecCards(){const has=REC&&REC.best>0;
 const h=$('gmHome');if(h){h.hidden=!has;if(has)h.querySelector('.gm-htt').textContent=T(`🏆 Récord: ${REC.best} · ${REC.nick}`,`🏆 Record: ${REC.best} · ${REC.nick}`)}
 const r=$('gmRoomRec');if(r){r.hidden=!has;if(has)r.innerHTML=`🏆 <b>${REC.best}</b> <span>${esc(REC.nick)}</span>`}
 const d=$('gmDot');if(d)d.hidden=!(logged()&&ST&&(ST.spin_ready||(ST.challenge&&!ST.challenge.done)))}

/* ---------- sala ---------- */
function build(){root=document.createElement('div');root.id='gmRoot';root.className='notr';root.setAttribute('role','dialog');root.setAttribute('aria-modal','true');root.setAttribute('aria-label',t('Sala de juegos'));
 root.innerHTML=`<div class="gm-top"><button class="gm-x" id="gmX" type="button" aria-label="${t('Volver')}">‹</button><b class="gm-ttl" id="gmTtl"></b><button class="gm-x gm-mus" id="gmMus" type="button" aria-pressed="true">🔊</button><span class="gm-coins"><img src="img/coin.png" alt=""><span id="gmPts">0</span></span></div>
 <div class="gm-body" id="gmBody"></div><div class="gm-play" id="gmPlay"></div><div class="gm-sheet" id="gmSheet"></div><div class="gm-say"></div>`;
 document.body.appendChild(root);$('gmX').onclick=back;$('gmMus').onclick=e=>{e.stopPropagation();musToggle()};drawMus();
 addEventListener('keydown',e=>{if(!root.classList.contains('on'))return;if(e.key==='Escape'){e.preventDefault();back();return}if(cur&&cur.key&&!PAUSA)cur.key(e)});
 document.addEventListener('visibilitychange',()=>{if(document.hidden&&CTA)cajaP();if(document.hidden&&cur&&cur.pause)cur.pause()})}
/* primera partida de alguien nuevo: directo a Vuelo, sin pasar por la lista */
let PRI=false;
function primera(){if(!H()){setTimeout(primera,200);return}if(!root)build();root.classList.add('on');document.body.classList.add('gmOn');window.HSAtras&&HSAtras.pon();try{history.replaceState(null,'','#juegos')}catch(e){}
 try{H().track('games_open','primera')}catch(e){}$('gmPts').textContent=H().bal?H().bal():0;warmSnd();PRI=true;play('vuelo');loadRuta();loadRec()}
async function open(g){if(!H()){setTimeout(()=>open(g),300);return}if(!root)build();root.classList.add('on');document.body.classList.add('gmOn');window.HSAtras&&HSAtras.pon();
 try{history.replaceState(null,'','#juegos')}catch(e){}try{H().track('games_open',g||'')}catch(e){}
 warmSnd();lobby();await Promise.all([loadState(),loadRec(),loadRuta()]);if(!cur)lobby();if(g&&!cur)play(g)}
function close(){if(!root)return;stopGame();music(null);root.classList.remove('on');document.body.classList.remove('gmOn');sheet(false);if(location.hash==='#juegos')try{history.replaceState(null,'',location.pathname+location.search)}catch(e){}}
/* «atrás» a media partida: se detiene el reloj y se pregunta; otro «atrás» sigue jugando. Tapa el juego: la pausa no da tiempo de más para pensar */
let PAUSA=0,CTA=0;const quitaP=()=>{clearTimeout(CTA);CTA=0;const e=$('gmPau');e&&e.remove()};
function sigueYa(){quitaP();if(!PAUSA)return;const d=performance.now()-PAUSA;PAUSA=0;if(cur&&cur.corre)cur.corre(d)}
/* Vuelo y Atrapa no perdonan: antes de seguir se ve el juego quieto y se cuenta 3, 2, 1 */
function sigue(){if(!PAUSA||CTA)return;quitaP();if(!cur||!cur.cuenta||cur._state&&cur._state().state==='rescate')return sigueYa();/* en el rescate Colmillín ya espera un toque: no hace falta contar */const e=document.createElement('div');e.id='gmPau';e.className='gm-cta3';e.setAttribute('role','status');root.appendChild(e);
 const n=k=>{if(!k)return sigueYa();e.innerHTML=`<b>${k}</b>`;sx('pop',.6);buzz(8);CTA=setTimeout(()=>n(k-1),700)};n(3)}
function pausa(){if(PAUSA||!cur||!cur._state)return false;const s=cur._state().state;if(s!=='play'&&s!=='gold'&&s!=='rescate')return false;PAUSA=performance.now();return cajaP()}
function cajaP(){quitaP();const e=document.createElement('div');e.id='gmPau';e.className='gm-pau';
 e.innerHTML=`<div role="dialog" aria-modal="true" aria-label="${T('Juego en pausa','Game paused')}"><b>${T('Juego en pausa','Game paused')}</b><p>${RETO?T('Si sales ahora, pierdes este reto y los tokens que usaste.','If you leave now, you lose this challenge and the tokens you used.'):T('Si sales ahora, esta partida no cuenta.','If you leave now, this game does not count.')}</p><button type="button" class="gm-cta big" data-si>${T('Seguir jugando','Keep playing')}</button><button type="button" class="gm-link" data-no>${T('Salir de la partida','Leave the game')}</button></div>`;
 root.appendChild(e);e.onclick=x=>{x.stopPropagation();const b=x.target.closest('button');if(!b)return;pop();if('si' in b.dataset)sigue();else{stopGame();lobby()}};e.querySelector('[data-si]').focus({preventScroll:true});return true}
function back(){if(window.HSRank&&HSRank.close())return;if($('gmSheet').classList.contains('on')){sheet(false);return}if(PAUSA){CTA?cajaP():sigue();return}if(cur){if(pausa())return;if(cur.back&&cur.back())return;stopGame();lobby();return}close()}
function setTop(ttl){$('gmTtl').textContent=ttl;drawMus();$('gmPts').textContent=H().bal?H().bal():(ST&&ST.points)||0}
const MED=['','🥉','🥈','🥇'];
function lobby(){stopGame();setTop(t('Sala de juegos'));music('sala');mPre(null);const b=$('gmBody');b.hidden=false;b.classList.remove('in');void b.offsetWidth;b.classList.add('in');$('gmPlay').innerHTML='';$('gmPlay').classList.remove('on');
 const s=ST||{},ch=s.challenge,lg=logged();const cg=ch&&gById(ch.game);
 b.innerHTML=`${lg?'':`<section class="gm-hero"><img class="gm-hpet" src="${P}c_wave_h.webp" alt=""><div><h2>${t('¡A jugar con Colmillín!')}</h2>
  <p class="gm-note">${t('Juega gratis. Crea tu cuenta para ganar tokens, boletos y salir en el ranking.')}</p><button class="gm-cta sm" type="button" id="gmAcc">${t('Crear mi cuenta')}</button></div></section>`}
  <h3 class="sj-h">${T('Juegos','Games')}</h3>
  ${rutaOn()?`<div class="sj-big" data-card="ruta" style="background-image:url('${RUTA.img}')"><b>${esc(t(RUTA.name))}</b><small>${esc(t(RUTA.sub))} · ★ ${rutaStars()}</small><button type="button" class="sj-pl" data-g="ruta">▶ ${T('Jugar','Play')}</button></div>`:''}
  <div class="sj-big" data-carrera style="background-image:url('img/carrera/portada.webp');--s:#7a2a12"><i class="sj-nv">${T('NUEVO','NEW')}</i><b>Gran Premio Catracho</b><small>${T('Carreras contra 7 rivales. Hasta 6 tokens por carrera.','Race against 7 rivals. Up to 6 tokens per race.')}${carRec()?` · ${t('Récord')} ${carRec()}`:''}</small><button type="button" class="sj-pl" data-carrera>▶ ${T('Jugar','Play')}</button><em>${T('La primera vez, mejor con Wi-Fi','First time, better on Wi-Fi')}</em></div>
  <div class="sj-g">${GAMES.filter(g=>g.id!=='ruta').map(g=>{const st=(s.stats||{})[g.id]||{},best=myBest(g.id),md=st.medal||0;return `<div class="sj-c" data-card="${g.id}" style="--k:${g.col}"><div class="sj-i" style="background-image:url('${g.img}')">${g.id==='atrapa'?'':`<span>${g.ic}</span>`}${md?`<i>${MED[md]}</i>`:''}</div>
   <div class="sj-b"><b>${esc(t(g.name))}</b><small>${best?`${t('Récord')} ${best} · ${T('Nivel','Level')} ${myLvl(g.id)}/${LVMAX[g.id]}`:esc(t(g.sub))}</small>
   <button type="button" class="sj-pl" data-g="${g.id}" aria-label="${T('Jugar','Play')} ${esc(t(g.name))}">▶ ${T('Jugar','Play')}</button><button type="button" class="sj-rt notr" data-reto="${g.id}" aria-label="${T('Modo Reto','Challenge Mode')}: ${esc(t(g.name))}">🎯 ${T('Reto: gana más','Challenge: win more')}</button></div></div>`}).join('')}</div>
  <h3 class="sj-h">${T('Hoy','Today')}</h3>
  ${ch&&cg?`<button class="sj-r${ch.done?' done':''}" type="button" data-g="${ch.game}"><i>⭐</i><span><b>${t('Desafío del día')}</b>${esc(t(cg.name))}: ${T(`haz ${ch.target} puntos`,`score ${ch.target} points`)}</span><em>${ch.done?'✅':`+${ch.bonus} <img src="img/coin.png" alt="tokens">`}</em></button>`:''}
  <button class="sj-r" type="button" id="gmSpinBtn"><i>🎡</i><span><b>${t('Ruleta diaria')}</b>${lg?(s.spin_ready?t('¡Lista! Un giro gratis hoy'):t('Vuelve mañana por otro giro')):t('Crea tu cuenta para girar')}</span><em>${lg&&!s.spin_ready?'✓':T('Girar','Spin')}</em></button>
  <div class="sj-cz notr"></div>
  <button class="sj-r notr" type="button" data-rank="${rutaOn()?'ruta':'vuelo'}"><i>🏆</i><span><b>${T('Ranking','Ranking')}</b>${REC&&REC.best>0?`${T('Récord mundial de Vuelo','Flight world record')}: ${REC.best} · ${esc(REC.nick)}`:T('Los mejores de cada juego y tu puesto','The best of each game and your place')}</span><em>${T('Ver','See')}</em></button>
  <div class="sj-lk notr"></div>
  <div class="gm-rowb">${lg?`<button class="gm-link" type="button" id="gmNick">✏️ ${t('Mi apodo')}: <b>${esc(s.nick||'')}</b></button>`:''}</div>
  ${lg&&window.HSBol?`<button type="button" class="bo-hint notr" id="gmGoldHint"><i>🎟️</i><span>${T('Hay boletos dorados escondidos… ¡Búscalos mientras juegas!','There are golden tickets hidden… Look for them while you play!')}</span></button>`:''}
  <p class="gm-note c">${t('Cada partida suma tokens, sin tope diario. Medalla de oro por primera vez en un juego o primer lugar semanal: 1 boleto para los sorteos (máximo 2 por semana).')}</p>`;
 /* un toque en la tarjeta = modo normal; el Reto es la segunda opción y abre su propia hoja (js/cacao.js) */
 b.querySelectorAll('[data-g]').forEach(x=>x.onclick=()=>{pop();play(x.dataset.g)});b.querySelectorAll('[data-card]').forEach(x=>x.onclick=e=>{if(e.target.closest('button'))return;pop();play(x.dataset.card)});
 b.querySelectorAll('.sj-big[data-carrera]').forEach(x=>x.onclick=()=>{if(x.dataset.ya)return;x.dataset.ya=1;pop();x.querySelector('.sj-pl').textContent=T('Abriendo…','Opening…');irCarrera()});
 b.querySelectorAll('[data-reto]').forEach(x=>x.onclick=()=>{pop();window.HSCacao&&HSCacao.retoPick(x.dataset.reto)});document.dispatchEvent(new CustomEvent('hs-lobby',{detail:b}));
 b.querySelectorAll('[data-rank]').forEach(x=>x.onclick=()=>{pop();ranking(x.dataset.rank,'all')});
 const a=$('gmAcc');if(a)a.onclick=()=>{close();try{window.HSPet&&HSPet.close()}catch(e){}setTimeout(()=>H().openAcc(),300)};
 const n=$('gmNick');if(n)n.onclick=()=>nick();const gh=$('gmGoldHint');if(gh)gh.onclick=()=>{pop();const s=document.createElement('span');BO().say('pista',s);bubble(s.textContent||T('Hay boletos dorados escondidos…','There are golden tickets hidden…'))};$('gmSpinBtn').onclick=()=>{pop();spin()};drawRecCards()}

/* ---------- hoja inferior (ranking, apodo, ruleta, resultado) ---------- */
function sheet(html,cls){const m=$('gmSheet');if(html===false){m.classList.remove('on');m.innerHTML='';return}
 m.innerHTML=`<div class="gm-sh ${cls||''}">${html}</div>`;m.classList.add('on');m.onclick=e=>{if(e.target===m||e.target.closest('[data-x]')){pop();sheet(false)}}}
/* un solo ranking para todos los juegos: js/ranking.js */
function ranking(g,per,lug){if(window.HSRank)HSRank.open({g:gById(g)||g==='cruza'?g:'vuelo',per:per||'all',lug})}
function nick(after){if(!logged())return;sheet(`<div class="gm-mh"><b>✏️ ${t(after?'Elige tu apodo para jugar':'Mi apodo')}</b><button type="button" class="gm-mx" data-x aria-label="${t('Cerrar')}">×</button></div>
 ${after?`<p class="gm-note"><b>${t('¡Tu apodo saldrá en los rankings y récords mundiales!')}</b></p>`:''}<p class="gm-note">${t('Así te verán en el ranking. Usa un apodo o el nombre de un personaje, nunca tu nombre completo ni tu correo.')}</p>
 <form id="gmNf" class="gm-form"><input name="n" maxlength="16" minlength="3" required value="${esc(ST&&ST.has_nick?ST.nick:'')}" placeholder="${t('Ej.: Guara Veloz')}" autocomplete="off"><p class="gm-err" id="gmNe"></p><button class="gm-cta">${t('Guardar')}</button></form>`);
 const ni=$('gmNf').n;setTimeout(()=>{try{ni.focus()}catch(e){}},300);$('gmNf').onsubmit=async e=>{e.preventDefault();const v=e.target.n.value;try{const r=await rpc('game_set_nick',{n:v});if(ST){ST.nick=r.nick;ST.has_nick=true}sheet(false);H().toast(t('¡Apodo guardado!'));if(after)after();else lobby()}catch(x){$('gmNe').textContent=t('Apodo no válido: usa de 3 a 16 letras, sin groserías ni datos personales')}}}

/* ---------- ruleta diaria ---------- */
function spin(){if(!logged()){H().toast(t('Crea tu cuenta para girar la ruleta'));return}
 const odds=(ST&&ST.spin)||{},keys=Object.keys(odds).sort((a,b)=>(a==='ticket')-(b==='ticket')||a-b);const n=keys.length,seg=360/n;
 const C=['#f4b10e','#2f7fd1','#41924a','#cb194e','#ff8a00','#8e44ad','#169bd5','#3c8a2e'];
 const grad=keys.map((k,i)=>`${C[i%8]} ${i*seg}deg ${(i+1)*seg}deg`).join(',');
 const lab=k=>k==='ticket'?'🎟️':`${k}`;
 sheet(`<div class="gm-mh"><b>🎡 ${t('Ruleta diaria')}</b><button type="button" class="gm-mx" data-x aria-label="${t('Cerrar')}">×</button></div>
 <div class="gm-wheelw"><div class="gm-ptr">▼</div><div class="gm-wheel" id="gmWheel" style="background:conic-gradient(${grad})">${keys.map((k,i)=>`<span style="transform:rotate(${i*seg+seg/2}deg)"><b>${lab(k)}</b>${k!=='ticket'?'<img src="img/coin.png" alt="">':''}</span>`).join('')}</div><img class="gm-wpet" src="${P}c_happy_h.webp" alt=""></div>
 <button class="gm-cta" type="button" id="gmSpin" ${ST&&ST.spin_ready?'':'disabled'}>${ST&&ST.spin_ready?t('¡Girar gratis!'):t('Vuelve mañana')}</button>
 <b class="gm-h3">${t('Probabilidades')}</b><ul class="gm-odds">${keys.map(k=>`<li><span>${k==='ticket'?'🎟️ '+t('1 boleto'):`<img src="img/coin.png" alt=""> ${k} ${t('tokens')}`}</span><b>${odds[k]}%</b></li>`).join('')}</ul>
 <p class="gm-note c">${t('Un giro gratis al día. Si sale boleto y ya llegaste al tope semanal, recibes 5 tokens.')}</p>`,'spin');
 const btn=$('gmSpin');btn.onclick=async()=>{btn.disabled=true;sx('box_drumroll');let r;try{r=await rpc('game_spin')}catch(e){H().toast(String(e.message||'').includes('Ya giraste')?t('Ya giraste la ruleta hoy'):t('Algo salió mal. Inténtalo otra vez'));return}
  if(ST)ST.spin_ready=false;const i=Math.max(0,keys.indexOf(r.pick==='ticket'&&!r.ticket?'5':r.pick));const to=360*6+(360-(i*seg+seg/2));
  const w=$('gmWheel');w.style.transition=reduce?'none':'transform 4.2s cubic-bezier(.12,.7,.15,1)';w.style.transform=`rotate(${to}deg)`;
  setTimeout(()=>{sx(r.ticket?'reveal_legendario':'coins_burst');buzz([20,40,20]);if(r.points!=null)H().setPts(r.points);setTop(t('Sala de juegos'));
   btn.textContent=r.ticket?t('¡Ganaste 1 boleto! 🎟️'):T(`¡Ganaste ${r.coins} tokens!`,`You won ${r.coins} tokens!`);say(r.ticket?'prize':'coins');if(r.ticket)confetti();drawRecCards()},reduce?50:4300)}}

/* ---------- jugar ---------- */
function stopGame(){PAUSA=0;quitaP();if(cur&&cur.stop)cur.stop();cur=null;GOLD=null;if(RETO){const R=RETO;RETO=null;rpc('reto_end',{run:R.run,score:0,lvl:0}).then(x=>document.dispatchEvent(new CustomEvent('hs-reto',{detail:x}))).catch(()=>{})}RM=null;document.body.classList.remove('gmPlay','gmRuta');const p=$('gmPlay');if(p){p.innerHTML='';p.classList.remove('on')}if(root)$('gmBody').hidden=false}
function play(g){const G=gById(g);if(!G)return;if(logged()&&ST&&!ST.has_nick){nick(()=>play(g));return}stopGame();sheet(false);setTop(t(G.name));$('gmBody').hidden=true;const p=$('gmPlay');p.classList.remove('in');p.classList.add('on');void p.offsetWidth;p.classList.add('in');document.body.classList.add('gmPlay');
 if(RMNEXT){RM=RMNEXT.cfg;RETO={run:RMNEXT.run};RMNEXT=null}
 try{H().track('game_play',g)}catch(e){}
 cur=({vuelo:Vuelo,atrapa:Atrapa,memoria:Memoria,trivia:Trivia,ruta:Ruta})[g](p,G)}
/* puente con js/ruta.js: carga el juego 3D al abrirlo y le presta sonido, servidor, resultado y boleto dorado */
function Ruta(p,G){const VIEJA=rutaVieja();let real=null,dead=false;music(null);acx();document.body.classList.add('gmRuta');
 /* el gesto «atrás» del teléfono abre la pausa en vez de sacar de la app */
 const my={id:'ruta',stop(){dead=true;real&&real.stop();document.body.classList.remove('gmRuta')},pause(){real&&real.pause()},key(e){real&&real.key(e)},back(){return !!(real&&real.back())},get _g(){return real}};
 const fail=m=>{if(dead)return;dead=true;real&&real.stop();document.body.classList.remove('gmRuta');p.innerHTML=`<div class="gm-rmsg"><img src="${P}c_dizzy_h.webp" alt=""><b>${m||T('Tu teléfono no pudo abrir este juego en 3D','Your phone could not open this 3D game')}</b><p>${T('Podés jugar los otros mientras tanto.','You can play the other games meanwhile.')}</p><button type="button" class="gm-cta" data-r>${T('Reintentar','Try again')}</button><button type="button" class="gm-link" data-o>${t('Otros juegos')}</button></div>`;p.querySelector('[data-r]').onclick=()=>{pop();play('ruta')};p.querySelector('[data-o]').onclick=()=>{pop();lobby()}};
 const api={EN,T,rm:RM,reduce,sndOk,musOk,ac:acx,sx,buzz,confetti,rpc,fail,best:myBest,startRun,endRun,ranking:(g,lug)=>ranking(g,'all',lug),lobby:()=>lobby(),abierto:()=>!!(RUS&&RUS.on),capitulos:()=>(RUS&&RUS.chapters)||1,lugar:k=>{LUG=k;play('ruta')},toast:x=>H().toast&&H().toast(x),mute:()=>musToggle(),tap:()=>H().play&&H().play('tap'),sonido:()=>{const b=document.getElementById('sndBtn');b&&b.click();drawMus()},idioma:l=>H().setLang&&H().setLang(l),
  warm(){try{warmSnd()}catch(e){}acx()},track(m){try{H().track('ruta_mision',m)}catch(e){}},setPts(n){H().setPts(n)},refresh(){loadState()},goldDue(s){if(goldDue('ruta',s)){GOLD.spawned=true;return true}return false},goldGot,
  oro:d=>{if(BO())setTimeout(()=>BO().celebrate(d),1200)},
  result(G2,res,again,extra){if(dead)return;result(G,res,again,extra)}};
 if(!VIEJA&&!$('ruta2Css')){const l=document.createElement('link');l.id='ruta2Css';l.rel='stylesheet';l.href='css/ruta2.css?v='+RUTA2V;document.head.appendChild(l)}
 if(!$('rutaCss')){const l=document.createElement('link');l.id='rutaCss';l.rel='stylesheet';l.href='css/ruta.css?v='+RUTAV;document.head.appendChild(l)}
 p.innerHTML=`<div class="gm-rmsg"${!VIEJA?` style="position:absolute;inset:0;color:#fff;background:linear-gradient(#0c18184d,#0c18184d),url(img/ruta/inicio_${LUG}.webp?v=${RUTA3V}) center/cover"`:''}><img src="${P}c_happy_h.webp" alt=""><b>${T('Preparando el viaje…','Getting the trip ready…')}</b></div>`;
 /* la red del teléfono falla de a ratos: se insiste antes de darse por vencido */
 const otra=(f,n)=>f(3-n).catch(e=>{if(dead||n<=0)throw e;return new Promise(r=>setTimeout(r,(4-n)*1500)).then(()=>otra(f,n-1))}),mod=(k,i)=>import('./ruta3.js?v='+RUTA3V+(k==='oak'?'':'&m='+k)+(i?'&i='+i:''));
 (VIEJA?import('./ruta.js?v='+RUTAV):Promise.all([otra(i=>mod(LUG,i),3),RUS||loadRuta()]).then(q=>{/* el código de los otros lugares se trae ya: si sale una versión nueva a media historia, no se mezclan */if(RUTAQ||api.abierto())setTimeout(()=>['oak','copan','mosquitia'].forEach(k=>mod(k).catch(()=>{})),4000);return q[0]})).then(M=>{if(dead)return;if(!M.supported())return fail();p.innerHTML='';return M.start(p,G,api)}).then(o=>{if(!o)return;if(dead)o.stop();else{real=o;if(document.hidden)o.pause()}}).catch(e=>{console.warn(e);fail(T('No se pudo cargar el juego: la conexión está fallando','The game could not load: the connection is failing'))});
 return my}


/* pantalla de resultado común (tokens animados, medalla, récord, botón Otra vez) */
function result(G,res,again,extra,againTxt){if(res.reto&&window.HSCacao){extra=HSCacao.retoBlock(res.reto,G.id);again=()=>HSCacao.retoPick(G.id);againTxt=T('Otro reto','Another challenge')}const p=$('gmPlay');let o=p.querySelector('.gm-res');if(!o){o=document.createElement('div');o.className='gm-res';p.appendChild(o)}
 const best0=res.best0||0,sc=res.score,rec=res.new_record||(sc>best0&&best0>0),wr=G.id==='vuelo'&&REC&&res.ok&&sc>0&&sc>REC.best&&!res.guest;
 const miss=best0>0&&sc<best0?best0-sc:0;
 const head=wr?T('¡NUEVO RÉCORD MUNDIAL!','NEW WORLD RECORD!'):rec?T('¡Nuevo récord!','New record!'):miss&&miss<=5?T(`¡Casi! Te faltaron ${miss} para tu récord`,`So close! ${miss} short of your record`):sc===0?T('¡Uy! Otra vez','Oops! Try again'):G.id==='ruta'?T('¡Qué viaje!','What a trip!'):T('¡Buen vuelo!','Nice run!');
 const st=res.ok===false&&!res.offline?(res.error?T('Esta partida no se pudo validar: no cuenta para premios.','This game could not be validated: it does not count for prizes.'):''):'';
 o.innerHTML=`<div class="gm-rc${rec||wr?' rec':''}"><img class="gm-rpet" src="${P}${rec||wr?'c_happy_h':sc>=best0*.7?'c_wave_h':'c_dizzy_h'}.webp" alt="">
  <span class="gm-rk1">${head}</span><div class="gm-big">${sc}</div>${extra||''}<div class="gm-rbest">${t('Tu récord')}: <b>${Math.max(best0,sc)}</b>${G.id==='vuelo'&&REC&&REC.best?` · 🏆 ${T('Mundial','World')}: <b>${Math.max(REC.best,wr?sc:0)}</b>`:''}</div>
  <div class="gm-rw">${res.coins?`<span class="gm-coinf"><img src="img/coin.png" alt="">+<b id="gmCn">0</b></span>`:''}${res.bonus?`<span class="gm-coinf b">🎯 +${res.bonus}</span>`:''}${res.ticket?'<span class="gm-coinf t">🎟️ +1</span>':''}${res.medal_now?`<span class="gm-coinf m">${MED[res.medal_now]}</span>`:''}</div>
  ${res.guest?`<p class="gm-note c">${t('Crea tu cuenta para guardar tu récord y ganar tokens.')}</p>`:''}${st?`<p class="gm-note c">${st}</p>`:''}
  <button type="button" class="gm-puesto notr" data-rk hidden></button>
  <button class="gm-cta big" type="button" data-again>↻ ${againTxt||t('Otra vez')}</button>${!res.reto&&!res.guest&&logged()&&window.HSCacao&&RETOS.includes(G.id)?`<button class="sj-rt big notr" type="button" data-reto>🎯 ${T('Probar el Reto: gana más','Try the Challenge: win more')}</button>`:''}<div class="gm-rowb"><button class="gm-link" type="button" data-rk>🏆 ${T('Ranking','Ranking')}</button><button class="gm-link" type="button" data-lobby>🎮 ${t('Otros juegos')}</button></div></div>`;
 o.classList.add('on');
 o.querySelector('[data-again]').onclick=()=>{o.classList.remove('on');again()};o.querySelectorAll('[data-rk]').forEach(b=>b.onclick=()=>ranking(G.id));if(!res.guest&&res.ok&&window.HSRank)HSRank.puesto({g:G.id}).then(q=>{const b=o.querySelector('.gm-puesto');if(!b||!q)return;b.innerHTML=`${T('Tu puesto','Your place')}: <b>${q.pos}</b>${q.total?` ${T('de','of')} ${q.total}`:''} ›`;b.hidden=false});o.querySelector('[data-lobby]').onclick=()=>{pop();lobby()};
 const rtb=o.querySelector('[data-reto]');if(rtb)rtb.onclick=()=>{pop();HSCacao.retoPick(G.id)};
 setTimeout(()=>{const b=o.querySelector('[data-gu],[data-again]');b&&b.focus({preventScroll:true})},60);
 if(res.guest&&G.id==='vuelo'&&window.HSEnt)HSEnt.final(o,res,again);
 if(res.coins){const el=$('gmCn');let k=0;const iv=setInterval(()=>{k++;el.textContent=k;sx('coin',.5);if(k>=res.coins)clearInterval(iv)},Math.max(60,500/res.coins));flyCoins(o.querySelector('.gm-coinf'),res.coins)}
 const vk=wr||rec?'gRec':res._vk?res._vk:miss&&miss<=5?'gAlmost':'gEnd',vq=JX&&JX[vk]&&!((vk==='gEnd'||vk==='gLose')&&performance.now()-jxLast<4000)?jxQ(vk):false;const say0=say;{const say=k=>{if(!vq&&!(performance.now()-jxLast<4000))say0(k)};
 if(window.HSFiesta&&(wr||rec||/gm-lvinfo ok/.test(extra||'')))try{HSFiesta.gana(o)}catch(e){}
 if(wr){confetti();sx('reveal_legendario');say('levelUp');buzz([40,60,40,60,120])}else if(rec){confetti();sx('streak_up');say('prize');buzz([30,50,30])}else if(res.coins){sx('coins_burst',.8);say('coins')}else if(sc===0)say(G.id==='vuelo'?'ballDrop':'playEnd');else say('playEnd')}
 if(res.ticket)setTimeout(()=>H().toast(t('¡Ganaste 1 boleto para los sorteos! 🎟️')),900)}
function flyCoins(from,n){if(reduce||!from)return;const r=from.getBoundingClientRect(),to=$('gmPts').getBoundingClientRect();
 for(let i=0;i<Math.min(10,n*2);i++){const c=document.createElement('img');c.src='img/coin.png';c.className='gm-fly';c.style.left=r.left+r.width/2+'px';c.style.top=r.top+'px';document.body.appendChild(c);
  c.animate([{transform:'translate(-50%,-50%) scale(1)',opacity:1},{transform:`translate(${to.left-r.left-r.width/2}px,${to.top-r.top}px) scale(.5)`,opacity:.9}],{duration:700+i*60,delay:i*50,easing:'cubic-bezier(.5,0,.6,1)',fill:'forwards'}).onfinish=()=>c.remove()}
 setTimeout(()=>{const p=$('gmPts');p.textContent=H().bal?H().bal():p.textContent;p.parentElement.animate([{transform:'scale(1.3)'},{transform:'none'}],{duration:300})},900)}
function confetti(){if(reduce)return;const w=document.createElement('div');w.className='gm-conf';const C=['#f4b10e','#cb194e','#2f7fd1','#41924a','#ff8a00','#8e44ad','#fff'];
 for(let k=0;k<120;k++){const i=document.createElement('i');i.style.cssText=`left:${Math.random()*100}%;background:${C[k%7]};animation-duration:${1.8+Math.random()*1.8}s;animation-delay:${Math.random()*.5}s;--r:${Math.random()*900-450}deg;--x:${(Math.random()-.5)*160}px`;w.appendChild(i)}
 document.body.appendChild(w);setTimeout(()=>w.remove(),4600)}

/* ---------- lienzo común ---------- */
function canvasIn(p){const c=document.createElement('canvas');c.className='gm-cv';p.appendChild(c);const x=c.getContext('2d');let W=0,Hh=0,dpr=1;
 const fit=()=>{const r=p.getBoundingClientRect();dpr=Math.min(2,devicePixelRatio||1);W=r.width;Hh=r.height;c.width=Math.round(W*dpr);c.height=Math.round(Hh*dpr);x.setTransform(dpr,0,0,dpr,0,0)};
 fit();const ro=new ResizeObserver(fit);ro.observe(p);return {c,x,get W(){return W},get H(){return Hh},done(){ro.disconnect()}}}
function hud(p,html){sinGlobo();const h=document.createElement('div');h.className='gm-hud';h.innerHTML=html;p.appendChild(h);return h}
function cover(x,im,W,H,off){if(!ok(im))return false;const s=Math.max(W/im.naturalWidth,H/im.naturalHeight)*1.15,w=im.naturalWidth*s,h=im.naturalHeight*s;
 const ox=-((off%(w-W))+(w-W))%(w-W);x.drawImage(im,ox,(H-h)/2,w,h);return true}

/* ===================== 1. VUELO DE COLMILLÍN ===================== */
/* Lugares de Honduras: nombre + dato corto verificado (colmillin-ia: datos_generales.md y mas_destinos_fiestas_historia.md). La dificultad sube en cada zona. */
const ZONES=[
 {at:0,es:'Selva de Pico Bonito',en:'Pico Bonito rainforest',fes:'Parque nacional junto a La Ceiba, creado en 1987',fen:'National park next to La Ceiba, created in 1987',bg:'img/juegos/bg_selva.webp',ob:'ceiba',mus:'selva'},
 {at:6,es:'Lago de Yojoa',en:'Lake Yojoa',fes:'El lago natural más grande de Honduras',fen:'The largest natural lake in Honduras',bg:'img/juegos/bg_yojoa.webp',ob:'ceiba',mus:'lago'},
 {at:12,es:'Cataratas de Pulhapanzak',en:'Pulhapanzak Falls',fes:'Cataratas cerca del Lago de Yojoa',fen:'Waterfalls near Lake Yojoa',bg:'img/juegos/bg_pulhapanzak.webp',ob:'ceiba',mus:'montana'},
 {at:18,es:'Copán Ruinas',en:'Copán Ruins',fes:'Ciudad maya, Patrimonio de la Humanidad desde 1980',fen:'Maya city, World Heritage Site since 1980',bg:'img/juegos/bg_copan.webp',ob:'estela',mus:'ruinas'},
 {at:25,es:'Gracias, Lempira',en:'Gracias, Lempira',fes:'Ciudad colonial fundada en 1536, puerta de Celaque',fen:'Colonial town founded in 1536, gateway to Celaque',bg:'img/juegos/bg_gracias.webp',ob:'estela',mus:'colonial'},
 {at:32,es:'Tela',en:'Tela',fes:'Playas y el Jardín Botánico Lancetilla',fen:'Beaches and the Lancetilla Botanical Garden',bg:'img/juegos/bg_tela.webp',ob:'palma',mus:'caribe'},
 {at:40,es:'Roatán',en:'Roatán',fes:'Parte del segundo arrecife de barrera más grande del mundo',fen:'Part of the second largest barrier reef in the world',bg:'img/juegos/bg_roatan.webp',ob:'palma',mus:'caribe'},
 {at:48,es:'Utila',en:'Utila',fes:'Famosa por el buceo y el tiburón ballena',fen:'Famous for diving and the whale shark',bg:'img/juegos/bg_roatan.webp',tint:'rgba(20,90,160,.2)',ob:'palma',mus:'caribe'},
 {at:56,es:'Amapala, isla del Tigre',en:'Amapala, Tigre Island',fes:'La isla entera es un volcán extinto',fen:'The whole island is an extinct volcano',bg:'img/juegos/bg_amapala.webp',ob:'palma',mus:'lago'},
 {at:65,es:'La Mosquitia · Río Plátano',en:'La Mosquitia · Río Plátano',fes:'Reserva Patrimonio de la Humanidad desde 1982',fen:'Reserve, World Heritage Site since 1982',bg:'img/juegos/bg_mosquitia.webp',ob:'ceiba',mus:'selva'}];
const zTint=z=>z.tint||'rgba(0,0,0,0)';
/* fondo pre-dibujado a la altura del lienzo (imagen + su espejo = mosaico sin costuras); por cuadro solo 2 drawImage sin escalar */
/* Año Nuevo: solo cambia el dibujo del cielo; física, tiempos y obstáculos son los de siempre */
let NOCHE=false;const BGC={};function bgTile(src,H){const k=src+'@'+Math.round(H)+(NOCHE?'n':'');if(BGC[k])return BGC[k];const im=img(src);if(!ok(im))return null;
 const dpr=Math.min(1.5,devicePixelRatio||1),h=Math.round(H*dpr),w=Math.round(im.naturalWidth*h/im.naturalHeight),c=document.createElement('canvas');c.width=w*2;c.height=h;const g=c.getContext('2d');
 g.drawImage(im,0,0,w,h);g.save();g.translate(w*2,0);g.scale(-1,1);g.drawImage(im,0,0,w,h);g.restore();
 if(NOCHE)anochece(g,w*2,h);
 return BGC[k]={c,w:c.width/dpr,h:H}}
function anochece(g,W,H){g.save();g.globalCompositeOperation='multiply';let q=g.createLinearGradient(0,0,0,H);q.addColorStop(0,'#1d2c66');q.addColorStop(.5,'#3c4a86');q.addColorStop(1,'#5b6796');g.fillStyle=q;g.fillRect(0,0,W,H);g.globalCompositeOperation='source-over';
 g.fillStyle='#fff';for(let i=0;i<90;i++){const y=(i*53%97)/97*.36;g.globalAlpha=.55*(1-y/.4);g.fillRect((i*61.803%100)/100*W,y*H,H/520,H/520)}g.restore()}
function bgDraw(x,src,W,H,off,a){const t=bgTile(src,H);if(!t)return false;const o=((off%t.w)+t.w)%t.w;x.globalAlpha=a==null?1:a;
 x.drawImage(t.c,-o,0,t.w,H);if(t.w-o<W)x.drawImage(t.c,t.w-o,0,t.w,H);x.globalAlpha=1;return true}
function Vuelo(p,G){const FIE=window.HSFiesta&&HSFiesta.on()?HSFiesta:null;NOCHE=!!FIE;let fcie=null,fdec=0,frec=false;ZONES.forEach(z=>img(z.bg));warmSnd();jxWarm(['gCrash','gRec','gAlmost','gEnd']);music(ZONES[0].mus);mPre(ZONES[1].mus);const vwz=()=>vWarm(ZONES.map((_,i)=>'z'+i));vwz();setTimeout(vwz,1500);const cv=canvasIn(p),x=cv.x;let raf=0,last=0,state='ready',S={},paused=false,dead=0;
 const h=hud(p,`<div class="gm-score" id="gvS">0</div><div class="gm-zone" id="gvZ"><b></b><small></small></div><div class="gm-zlv" id="gvL"></div><div class="gm-tap${PRI?' pri':''}" id="gvT">${PRI?`<img src="${P}c_happy_h.webp" alt=""><b>${T('Tocá la pantalla para volar','Tap the screen to fly')}</b><i class="dedo" aria-hidden="true">👆</i><i hidden data-rk></i>`:`<img src="${P}c_happy_h.webp" alt=""><b>${t('Toca para aletear')}</b><span>${t('Esquiva los troncos y las estelas. ¡Recoge tokens y mangos!')}</span><span class="gm-tz">${T(`Recorre ${ZONES.length} lugares de Honduras · Tu zona máxima: ${myLvl('vuelo')}`,`Fly through ${ZONES.length} places in Honduras · Your best zone: ${myLvl('vuelo')}`)}</span><button type="button" class="gm-link hr-ac" data-rk>🏆 ${T('Ranking','Ranking')}</button>`}</div>`);let resc=PRI?2:0,resT=0,resA=null;PRI=false;h.querySelector('[data-rk]').onclick=e=>{e.stopPropagation();pop();ranking('vuelo')};
 const sEl=h.querySelector('#gvS'),zEl=h.querySelector('#gvZ'),lEl=h.querySelector('#gvL'),tap=h.querySelector('#gvT');
 const best=()=>myBest('vuelo'),wbest=()=>REC&&REC.best||0;
 function reset(){const u=cv.H/700;S={u,y:cv.H*.42,vy:0,bx:Math.min(cv.W*.28,260*u),dist:0,score:0,obs:[],items:[],next:Math.min(cv.W*.9,cv.W*.28+380*u),zone:0,shake:0,t:0,parts:[],flapT:0};fdec=0;frec=false;if(FIE&&!reduce)fcie=fcie||FIE.cielo(u);sEl.textContent='0';zone(RM?Math.min(ZONES.length-1,RM.zb||0):0,true);if(RM)lEl.textContent=T(`🎯 Reto: ${RM.goal} puntos`,`🎯 Challenge: ${RM.goal} points`)}
 function zone(i,silent){S.prevZ=silent?null:S.zone;S.zf=silent?1:0;S.zone=i;const z=ZONES[i];music(z.mus);mPre(ZONES[i+1]&&ZONES[i+1].mus);
  lEl.textContent=T(`Zona ${i+1}/${ZONES.length}`,`Zone ${i+1}/${ZONES.length}`);if(!silent)banner(i)}
 function banner(i){const z=ZONES[i];zEl.querySelector('b').textContent='📍 '+(EN()?z.en:z.es);zEl.querySelector('small').textContent=EN()?z.fen:z.fes;zEl.classList.remove('on');void zEl.offsetWidth;zEl.classList.add('on');
  if(i>0)sx('streak_up',.6);else sx('sparkle',.7);gsay('z'+i)}
 const zin=()=>Math.max(0,S.score-ZONES[S.zone].at);
 const gap=()=>Math.max(146,212-S.zone*6.5-Math.min(8,zin()))*S.u, spd=()=>(182+S.zone*15+Math.min(18,zin()*2))*S.u, spacing=()=>Math.max(212,272-S.zone*6)*S.u;
 function spawn(){const u=S.u,g=gap(),top=cv.H*.12,bot=cv.H*.86;const mid=top+g/2+Math.random()*(bot-top-g);
  const z=ZONES[S.zone],w=(z.ob==='estela'?78:64)*u;
  const ob={x:cv.W+40*u,w,gy:mid,g,type:z.ob,passed:false,idx:S.obs.length?S.obs[S.obs.length-1].idx+1:(S.cnt=(S.cnt||0)+1),bob:S.zone>=3&&Math.random()<Math.min(.5,.1+S.zone*.045)?Math.random()*6.28:null};
  ob.idx=S.cnt=(S.cnt||0)+1;S.obs.push(ob);
  if(Math.random()<.75)S.items.push({x:ob.x+ob.w/2+spacing()/2,y:mid+(Math.random()-.5)*g*.4,k:Math.random()<.22?'mango':'coin',r:15*u,got:false})}
 /* primera partida sin cuenta: hasta 2 rescates, solo antes del primer punto. Rebota, se detiene y espera un toque; el obstáculo queda otra vez adelante */
 function rescate(){resc--;state='rescate';resT=performance.now();S.shake=8;S.flapT=0;buzz([30,30,30]);sx('tail_ouch',.6);const nx=S.obs.find(o=>o.x+o.w>S.bx-30*S.u);resA={y0:S.y,y1:nx?Math.max(cv.H*.25,Math.min(cv.H*.62,nx.gy)):cv.H*.42,dx:nx?Math.max(0,S.bx+230*S.u-nx.x):0,k:0};
  tap.classList.add('pri');tap.innerHTML=`<b>${T('¡Casi! Tocá para subir','So close! Tap to go up')}</b><i class="dedo" aria-hidden="true">👆</i>`;
  /* el letrero va arriba o abajo de donde queda Colmillín, nunca encima; de lado ya cabe a su derecha */
  {const w=tap.offsetWidth,a=tap.offsetHeight,y=resA.y1,m=46*S.u;tap.style.top='';if(tap.offsetLeft-w/2<S.bx+m){const ab=y+m+a/2,ar=y-m-a/2;tap.style.top=Math.round(ab+a/2<=cv.H-70?ab:Math.max(a/2+8,ar))+'px'}}
  tap.classList.remove('off');try{H().track('guest_rescue',2-resc)}catch(e){}}
 function flap(){if(state==='dead')return;if(state==='rescate'){if(performance.now()-resT<650)return;state='play';tap.classList.add('off')}if(state==='ready'){state='play';tap.classList.add('off');sinGlobo();startRun('vuelo');banner(S.zone)}
  S.vy=-500*S.u;S.flapT=.18;sx('wing',.55);for(let i=0;i<4;i++)S.parts.push({x:S.bx-14*S.u,y:S.y+10*S.u,vx:-60-Math.random()*80,vy:40+Math.random()*60,l:.45,c:'#fff'})}
 async function die(){if(state!=='play')return;if(resc>0&&S.score===0)return rescate();resc=0;state='dead';dead=performance.now();S.shake=14;sx('ball_hit',.9);sx('tail_ouch',.7);buzz([40,30,60]);jx('gCrash',{p:.7,gap:0});
  const sc=S.score,zr=S.zone+1;const res=await endRun('vuelo',sc,zr);if(!cur||cur.id!==id)return;
  setTimeout(()=>{if(!cur||cur.id!==id)return;const z=ZONES[zr-1];result(G,res,again,`<div class="gm-lvinfo">📍 ${esc(EN()?z.en:z.es)} · ${T(`zona ${zr} de ${ZONES.length}`,`zone ${zr} of ${ZONES.length}`)}</div>`)},Math.max(0,550-(performance.now()-dead)))}
 function again(){reset();state='ready';tap.classList.remove('off');flap()}
 function hit(ob){const r=13*S.u,bx=S.bx,by=S.y;if(bx+r<ob.x||bx-r>ob.x+ob.w)return false;
  let y1=ob.gy-ob.g/2,y2=ob.gy+ob.g/2;if(ob.bob!=null){const o=Math.sin(S.t*2+ob.bob)*ob.g*.18;y1+=o;y2+=o}return by-r<y1||by+r>y2}
 function step(dt){S.t+=dt;if(fcie){fcie.paso(dt,cv.W,cv.H);const d=S.score/10|0,r=best()>0&&S.score>best();if(d>fdec||r&&!frec)fcie.grande(cv.W,cv.H);fdec=d;frec=r}if(state==='play')S.pt=(S.pt||0)+dt;if(S.flapT>0)S.flapT-=dt;if(S.shake>0)S.shake=Math.max(0,S.shake-60*dt);
  if(state==='play'&&goldDue('vuelo',S.pt||0)){GOLD.spawned=true;const ob=S.obs.filter(o=>o.x>S.bx+60*S.u).pop();S.items.push({x:ob?ob.x+ob.w/2:cv.W+40*S.u,y:ob?ob.gy:cv.H*.45,k:'gold',r:20*S.u,got:false})}
  for(const q of S.parts){q.x+=q.vx*dt;q.y+=q.vy*dt;q.l-=dt}S.parts=S.parts.filter(q=>q.l>0);
  if(!S.pre){S.pre=ZONES.every(z=>bgTile(z.bg,cv.H))} /* prepara los fondos antes de que hagan falta: sin tirones al cambiar de zona */
  if(state==='ready'){S.y=cv.H*.42+Math.sin(S.t*3)*10*S.u;S.dist+=60*S.u*dt;return}
  if(state==='rescate'){const a=resA,k0=a.k;a.k=Math.min(1,a.k+dt/.5);const e=k=>1-(1-k)**3,d=(e(a.k)-e(k0))*a.dx;for(const o of S.obs)o.x+=d;for(const it of S.items)it.x+=d;S.next+=d;S.vy=0;S.y=a.y0+(a.y1-a.y0)*e(a.k)+(a.k<1?0:Math.sin(S.t*3)*6*S.u);return}
  S.vy=Math.min(S.vy+1500*S.u*dt,720*S.u);S.y+=S.vy*dt;
  if(state==='dead'){if(S.y>cv.H+60)S.y=cv.H+60;return}
  const v=spd()*dt;S.dist+=v;S.next-=v;if(S.next<=0){spawn();S.next=spacing()}
  for(const o of S.obs){o.x-=v;if(!o.passed&&o.x+o.w<S.bx){o.passed=true;S.score++;sEl.textContent=S.score;sEl.classList.remove('pop');void sEl.offsetWidth;sEl.classList.add('pop');sx('coin',.45);
   const zi=Math.max(RM?RM.zb||0:0,ZONES.reduce((a,z,i)=>S.score>=z.at?i:a,0));if(zi!==S.zone)zone(zi);if(RM&&S.score===RM.goal){bubble(T('¡Reto cumplido! Sigue volando','Challenge done! Keep flying'));sx('reveal_epico',.7)}
   if(S.score===best()+1&&best()>0){bubble(T('¡Nuevo récord personal!','New personal record!'));sx('streak_up',.7);jx('gRec',{gap:0})}
   if(wbest()&&S.score===wbest()+1){bubble(T('¡Récord mundial!','World record!'));sx('reveal_epico',.7)}}
   if(hit(o))return die()}
  S.obs=S.obs.filter(o=>o.x+o.w>-40);
  for(const it of S.items){it.x-=v;if(it.k==='gold'&&!it.got&&Math.hypot(it.x-S.bx,it.y-S.y)<it.r+22*S.u){it.got=true;goldGot();for(let i=0;i<16;i++)S.parts.push({x:it.x,y:it.y,vx:(Math.random()-.5)*300,vy:(Math.random()-.5)*300,l:.7,c:i%2?'#ffd54a':'#fff'});continue}
   if(!it.got&&Math.hypot(it.x-S.bx,it.y-S.y)<it.r+16*S.u){it.got=true;S.score++;sEl.textContent=S.score;sx('coin',.8);buzz(8);
   for(let i=0;i<8;i++)S.parts.push({x:it.x,y:it.y,vx:(Math.random()-.5)*220,vy:(Math.random()-.5)*220,l:.5,c:it.k==='coin'?'#f4b10e':'#ff8a00'})}}
  S.items=S.items.filter(i=>i.x>-40&&!i.got);
  if(S.y>cv.H*.93||S.y<-30*S.u)die()}
 function drawOb(o){const u=S.u,y1=o.gy-o.g/2,y2=o.gy+o.g/2;let off=0;if(o.bob!=null)off=Math.sin(S.t*2+o.bob)*o.g*.18;
  const seg=(y,hh,top)=>{if(o.type==='estela'){const g=x.createLinearGradient(o.x,0,o.x+o.w,0);g.addColorStop(0,'#8d8473');g.addColorStop(.5,'#c2b8a3');g.addColorStop(1,'#7a705f');x.fillStyle=g;x.fillRect(o.x,y,o.w,hh);
    x.strokeStyle='rgba(60,50,35,.55)';x.lineWidth=2*u;for(let k=(top?y+hh-30*u:y+18*u);top?k>y:k<y+hh;k+=(top?-34:34)*u){x.strokeRect(o.x+10*u,k-10*u,o.w-20*u,22*u);x.beginPath();x.arc(o.x+o.w/2,k+1*u,5*u,0,6.3);x.stroke()}
    x.fillStyle='#6d6454';x.fillRect(o.x-6*u,top?y+hh-14*u:y,o.w+12*u,14*u)}
   else if(o.type==='palma'){const g=x.createLinearGradient(o.x,0,o.x+o.w,0);g.addColorStop(0,'#8a6235');g.addColorStop(.5,'#c08a4e');g.addColorStop(1,'#7a5228');x.fillStyle=g;x.fillRect(o.x+o.w*.18,y,o.w*.64,hh);
    x.strokeStyle='rgba(70,40,15,.5)';x.lineWidth=2*u;for(let k=y;k<y+hh;k+=16*u){x.beginPath();x.moveTo(o.x+o.w*.18,k);x.lineTo(o.x+o.w*.82,k+6*u);x.stroke()}
    const ey=top?y+hh:y;x.fillStyle='#2f8a3c';for(let a=0;a<5;a++){x.beginPath();x.ellipse(o.x+o.w/2+(a-2)*14*u,ey+(top?4:-4)*u,26*u,8*u,(a-2)*.5,0,6.3);x.fill()}
    x.fillStyle='#6b4a1f';for(let a=0;a<3;a++){x.beginPath();x.arc(o.x+o.w/2+(a-1)*13*u,ey+(top?12:-12)*u,8*u,0,6.3);x.fill()}}
   else{const g=x.createLinearGradient(o.x,0,o.x+o.w,0);g.addColorStop(0,'#6d5a45');g.addColorStop(.45,'#a89077');g.addColorStop(1,'#5b4a38');x.fillStyle=g;x.fillRect(o.x,y,o.w,hh);
    x.strokeStyle='rgba(50,35,20,.45)';x.lineWidth=2*u;for(let k=0;k<3;k++){x.beginPath();x.moveTo(o.x+o.w*(.25+k*.25),y);x.lineTo(o.x+o.w*(.22+k*.25),y+hh);x.stroke()}
    const ey=top?y+hh:y;x.fillStyle='#3f8f3a';x.beginPath();x.ellipse(o.x+o.w/2,ey,o.w*.75,12*u,0,0,6.3);x.fill();x.fillStyle='#5b4a38';x.fillRect(o.x-5*u,top?ey-10*u:ey,o.w+10*u,10*u)}};
  seg(-10,y1+off+10,true);seg(y2+off,cv.H-(y2+off),false)}
 function ghost(val,label,col){if(!val||state==='ready')return;const ahead=val-S.score;if(ahead<0||ahead>6)return;
  const nx=S.obs.find(o=>!o.passed);let xx;if(!nx)return;xx=nx.x+nx.w+(ahead)*spacing()+6*S.u;if(xx>cv.W+20)return;
  x.save();x.strokeStyle=col;x.lineWidth=3*S.u;x.setLineDash([10*S.u,8*S.u]);x.globalAlpha=.85;x.beginPath();x.moveTo(xx,0);x.lineTo(xx,cv.H);x.stroke();x.setLineDash([]);
  x.fillStyle=col;x.font=`800 ${13*S.u+3}px Nunito,system-ui,sans-serif`;x.textAlign='center';const w=x.measureText(label).width+16;x.beginPath();x.roundRect?x.roundRect(xx-w/2,cv.H*.06,w,24*S.u+4,10):x.rect(xx-w/2,cv.H*.06,w,24*S.u+4);x.fill();
  x.fillStyle='#fff';x.fillText(label,xx,cv.H*.06+17*S.u+2);x.restore()}
 function draw(){const W=cv.W,Hh=cv.H,u=S.u;x.save();if(S.shake)x.translate((Math.random()-.5)*S.shake,(Math.random()-.5)*S.shake);
  const z=ZONES[S.zone],off=Math.round(S.dist*.25);if(S.zf<1)S.zf=Math.min(1,(S.zf||0)+1/45);
  const pz=S.prevZ!=null&&S.zf<1?ZONES[S.prevZ]:null;
  if(pz){bgDraw(x,pz.bg,W,Hh,off);x.fillStyle=zTint(pz);x.fillRect(0,0,W,Hh)}
  if(!bgDraw(x,z.bg,W,Hh,off,pz?S.zf:1)&&!pz){const g=x.createLinearGradient(0,0,0,Hh);g.addColorStop(0,'#8fd3ff');g.addColorStop(1,'#5fb86a');x.fillStyle=g;x.fillRect(0,0,W,Hh)}
  x.globalAlpha=pz?S.zf:1;x.fillStyle=zTint(z);x.fillRect(0,0,W,Hh);x.globalAlpha=1;
  if(fcie)fcie.pinta(x);
  // colinas en primer plano (paralaje)
  x.fillStyle='rgba(30,90,40,.55)';x.beginPath();x.moveTo(0,Hh);for(let i=0;i<=W+40;i+=40){x.lineTo(i,Hh*.86+Math.sin((i+S.dist*.5)/90)*14*u)}x.lineTo(W,Hh);x.fill();
  for(const o of S.obs)drawOb(o);
  ghost(best(),T('Tu récord','Your record'),'#2f7fd1');ghost(wbest()>best()?wbest():0,T('Récord mundial','World record'),'#cb194e');
  for(const it of S.items){if(it.k==='gold'){if(BO())BO().drawTicket(x,it.x,it.y+Math.sin(S.t*4)*4*u,it.r*1.6,S.t);continue}const im=img(it.k==='coin'?'img/coin.png':P+'f_mango.webp'),s=it.r*2.2,bob=Math.sin(S.t*4+it.x*.02)*3*u;if(ok(im))x.drawImage(im,it.x-s/2,it.y-s/2+bob,s,s)}
  for(const q of S.parts){x.globalAlpha=Math.max(0,q.l*2);x.fillStyle=q.c;x.beginPath();x.arc(q.x,q.y,3*u,0,6.3);x.fill()}x.globalAlpha=1;
  // suelo
  x.fillStyle='#3d7a2c';x.fillRect(0,Hh*.93,W,Hh*.07);x.fillStyle='#57a23c';for(let i=-((S.dist)%30);i<W;i+=30){x.fillRect(i,Hh*.93,16,5*u)}
  // Colmillín (con sombrero, dos alas)
  const im=img(P+(state==='dead'?'c_dizzy_h':S.flapT>0?'c_surprised_h':'c_happy_h')+'.webp'),s=72*u,rot=state==='ready'?0:Math.max(-.45,Math.min(1.1,S.vy/(700*u)));
  x.save();x.translate(S.bx,S.y);x.rotate(rot);if(S.flapT>0)x.scale(1.06,.94);if(ok(im))x.drawImage(im,-s/2,-s*.55,s,s);else{x.fillStyle='#cb194e';x.beginPath();x.arc(0,0,16*u,0,6.3);x.fill()}x.restore();
  x.restore()}
 function loop(ts){raf=requestAnimationFrame(loop);if(paused||PAUSA)return;const dt=Math.min(.033,(ts-(last||ts))/1000);last=ts;step(dt);draw()}
 const down=e=>{if(e.target.closest('.gm-res,button'))return;e.preventDefault();flap()};
 p.addEventListener('pointerdown',down);
 const id=Math.random();reset();raf=requestAnimationFrame(loop);
 return {id,stop(){cancelAnimationFrame(raf);p.removeEventListener('pointerdown',down);cv.done()},cuenta:1,pause(){},key(e){if((e.code==='Space'||e.key===' '||e.key==='ArrowUp')&&!e.repeat){const r=p.querySelector('.gm-res.on');if(r){r.querySelector('[data-again],[data-ag]').click()}else flap();e.preventDefault()}},
  _state:()=>({state,zone:S.zone,score:S.score,y:S.y,obs:S.obs.map(o=>({x:o.x,w:o.w,gy:o.gy,g:o.g,bob:o.bob,passed:o.passed})),t:S.t,bx:S.bx,vy:S.vy,u:S.u,H:cv.H}),_flap:flap}}

/* ===================== 2. ATRAPA LA BALEADA (10 niveles) ===================== */
const FOOD=[['f_baleada',3,.24],['f_mango',1,.2],['f_tajadas',1,.16],['f_semita',1,.14],['f_coco',1,.12],['f_tipico',5,.04]];
/* nivel: más velocidad, más piedras y botas, y una meta más alta para pasar */
const ATL=l=>({goal:18+l*7,spd:1+(l-1)*.13,bad:Math.min(.5,.16+(l-1)*.035),every:Math.max(.3,.8-(l-1)*.04)});
function Atrapa(p,G){music('atrapa');vWarm(LVWARM);jxWarm(JXG.concat('gOuch'));const cv=canvasIn(p),x=cv.x;let raf=0,last=0,state='ready',S={},L=1;const DUR=40;
 const h=hud(p,`<div class="gm-score" id="gaS">0</div><div class="gm-timer"><i id="gaT"></i></div><div class="gm-lives" id="gaL">❤️❤️❤️</div><div class="gm-goal" id="gaG"></div>
  <div class="gm-tap" id="gaP"><img src="${P}c_happy_h.webp" alt=""><b>${t('Desliza para moverte')}</b><span>${t('Atrapa baleadas (+3), mangos y semitas. ¡Cuidado con las piedras!')}</span><span class="gm-tz" id="gaI"></span><button class="gm-cta" type="button" id="gaGo">▶ ${t('Jugar')}</button></div>`);
 const sEl=h.querySelector('#gaS'),tEl=h.querySelector('#gaT'),lEl=h.querySelector('#gaL'),gEl=h.querySelector('#gaG'),pr=h.querySelector('#gaP');
 function reset(){const u=Math.min(cv.W/420,cv.H/700);S={u,px:cv.W/2,tx:cv.W/2,score:0,lives:3,time:DUR,items:[],next:.5,t:0,fx:[],hurt:0,cf:ATL(L)};sEl.textContent=0;lEl.textContent='❤️❤️❤️';tEl.style.width='100%';
  gEl.textContent=T(`Nivel ${L} · meta ${S.cf.goal}`,`Level ${L} · goal ${S.cf.goal}`);h.querySelector('#gaI').textContent=T(`Nivel ${L}: junta ${S.cf.goal} puntos en ${DUR} s`,`Level ${L}: get ${S.cf.goal} points in ${DUR} s`)}
 function ready(l){L=l;reset();state='ready';pr.classList.remove('off')}
 function go(){reset();S.end=performance.now()+DUR*1000;state='play';pr.classList.add('off');startRun('atrapa');jx('gStart',{p:.8,gap:0})}
 h.querySelector('#gaGo').onclick=e=>{e.stopPropagation();pop();go()};
 function spawn(){const u=S.u,bad=Math.random()<Math.min(.55,S.cf.bad+S.t*.003);let k,v;
  if(bad){k=Math.random()<.5?'🪨':'🥾';v=0}else{let r=Math.random(),a=0;for(const f of FOOD){a+=f[2];if(r<a*1.11){k=f[0];v=f[1];break}}if(!k){k='f_mango';v=1}}
  S.items.push({x:30*u+Math.random()*(cv.W-60*u),y:-40*u,vy:(170+S.t*4+Math.random()*60)*S.cf.spd*u,k,v,bad,r:(k==='f_tipico'?30:24)*u,rot:Math.random()*6,vr:(Math.random()-.5)*3})}
 async function end(){if(state!=='play')return;state='end';const pass=S.lives>0&&S.score>=S.cf.goal,lv=pass?L:0;sx(pass?'streak_up':'game_over',.8);
  const res=await endRun('atrapa',S.score,lv);if(!(cur&&cur.id===id))return;if(!pass)res._vk='gLose';
  if(pass&&L>=myLvl('atrapa')&&L<LVMAX.atrapa)lvlUp(T(`¡Nivel ${L+1} desbloqueado!`,`Level ${L+1} unlocked!`),T('Más rápido y con más piedras','Faster and with more rocks'),lvKey(L+1));
  const nx=pass?Math.min(LVMAX.atrapa,L+1):L;
  result(G,res,()=>ready(nx),`<div class="gm-lvinfo ${pass?'ok':'ko'}">${pass?T(`✅ Pasaste el nivel ${L}`,`✅ You beat level ${L}`):T(`❌ Necesitabas ${S.cf.goal} puntos${S.lives<=0?' y te quedaste sin vidas':''}: repite el nivel ${L}`,`❌ You needed ${S.cf.goal} points${S.lives<=0?' and ran out of lives':''}: replay level ${L}`)}</div>`,
   pass&&L<LVMAX.atrapa?T(`Nivel ${nx}`,`Level ${nx}`):T(`Repetir nivel ${L}`,`Replay level ${L}`))}
 function step(dt){if(state!=='play')return;S.t+=dt;S.time=(S.end-performance.now())/1000;tEl.style.width=Math.max(0,S.time/DUR*100)+'%';if(S.time<=0)return end();if(S.hurt>0)S.hurt-=dt;
  S.px+=(S.tx-S.px)*Math.min(1,dt*14);S.next-=dt;if(S.next<=0){spawn();S.next=Math.max(S.cf.every*.55,S.cf.every-S.t*.008)}
  if(goldDue('atrapa',S.t)){GOLD.spawned=true;S.items.push({x:40*S.u+Math.random()*(cv.W-80*S.u),y:-40*S.u,vy:150*S.u,k:'gold',v:0,gold:true,r:26*S.u,rot:0,vr:0})}
  const py=cv.H*.84,u=S.u;
  for(const it of S.items){it.y+=it.vy*dt;it.rot+=it.vr*dt;
   if(!it.got&&Math.abs(it.x-S.px)<(it.gold?56:46)*u&&Math.abs(it.y-py)<(it.gold?46:36)*u){it.got=true;
    if(it.gold){goldGot();S.fx.push({x:it.x,y:py-40*u,txt:'🎟️',l:1.1});continue}
    if(it.bad){S.lives--;S.hurt=.5;lEl.textContent='❤️'.repeat(Math.max(0,S.lives))+'🤍'.repeat(3-Math.max(0,S.lives));sx('tail_ouch',.8);buzz([40,30,40]);if(S.lives<=0)return end();jx('gOuch',{p:.6,gap:5000})}
    else{S.score+=it.v;sEl.textContent=S.score;sx(it.v>=3?'yum':'munch',.6);buzz(8);S.fx.push({x:it.x,y:py-40*u,txt:'+'+it.v,l:.8});if(S.score>=S.cf.goal&&S.score-it.v<S.cf.goal){bubble(T('¡Meta lograda! Sigue sumando','Goal reached! Keep going'));sx('sparkle',.7)}}}}
  S.items=S.items.filter(i=>!i.got&&i.y<cv.H+50);for(const f of S.fx){f.y-=50*dt;f.l-=dt}S.fx=S.fx.filter(f=>f.l>0)}
 function draw(){const W=cv.W,Hh=cv.H,u=S.u;if(!cover(x,img('img/pet/bg_roatan.webp'),W,Hh,0)){x.fillStyle='#8fd3f4';x.fillRect(0,0,W,Hh)}x.fillStyle='rgba(255,255,255,.18)';x.fillRect(0,0,W,Hh);
  x.fillStyle='#e9d49a';x.fillRect(0,Hh*.9,W,Hh*.1);
  for(const it of S.items){if(it.gold){if(BO())BO().drawTicket(x,it.x,it.y,it.r*1.2,S.t);continue}x.save();x.translate(it.x,it.y);x.rotate(it.rot*.3);if(it.bad){x.font=`${it.r*1.8}px system-ui`;x.textAlign='center';x.textBaseline='middle';x.fillText(it.k,0,0)}else{const im=img(P+it.k+'.webp');if(ok(im))x.drawImage(im,-it.r,-it.r,it.r*2,it.r*2)}x.restore()}
  const im=img(P+(S.hurt>0?'c_dizzy_h':'c_happy_h')+'.webp'),s=100*u;if(ok(im))x.drawImage(im,S.px-s/2,Hh*.84-s*.6,s,s);
  x.font=`900 ${22*u+6}px Nunito,system-ui`;x.textAlign='center';for(const f of S.fx){x.globalAlpha=Math.min(1,f.l*2);x.fillStyle='#fff';x.strokeStyle='#cb194e';x.lineWidth=4;x.strokeText(f.txt,f.x,f.y);x.fillText(f.txt,f.x,f.y)}x.globalAlpha=1}
 function loop(ts){raf=requestAnimationFrame(loop);if(PAUSA)return;const dt=Math.min(.033,(ts-(last||ts))/1000);last=ts;step(dt);draw()}
 const mv=e=>{if(state!=='play')return;const r=cv.c.getBoundingClientRect();S.tx=Math.max(30,Math.min(cv.W-30,e.clientX-r.left))};
 p.addEventListener('pointermove',mv);p.addEventListener('pointerdown',mv);
 const id=Math.random();reset();pr.classList.add('off');raf=requestAnimationFrame(loop);
 pickLevel(p,'atrapa',l=>T(`meta ${ATL(l).goal}`,`goal ${ATL(l).goal}`),l=>ready(l));
 return {id,stop(){cancelAnimationFrame(raf);p.removeEventListener('pointermove',mv);p.removeEventListener('pointerdown',mv);cv.done()},cuenta:1,corre(d){S.end+=d;last=0},
  key(e){if(e.key==='ArrowLeft')S.tx=Math.max(30,S.tx-70);if(e.key==='ArrowRight')S.tx=Math.min(cv.W-30,S.tx+70);if((e.key===' '||e.key==='Enter')&&state==='ready'&&!p.querySelector('.gm-lvp')){e.preventDefault();go()}},
  _state:()=>({state,L,goal:S.cf.goal,score:S.score,items:S.items.map(i=>({x:i.x,y:i.y,bad:i.bad})),px:S.px,W:cv.W}),_move:v=>{S.tx=v},_go:go,_ready:ready}}

/* ===================== 3. MEMORIA CATRACHA (8 niveles: 4→6→8→10→12 parejas, menos tiempo y movimientos) ===================== */
const CARDS=[
 {id:'copan',img:'img/d_copan.jpg',es:'Copán Ruinas',en:'Copán Ruins',fes:'Sitio maya, Patrimonio de la Humanidad de la UNESCO desde 1980.',fen:'Maya site, UNESCO World Heritage Site since 1980.'},
 {id:'roatan',img:'img/d_roatan.jpg',es:'Roatán',en:'Roatán',fes:'Las Islas de la Bahía son parte del Sistema Arrecifal Mesoamericano, el segundo arrecife de barrera más grande del mundo.',fen:'The Bay Islands are part of the Mesoamerican Reef, the second largest barrier reef in the world.'},
 {id:'yojoa',img:'img/d_yojoa.jpg',es:'Lago de Yojoa',en:'Lake Yojoa',fes:'Es el lago natural más grande de Honduras.',fen:'It is the largest natural lake in Honduras.'},
 {id:'platano',img:'img/d_platano.jpg',es:'Río Plátano',en:'Río Plátano',fes:'La Reserva de la Biosfera del Río Plátano es Patrimonio de la Humanidad desde 1982.',fen:'The Río Plátano Biosphere Reserve has been a World Heritage Site since 1982.'},
 {id:'amapala',img:'img/d_amapala.jpg',es:'Amapala',en:'Amapala',fes:'Está en la isla del Tigre, en el Golfo de Fonseca. La isla entera es un volcán extinto.',fen:'It is on Tigre Island in the Gulf of Fonseca. The whole island is an extinct volcano.'},
 {id:'guara',img:P+'c_happy_h.webp',es:'Guara roja',en:'Scarlet macaw',fes:'La guara roja es el ave nacional de Honduras.',fen:'The scarlet macaw is the national bird of Honduras.'},
 {id:'baleada',img:P+'f_baleada.webp',es:'Baleada',en:'Baleada',fes:'Tortilla de harina con frijoles fritos, queso o mantequilla rala.',fen:'A flour tortilla with refried beans, cheese or Honduran cream.'},
 {id:'talgua',img:'img/d_talgua.jpg',es:'Cuevas de Talgua',en:'Talgua Caves',fes:'En Catacamas, Olancho. Les dicen "Cueva de las Calaveras Brillantes" por la calcita.',fen:'In Catacamas, Olancho. Called the "Cave of the Glowing Skulls" because of calcite.'},
 {id:'omoa',img:'img/d_omoa.jpg',es:'Fortaleza de Omoa',en:'Omoa Fortress',fes:'Los españoles la construyeron en el siglo XVIII, en la costa caribe de Cortés.',fen:'The Spanish built it in the 18th century, on the Caribbean coast of Cortés.'},
 {id:'valle',img:'img/d_valle.jpg',es:'Valle de Ángeles',en:'Valle de Ángeles',fes:'Pueblo colonial de origen minero cerca de Tegucigalpa.',fen:'Colonial former mining town near Tegucigalpa.'},
 {id:'lencas',img:'img/m_lencas.jpg',es:'Pueblo lenca',en:'Lenca people',fes:'Es el pueblo indígena más numeroso de Honduras.',fen:'It is the most numerous Indigenous people of Honduras.'},
 {id:'navidad',img:'img/m_navidad.jpg',es:'Nacatamales',en:'Nacatamales',fes:'Tamales y nacatamales son comida típica de Navidad.',fen:'Tamales and nacatamales are typical Christmas food.'}];
const MEML=[null,[4,45,12],[6,60,16],[8,80,20],[10,100,24],[12,120,28],[12,105,26],[12,95,25],[12,85,24]]; /* parejas, segundos, movimientos */
function Memoria(p,G){music('memoria');vWarm(LVWARM);jxWarm(JXG);let t0=0,iv=0,open=[],lock=false,found=0,miss=0,moves=0,state='ready',L=1,NP=4,TL=45,MM=12;const id=Math.random();
 const w=document.createElement('div');w.className='gm-mem';p.appendChild(w);
 const h=hud(p,`<div class="gm-mstat"><span>🏅 <b id="gmL">1</b></span><span>⏱️ <b id="gmT">0</b>s</span><span>✅ <b id="gmF">0</b>/<i id="gmN">4</i></span><span>👆 <b id="gmM">0</b>/<i id="gmMM">12</i></span></div><div class="gm-fact" id="gmFact"></div>`);
 const q=s=>h.querySelector(s);
 function deal(l){if(l)L=l;[NP,TL,MM]=MEML[L];const pick=CARDS.map(c=>({c,r:Math.random()})).sort((a,b)=>a.r-b.r).slice(0,NP).map(o=>o.c);
  const d=[...pick,...pick].map(c=>({c,r:Math.random()})).sort((a,b)=>a.r-b.r).map(o=>o.c);found=0;miss=0;moves=0;open=[];lock=false;state='play';
  const cols=NP<=8?4:NP<=10?5:6;w.style.setProperty('--cols',cols);w.style.maxWidth=cols*104+'px';
  w.innerHTML=d.map((c,i)=>`<button class="gm-mc" type="button" data-c="${c.id}" data-i="${i}" aria-label="${t('Carta')}" style="animation-delay:${i*18}ms"><span class="bk"><img src="img/logo.png" alt=""></span><span class="fr"><img src="${c.img}" alt=""><b>${esc(EN()?c.en:c.es)}</b></span></button>`).join('');
  q('#gmL').textContent=L;q('#gmN').textContent=NP;q('#gmMM').textContent=MM;q('#gmF').textContent=0;q('#gmM').textContent=0;q('#gmT').textContent=TL;q('#gmFact').classList.remove('on');
  t0=performance.now();clearInterval(iv);iv=setInterval(()=>{if(PAUSA)return;const left=Math.max(0,Math.ceil(TL-(performance.now()-t0)/1000));const el=q('#gmT');el.textContent=left;el.parentElement.classList.toggle('warn',left<=10);if(left<=0&&state==='play')finish(false,'time')},250);startRun('memoria');goldCard();jx('gStart',{p:.7,gap:0})}
 /* carta dorada: aparece cuando el servidor dice que en esta partida hay boleto dorado */
 let goldIv=0;function goldCard(){clearInterval(goldIv);let n=0;goldIv=setInterval(()=>{if(++n>40||state!=='play')return clearInterval(goldIv);if(!(GOLD&&GOLD.g==='memoria'&&!GOLD.spawned))return;clearInterval(goldIv);GOLD.spawned=true;
  const cs=w.querySelectorAll('.gm-mc'),ref=cs[Math.floor(Math.random()*cs.length)];const g=document.createElement('button');g.type='button';g.className='gm-mc gm-gold';g.dataset.gold='1';g.setAttribute('aria-label',T('Carta dorada','Golden card'));
  g.innerHTML=`<span class="bk"><b>🎟️</b></span><span class="fr"><b>🎟️</b><b>${T('¡Boleto dorado!','Golden ticket!')}</b></span>`;ref.after(g);w.style.setProperty('--cols',getComputedStyle(w).getPropertyValue('--cols'))},150)}
 w.onclick=e=>{const gb=e.target.closest('.gm-gold');if(gb){if(gb.classList.contains('up')||state!=='play')return;gb.classList.add('up','ok');goldGot();return}const b=e.target.closest('.gm-mc');if(!b||lock||b.classList.contains('up')||state!=='play')return;b.classList.add('up');sx('wing',.4);open.push(b);
  if(open.length<2)return;const [a,c]=open;open=[];moves++;q('#gmM').textContent=moves;
  if(a.dataset.c===c.dataset.c){found++;a.classList.add('ok');c.classList.add('ok');sx('coin',.8);buzz(10);q('#gmF').textContent=found;
   const k=CARDS.find(x=>x.id===a.dataset.c),f=q('#gmFact');f.innerHTML=`<b>${esc(EN()?k.en:k.es)}</b> ${esc(EN()?k.fen:k.fes)}<small>${t('Fuente')}: ${t('Base de datos verificada de Colmillín')}</small>`;f.classList.remove('on');void f.offsetWidth;f.classList.add('on');
   if(found===NP)finish(true)}
  else{miss++;lock=true;setTimeout(()=>{a.classList.remove('up');c.classList.remove('up');lock=false},700)}
  if(state==='play'&&moves>=MM&&found<NP)finish(false,'moves')};
 function finish(pass,why){if(state!=='play')return;state='end';clearInterval(iv);const s=(performance.now()-t0)/1000;
  const score=pass?Math.max(0,NP*8+Math.min(30,Math.floor(Math.max(0,TL-s)/3))+Math.max(0,MM-moves)):found*4;const lv=pass?L:0;
  if(!pass){sx('game_over',.7);w.classList.add('lose')}
  setTimeout(async()=>{w.classList.remove('lose');const res=await endRun('memoria',score,lv);if(!(cur&&cur.id===id))return;if(!pass)res._vk='gLose';
   if(pass&&L>=myLvl('memoria')&&L<LVMAX.memoria)lvlUp(T(`¡Nivel ${L+1} desbloqueado!`,`Level ${L+1} unlocked!`),T(`${MEML[L+1][0]} parejas · ${MEML[L+1][1]} s`,`${MEML[L+1][0]} pairs · ${MEML[L+1][1]} s`),lvKey(L+1));
   const nx=pass?Math.min(LVMAX.memoria,L+1):L;
   result(G,res,()=>deal(nx),`<div class="gm-lvinfo ${pass?'ok':'ko'}">${pass?T(`✅ Pasaste el nivel ${L}`,`✅ You beat level ${L}`):why==='time'?T(`⏱️ Se acabó el tiempo: repite el nivel ${L}`,`⏱️ Time is up: replay level ${L}`):T(`👆 Sin movimientos: repite el nivel ${L}`,`👆 Out of moves: replay level ${L}`)}</div>`,
    pass&&L<LVMAX.memoria?T(`Nivel ${nx}`,`Level ${nx}`):T(`Repetir nivel ${L}`,`Replay level ${L}`))},pass?700:900)}
 pickLevel(p,'memoria',l=>T(`${MEML[l][0]} parejas`,`${MEML[l][0]} pairs`),l=>deal(l));
 return {id,stop(){clearInterval(iv);clearInterval(goldIv)},corre(d){t0+=d},_state:()=>({state,L,NP,TL,MM,found,miss,moves}),_deal:deal}}

/* ===================== 4. TRIVIA HONDURAS ===================== */
// Datos tomados solo de pagina-web/colmillin-ia/*.md (datos_generales y mas_destinos_fiestas_historia).
const SRC1='datos_generales.md',SRC2='mas_destinos_fiestas_historia.md';
const QS=[
 ['¿Cuál es la capital de Honduras?','What is the capital of Honduras?',['Tegucigalpa','San Pedro Sula','La Ceiba','Comayagua'],['Tegucigalpa','San Pedro Sula','La Ceiba','Comayagua'],'Tegucigalpa; con Comayagüela forma el Distrito Central.','Tegucigalpa; together with Comayagüela it forms the Central District.',SRC1],
 ['¿Cuántos departamentos tiene Honduras?','How many departments does Honduras have?',['18','12','20','15'],['18','12','20','15'],'Honduras tiene 18 departamentos.','Honduras has 18 departments.',SRC1],
 ['¿Cómo se llama la moneda de Honduras?','What is the currency of Honduras called?',['Lempira','Colón','Quetzal','Córdoba'],['Lempira','Colón','Quetzal','Córdoba'],'El lempira, nombrado por el cacique lenca Lempira.','The lempira, named after the Lenca chief Lempira.',SRC1],
 ['¿Cuál es el ave nacional de Honduras?','What is the national bird of Honduras?',['La guara roja','El tucán','El quetzal','El colibrí'],['The scarlet macaw','The toucan','The quetzal','The hummingbird'],'La guara roja (guacamaya roja) es el ave nacional.','The scarlet macaw is the national bird.',SRC1],
 ['¿Cuál es el mamífero nacional?','What is the national mammal?',['El venado cola blanca','El jaguar','El manatí','El mono aullador'],['The white-tailed deer','The jaguar','The manatee','The howler monkey'],'El venado cola blanca es el mamífero nacional.','The white-tailed deer is the national mammal.',SRC1],
 ['¿Cuál es el árbol nacional de Honduras?','What is the national tree of Honduras?',['El pino','La ceiba','El mango','La caoba'],['The pine','The ceiba','The mango tree','Mahogany'],'El árbol nacional es el pino.','The national tree is the pine.',SRC1],
 ['¿Qué representan las cinco estrellas de la bandera?','What do the five stars on the flag represent?',['Los países de la antigua Federación Centroamericana','Cinco ríos','Cinco islas','Cinco ciudades'],['The countries of the former Central American Federation','Five rivers','Five islands','Five cities'],'Representan a los cinco países de la antigua Federación Centroamericana.','They represent the five countries of the former Central American Federation.',SRC1],
 ['¿Qué día se celebra la independencia?','When is Independence Day?',['15 de septiembre','12 de octubre','1 de enero','3 de octubre'],['September 15','October 12','January 1','October 3'],'Honduras se independizó el 15 de septiembre de 1821, junto con Centroamérica.','Honduras became independent on September 15, 1821, with Central America.',SRC1],
 ['¿Desde qué año Copán Ruinas es Patrimonio de la Humanidad?','Since what year is Copán Ruins a World Heritage Site?',['1980','1950','2001','1995'],['1980','1950','2001','1995'],'Copán es Patrimonio de la Humanidad de la UNESCO desde 1980.','Copán has been a UNESCO World Heritage Site since 1980.',SRC1],
 ['¿Cuál es el lago natural más grande de Honduras?','What is the largest natural lake in Honduras?',['Lago de Yojoa','Laguna de Caratasca','Lago de Nicaragua','Laguna de Ticamaya'],['Lake Yojoa','Caratasca Lagoon','Lake Nicaragua','Ticamaya Lagoon'],'El Lago de Yojoa es el lago natural más grande del país.','Lake Yojoa is the country\'s largest natural lake.',SRC1],
 ['¿Cuál es la montaña más alta de Honduras?','What is the highest mountain in Honduras?',['Cerro Las Minas (Celaque)','Pico Bonito','El Picacho','Volcán Amapala'],['Cerro Las Minas (Celaque)','Pico Bonito','El Picacho','Amapala Volcano'],'El Cerro Las Minas, en Celaque, mide más de 2,800 metros.','Cerro Las Minas, in Celaque, is over 2,800 meters high.',SRC1],
 ['¿Qué lleva una baleada?','What is in a baleada?',['Tortilla de harina con frijoles y queso','Masa de maíz con pollo','Pan con coco','Arroz con leche'],['Flour tortilla with beans and cheese','Corn dough with chicken','Bread with coconut','Rice pudding'],'Tortilla de harina con frijoles fritos, queso o mantequilla rala.','Flour tortilla with refried beans, cheese or Honduran cream.',SRC1],
 ['¿Qué significa "cipote"?','What does "cipote" mean?',['Niño','Amigo','Dinero','Bonito'],['Kid','Friend','Money','Pretty'],'Cipote: niño. Pisto: dinero. Maje: amigo.','Cipote: kid. Pisto: money. Maje: friend.',SRC1],
 ['¿Cuándo es el Gran Carnaval de La Ceiba?','When is the Great Carnival of La Ceiba?',['En mayo','En diciembre','En marzo','En agosto'],['In May','In December','In March','In August'],'El Gran Carnaval de La Ceiba es en mayo.','The Great Carnival of La Ceiba is in May.',SRC1],
 ['¿Qué se celebra el 12 de abril?','What is celebrated on April 12?',['La llegada garífuna','La independencia','La Feria Juniana','El Día del Árbol'],['The Garifuna arrival','Independence','The Feria Juniana','Arbor Day'],'El 12 de abril se celebra la llegada garífuna.','April 12 celebrates the Garifuna arrival.',SRC1],
 ['¿Cuál es el código telefónico de Honduras?','What is the phone code of Honduras?',['+504','+502','+505','+506'],['+504','+502','+505','+506'],'Código +504. Emergencias: 911.','Code +504. Emergencies: 911.',SRC1],
 ['¿A qué isla llegó Colón en 1502?','Which island did Columbus reach in 1502?',['Guanaja','Utila','Roatán','Isla del Tigre'],['Guanaja','Utila','Roatán','Tigre Island'],'Cristóbal Colón llegó a Guanaja en 1502, en su cuarto viaje.','Columbus reached Guanaja in 1502, on his fourth voyage.',SRC2],
 ['¿Qué isla llaman la "Venecia de Honduras"?','Which island is called the "Venice of Honduras"?',['Guanaja','Utila','Roatán','Cayo Menor'],['Guanaja','Utila','Roatán','Cayo Menor'],'Guanaja, por sus canales: casi todo el transporte es en lancha.','Guanaja, for its canals: almost all transport is by boat.',SRC2],
 ['¿Qué animal en peligro vive en Cayos Cochinos?','Which endangered animal lives in Cayos Cochinos?',['La boa rosada','El jaguar','El quetzal','El pingüino'],['The pink boa','The jaguar','The quetzal','The penguin'],'En Cayos Cochinos vive la boa rosada, una serpiente en peligro.','The pink boa, an endangered snake, lives in Cayos Cochinos.',SRC2],
 ['¿Cuál fue el primer parque nacional de Honduras?','What was the first national park in Honduras?',['La Tigra','Pico Bonito','Celaque','Jeannette Kawas'],['La Tigra','Pico Bonito','Celaque','Jeannette Kawas'],'La Tigra es el primer parque nacional de Honduras (1980).','La Tigra is the first national park of Honduras (1980).',SRC2],
 ['¿Por qué es famoso Ojojona?','What is Ojojona famous for?',['Artesanías de barro','Playas','Volcanes','Café'],['Clay crafts','Beaches','Volcanoes','Coffee'],'Ojojona es famoso por sus artesanías de barro.','Ojojona is famous for its clay crafts.',SRC2],
 ['¿Cuál es el símbolo de Cuero y Salado?','What is the symbol of Cuero y Salado?',['El manatí antillano','La guara roja','El tiburón ballena','El tucán'],['The Antillean manatee','The scarlet macaw','The whale shark','The toucan'],'Su símbolo es el manatí antillano, en peligro de extinción.','Its symbol is the Antillean manatee, an endangered species.',SRC2],
 ['¿Qué pez gigante e inofensivo se ve en Utila?','Which giant, harmless fish can be seen in Utila?',['El tiburón ballena','El pez espada','La barracuda','El pez león'],['The whale shark','The swordfish','The barracuda','The lionfish'],'El tiburón ballena: el pez más grande del mundo, pero inofensivo.','The whale shark: the biggest fish in the world, but harmless.',SRC2],
 ['¿Qué río de La Ceiba es famoso por el rafting?','Which La Ceiba river is famous for rafting?',['Río Cangrejal','Río Choluteca','Río Ulúa','Río Plátano'],['Cangrejal River','Choluteca River','Ulúa River','Plátano River'],'El río Cangrejal es de los más conocidos para hacer rafting.','The Cangrejal River is one of the best known for rafting.',SRC2]];
/* Trivia por niveles. El banco (234 preguntas con fuente) vive en Supabase: trivia_next entrega preguntas no vistas
   sin decir cuál es la correcta y trivia_check la revisa. Las vistas se guardan en el servidor (cuentas) y en el teléfono (invitados).
   Si falla el nivel, no avanza: repite el nivel con otras preguntas. Sin conexión usa las 24 de arriba (QS). */
const TVN=5,tvNeed=l=>RM&&RM.need?RM.need:l<=2?3:4,tvTL=l=>RM&&RM.tl?RM.tl:Math.max(10,18-l);
const TVK='hsg_tv_seen',tvSeen=()=>{try{return JSON.parse(localStorage.getItem(TVK)||'[]')}catch(e){return []}};
function tvMark(ids){const s=new Set(tvSeen());ids.forEach(i=>s.add(i));localStorage.setItem(TVK,JSON.stringify([...s].slice(-600)))}
const tvLk=q=>'L'+q[0].length+q[0].slice(0,12);
async function tvFetch(l){if(RETO){const d=await rpc('reto_trivia_q',{run:RETO.run});return d.qs.map(q=>({id:q.id,cat:q.cat,q:[q.q_es,q.q_en],o:[q.o_es,q.o_en],reto:RETO.run}))}try{const r=await SB().rpc('trivia_next',{lv:l,n:TVN,seen:tvSeen().filter(x=>typeof x==='number')});if(r.error)throw r.error;const d=r.data;
  if(d.reset)localStorage.setItem(TVK,'[]');if(!d.qs||d.qs.length<TVN)throw 0;tvMark(d.qs.map(q=>q.id));return d.qs.map(q=>({id:q.id,cat:q.cat,q:[q.q_es,q.q_en],o:[q.o_es,q.o_en]}))}
 catch(e){const seen=new Set(tvSeen());let pool=QS.filter(q=>!seen.has(tvLk(q)));if(pool.length<TVN){pool=QS.slice();localStorage.setItem(TVK,'[]')}
  const pick=pool.map(q=>({q,r:Math.random()})).sort((a,b)=>a.r-b.r).slice(0,TVN).map(o=>o.q);tvMark(pick.map(tvLk));
  return pick.map(q=>{const perm=[0,1,2,3].map(k=>({k,r:Math.random()})).sort((a,b)=>a.r-b.r).map(o=>o.k);return {local:q,q:[q[0],q[1]],o:[perm.map(k=>q[2][k]),perm.map(k=>q[3][k])]}})}}
async function tvCheck(q,txt){if(q.reto)return rpc('reto_answer',{run:q.reto,q:q.id,a:txt});if(q.local){const k=q.local;return {ok:txt===k[2][0]||txt===k[3][0],right_es:k[2][0],right_en:k[3][0],exp_es:k[4],exp_en:k[5],src:'colmillin-ia/'+k[6]}}
 const r=await SB().rpc('trivia_check',{q:q.id,a:txt});if(r.error)throw r.error;return r.data}
const CATN={geo:['🗺️ Geografía','🗺️ Geography'],his:['🏛️ Historia','🏛️ History'],cul:['🎭 Cultura','🎭 Culture'],nat:['🌿 Naturaleza','🌿 Nature'],com:['🫓 Comida','🫓 Food'],pue:['🤝 Pueblos','🤝 Peoples']};
function Trivia(p,G){music('trivia');vWarm(LVWARM);jxWarm(['tvOk','tvNo','tvTime','tvStreak','tvHard','tvLose','tvWin','gLvUp']);let strk=0,qs=[],i=0,score=0,tq=0,tim=0,state='ready',okN=0,L=1,L0=1,passed=0;const seenRun=[];const id=Math.random();
 const w=document.createElement('div');w.className='gm-tv';p.appendChild(w);
 async function level(l,fresh){L=l;i=0;okN=0;state='load';w.innerHTML=`<div class="gm-tvload"><img src="${P}c_point_h.webp" alt=""><b>${T(`Nivel ${L}`,`Level ${L}`)}</b><span>${T(`Acierta ${tvNeed(L)} de ${TVN} para pasar`,`Get ${tvNeed(L)} of ${TVN} right to pass`)}</span></div>`;
  if(fresh){score=0;passed=0;L0=l;startRun('trivia')}
  const got=await tvFetch(L);if(!(cur&&cur.id===id))return;qs=got;seenRun.push(...qs.map(q=>q.id||q.q[0]));state='play';ask()}
 function ask(){const q=qs[i],e=EN()?1:0;
  w.innerHTML=`<div class="gm-tvh"><span>🏅 ${T('Nivel','Level')} ${L} · ${i+1}/${TVN}</span><span class="gm-tvok">${'●'.repeat(okN)}${'○'.repeat(Math.max(0,tvNeed(L)-okN))}</span><span class="gm-tvs">⭐ <b>${score}</b></span></div><div class="gm-timer"><i id="gtT"></i></div>
  <div class="gm-q"><img src="${P}c_point_h.webp" alt=""><p>${q.cat&&CATN[q.cat]?`<small>${CATN[q.cat][e]}</small>`:''}${esc(q.q[e])}</p></div>
  <div class="gm-opts">${q.o[e].map((o,k)=>`<button type="button" class="gm-op" data-k="${k}">${esc(o)}</button>`).join('')}</div><div class="gm-ans" id="gtA"></div>`;
  const TL=tvTL(L);tq=performance.now();clearInterval(tim);tim=setInterval(()=>{if(PAUSA)return;const left=TL-(performance.now()-tq)/1000;const b=$('gtT');if(b)b.style.width=Math.max(0,left/TL*100)+'%';if(left<=0)pick(-1)},100);
  w.querySelectorAll('.gm-op').forEach(b=>b.onclick=()=>pick(+b.dataset.k));
  if(L>=4&&Math.random()<(L>=8?.3:.15))setTimeout(()=>{if(state==='play'&&qs[i]===q&&!w.querySelector('.gm-op[disabled]'))jx('tvHard',{gap:4000})},600)}
 async function pick(k){if(state!=='play'||w.querySelector('.gm-op[disabled]'))return;clearInterval(tim);const q=qs[i],e=EN()?1:0,left=Math.max(0,tvTL(L)-(performance.now()-tq)/1000);
  w.querySelectorAll('.gm-op').forEach(b=>b.disabled=true);const txt=k>=0?q.o[e][k]:'';let r;
  try{r=await tvCheck(q,txt)}catch(x){r={ok:false,right_es:'',right_en:'',exp_es:'No se pudo revisar la respuesta. Revisa tu conexión.',exp_en:'Could not check the answer. Check your connection.',src:''}}
  if(!(cur&&cur.id===id))return;const right=!!r.ok,rt=e?r.right_en:r.right_es;
  w.querySelectorAll('.gm-op').forEach(b=>{const o=q.o[e][+b.dataset.k];if(o===rt)b.classList.add('ok');else if(+b.dataset.k===k)b.classList.add('bad')});
  if(right){okN++;strk++;score+=10+Math.min(5,Math.ceil(left/3));sx('coin',.8);buzz(10);if(!(strk>=3&&strk%3===0&&jx('tvStreak',{gap:0})))jx('tvOk',{p:.75,gap:0})}else{strk=0;sx('tail_ouch',.6);buzz([30,20,30]);jx(k<0?'tvTime':'tvNo',{p:k<0?1:.85,gap:0})}
  const last=i+1>=TVN,fail=TVN-(i+1)<tvNeed(L)-okN;
  const a=$('gtA');a.innerHTML=`<b>${right?T('¡Correcto!','Correct!'):k<0?T('¡Se acabó el tiempo!','Time is up!'):T('¡Casi!','Almost!')}</b> ${esc(e?r.exp_en:r.exp_es)}${r.src?`<small>${t('Fuente')}: ${esc(r.src)}</small>`:''}<button class="gm-cta" type="button" id="gtN">${fail||(last&&L>=LVMAX.trivia)?t('Ver resultado'):last?T('Siguiente nivel','Next level'):t('Siguiente')} ›</button>`;a.classList.add('on');
  w.querySelector('.gm-tvs b').textContent=score;w.querySelector('.gm-tvok').textContent='●'.repeat(okN)+'○'.repeat(Math.max(0,tvNeed(L)-okN));
  $('gtN').onclick=()=>{pop();if(fail)return endLevel(false);i++;if(i<TVN){if(i===2&&GOLD&&GOLD.g==='trivia'&&GOLD.q&&!GOLD.spawned)return goldQ(ask);ask()}else endLevel(true)}}
 /* pregunta bonus dorada: no cuenta para el nivel; si aciertas (lo revisa el servidor) ganas 1 boleto */
 function goldQ(then){const G0=GOLD;G0.spawned=true;const e=EN()?1:0,q=G0.q,ops=(e?q.opts_en:q.opts)||q.opts||[],ord=ops.map((_,k)=>({k,r:Math.random()})).sort((a,b)=>a.r-b.r).map(o=>o.k);state='gold';
  w.innerHTML=`<div class="gm-goldq notr"><div class="gm-goldt">🎟️ ${T('¡PREGUNTA BONUS DORADA!','GOLDEN BONUS QUESTION!')}</div><p class="gm-goldh">${T('Si aciertas, ganas un boleto para el sorteo de Roatán. No cuenta para el nivel.','Get it right and win a Roatán draw ticket. It does not count for the level.')}</p>
   <div class="gm-q"><img src="${P}c_surprised_h.webp" alt=""><p>${esc(e&&q.q_en?q.q_en:q.q)}</p></div><div class="gm-opts">${ord.map(k=>`<button type="button" class="gm-op" data-k="${k}">${esc(ops[k])}</button>`).join('')}</div><div class="gm-ans" id="gtA"></div></div>`;
  try{BO().caught()}catch(x){}
  w.querySelectorAll('.gm-op').forEach(b=>b.onclick=async()=>{if(w.querySelector('.gm-op[disabled]'))return;w.querySelectorAll('.gm-op').forEach(z=>z.disabled=true);const k=+b.dataset.k;let d=null,err=null;
   try{d=await BO().claim(G0.run,k)}catch(x){err=x}if(!(cur&&cur.id===id))return;GOLD=null;b.classList.add(d?'ok':'bad');
   const a=$('gtA');a.innerHTML=`<b>${d?T('¡Correcto! ¡Boleto dorado!','Correct! Golden ticket!'):BO().err(err)}</b><button class="gm-cta" type="button" id="gtN">${t('Siguiente')} ›</button>`;a.classList.add('on');
   if(d){sx('coin',.9);BO().celebrate(d)}else{sx('tail_ouch',.6)}
   $('gtN').onclick=()=>{pop();state='play';then()}})}
 function endLevel(pass){if(RM){passed=pass?L:0;return finish(pass)}if(pass){passed=L;const nx=Math.min(LVMAX.trivia,L+1);const up=L>=myLvl('trivia');
   if(L>localLvl('trivia'))localStorage.setItem('hsg_lvl_trivia',L);
   if(L<LVMAX.trivia){state='lvup';lvlUp(T(`¡Nivel ${nx}!`,`Level ${nx}!`),up?T('Nivel nuevo desbloqueado · preguntas más difíciles','New level unlocked · harder questions'):T('Preguntas más difíciles','Harder questions'),lvKey(nx));
    return setTimeout(()=>{if(cur&&cur.id===id)level(nx,false)},1700)}}
  finish(pass)}
 async function finish(pass){state='end';clearInterval(tim);const res=await endRun('trivia',score,passed);if(!(cur&&cur.id===id))return;res._vk=pass?'tvWin':'tvLose';
  result(G,res,()=>level(L,true),`<div class="gm-lvinfo ${pass?'ok':'ko'}">${pass?T('🏆 ¡Terminaste todos los niveles!','🏆 You finished every level!'):T(`❌ Te faltaron respuestas para pasar el nivel ${L}. Vuelve a intentarlo con otras preguntas.`,`❌ Not enough right answers to pass level ${L}. Try again with other questions.`)}${passed?`<br>${T(`Niveles superados en esta partida: ${L0} a ${passed}`,`Levels beaten this game: ${L0} to ${passed}`)}`:''}</div>`,
   T(`Repetir nivel ${L}`,`Replay level ${L}`))}
 pickLevel(p,'trivia',l=>`${tvNeed(l)}/${TVN}`,l=>level(l,true));
 return {id,stop(){clearInterval(tim)},corre(d){tq+=d},key(e){if(/^[1-4]$/.test(e.key)){const b=w.querySelectorAll('.gm-op')[+e.key-1];b&&b.click()}if(e.key==='Enter'){const n=$('gtN');n&&n.click()}},
  _state:()=>({state,i,L,score,okN,passed,ids:seenRun.slice()}),_qs:()=>qs}}

/* ---------- arranque ---------- */
function boot(){if(!H()){setTimeout(boot,300);return}
 injectHome();loadRec();if(logged())loadState().then(drawRecCards);
 const watch=()=>{const pet=$('pet');if(!pet)return false;injectRoom();new MutationObserver(()=>{if(pet.classList.contains('on')){injectRoom();loadRec()}}).observe(pet,{attributes:true,attributeFilter:['class']});return true};
 if(!watch()){const mo=new MutationObserver(()=>{if(watch())mo.disconnect()});mo.observe(document.body,{childList:true})}
 if(RUTAQ)setTimeout(()=>open('ruta'),900);else if(location.hash==='#juegos'||(()=>{try{const v=sessionStorage.getItem('hs_aSala');sessionStorage.removeItem('hs_aSala');return v}catch(e){}})())setTimeout(()=>open(),500);addEventListener('hashchange',()=>{if(location.hash==='#juegos'&&!(root&&root.classList.contains('on')))open()})}
window.HSGames={_cur:()=>cur,open,primera,close,back,play,lobby,ranking,spin,sheet,confetti,sx,say:gsay,music,warm:()=>{try{warmSnd()}catch(e){}},buzz,reto(g,r){RMNEXT=r;play(g)},/* la versión nueva todavía no tiene retos ni modo infinito: no se ofrecen */get ruta(){return false},get rutaReto(){return null},get rm(){return RM},get state(){return ST},get cur(){return cur},get rec(){return REC},get gold(){return GOLD}};
boot();
})();
