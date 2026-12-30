/* Honduras Secreta · Mi Colmillín (mascota virtual).
   Todo lo que da o gasta puntos lo decide el servidor (funciones pet_*, mission_*). Sin cuenta, el cuidado se guarda en este teléfono. */
(()=>{
const H=window.HS;if(!H||window.HSPet)return;
const $=id=>document.getElementById(id),esc=H.esc,IMG='img/pet/';
const now=()=>Date.now(),rnd=a=>a[Math.floor(Math.random()*a.length)],clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
const EN=()=>H.LANG==='en';
const reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;

/* ---------- catálogo (respaldo local; el servidor manda los precios reales) ---------- */
let ITEMS=[
 ['mango','food','Mango','Mango','f_mango',0,'comun',{hunger:15,fun:2}],['semita','food','Semita','Semita sweet bread','f_semita',3,'comun',{hunger:25,fun:4}],
 ['coco','food','Agua de coco','Coconut water','f_coco',4,'comun',{hunger:12,energy:12,fun:5}],['tajadas','food','Tajadas','Fried plantain chips','f_tajadas',4,'comun',{hunger:30,fun:5}],
 ['baleada','food','Baleada','Baleada','f_baleada',6,'comun',{hunger:45,fun:7}],['tipico','food','Plato típico','Honduran platter','f_tipico',25,'epico',{hunger:100,fun:25,energy:15}],
 ['explorer','hat','Sombrero explorador','Explorer hat','hat_explorer',0,'comun'],['mono','neck','Corbatín dorado','Golden bow tie','acc_mono',40,'comun'],
 ['lentes','eyes','Lentes de corazón','Heart sunglasses','acc_lentes',50,'raro'],['navidad','hat','Gorro navideño','Christmas hat','hat_navidad',60,'raro'],
 ['bufanda','neck','Bufanda catracha','Honduran scarf','acc_bufanda',70,'raro'],['pescador','hat','Sombrero de pescador','Fisherman hat','hat_pescador',80,'raro'],
 ['paja','hat','Sombrero de palma','Palm straw hat','hat_paja',120,'epico'],['camisa','body','Camiseta catracha','Honduras jersey','acc_camisa',150,'epico'],
 ['capa','back','Capa de héroe','Hero cape','acc_capa',350,'epico'],['maya','hat','Penacho real maya','Royal Maya headdress','hat_maya',900,'legendario'],
 ['arbol','room','Casa del árbol','Tree house','bg_arbol',0,'comun'],['roatan','room','Casita en Roatán','Roatán beach house','bg_roatan',500,'epico'],
 ['ceiba','room','Carnaval de La Ceiba','La Ceiba Carnival','bg_ceiba',700,'legendario'],['copan','room','Templo de Copán','Copán temple','bg_copan',1000,'legendario'],
 ['carro','ride','Carrito rojo','Little red car','v_carro',1200,'legendario'],['lancha','ride','Lancha caribeña','Caribbean boat','v_lancha',1500,'legendario']
].map(([id,kind,name,name_en,img,cost,rarity,effect],j)=>({id,kind,name,name_en,img,cost,rarity,effect:effect||{},in_shop:cost>0,in_box:cost>0&&id!=='mango',sort:j}));
const IT=id=>ITEMS.find(i=>i.id===id);
const nm=i=>i?(EN()&&i.name_en?i.name_en:i.name):'';
const RAR={comun:'Común',raro:'Raro',epico:'Épico',legendario:'Legendario'};
const SLOTS=['hat','eyes','neck','body','back','room','ride'];
/* posición de cada accesorio sobre el dibujo: [ancho %, centro x %, arriba %] */
const POS={cc_corona:[62,50,-16],cc_sombrero:[66,50,-12],cc_embajador:[66,50,-12],cc_capa:[88,50,30],cc_traje:[50,50,42],explorer:[64,50,-11],navidad:[60,52,-12.5],pescador:[62,50,-10],paja:[78,50,-13],maya:[66,50,-22],lentes:[46,50,15.5],mono:[28,50,40.5],bufanda:[42,50,35],camisa:[48,50,43],capa:[88,50,30]};
const SPR=['base','talk','happy','sleep','sad','wave','dizzy','surprised','angry','back','yawn','fallen','scratch','point'];
const NOACC={back:1,fallen:1};
/* el sombrero nunca se quita: en poses distintas se mueve con la cabeza */
const HATPOSE={wave:'translate(3.4%,0.4%) rotate(3deg)',back:'translate(6.6%,0) rotate(6deg)',angry:'translate(2.6%,0) rotate(4deg)',point:'translate(2.2%,1%) rotate(3deg)',surprised:'translate(0,-1.6%)',scratch:'translate(.3%,0) rotate(-2deg)',dizzy:'rotate(-4deg)',fallen:'translate(30%,52%) rotate(14deg) scale(.9)'};

/* ---------- frases (cortas, tiernas y graciosas; nunca agresivas) ---------- */
const PH={
 hola:['¡Hola, hola! ¿Me extrañaste?','¡Llegaste! Me estaba peinando las plumas para ti','¡Qué alegría verte! Hoy amanecí muy guapo'],
 head:['¡Jiji, me haces sonrojar!','Ay, qué cariñito más rico','¡Mis plumas están felices!'],
 belly:['¡Jajaja, cosquillas no!','¡Jijiji, ahí no, ahí no!','¡Me haces reír mucho!'],
 fall:['¡Jajaja! ¡Me caí de la risa!','¡No puedo más, jajaja!'],
 wing:['¡Hola, hola!','¡Choca esas plumas!','¿Vamos de aventura?'],
 tail:['¡Uy! ¡Mi colita!','¡Bwak! ¡Esa es mi cola!','¡Oye, eso da cosquillas!'],
 hat:['¡Mi sombrero!','¡Ups! Ya lo recojo','¡Sin mi sombrero no soy explorador!'],
 stroke:['Mmm… qué rico','Me encantan tus mimos','Eres mi persona favorita'],
 hug:['¡Abrazo de guacamaya!','¡Te quiero muuucho!','¡Qué abrazo tan calientito!'],
 dizzy:['Todo me da vueltas…','¿Por qué hay tres de ti?','Uy, uy, uy… mareado'],
 annoy:['¡Ey, ya, ya!','Oye, despacito por favor','¡Mis plumas, mis plumas!'],
 angry:['¡Hmph! Ya no te hablo','¡Estoy enojado! Bueno… un poquito','Necesito mi espacio… cinco segunditos'],
 back:['Sigo enojado… creo','No te veo, no te escucho','Mmm… ¿me das un abrazo?'],
 calm:['Bueno, ya se me pasó','¡Amigos otra vez!','Está bien, te perdono'],
 sleepy:['Tengo sueñito…','¿Apagamos la luz?','Cinco minutitos más…'],
 hungry:['¡Tengo hambre! Mi plato está vacío','¿Me das una baleada?','Mi pancita hace ruidos'],
 dirty:['Me pica todo… ¿un baño?','Tengo las plumas despeinadas','¡Necesito burbujas!'],
 eat:['¡Ñam ñam! ¡Qué rico!','¡Delicioso! Gracias','¡Mmm! Esto es lo mejor de Honduras'],
 full:['Ya estoy llenito, gracias','No me cabe ni un mango más'],
 bath:['Frota, frota… ¡más burbujas!','¡Jiji, el agua está tibiecita!'],
 bathDone:['¡Quedé brillante!','¡Huelo a flores!','¡Mira qué plumas tan bonitas!'],
 wake:['¡Buenos días! ¿Qué hacemos hoy?','Soñé que volaba sobre Roatán'],
 sleep:['Buenas noches…','Gracias por cuidarme'],
 asleepTap:['Zzz… cinco minutitos más…','Mmm… estoy soñando…'],
 play:['¡A jugar! Toca la pelota','¡Pásamela!'],
 playEnd:['¡Qué divertido!','¡Otra vez, otra vez!'],
 tired:['Estoy muy cansado para jugar','Mejor una siesta primero'],
 shake:['¡Aaaah, terremoto!','¡Me mareas!'],
 idle:['¿Sabías que la guacamaya roja es el ave nacional de Honduras?','¿Jugamos?','Me gusta tu sonrisa','¿Vamos a ver un episodio?','¡Hoy me siento coqueto!','Si cumples misiones ganamos tokens'],
 bored:['Estoy aburrido… ¿jugamos?','¿Me haces cosquillas?'],
 sad:['Me siento solito…','¿Me cuidas un ratito?'],
 dress:['¡Qué elegante me veo!','¿Verdad que me queda bonito?'],
 parrot:['¡Habla y yo te repito!']
};
const lastPh={};
const PHX={},PHXE={};
function pick(k){pkK=k;pkT=now();const a=EN()?(PH[k]||[]).concat(PHXE[k]||[]):(PH[k]||[]).concat(PHX[k]||[]);if(!a.length)a.push(k);if(a.length<2)return a[0];let t;do{t=rnd(a)}while(t===lastPh[k]);lastPh[k]=t;return t}

/* ---------- sonidos ---------- */
const SND={};['s_giggle','s_squawk','s_grumpy','s_munch','s_bubbles','s_chest','s_yawn','s_sparkle'].forEach(n=>SND[n]=null);
/* voces grabadas (snd/pet/voz/manifest.json): la frase suena con el pico moviéndose; nunca encima de la IA; sin repetir */
/* VZON: hay conversación de voz con el agente; el cuarto calla (ni ambiente, ni efectos, ni frases grabadas) para que el micrófono no recoja nada que corte a Colmillín */
let VZON=false;
let VZ=null,VZL={},vzA=null,vzAn=null,vzBuf=null,pkK='',pkT=0;
fetch('snd/pet/voz/manifest.json').then(r=>r.ok?r.json():null).then(m=>{if(!m)return;const o={};const root=m.events||m;
 const add=(k,x,lg)=>{if(!x)return;if(typeof x==='string')x={file:x};const f=x.file||x.src||x.path||x.f;if(!f)return;const en=lg?lg==='en':/_en\.(mp3|ogg|m4a|wav)$/i.test(f)||x.lang==='en';
  const K=String(k).toLowerCase();(o[K]=o[K]||{es:[],en:[]})[en?'en':'es'].push({f:/^(https?:|\/|snd\/)/.test(f)?f:'snd/pet/voz/'+f,t:x.text||x.t||x.texto||'',v:x.vol||x.volume||1})};
 for(const k in root){if(k[0]==='_')continue;const e=root[k];if(Array.isArray(e))e.forEach(x=>{if(x&&typeof x==='object'&&(x.es||x.en)&&!x.file){if(x.es)add(k,{file:x.es,text:x.es_txt||''},'es');if(x.en)add(k,{file:x.en,text:x.en_txt||''},'en')}else add(k,x)});else if(e&&typeof e==='object'){if(e.es||e.en){(e.es||[]).forEach(x=>add(k,x,'es'));(e.en||[]).forEach(x=>add(k,x,'en'))}else if(e.files)(e.files||[]).forEach((x,i)=>add(k,typeof x==='string'?{file:x,text:(e.texts||[])[i]}:x));else add(k,e)}}
 VZ=o;/* las frases grabadas nuevas también salen en texto (sin sonido) */for(const k in root){if(k[0]==='_'||!Array.isArray(root[k]))continue;const have=new Set(PH[k]||[]);root[k].forEach(x=>{const t=x&&x.es_txt,te=x&&x.en_txt;if(t&&!have.has(t)){have.add(t);(PHX[k]=PHX[k]||[]).push(t);if(te)(PHXE[k]=PHXE[k]||[]).push(te)}})}}).catch(()=>{});
function vzBusy(){return !!(vzA&&!vzA.paused&&!vzA.ended)}
function vzStop(){if(vzA){try{vzA.pause()}catch(e){}vzA=null}}
/* devuelve el texto que se va a decir (o null si no hay voz para ese evento) */
function vz(k,t){if(VZON||!VZ||!H.sndOn()||aiV||(talking&&!vzBusy()))return null;const e=VZ[String(k).toLowerCase()];if(!e)return null;let L=EN()?e.en:e.es;if(!L.length)L=EN()?[]:e.es;if(!L.length)return null;
 let c=L.length>1?L.filter(x=>x.f!==VZL[k]):L;const x=rnd(c);VZL[k]=x.f;vzStop();
 try{const a=new Audio(x.f);a.volume=clamp(.95*x.v,0,1);vzA=a;
  try{const C=ac();if(C&&C.state!=='running'){try{C.resume()}catch(x){}}if(C&&C.state==='running'){const src=C.createMediaElementSource(a);vzAn=C.createAnalyser();vzAn.fftSize=256;vzBuf=new Uint8Array(vzAn.fftSize);src.connect(vzAn);vzAn.connect(C.destination)}else vzAn=null}catch(err){vzAn=null}
  a.onplaying=()=>{if(vzA!==a)return;ambVol();if(!busyAnim&&(!AN.cur||ALOOP[AN.cur.n]||AN.cur.n==='idle'))mouth(Math.round((a.duration||2)*1000)+150)};
  a.onended=a.onerror=()=>{if(vzA===a){vzA=null;vzAn=null;ambVol()}};
  a.play().catch(()=>{if(vzA===a)vzA=null})}catch(err){return null}
 return x.t||t}
function vzLevel(){if(!vzAn)return -1;vzAn.getByteTimeDomainData(vzBuf);let m=0;for(let i=0;i<vzBuf.length;i++)m=Math.max(m,Math.abs(vzBuf[i]-128));return m/128}
/* efectos nuevos (snd/pet/manifest.json): variante al azar sin repetir; más bajos mientras alguien habla */
let SM=null,SML={};fetch('snd/pet/manifest.json').then(r=>r.ok?r.json():null).then(m=>{SM=m}).catch(()=>{});
const OLD={s_giggle:'giggle',s_munch:'munch',s_grumpy:'grumpy',s_yawn:'yawn',s_sparkle:'sparkle',s_bubbles:'bubbles',s_chest:'box_open',s_squawk:'tail_ouch'};
/* efectos con Web Audio: cada archivo se decodifica una sola vez y suena con un AudioBufferSourceNode (sin <audio> nuevo por toque) */
const ABUF={},ALOAD={};let lastBub=0,sfxG=null;
function abuf(f){if(ABUF[f])return ABUF[f];if(ALOAD[f])return null;let C;try{C=ac()}catch(e){return null}
 ALOAD[f]=fetch(f).then(r=>r.ok?r.arrayBuffer():Promise.reject(r.status)).then(b=>new Promise((ok,ko)=>C.decodeAudioData(b,ok,ko))).then(d=>{ABUF[f]=d;return d}).catch(()=>{delete ALOAD[f];return null});return null}
function aplay(f,v){if(VZON)return;let C;try{C=ac()}catch(e){return}if(C.state!=='running'){try{C.resume()}catch(e){}}
 const go=b=>{if(!b)return;try{if(!sfxG){sfxG=C.createGain();sfxG.connect(C.destination)}const s=C.createBufferSource(),g=C.createGain();g.gain.value=clamp(v,0,1);s.buffer=b;s.connect(g);g.connect(sfxG);s.onended=()=>{try{s.disconnect();g.disconnect()}catch(e){}};s.start()}catch(e){}};
 const b=abuf(f);if(b)return go(b);const t=performance.now();if(ALOAD[f])ALOAD[f].then(d=>{if(performance.now()-t<450)go(d)})}
/* precarga en ratos libres los efectos que más se usan en el cuarto */
const SFXPRE=['ui_pop','giggle','tap_head','wing','tail_ouch','dizzy','grumpy','angry','calm','kiss','hug','munch','bubbles','sparkle','room_open','yawn','light_switch','feather_shake','belly_fall','scratch','hungry','hat_pop','snore'];
const idle=(f,t)=>window.requestIdleCallback?requestIdleCallback(f,{timeout:t||2000}):setTimeout(f,t?Math.min(t,600):300);
function sfxPre(){if(!SM)return;let k=0;const fs=[];SFXPRE.forEach(ev=>{const e=SM[ev];if(e&&e.files)e.files.forEach(f=>fs.push(f))});
 const nx=()=>{if(!opened||k>=fs.length)return;abuf(fs[k++]);idle(nx,900)};idle(nx,1200)}
function sx(ev,mul=1){if(!H.sndOn()||!SM||!SM[ev])return false;const e=SM[ev];if(ev==='bubbles'){if(now()-lastBub<250)return true;lastBub=now()}
 let fs=e.files;if(fs.length>1)fs=fs.filter(f=>f!==SML[ev]);const f=rnd(fs);SML[ev]=f;
 aplay(f,e.vol*mul*(talking||aiV||vzBusy()?.4:1));return true}
/* ambiente en loop sin hueco (WebAudio) */
let amb=null;
async function ambOn(){if(!H.sndOn()||!SM||!SM.ambient_room||!opened)return;try{const c=ac();if(c.state==='suspended')c.resume().catch(()=>{});
 if(!amb){const g=c.createGain();g.gain.value=0;g.connect(c.destination);amb={g,src:null,buf:null}}
 if(!amb.buf){const r=await fetch(SM.ambient_room.files[0]);amb.buf=await c.decodeAudioData(await r.arrayBuffer())}
 if(!amb.src){const s=c.createBufferSource();s.buffer=amb.buf;s.loop=true;s.connect(amb.g);s.start();amb.src=s}ambVol()}catch(e){}}
function ambVol(){if(!amb)return;const c=ac(),v=!opened||!H.sndOn()||VZON?0:(SM.ambient_room.vol||.35)*(P&&P.asleep?.35:1)*(talking||aiV||vzBusy()?.3:1);amb.g.gain.setTargetAtTime(v,c.currentTime,.4)}
function ambOff(){if(!amb)return;ambVol();const s=amb.src;amb.src=null;if(s)setTimeout(()=>{try{s.stop()}catch(e){}},1500)}
function snd(n,vol=.8){if(OLD[n]&&sx(OLD[n],vol/.8))return;if(!H.sndOn())return;aplay('snd/'+n+'.mp3',vol)}
let AC=null;const ac=()=>AC||(AC=new (window.AudioContext||window.webkitAudioContext)());
addEventListener('pointerdown',()=>{try{const C=ac();if(C.state!=='running')C.resume()}catch(e){}},{passive:true,capture:true});
function beep(f=880,d=.08,type='sine',v=.08,slide=0){if(!H.sndOn()||VZON)return;try{const c=ac(),o=c.createOscillator(),g=c.createGain();o.type=type;o.frequency.value=f;if(slide)o.frequency.exponentialRampToValueAtTime(f*slide,c.currentTime+d);
 g.gain.setValueAtTime(v,c.currentTime);g.gain.exponentialRampToValueAtTime(.0001,c.currentTime+d);o.connect(g).connect(c.destination);o.start();o.stop(c.currentTime+d+.02)}catch(e){}}
const pop=()=>{if(!sx('ui_pop'))beep(600+Math.random()*500,.09,'triangle',.07,1.8)};
const buzz=(ms=15)=>{try{navigator.vibrate&&navigator.vibrate(ms)}catch(e){}};

/* ---------- estado ---------- */
let P=null,elRoot=null,opened=false,guest=true,curPose='base',poseT=0,angryUntil=0,backUntil=0,annoy=0,taps=[],bellyT=[],busyAnim=false,talking=false,vol=0;
const RATE={hunger:-4,clean:-2.5,fun:-3,energy:-2.5};
function cur(){if(!P)return {hunger:70,clean:80,fun:70,energy:80};const h=Math.min(48,(now()-P.t0)/3600000),s=P.stats;
 return {hunger:clamp(s.hunger+RATE.hunger*h,0,100),clean:clamp(s.clean+RATE.clean*h,0,100),fun:clamp(s.fun+(P.asleep?-1:RATE.fun)*h,0,100),energy:clamp(s.energy+(P.asleep?15:RATE.energy)*h,0,100)}}
const hnDay=()=>H.hnDay();
const gDef=()=>({stats:{hunger:70,clean:80,fun:70,energy:80},t:now(),asleep:false,outfit:{hat:'explorer',room:'arbol'},streak:0,streak_day:'',cared:{d:'',a:[]}});
function loadGuest(){const g=Object.assign(gDef(),H.ls.get('pet_guest',{}));P={stats:g.stats,t0:g.t,asleep:g.asleep,outfit:g.outfit,streak:g.streak,inv:{},cared_today:g.cared.d===hnDay()?g.cared.a:[],care_pts_today:0,boxes_left:0,free_box:false,points:null,_g:g}}
function saveGuest(){if(!guest||!P)return;const s=cur();const g=P._g||gDef();Object.assign(g,{stats:s,t:now(),asleep:P.asleep,outfit:P.outfit,streak:P.streak});H.ls.set('pet_guest',g);P.stats=s;P.t0=now();cache()}
function cache(){if(P)H.ls.set('pet_cache',{s:cur(),t:now(),a:P.asleep})}
function apply(d){if(!d)return;const keep=P&&P._g;P=Object.assign({},d,{t0:now()});if(keep)P._g=keep;if(d.points!=null)H.setPts(d.points);cache();drawAll()}
async function rpc(fn,args){const {data,error}=await H.SB.rpc(fn,args||{});if(error)throw error;return data}
const ERR=m=>{m=String(m&&m.message||m||'');return /suficientes/.test(m)?'No tienes tokens suficientes':/Ya lo tienes/.test(m)?'Ya lo tienes':/lleno/.test(m)?'Ya está lleno':/dormido/.test(m)?'Está dormido. Enciende la luz primero':/cansado/.test(m)?'Está muy cansado para jugar':/todas las cajas/.test(m)?'Ya abriste todas las cajas de hoy. ¡Vuelve mañana!':/caja gratis/.test(m)?'La caja gratis todavía no está lista':/No tienes esa comida/.test(m)?'No te queda de esa comida':/despacio/.test(m)?'¡Más despacio!':/Ya enviaste/.test(m)?'Ya enviaste esta misión':/fotos por día/.test(m)?'Ya enviaste el máximo de fotos de hoy':/no está activa/.test(m)?'Esa misión ya no está activa hoy':/Ya la cobraste/.test(m)?'Ya la cobraste':/no la completas/.test(m)?'Todavía no la completas':/Todavía no lo tienes/.test(m)?'Todavía no lo tienes':/sesión/.test(m)?'Inicia sesión para guardar tu progreso':'No se pudo completar. Revisa tu conexión'};
function mood(){if(!P)return 'contento';if(P.asleep)return 'dormido';if(angryUntil>now())return 'enojado';const s=cur();
 if(s.hunger<22||s.clean<18||s.fun<18)return 'triste';if(s.fun<45||s.energy<22||s.hunger<40)return 'aburrido';return (s.hunger+s.clean+s.fun+s.energy)/4>70?'feliz':'contento'}
const MOODS={feliz:['😊','Feliz'],contento:['🙂','Contento'],aburrido:['😐','Aburrido'],triste:['🥺','Triste'],enojado:['😤','Enojado'],dormido:['😴','Dormido']};

/* ---------- interfaz ---------- */
function build(){
 const r=document.createElement('div');r.id='pet';r.setAttribute('role','dialog');r.setAttribute('aria-modal','true');r.setAttribute('aria-label','Mi Colmillín');
 r.innerHTML=`<div class="pw-bg" id="pwBg"></div><div class="pw-glow"></div><div class="pw-dust" id="pwDust"></div><div class="pw-night"></div><div class="pw-stars" id="pwStars"></div><div class="pw-vig"></div>
 <div class="pw-top"><button class="pw-x" id="pwX" type="button" aria-label="Salir">‹</button><div class="pw-ttl"><b>Mi Colmillín</b><span class="pw-mood" id="pwMood"></span></div>
  <button class="pw-streak pw-bell" data-p="push" type="button" aria-label="Avisos de Colmillín">🔔</button><button class="pw-streak" id="pwStreak" type="button" aria-label="Racha de días">🔥 <span id="pwStreakN">0</span></button><button class="pw-coins" id="pwCoins" type="button" aria-label="Mis tokens"><img src="img/coin.png" alt=""><span id="pwCoinN">0</span></button></div>
 <div class="pw-bars" id="pwBars">${[['hunger','🍗','Comida','var(--o)'],['clean','🫧','Baño','var(--c)'],['fun','💛','Ánimo','var(--y)'],['energy','⚡','Energía','var(--g)']].map(([k,i,l,c])=>`<div class="pw-bar" data-k="${k}" style="--k:${c}" title="${l}"><span class="ic">${i}</span><span class="lb">${l}</span><span class="tr"><i></i></span></div>`).join('')}</div>
 <!-- izquierda: lo que te da premios · derecha: jugar y vestir -->
 <div class="pw-left"><button class="pw-btn" style="--k:var(--p)" data-p="cal" type="button"><span class="ic">📅</span><span>Regalo</span></button>
  <button class="pw-btn" style="--k:var(--g)" data-p="miss" type="button"><span class="ic">📋</span><span>Misiones</span><b class="dot" id="pwMDot" hidden></b></button><button class="pw-btn" style="--k:var(--o)" data-p="box" type="button"><span class="ic">🎁</span><span>Caja</span><b class="dot" id="pwBDot" hidden></b></button></div>
 <div class="pw-side"><button class="pw-btn" style="--k:var(--m)" data-p="shop" type="button"><span class="ic">🛍️</span><span>Tienda</span></button><button class="pw-btn" style="--k:var(--p)" data-p="ward" type="button"><span class="ic">👕</span><span>Vestidor</span></button></div>
 <div class="pw-stage" id="pwStage"><div class="pw-floor"></div><img class="pw-ride" id="pwRide" alt="" hidden>
  <div class="pw-pet" id="pwPet" aria-label="Colmillín: hazle cosquillas o mantén presionado para abrazarlo" role="img">
   <div class="pw-say" id="pwSay"></div>
   <div class="bd" id="pwBd"><div class="acc"><img class="L" data-s="back" alt=""></div><img class="L sp" id="pwSp" src="${IMG}c_base.webp" alt="">
    <div class="dirt" id="pwDirt"></div><span class="blush l"></span><span class="blush r"></span>
    <div class="acc"><img class="L" data-s="body" alt=""><img class="L" data-s="neck" alt=""><img class="L" data-s="eyes" alt=""></div><div class="acc hatw"><img class="L" data-s="hat" alt=""></div></div>
  </div></div>
 <div class="pw-ai notr" id="pwAi" aria-live="polite"></div><div class="pw-fx" id="pwFx"></div><div class="pw-ring" id="pwRing"></div><div class="pw-tip" id="pwTip"></div><div class="pw-parrot" id="pwParrot"></div><div class="pw-lv" id="pwLv"><i></i><i></i><i></i><i></i><i></i></div><div class="pw-vs" id="pwVs" aria-live="polite"><i class="dot"></i><span></span><button type="button" class="t">⌨️ <b>Escribir</b></button><button type="button" class="e" aria-label="Terminar">⏹</button></div>
 <div class="pw-tray" id="pwTray"></div>
 <form class="pw-talk" id="pwTalk"><button class="pw-mic" id="pwMic" type="button" aria-label="Hablar con Colmillín por voz">🎙️</button><input id="pwIn" maxlength="200" autocomplete="off" placeholder="Escríbele a Colmillín…" aria-label="Escríbele a Colmillín"><button class="pw-send" aria-label="Enviar">➤</button></form>
 <div class="pw-dock" id="pwDock">
  <button class="pw-btn" style="--k:var(--o)" data-a="feed" type="button"><span class="ic">🍽️</span><span>Comer</span></button>
  <button class="pw-btn" style="--k:var(--c)" data-a="bath" type="button"><span class="ic">🛁</span><span>Bañar</span></button>
  <button class="pw-btn" style="--k:var(--b)" data-a="light" type="button"><span class="ic" id="pwLight">🌙</span><span id="pwLightL">Dormir</span></button>
  <button class="pw-btn" style="--k:var(--g)" data-a="play" type="button"><span class="ic">⚽</span><span>Jugar</span></button>
  <button class="pw-btn" style="--k:var(--m)" data-a="talk" type="button"><span class="ic">🎙️</span><span>Hablar</span></button>
  <button class="pw-btn" style="--k:var(--p)" data-a="parrot" type="button"><span class="ic">🦜</span><span>Loro</span></button>
 </div>
 <div class="pw-sponge" id="pwSponge">🧽</div>
 <section class="pw-panel" id="pwPanel" aria-live="polite"><div class="pw-ph"><h2 id="pwPT"></h2><span class="pw-coins" style="cursor:default"><img src="img/coin.png" alt=""><span id="pwPC">0</span></span><button class="pw-close" id="pwPX" type="button" aria-label="Cerrar">×</button></div><div class="pw-tabs" id="pwTabs"></div><div class="pw-body" id="pwBody"></div></section>
 <div class="pw-reveal" id="pwRev"></div>`;
 document.body.appendChild(r);elRoot=r;AN.hw=r.querySelector('.hatw');AN.ey=r.querySelector('img[data-s=eyes]');
 const dust=$('pwDust');if(!reduce)for(let k=0;k<(LITE?8:14);k++){const i=document.createElement('i');i.style.cssText=`left:${Math.random()*100}%;--dx:${(Math.random()-.5)*80}px;animation-duration:${9+Math.random()*9}s;animation-delay:${-Math.random()*12}s`;dust.appendChild(i)}
 const stars=$('pwStars');for(let k=0;k<(LITE?24:40);k++){const i=document.createElement('i');i.style.cssText=`left:${Math.random()*100}%;top:${Math.random()*55}%;animation-delay:${Math.random()*2.4}s`;stars.appendChild(i)}
 const dirt=$('pwDirt');[[38,52,16],[60,62,13],[45,74,12],[30,40,9],[64,44,10]].forEach(([x,y,s])=>{const i=document.createElement('i');i.style.cssText=`left:${x}%;top:${y}%;width:${s}%;height:${s*.8}%`;dirt.appendChild(i)});
 $('pwX').onclick=()=>close();
 $('pwCoins').onclick=()=>panel('shop');$('pwStreak').onclick=()=>{H.toast(P&&P.streak?`¡${P.streak} ${P.streak>1?'días':'día'} seguidos cuidándome!`:'Cuídame cada día para hacer una racha 🔥')};
 r.querySelectorAll('[data-p]').forEach(b=>b.onclick=()=>{pop();panel(b.dataset.p)});
 r.querySelectorAll('[data-a]').forEach(b=>b.onclick=()=>action(b.dataset.a,b));
 $('pwPX').onclick=closePanel;
 $('pwTalk').onsubmit=e=>{e.preventDefault();const v=$('pwIn').value.trim();if(!v)return;$('pwIn').value='';aiAsk(v);if(vS){$('pwIn').blur();vzType(false)}};
 $('pwMic').onclick=voiceToggle;$('pwVs').querySelector('.e').onclick=()=>{vS&&vS.end()};$('pwVs').querySelector('.t').onclick=()=>{if(vS){vzType(true);return}talkUI(true);setTimeout(()=>$('pwIn').focus(),80)};
 $('pwAi').addEventListener('scroll',e=>e.target.classList.toggle('scr',e.target.scrollTop>4),{passive:true});
 $('pwIn').addEventListener('blur',()=>setTimeout(()=>{if(vS&&!$('pwIn').value.trim()&&document.activeElement!==$('pwIn'))vzType(false)},250));
 touchSetup();
 ['gesturestart','gesturechange'].forEach(t=>r.addEventListener(t,e=>e.preventDefault(),{passive:false}));
 r.addEventListener('contextmenu',e=>{if(!/^(INPUT|TEXTAREA)$/.test(e.target.tagName))e.preventDefault()});
 addEventListener('keydown',e=>{if(e.key==='Escape'&&opened){if($('pwPanel').classList.contains('on'))closePanel();else close()}});
}
const petEl=()=>$('pwPet');
function setRoom(){const o=(P&&P.outfit)||{},it=IT(o.room||'arbol')||IT('arbol'),bg=$('pwBg'),url=`url(${IMG}${it.img}.webp)`;if(bg.dataset.u===url)return;
 bg.dataset.u=url;bg.classList.add('swap');const im=new Image();im.onload=im.onerror=()=>{bg.style.backgroundImage=url;bg.classList.remove('swap')};im.src=`${IMG}${it.img}.webp`}
function drawOutfit(){const o=(P&&P.outfit)||{hat:'explorer'};
 elRoot.querySelectorAll('img[data-s]').forEach(im=>{const s=im.dataset.s,id=o[s]||(s==='hat'?'explorer':''),it=id&&IT(id),p=it&&POS[id];
  if(!it||!p){im.hidden=true;return}im.hidden=false;const src=`${IMG}${it.img}.webp`;if(im.getAttribute('src')!==src)im.src=src;
  im.style.cssText=`width:${p[0]}%;left:${p[1]-p[0]/2}%;top:${p[2]}%`});
 if(AN.set&&AN.set!==anSet()){Object.keys(LOADED).forEach(k=>delete LOADED[k]);anLoad().then(()=>{if(opened&&!busyAnim&&!talking)pose(idlePose())});if(curPose)spr(curPose);petEl().classList.toggle('hm',HM())}
 const rd=o.ride&&IT(o.ride),re=$('pwRide');if(rd){re.src=`${IMG}${rd.img}.webp`;re.hidden=false}else re.hidden=true;setRoom()}
function drawBars(){const s=cur();elRoot.querySelectorAll('.pw-bar').forEach(b=>{const v=s[b.dataset.k];b.querySelector('i').style.width=Math.max(3,v)+'%';b.classList.toggle('low',v<25)});
 const m=mood(),M=MOODS[m];$('pwMood').textContent=`${M[0]} ${M[1]}`;
 const pe=petEl();pe.classList.toggle('dirty',s.clean<45);pe.style.setProperty('--dirt',String(clamp((45-s.clean)/35,.25,.95)));
 if(s.clean<25&&!elRoot.querySelector('.pw-fly')){const f=document.createElement('span');f.className='pw-fly';f.textContent='🪰';f.style.cssText='left:70%;top:20%';$('pwBd').appendChild(f)}
 if(s.clean>=25)elRoot.querySelectorAll('.pw-fly').forEach(x=>x.remove());
 $('pwStreakN').textContent=P?P.streak||0:0;$('pwCoinN').textContent=H.bal();$('pwPC').textContent=H.bal();
 $('pwLight').textContent=P&&P.asleep?'💡':'🌙';$('pwLightL').textContent=P&&P.asleep?'Despertar':'Dormir';elRoot.classList.toggle('dark',!!(P&&P.asleep));
 $('pwBDot').hidden=guest||!(P&&P.free_box);$('pwBDot').textContent='';}
function drawAll(){if(!elRoot)return;drawOutfit();drawBars();if(!busyAnim)pose(idlePose())}
function idlePose(){const m=mood();return m==='dormido'?'sleep':m==='enojado'?(backUntil>now()?'back':'angry'):m==='triste'?'sad':'base'}

/* poses: imágenes ya cargadas para cambiar sin parpadeo */
const LOADED={};
function preload(list){list.forEach(n=>{if(LOADED[n])return;const i=new Image();i.decoding='async';i.src=`${IMG}c_${n}${hatId()==='explorer'&&HSPR[n]?'_h':''}.webp`;LOADED[n]=i})}
/* ---------- animaciones (hojas WebP con alfa, 12 cuadros/s). Si algo no carga, siguen las poses fijas ---------- */
/* sombrero de explorador dibujado dentro del personaje (hojas anim_h y sprites c_<pose>_h); otros sombreros van como capa */
const HSPR={base:1,back:1,sleep:1,sad:1,surprised:1,fallen:1,talk:1,happy:1,wave:1,angry:1,dizzy:1,yawn:1,scratch:1,point:1};
const hatId=()=>((P&&P.outfit&&P.outfit.hat)||'explorer');
const HM=()=>hatId()==='explorer'&&!(elRoot&&petEl().classList.contains('hatoff'));
function spr(n){const h=HM()&&HSPR[n];const sp=$('pwSp');if(sp){sp.classList.toggle('ext',!!h);sp.src=`${IMG}c_${n}${h?'_h':''}.webp`}}
const AN={meta:null,img:{},cur:null,raf:0,lru:[],loading:null,fi:-1,set:'',want:null,hw:null,ey:null,tr:''};
/* teléfonos (iPhone sobre todo): hojas al 75 % (≈32 MB decodificadas en vez de ≈58 MB) y como mucho 4 vivas a la vez */
const LITE=(()=>{try{const c=matchMedia('(pointer:coarse)').matches,sm=Math.min(screen.width,screen.height)<700,dm=navigator.deviceMemory;return (c&&sm)||(!!dm&&dm<=4)||/iPhone|iPod/.test(navigator.userAgent)}catch(e){return false}})();
const ASUB=LITE?'m/':'',AMAX=LITE?4:8;
if(LITE)document.documentElement.classList.add('pwLite');
const CLIP={base:'idle',talk:'talk',happy:'tickle',wave:'wave',angry:'angry',dizzy:'dizzy',yawn:'yawn',scratch:'scratch',point:'point',fallen:'laughfall'};
const ALOOP={idle:1,talk:1,sleep:1},AACC={idle:1,talk:1,sleep:1,doze:1};
function anSet(){return hatId()==='explorer'?'anim_h':'anim'}
function anLoad(){if(reduce)return Promise.resolve(null);const set=anSet();if(AN.set!==set){anStop();Object.keys(AN.img).forEach(anFree);AN.img={};AN.lru=[];AN.meta=null;AN.loading=null;AN.want=null;AN.set=set}if(AN.loading)return AN.loading;
 AN.loading=fetch(IMG+set+'/'+ASUB+'anim.json').then(r=>r.ok?r.json():null).then(m=>{AN.meta=m;if(m){anSheet('idle');anSheet('wave');idle(()=>anSheet('talk'),1500);
  /* el resto solo se descarga (queda en caché) sin decodificar: se decodifica cuando se necesita y fuera del hilo principal */
  let k=0;const rest=Object.keys(m).filter(x=>!AN.img[x]);const nx=()=>{if(!opened||AN.set!==set||k>=rest.length)return;const u=IMG+set+'/'+ASUB+m[rest[k++]].src;fetch(u).then(r=>r.blob()).catch(()=>{}).then(()=>idle(nx,2500))};setTimeout(()=>idle(nx,2500),3000)}return m}).catch(()=>null);return AN.loading}
const anKeep=x=>x==='idle'||x==='talk'||((x==='sleep'||x==='doze')&&!!(P&&P.asleep));
function anFree(n){const i=AN.img[n];if(!i)return;try{i.bm&&i.bm.close()}catch(e){}if(i.el)i.el.src='';i.src=null;delete AN.img[n]}
function anSheet(n){const m=AN.meta&&AN.meta[n];if(!m)return null;let i=AN.img[n];
 if(!i){const set=AN.set,url=IMG+set+'/'+ASUB+m.src;i=AN.img[n]={ready:0,src:null};
  const done=s=>{if(AN.img[n]!==i||AN.set!==set){try{s.close&&s.close()}catch(e){}return}i.src=s;i.ready=1;if(s.close)i.bm=s;anWant(n)};
  const viaImg=()=>{const im=new Image();im.decoding='async';i.el=im;const p=new Promise((ok,ko)=>{im.onload=ok;im.onerror=ko});im.src=url;return p.then(()=>im.decode?im.decode().catch(()=>{}):0).then(()=>done(im))};
  (window.createImageBitmap?fetch(url).then(r=>r.ok?r.blob():Promise.reject(r.status)).then(b=>createImageBitmap(b)).then(done):Promise.reject(0))
   .catch(()=>{if(AN.img[n]===i&&!i.ready)return viaImg()}).catch(()=>{if(AN.img[n]===i)delete AN.img[n]})}
 AN.lru=AN.lru.filter(x=>x!==n);AN.lru.push(n);
 while(AN.lru.length>AMAX){const o=AN.lru.find(x=>!anKeep(x)&&x!==n&&!(AN.cur&&AN.cur.n===x));if(!o)break;AN.lru=AN.lru.filter(x=>x!==o);anFree(o)}
 return i}
function anOk(n){const i=AN.img[n];if(!i){anSheet(n);return false}return !!i.ready}
/* si la hoja todavía se estaba decodificando, arranca apenas está lista (si la pose sigue siendo la misma) */
function anWant(n){const w=AN.want;if(!w||w.n!==n||!opened)return;if(curPose!==w.pose||(w.ttl&&performance.now()-w.t>w.ttl)){AN.want=null;return}AN.want=null;anPlay(n,w.o)}
function anAsk(n,o,ttl){AN.want={n,o,ttl,t:performance.now(),pose:curPose};anSheet(n)}
function anDur(n,rate=1){const m=AN.meta&&AN.meta[n];return m?m.n/m.fps/rate*1000:0}
function anCv(){let c=$('pwCv');if(!c){c=document.createElement('canvas');c.id='pwCv';c.className='pw-cv';$('pwSp').after(c)}return c}
/* o: {loop, rate, next:{n,o}, group} */
function anPlay(n,o={}){if(!AN.meta||!anOk(n))return false;const m=AN.meta[n],c=anCv();
 if(c.width!==m.fw){c.width=m.fw;c.height=m.fh}AN.cx=AN.cx||c.getContext('2d');AN.want=null;AN.lru=AN.lru.filter(x=>x!==n);AN.lru.push(n);
 AN.cur={n,m,img:AN.img[n].src,loop:!!o.loop,rate:o.rate||1,next:o.next,group:o.group||n,t0:performance.now()};AN.fi=-1;
 const pe=petEl();pe.classList.add('anim');pe.classList.toggle('anx',!AACC[n]);sfxClip(n);
 if(!AN.raf)AN.raf=requestAnimationFrame(anTick);return true}
function anStop(){if(!AN.cur)return;AN.cur=null;AN.tr='';cancelAnimationFrame(AN.raf);AN.raf=0;const pe=petEl();pe.classList.remove('anim','anx');
 AN.hw.style.transform=HATPOSE[curPose]||'';if(AN.ey)AN.ey.style.transform=''}
function anTick(t){AN.raf=0;const a=AN.cur;if(!a)return;AN.raf=requestAnimationFrame(anTick);if(!opened||document.hidden||document.body.classList.contains('gmOn'))return;
 const m=a.m;if(a.n==='talk'&&aiV&&aiV.getOutputVolume){let v=0;try{v=aiV.getOutputVolume()}catch(e){}if(v<.015&&a.lt){a.t0+=t-a.lt}}a.lt=t;let f=Math.floor((t-a.t0)/1000*m.fps*a.rate);
 if(f>=m.n){if(a.loop)f%=m.n;else if(a.next){const nx=a.next;anPlay(nx.n,nx.o);return}else f=m.n-1}
 if(f===AN.fi)return;AN.fi=f;const cx=AN.cx;cx.clearRect(0,0,m.fw,m.fh);
 try{cx.drawImage(a.img,(f%m.cols)*m.fw,Math.floor(f/m.cols)*m.fh,m.fw,m.fh,0,0,m.fw,m.fh)}catch(e){anStop();return}
 const h=m.hat[f];if(h){const tr=`translate(${h[0]}%,${h[1]}%) rotate(${h[2]}deg)`;if(tr!==AN.tr){AN.tr=tr;if(AN.set==='anim')AN.hw.style.transform=tr;const ey=AN.ey;if(ey&&!ey.hidden)ey.style.transform=tr}}}
/* elige la animación de cada pose; devuelve cuánto dura (o 0 si se queda la pose fija) */
function anPose(n,ms,clip,rate){if(!AN.meta)return 0;if(hatId()==='explorer'&&!HM()){anStop();return 0}
 if(n==='sleep'&&P&&P.asleep){if(AN.cur&&AN.cur.group==='sleep')return -1;
  if(anOk('doze')&&anOk('sleep')){anPlay('doze',{group:'sleep',next:{n:'sleep',o:{loop:1,group:'sleep'}}});return -1}
  if(anOk('sleep')){anPlay('sleep',{loop:1,group:'sleep'});return -1}anStop();anSheet('doze');anAsk('sleep',{loop:1,group:'sleep'});return 0}
 const c=clip||CLIP[n];if(!c){anStop();return 0}
 if(ALOOP[c]){if(AN.cur&&AN.cur.n===c)return -1;if(anPlay(c,{loop:1}))return -1;anStop();anAsk(c,{loop:1});return 0}
 const d=anDur(c);const r=rate||(ms?clamp(d/(ms*1.5),1,1.7):1),o={rate:r,next:ms?null:{n:'idle',o:{loop:1}}};
 if(!anPlay(c,o)){anStop();anAsk(c,o,500);return 0}return d/r}
function sfxClip(n){const E={bath:'feather_shake',wave:'wing',reconcile:'kiss',laughfall:'belly_fall',scratch:'scratch',dizzy:'dizzy',point:'hungry'};if(E[n])sx(E[n])}
function pose(n,ms,clip,rate){const sp=$('pwSp');if(!sp)return;curPose=n;spr(n);petEl().classList.toggle('hm',HM());petEl().classList.toggle('noacc',!!NOACC[n]);{AN.hw.style.transform=HATPOSE[n]||''}petEl().classList.toggle('sleeping',n==='sleep'&&!!(P&&P.asleep));
 {const ad=anPose(n,ms,clip,rate);if(ad>0&&ms)ms=Math.max(ms,ad)}
 clearTimeout(poseT);if(ms){busyAnim=true;poseT=setTimeout(()=>{busyAnim=false;pose(idlePose())},ms)}else busyAnim=false}
function anim(c,ms=700){const e=petEl();e.classList.remove('hop','squash','wiggle','shake','dizzy','hug');void e.offsetWidth;e.classList.add(c);setTimeout(()=>e.classList.remove(c),ms)}
let sayT=0,aiT0=0,vzQuiet=false,hadTap=false,lastIdleV=0,idleGap=30000;
addEventListener('pointerdown',()=>{hadTap=true},{passive:true,capture:true});
/* habla sola con voz solo si ya hubo un toque, nada más sonando y como máximo 1 vez cada 25–40 s */
const idleVoiceOk=()=>hadTap&&!vzBusy()&&now()-lastIdleV>idleGap;
function say(t,ms=2600,ai){if(!ai&&vzQuiet)pkK='';if(!ai&&pkK&&now()-pkT<30){const k=pkK;pkK='';const r=vz(k,t);if(r){t=r;if(ms)ms=Math.max(ms,1800+t.length*45)}}const b=$(ai?'pwAi':'pwSay');if(ai)$('pwSay').classList.remove('on');b.textContent=t;b.classList.add('on');b.scrollTop=0;if(ai){clearTimeout(aiT0);if(ms)aiT0=setTimeout(()=>b.classList.remove('on'),ms)}else{clearTimeout(sayT);if(ms)sayT=setTimeout(()=>b.classList.remove('on'),ms)}}
function blush(ms=1600){const e=petEl();e.classList.add('blushing');setTimeout(()=>e.classList.remove('blushing'),ms)}

/* partículas */
function fx(x,y,ch,o={}){if(reduce&&!o.force)return;const f=$('pwFx'),e=document.createElement('span');e.className='p';e.textContent=ch;e.style.fontSize=(o.size||26)+'px';f.appendChild(e);
 const dx=o.dx??(Math.random()-.5)*120,dy=o.dy??-(90+Math.random()*90),rot=(Math.random()-.5)*60,d=o.d||1100+Math.random()*500;
 e.animate([{transform:`translate(${x}px,${y}px) scale(.3)`,opacity:0},{transform:`translate(${x+dx*.3}px,${y+dy*.3}px) scale(1.15) rotate(${rot/2}deg)`,opacity:1,offset:.2},{transform:`translate(${x+dx}px,${y+dy}px) scale(.8) rotate(${rot}deg)`,opacity:0}],{duration:d,easing:'cubic-bezier(.2,.7,.3,1)'}).onfinish=()=>e.remove()}
function petPt(px,py){const r=petEl().getBoundingClientRect(),s=$('pwFx').getBoundingClientRect();return [r.left-s.left+r.width*px,r.top-s.top+r.height*py]}
function burstAt(px,py,chs,n=6,o){const [x,y]=petPt(px,py);for(let k=0;k<n;k++)setTimeout(()=>fx(x+(Math.random()-.5)*40,y+(Math.random()-.5)*30,rnd(chs),o),k*60)}
function hearts(n=5){burstAt(.5,.25,['💖','💕','💗','❤️'],n)}
function zzz(){if(!P||!P.asleep||!opened)return;if(Math.random()<.33)sx('snore');const [x,y]=petPt(.62,.12);const f=$('pwFx'),e=document.createElement('span');e.className='z';e.textContent='Z';e.style.fontSize=(18+Math.random()*16)+'px';f.appendChild(e);
 e.animate([{transform:`translate(${x}px,${y}px) scale(.5)`,opacity:0},{opacity:1,offset:.3},{transform:`translate(${x+40+Math.random()*30}px,${y-110}px) scale(1.3) rotate(15deg)`,opacity:0}],{duration:2600,easing:'ease-out'}).onfinish=()=>e.remove();
 setTimeout(zzz,900+Math.random()*700)}
function smoke(){const [x,y]=petPt(.5,.0);for(let k=0;k<5;k++)setTimeout(()=>{const f=$('pwFx'),e=document.createElement('span');e.className='smoke';f.appendChild(e);
 e.animate([{transform:`translate(${x-30+(Math.random()-.5)*40}px,${y}px) scale(.3)`,opacity:.9},{transform:`translate(${x-30+(Math.random()-.5)*90}px,${y-90}px) scale(1.4)`,opacity:0}],{duration:1300,easing:'ease-out'}).onfinish=()=>e.remove()},k*160)}
function coinFly(n,from){if(reduce||!n)return;const t=$('pwCoins').getBoundingClientRect(),r=(from||petEl()).getBoundingClientRect();
 for(let k=0;k<Math.min(n*2,10);k++){const c=document.createElement('img');c.src='img/coin.png';c.className='fly';c.style.zIndex=90;const x0=r.left+r.width/2-22+(Math.random()-.5)*90,y0=r.top+r.height*.4+(Math.random()-.5)*60;
  c.style.left=x0+'px';c.style.top=y0+'px';document.body.appendChild(c);
  c.animate([{transform:'scale(0)',opacity:0},{transform:'scale(1.2)',opacity:1,offset:.2},{transform:`translate(${t.left-x0}px,${t.top-y0}px) scale(.45)`,opacity:.9}],{duration:850+k*70,easing:'cubic-bezier(.5,-0.3,.6,1)',fill:'forwards'}).onfinish=()=>c.remove()}
 setTimeout(()=>{const c=$('pwCoins');c.classList.remove('bump');void c.offsetWidth;c.classList.add('bump');H.play('coin');countUp()},900)}
function countUp(){const el=$('pwCoinN'),to=H.bal(),from=+el.textContent||0;if(from===to||reduce){el.textContent=to;return}const t0=performance.now();
 const f=t=>{const p=Math.min(1,(t-t0)/800);el.textContent=Math.round(from+(to-from)*(1-Math.pow(1-p,3)));if(p<1)requestAnimationFrame(f)};requestAnimationFrame(f);$('pwPC').textContent=to}
function gotPoints(d,label){const n=(d&&(d.added||0)+(d.bonus||0))||0;if(n>0){coinFly(n);setTimeout(()=>H.toast(`+${n} ${n>1?'tokens':'token'}${d.bonus?' (bono de racha)':''}`,1),300)}
 else if(guest&&label&&!H.ls.get('pet_gtip',0)){H.ls.set('pet_gtip',1);setTimeout(()=>H.toast('Crea tu cuenta para ganar tokens cuidándolo'),900)}}

/* ---------- vida en reposo: respira, parpadea, mira, habla solo ---------- */
let lifeT=0,blinkT=0,lastTouch=now();
function life(){clearTimeout(blinkT);blinkT=setTimeout(function b(){if(opened&&!busyAnim&&!talking&&curPose==='base'&&!AN.cur){spr('sleep');setTimeout(()=>{if(curPose==='base')spr('base')},140)}
  blinkT=setTimeout(b,2600+Math.random()*3800)},2200);
 clearInterval(lifeT);lifeT=setInterval(()=>{if(!opened)return;drawBars();if(busyAnim||talking||P.asleep||game||$('pwAi').classList.contains('on')||aiV)return;
  if(now()-lastTouch>9000&&Math.random()<.35){const m=mood(),s=cur();lastTouch=now();vzQuiet=!idleVoiceOk();try{
   if(s.hunger<30){pose('point',2600);say(pick('hungry'))}else if(s.clean<30){pose('scratch',2200);say(pick('dirty'))}else if(s.energy<22){pose('yawn',2000);snd('s_yawn',.6);say(pick('sleepy'))}
   else if(m==='aburrido'){pose('sad',2400);say(pick('bored'))}else if(m==='triste'){say(pick('sad'))}
   else{const r=Math.random();if(r<.35){pose('wave',1800);anim('hop')}else if(r<.6){pose('happy',1600)}say(pick('idle'),3200)}}finally{if(!vzQuiet&&vzBusy()){lastIdleV=now();idleGap=25000+Math.random()*15000}vzQuiet=false}}},3000)}

/* ---------- tocarlo ---------- */
let down=null,hugT=0,strokeAcc=0,lastPetSrv=0;
function zone(px,py){const hatOn=curPose!=='back'&&curPose!=='fallen';if(py<.13&&hatOn)return 'hat';if(py<.36)return 'head';if(py>.8&&px>.58)return 'tail';if(py>.86)return 'tail';if((px<.3||px>.7)&&py<.8)return 'wing';return 'belly'}
function touchSetup(){const pe=petEl();
 pe.addEventListener('pointerdown',e=>{if(bathing||game)return;e.preventDefault();try{pe.setPointerCapture(e.pointerId)}catch(x){}ac();askMotion();
  const r=pe.getBoundingClientRect();down={x:e.clientX,y:e.clientY,t:now(),px:(e.clientX-r.left)/r.width,py:(e.clientY-r.top)/r.height,dist:0,lx:e.clientX,ly:e.clientY,stroke:false,hug:false};
  clearTimeout(hugT);hugT=setTimeout(()=>{if(down&&!down.stroke){down.hug=true;hug()}},650)});
 pe.addEventListener('pointermove',e=>{if(!down||bathing)return;const d=Math.hypot(e.clientX-down.lx,e.clientY-down.ly);down.dist+=d;down.lx=e.clientX;down.ly=e.clientY;
  if(down.dist>28&&!down.hug){clearTimeout(hugT);if(!down.stroke){down.stroke=true;strokeAcc=0}strokeAcc+=d;
   if(strokeAcc>45){strokeAcc=0;const s=$('pwFx').getBoundingClientRect();fx(e.clientX-s.left,e.clientY-s.top,rnd(['💖','💕','✨']),{size:20,dy:-60,d:800});if(Math.random()<.4)pop()}}});
 const up=e=>{if(!down)return;clearTimeout(hugT);const d=down;down=null;lastTouch=now();
  if(d.hug)return;if(d.stroke){if(d.dist>120)stroked();return}if(now()-d.t<450)tap(zone(d.px,d.py))};
 pe.addEventListener('pointerup',up);pe.addEventListener('pointercancel',()=>{down=null;clearTimeout(hugT)});
 pe.addEventListener('contextmenu',e=>e.preventDefault());}
setInterval(()=>{if(annoy>0)annoy=Math.max(0,annoy-1)},1300);
function isAngry(){return angryUntil>now()}
function tap(z){buzz(10);const t=now();taps=taps.filter(x=>t-x<1700);taps.push(t);annoy++;
 if(P&&P.asleep){anim('wiggle');say(pick('asleepTap'),1800);if(annoy>=6){annoy=0;snd('s_grumpy',.6);say('¡Ey! Estoy durmiendo…',2000)}return}
 if(isAngry()){backUntil=Math.max(backUntil,t+2500);pose('back',2500);anim('wiggle');snd('s_grumpy',.5);say(pick('back'),2000);return}
 if(annoy>=11){getAngry();return}
 if(taps.length>=6){taps=[];pose('dizzy',2200);anim('dizzy',1600);burstAt(.5,.12,['⭐','💫','✨'],6,{dy:-40});snd('s_squawk',.6);say(pick('dizzy'),2200);return}
 if(annoy>=7){pose('surprised',1400);anim('shake',500);snd('s_squawk',.7);say(pick('annoy'),1600);return}
 const s=cur();
 if(s.hunger<28&&Math.random()<.55){pose('point',2200);anim('wiggle');say(pick('hungry'));return}
 if(s.energy<20&&Math.random()<.55){pose('yawn',2000);snd('s_yawn',.6);say(pick('sleepy'));return}
 if(s.clean<28&&Math.random()<.55){pose('scratch',2000);anim('wiggle');say(pick('dirty'));return}
 if(z==='head'){pose('happy',1700);blush();anim('squash',450);snd('s_giggle',.6);hearts(3);say(pick('head'))}
 else if(z==='belly'){bellyT=bellyT.filter(x=>t-x<3000);bellyT.push(t);
  if(bellyT.length>=4){bellyT=[];pose('fallen',2800);snd('s_giggle',.9);setTimeout(()=>snd('s_giggle',.7),700);burstAt(.5,.6,['😂','✨','💛'],8);say(pick('fall'),2600);care('pet');return}
  pose('happy',1300);anim('wiggle');snd('s_giggle',.6);say(pick('belly'),1500)}
 else if(z==='wing'){pose('wave',1800);anim('hop');say(pick('wing'))}
 else if(z==='tail'){pose('surprised',1200);anim('hop');snd('s_squawk',.8);burstAt(.75,.85,['💥','✨'],3);say(pick('tail'),1600)}
 else if(z==='hat'){const pe=petEl();if(pe.classList.contains('hatoff'))return;pe.classList.add('hatoff');pose('surprised',1100);snd('s_squawk',.6);say(pick('hat'),2200);
  setTimeout(()=>{pose('happy',1200)},1300);setTimeout(()=>{pe.classList.remove('hatoff');if(!busyAnim)pose(idlePose());else{spr(curPose);pe.classList.toggle('hm',HM())}},2450)}}
function getAngry(){annoy=0;sx('angry');const t=now();const ad=anOk('angry')?Math.round(anDur('angry',1.25)):2400;angryUntil=t+9000+ad-2400;backUntil=t+6500+ad-2400;pose('angry',ad,null,1.25);anim('shake',500);petEl().classList.add('huff','blushing');snd('s_grumpy',.8);smoke();say(pick('angry'),2400);buzz([20,40,20]);drawBars();
 setTimeout(()=>{if(isAngry()){pose('back',3800);say(pick('back'),2400)}},ad);
 setTimeout(()=>{petEl().classList.remove('huff','blushing')},2200);
 setTimeout(()=>{if(angryUntil&&now()>=angryUntil-50)calm()},9050+ad-2400);
 aiCtx()}
function calm(){const wb=curPose==='back';angryUntil=0;backUntil=0;annoy=0;setTimeout(drawBars,50);pose('happy',1600,wb?'reconcile':null,wb?1.2:0);anim('hop');hearts(4);say(pick('calm'));aiCtx()}
function hug(){buzz([10,30,10]);sx(Math.random()<.5?'kiss':'hug');anim('hug',1200);pose('happy',1800);blush(2000);hearts(8);snd('s_sparkle',.6);if(isAngry()){calm();return}say(pick('hug'));care('pet')}
function stroked(){if(isAngry()){pose('back',1800);say(pick('back'),1600);return}pose('happy',1500);blush();hearts(4);snd('s_sparkle',.4);say(pick('stroke'));care('pet')}
/* sacudir el teléfono */
let motionAsked=false,lastShake=0;
function askMotion(){if(motionAsked)return;motionAsked=true;try{if(window.DeviceMotionEvent&&typeof DeviceMotionEvent.requestPermission==='function')DeviceMotionEvent.requestPermission().catch(()=>{})}catch(e){}}
addEventListener('devicemotion',e=>{if(!opened||!e.accelerationIncludingGravity)return;const a=e.acceleration||{},m=Math.hypot(a.x||0,a.y||0,a.z||0);
 if(m>22&&now()-lastShake>3500){lastShake=now();if(P&&P.asleep){say(pick('asleepTap'));return}pose('dizzy',2400);anim('dizzy',1600);snd('s_squawk',.7);burstAt(.5,.1,['⭐','💫'],6);say(pick('shake'),2200);buzz(40)}});

/* ---------- cuidados ---------- */
async function care(act,item){if(!P)return null;
 if(act==='pet'){if(now()-lastPetSrv<15000)return null;lastPetSrv=now()}
 if(guest){const s=cur();const it=item&&IT(item);
  if(act==='feed'){s.hunger+=(it.effect.hunger||15);s.fun+=(it.effect.fun||0);s.energy+=(it.effect.energy||0)}else if(act==='bath'){s.clean=100;s.fun+=4}else if(act==='play'){s.fun+=20;s.energy-=8;s.hunger-=3}else if(act==='pet')s.fun+=6;
  else if(act==='sleep')P.asleep=true;else if(act==='wake')P.asleep=false;
  Object.keys(s).forEach(k=>s[k]=clamp(s[k],0,100));P.stats=s;P.t0=now();const g=P._g||gDef(),d=hnDay();
  if(act!=='wake'){if(g.cared.d!==d){const y=new Date(Date.parse(d+'T12:00:00Z')-864e5).toISOString().slice(0,10);P.streak=g.streak_day===y?(P.streak||0)+1:1;g.streak_day=d;g.cared={d,a:[]}}if(!g.cared.a.includes(act))g.cared.a.push(act)}
  P._g=g;saveGuest();drawBars();gotPoints(null,act);return {}}
 try{const d=await rpc('pet_act',{act,item:item||null});apply(d);gotPoints(d);H.track('pet_'+act,item||'');return d}
 catch(e){H.toast(ERR(e));refresh();return null}}
async function refresh(){if(guest)return;try{apply(await rpc('pet_open'))}catch(e){}}

function action(a,b){pop();buzz(8);lastTouch=now();if(a!=='feed')tray(false);if(a!=='talk')talkUI(false);if(a!=='bath'&&bathing)bathEnd(false);
 if(a==='feed')return tray(!$('pwTray').classList.contains('on'));
 if(a==='bath')return bathing?bathEnd(false):bathStart();
 if(a==='light')return light();
 if(a==='play')return play();
 if(a==='talk'){if(vS){vS.end();return talkUI(false)}return voiceToggle()}
 if(a==='parrot')return parrot(b)}
/* comer: arrastrar la comida a su pico */
function tray(on){const t=$('pwTray');t.classList.toggle('on',on);elRoot.querySelector('[data-a=feed]').classList.toggle('on',on);if(!on)return;
 const foods=ITEMS.filter(i=>i.kind==='food'&&(i.active!==false)).sort((a,b)=>a.cost-b.cost);
 t.innerHTML=foods.map(f=>{const q=f.cost?((P.inv||{})[f.id]||0):'∞';return `<button type="button" class="pw-food ${q===0?'none':''}" data-f="${f.id}"><img src="${IMG}${f.img}.webp" alt="">${esc(nm(f))}<span class="q">${q===0?'+':q}</span></button>`}).join('');
 tip('Arrastra la comida a su pico 👄');
 t.querySelectorAll('[data-f]').forEach(b=>foodDrag(b))}
function tip(t,ms=2400){const e=$('pwTip');e.textContent=t;e.classList.add('on');clearTimeout(tip.t);tip.t=setTimeout(()=>e.classList.remove('on'),ms)}
function foodDrag(b){const id=b.dataset.f;let g=null,sx=0,sy=0,moved=false,PR=null;
 b.addEventListener('pointerdown',e=>{const f=IT(id);if(f.cost&&!((P.inv||{})[id]>0)){e.preventDefault();if(guest){H.toast('Crea tu cuenta para comprar comida rica');return}panel('shop','food');return}
  e.preventDefault();sx=e.clientX;sy=e.clientY;moved=false;try{b.setPointerCapture(e.pointerId)}catch(x){}
  g=document.createElement('div');g.className='pw-drag';g.innerHTML=`<img src="${IMG}${f.img}.webp" alt="">`;g.style.left=e.clientX+'px';g.style.top=e.clientY+'px';document.body.appendChild(g);PR=petEl().getBoundingClientRect();
  if(P.asleep){tip('Está dormido. Enciende la luz 💡')}else if(cur().hunger<60&&curPose==='base')pose('talk')});
 b.addEventListener('pointermove',e=>{if(!g)return;if(Math.hypot(e.clientX-sx,e.clientY-sy)>8)moved=true;g.style.left=e.clientX+'px';g.style.top=e.clientY+'px';
  const r=PR,over=e.clientX>r.left&&e.clientX<r.right&&e.clientY>r.top&&e.clientY<r.top+r.height*.6;if(over!==g.ov){g.ov=over;petEl().classList.toggle('drag-over',over)}});
 const end=e=>{if(!g)return;const r=petEl().getBoundingClientRect();petEl().classList.remove('drag-over');
  const over=e.clientX>r.left&&e.clientX<r.right&&e.clientY>r.top&&e.clientY<r.top+r.height*.6;
  if(over||!moved){const mx=r.left+r.width*.5,my=r.top+r.height*.3;g.animate([{left:g.style.left,top:g.style.top,transform:'scale(1)'},{left:mx+'px',top:my+'px',transform:'scale(.25)',opacity:.4}],{duration:moved?220:420,easing:'ease-in',fill:'forwards'}).onfinish=(x=>()=>{x.remove();eat(id)})(g)}
  else{g.animate([{opacity:1},{opacity:0,transform:'scale(.4)'}],{duration:220,fill:'forwards'}).onfinish=(x=>()=>x.remove())(g);if(curPose==='talk')pose(idlePose())}
  g=null};
 b.addEventListener('pointerup',end);b.addEventListener('pointercancel',end)}
async function eat(id){if(P.asleep){say(pick('asleepTap'));return}if(isAngry()){calmFood();}
 if(cur().hunger>=97){pose('base');anim('shake',500);say(pick('full'));return}
 const ed=anOk('eat')?Math.round(anDur('eat',1.3)):0;if(ed)pose('happy',ed,'eat',1.3);else{busyAnim=true;let k=0;const chew=setInterval(()=>{spr(k++%2?'base':'talk');if(k>7){clearInterval(chew)}},150)}snd('s_munch',.8);
 burstAt(.5,.4,['✨','🟡','🟤'],5,{size:12,dy:60,dx:0});
 const d=await care('feed',id);setTimeout(()=>{if(d){if(!ed)pose('happy',1700);anim('hop');hearts(3);say(pick('eat'))}else if(!ed)pose(idlePose())},ed?Math.max(400,ed*.6):1250);
 setTimeout(()=>{if($('pwTray').classList.contains('on'))tray(true)},400)}
function calmFood(){angryUntil=0;backUntil=0;annoy=0;setTimeout(()=>say(pick('calm')),1400)}
/* bañarlo: frotar con la esponja hace espuma */
let bathing=false,scrub=0,bathMove=null;
function bathStart(){if(P.asleep){say(pick('asleepTap'));tip('Está dormido. Enciende la luz 💡');return}
 bathing=true;scrub=0;elRoot.classList.add('bathing');elRoot.querySelector('[data-a=bath]').classList.add('on');tip('Frota a Colmillín con la esponja 🧽',3000);say(pick('bath'));
 const sp=$('pwSponge'),ring=$('pwRing');let isDown=false,lx=0,ly=0,R0=null,S0=null,ev=null,raf=0;
 const rects=()=>{R0=petEl().getBoundingClientRect();S0=$('pwFx').getBoundingClientRect();ring.style.left=(R0.left-S0.left+R0.width/2)+'px';ring.style.top=(R0.top-S0.top+R0.height*.08)+'px'};rects();
 const spAt=(x,y)=>{sp.style.transform=`translate3d(${x}px,${y}px,0)`};
 const step=()=>{raf=0;const e=ev;if(!e||!bathing)return;spAt(e.clientX,e.clientY);if(!isDown&&e.pointerType!=='mouse')return;
  const r=R0;if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)return;
  const d=Math.hypot(e.clientX-lx,e.clientY-ly);lx=e.clientX;ly=e.clientY;if(d>120||d<1)return;scrub+=Math.min(d,60);
  if(Math.random()<.5)foam(e.clientX-r.left,e.clientY-r.top);if(Math.random()<.25)bubble(e.clientX,e.clientY,S0);
  ring.style.setProperty('--v',Math.min(100,scrub/14));ring.classList.add('on');
  if(Math.random()<.04){pose('happy',900);snd('s_bubbles',.5)}
  if(scrub>1400)bathEnd(true)};
 /* los eventos de movimiento se juntan: se procesa uno por cuadro */
 bathMove=e=>{ev={clientX:e.clientX,clientY:e.clientY,pointerType:e.pointerType};if(!raf)raf=requestAnimationFrame(step)};
 bathMove.down=e=>{isDown=true;lx=e.clientX;ly=e.clientY;rects();spAt(e.clientX,e.clientY);snd('s_bubbles',.5)};bathMove.up=()=>{isDown=false};
 elRoot.addEventListener('pointermove',bathMove);elRoot.addEventListener('pointerdown',bathMove.down);elRoot.addEventListener('pointerup',bathMove.up)}
function foam(x,y){const pe=$('pwBd');const fs=pe.getElementsByClassName('pw-fx-foam');if(fs.length>=36)fs[0].remove();const f=document.createElement('span');f.className='pw-fx-foam';const s=18+Math.random()*26;
 f.style.cssText=`position:absolute;left:${x-s/2}px;top:${y-s/2}px;width:${s}px;height:${s}px;border-radius:50%;pointer-events:none;background:radial-gradient(circle at 35% 35%,#fff,#f3f9ff 50%,#dcecff);box-shadow:0 2px 4px #0002;z-index:5`;
 pe.appendChild(f);f.animate([{transform:'scale(0)'},{transform:'scale(1)'}],{duration:220,easing:'ease-out'})}
function bubble(cx,cy,S){const s=S||$('pwFx').getBoundingClientRect(),e=document.createElement('span');e.className='bub';const z=10+Math.random()*22;e.style.width=e.style.height=z+'px';$('pwFx').appendChild(e);
 e.animate([{transform:`translate(${cx-s.left}px,${cy-s.top}px) scale(.4)`,opacity:.9},{transform:`translate(${cx-s.left+(Math.random()-.5)*80}px,${cy-s.top-140-Math.random()*80}px) scale(1)`,opacity:0}],{duration:1600+Math.random()*800,easing:'ease-out'}).onfinish=()=>e.remove()}
async function bathEnd(done){bathing=false;elRoot.classList.remove('bathing');elRoot.querySelector('[data-a=bath]').classList.remove('on');$('pwRing').classList.remove('on');
 if(bathMove){elRoot.removeEventListener('pointermove',bathMove);elRoot.removeEventListener('pointerdown',bathMove.down);elRoot.removeEventListener('pointerup',bathMove.up);bathMove=null}
 const foams=[...$('pwBd').querySelectorAll('.pw-fx-foam')];
 if(!done){foams.forEach(f=>f.remove());return}
 const sh=document.createElement('div');sh.className='pw-shower on';$('pwStage').appendChild(sh);snd('s_bubbles',.8);pose('happy');busyAnim=true;
 foams.forEach((f,k)=>setTimeout(()=>f.animate([{opacity:1},{opacity:0,transform:'translateY(40px)'}],{duration:500,fill:'forwards'}).onfinish=()=>f.remove(),k*12));
 {const r=petEl().getBoundingClientRect(),S=$('pwFx').getBoundingClientRect();for(let k=0;k<(LITE?9:14);k++)setTimeout(()=>bubble(r.left+Math.random()*r.width,r.top+r.height*(.2+Math.random()*.6),S),k*90)}
 const d=await care('bath');
 setTimeout(()=>{sh.remove();pose('happy',1800,'bath',1.2);anim('hop');burstAt(.5,.3,['✨','🌟','🫧'],10);snd('s_sparkle',.7);say(pick('bathDone'))},1500);return d}
/* dormir / despertar */
async function light(){if(!P)return;sx('light_switch');setTimeout(ambVol,1200);if(P.asleep){pose('yawn',1700);snd('s_yawn',.6);const d=await care('wake');setTimeout(()=>{pose('wave',1500);say(pick('wake'))},1700);return d}
 tray(false);pose('yawn');snd('s_yawn',.6);say(pick('sleep'),2200);beep(220,.25,'sine',.05,.5);
 const d=await care('sleep');setTimeout(()=>{pose('sleep');zzz();ambVol()},1100);return d}
/* jugar: mantén la pelota en el aire */
let game=null;
function play(){if(P.asleep){tip('Está dormido. Enciende la luz 💡');return}if(cur().energy<8){pose('yawn',1800);say(pick('tired'));return}if(game)return;
 if(isAngry()){say(pick('back'));return}
 const st=$('pwStage'),b=document.createElement('div');b.className='pw-ball';st.appendChild(b);const sc=document.createElement('div');sc.className='pw-score';sc.textContent='0';elRoot.appendChild(sc);
 const R=st.getBoundingClientRect();game={x:R.width*.5,y:R.height*.15,vx:(Math.random()-.5)*2,vy:0,n:0,b,sc,alive:true};say(pick('play'),1800);pose('wave',1200);
 b.addEventListener('pointerdown',e=>{e.preventDefault();e.stopPropagation();if(!game)return;game.vy=-(9+Math.random()*2.5);game.vx=(Math.random()-.5)*6;game.n++;sc.textContent=game.n;beep(520+game.n*30,.07,'square',.04);buzz(8);
  sc.animate([{transform:'translateX(-50%) scale(1.4)'},{transform:'translateX(-50%) scale(1)'}],{duration:250});if(game.n%3===0){pose('happy',700);anim('hop',550)}});
 const step=()=>{if(!game||!game.alive)return;const W=st.clientWidth,Hh=st.clientHeight;game.vy+=.32;game.x+=game.vx;game.y+=game.vy;
  if(game.x<32){game.x=32;game.vx*=-1}if(game.x>W-32){game.x=W-32;game.vx*=-1}
  b.style.left=game.x+'px';b.style.top=game.y+'px';b.style.transform=`rotate(${game.x*3}deg)`;
  const pr=petEl().getBoundingClientRect(),sr=st.getBoundingClientRect(),hx=pr.left-sr.left+pr.width/2,hy=pr.top-sr.top+pr.height*.08;
  if(game.vy>0&&Math.abs(game.x-hx)<pr.width*.3&&Math.abs(game.y-hy)<26){game.vy=-8.5;game.vx=(Math.random()-.5)*5;game.n++;sc.textContent=game.n;pose('surprised',400);anim('squash',400);beep(300,.08,'triangle',.06)}
  if(game.y>Hh-30){endGame();return}requestAnimationFrame(step)};requestAnimationFrame(step)}
async function endGame(){const g=game;game=null;g.alive=false;g.b.animate([{opacity:1},{opacity:0,transform:'scale(.5)'}],{duration:300,fill:'forwards'}).onfinish=()=>g.b.remove();setTimeout(()=>g.sc.remove(),900);
 if(g.n>=3){pose('happy',1800);anim('hop');hearts(4);say(pick('playEnd'));snd('s_giggle',.6);await care('play')}else{pose('sad',1400);say('¡Uy! Se cayó. ¿Otra vez?',1800)}}

/* ---------- hablar con Colmillín (agente de voz) ---------- */
let aiT=null,aiV=null,mouthT=0;
function talkUI(on){$('pwTalk').classList.toggle('on',on);elRoot.querySelector('[data-a=talk]').classList.toggle('on',on);if(on&&!matchMedia('(pointer:coarse)').matches)setTimeout(()=>$('pwIn').focus(),250)}
function aiCtx(c){c=c||aiV||aiT;if(!c)return;try{const s=cur(),o=(P&&P.outfit)||{},m=mood();
 const wear=SLOTS.filter(k=>o[k]&&!['explorer','arbol'].includes(o[k])).map(k=>(IT(o[k])||{}).name).filter(Boolean);
 c.sendContextualUpdate((EN()?'IMPORTANT: answer in English. ':'')+`MODO MASCOTA "Mi Colmillín": ahora eres Colmillín como mascota virtual del usuario dentro de la app de Honduras Secreta. Habla en primera persona, con respuestas cortas (1 o 2 frases), tierno, gracioso y un poquito coqueto, siempre apto para niños (nada de romance de adultos ni temas delicados). Puedes preguntar cosas al usuario y recordar lo que te cuente en esta conversación. Tu ánimo ahora: ${m}${m==='enojado'?' (un enojo gracioso porque te tocaron demasiado; se te pasa con un abrazo o comida)':''}. Tu panza está llena al ${Math.round(s.hunger)}%, limpieza ${Math.round(s.clean)}%, felicidad ${Math.round(s.fun)}%, energía ${Math.round(s.energy)}%. ${s.hunger<35?'Tienes hambre: pide con gracia que te den de comer (baleada, mango, tajadas, semita). ':''}${s.clean<35?'Estás sucio: pide un baño con burbujas. ':''}${s.energy<25?'Tienes sueño. ':''}${wear.length?'Llevas puesto: '+wear.join(', ')+'. ':''}Siempre llevas tu sombrero con el logo de Honduras Secreta. Si preguntan cómo ganar tokens: viendo episodios en la app, cumpliendo misiones y escaneando sellos del Pasaporte Secreto; cuidarte da poquitas.${H.prof&&H.prof.name?' El usuario se llama '+H.prof.name+'.':''}`)}catch(e){}}
function aiMsg(m){const txt=(m.message||'').trim();if(!txt)return;const who=m.role||m.source;if(who==='user'||who==='human')return;
 if(vS){clearTimeout(aiAsk.to);aiShow(txt.replace(/\*\*/g,''));H.track('pet_ai',txt.slice(0,60));return}
 say(txt.replace(/\*\*/g,''),aiV?0:Math.min(9000,2500+txt.length*55),true);if(!aiV){mouth(Math.min(4000,600+txt.length*40))}H.track('pet_ai',txt.slice(0,60))}
function mouth(ms){talking=true;setTimeout(ambVol,0);petEl().classList.add('talking');if(!(AN.cur&&AN.cur.n==='talk'))anPlay('talk',{loop:1});clearInterval(mouthT);let k=0;const t0=now();
 mouthT=setInterval(()=>{let open;if(aiV&&aiV.getOutputVolume){try{vol=aiV.getOutputVolume()}catch(e){vol=0}open=vol>.04}else if(vzBusy()&&vzAn){vol=vzLevel();open=vol>.06}else open=k++%2===0;
  if(!(AN.cur&&AN.cur.n==='talk'))spr(open?'talk':'base');if(ms&&now()-t0>ms)stopMouth()},120)}
function stopMouth(){clearInterval(mouthT);talking=false;setTimeout(ambVol,0);petEl().classList.remove('talking');if(AN.cur&&AN.cur.n==='talk')anPlay('idle',{loop:1});if(!busyAnim)pose(idlePose())}
const offAns=t=>{const R=window.HSResp,L=EN()?'en':'es';return R?(R.find(t,L)||R.dunno(L)).replace(/<[^>]+>/g,''):(EN()?'My feathers got tangled… can you say that again?':'Se me enredaron las plumas… ¿me lo dices otra vez?')};
async function aiAsk(t){if(!navigator.onLine){const r=offAns(t);say(r,Math.min(9000,2500+r.length*55),true);mouth(Math.min(4000,600+r.length*40));return}
 say('…',0,true);clearTimeout(aiAsk.to);aiAsk.to=setTimeout(()=>{if($('pwAi').textContent==='…'){const r=offAns(t);say(r,Math.min(9000,2500+r.length*55),true)}},12000);
 if(aiV){try{aiV.sendUserMessage(t);return}catch(e){}}
 try{await H.loadAI();const {Conversation}=window.ElevenLabsClient;
  if(!aiT){aiT=await Conversation.startSession({agentId:H.AGENT,textOnly:true,connectionType:'websocket',overrides:EN()?{agent:{language:'en'}}:undefined,onMessage:aiMsg,onDisconnect:()=>{aiT=null},onError:()=>{}});aiCtx(aiT)}
  aiCtx(aiT);aiT.sendUserMessage(t);H.track('pet_chat',t.slice(0,60))}
 catch(e){aiT=null;const r=offAns(t);say(r,Math.min(9000,2500+r.length*55),true)}}
/* voz: "Hablar" o 🎙️ = micrófono pedido en el mismo toque y conversación enseguida (js/voz.js) */
let vS=null;const VST={connecting:['Conectando…','Connecting…'],listening:['🎙️ Te escucho…','🎙️ I\'m listening…'],thinking:['💭 Pensando…','💭 Thinking…'],speaking:['🦜 Hablando…','🦜 Talking…'],
 noaudio:['No me llega tu voz 🎙️','I can\'t hear you 🎙️'],reconnecting:['Reconectando…','Reconnecting…']};
function vsUI(k){const b=$('pwMic'),v=$('pwVs'),x=VST[k];
 if(x){if(!VZON){VZON=true;vzStop();dockH();elRoot.classList.add('vzOn');ambVol()}
  v.className='pw-vs on '+k;v.querySelector('span').textContent=x[EN()?1:0];v.querySelector('.t b').textContent=EN()?'Type':'Escribir';v.querySelector('.e').setAttribute('aria-label',EN()?'End':'Terminar');b.classList.add('on');b.textContent='⏹';b.setAttribute('aria-label',EN()?'End conversation':'Terminar la conversación');
  elRoot.querySelector('[data-a=talk]').classList.add('on');
  if(k==='speaking')mouth(0);else{if(aiV&&talking&&!vzBusy())stopMouth();if(k==='listening'&&AIR.go)aiFlush()}}
 else{const was=VZON;VZON=false;elRoot.classList.remove('vzOn','vzType');v.className='pw-vs';b.classList.remove('on');b.textContent='🎙️';b.setAttribute('aria-label','Hablar con Colmillín por voz');
  elRoot.querySelector('[data-a=talk]').classList.remove('on');$('pwTalk').classList.remove('on');aiFlush();
  if(was){const a=$('pwAi');clearTimeout(aiT0);if(a.classList.contains('on')&&a.textContent)aiT0=setTimeout(()=>a.classList.remove('on'),2500);else a.classList.remove('on')}
  if(talking&&!vzBusy())stopMouth();ambVol()}}
/* alto real de la fila de botones: la barra de conversación y la caja de texto van justo encima, con aire */
function dockH(){try{elRoot.style.setProperty('--dockH',$('pwDock').offsetHeight+'px')}catch(e){}}
/* en conversación: una sola barra abajo; "Escribir" la cambia por la caja de texto (nunca las dos a la vez) */
function vzType(on){elRoot.classList.toggle('vzType',!!on);$('pwTalk').classList.toggle('on',!!on);if(on)setTimeout(()=>$('pwIn').focus(),60)}
/* burbuja de la IA: el texto se va mostrando al ritmo del audio (alineación del SDK; si no llega, ~14 letras/s mientras suena) y al terminar queda completo */
let AIR={t:'',n:0,tm:0,f:0,al:null};
function aiRender(n){const b=$('pwAi');b.textContent=n?AIR.t.slice(0,n):'…';b.scrollTop=b.scrollHeight;b.classList.toggle('scr',b.scrollTop>4)}
function aiShow(t){aiFlush();AIR={t,n:0,tm:0,f:0,al:null,base:0,go:false};const b=$('pwAi');$('pwSay').classList.remove('on');clearTimeout(aiT0);b.classList.add('on');b.scrollTop=0;aiRender(0);AIR.tm=setInterval(aiTick,80)}
function aiAlign(a){if(!AIR.tm||!a)return;const ch=a.chars||a.characters||[],st=a.char_start_times_ms||a.character_start_times_seconds&&a.character_start_times_seconds.map(x=>x*1000)||[];
 if(AIR.al)AIR.base+=AIR.al.ch.length;AIR.al={ch,st,t0:performance.now()};AIR.go=true}
function aiTick(){const t=AIR.t;if(!t||!vS)return aiFlush();const sp=vS.mode==='speaking';if(sp)AIR.go=true;if(!AIR.go)return;
 let n;if(AIR.al){const e=performance.now()-AIR.al.t0;let k=0;while(k<AIR.al.st.length&&AIR.al.st[k]<=e)k++;n=AIR.base+k}
 else{if(sp)AIR.f+=1.15;n=Math.floor(AIR.f)}
 if(n>=t.length)return aiFlush();if(n>0){const w=t.indexOf(' ',n);n=w<0?t.length:w}
 if(n>AIR.n){AIR.n=n;aiRender(n)}}
function aiFlush(){if(!AIR.tm)return;clearInterval(AIR.tm);AIR.tm=0;AIR.n=AIR.t.length;aiRender(AIR.n)}
function vHelp(html){let h=$('pwVh');if(!h){h=document.createElement('div');h.id='pwVh';h.className='pw-vhelp';elRoot.appendChild(h)}
 h.innerHTML=html;h.hidden=false;h.querySelectorAll('[data-x]').forEach(x=>x.onclick=()=>{h.hidden=true;if(x.dataset.x==='w'){talkUI(true);setTimeout(()=>$('pwIn').focus(),80)}if(x.dataset.x==='r')voiceToggle()})}
function voiceToggle(){if(vS){vS.end();return}dockH();
 if(!window.HSVoz){H.toast(EN()?'One second, voice is loading…':'Un segundito, la voz está cargando…');return}
 vzStop();const h=$('pwVh');if(h)h.hidden=true;
 if(aiT){try{aiT.endSession()}catch(e){}aiT=null}
 try{ac().resume().catch(()=>{})}catch(e){}
 const first=EN()?`Hi${H.prof&&H.prof.name?', '+H.prof.name.split(' ')[0]:''}! It's me, Colmillín! What shall we do today?`:`¡Hola${H.prof&&H.prof.name?', '+H.prof.name.split(' ')[0]:''}! Soy Colmillín, ¿qué hacemos hoy?`;
 $('pwTalk').classList.remove('on');
 vS=HSVoz.start({firstMessage:first,onMessage:aiMsg,context:c=>{aiV=c;aiCtx(c)},onAlign:aiAlign,
  onLevel:(vi,vo,mode)=>{$('pwVs').style.setProperty('--lv',Math.min(1,(mode==='speaking'?vo:vi)*5).toFixed(2))},
  onState:(k,i)=>{if(VST[k]){if(k==='listening'&&!aiV)return vsUI('connecting');return vsUI(k)}
   vS=null;aiV=null;vsUI(null);
   if(k==='denied')vHelp(`<h3>${EN()?'🎙️ I need the microphone':'🎙️ Necesito el micrófono'}</h3>${EN()?'Your phone blocked it. To turn it on:':'Tu teléfono lo tiene bloqueado. Para activarlo:'}${i.help||''}<div class="row"><button type="button" data-x="w">✍️ ${EN()?'Type instead':'Mejor escribo'}</button><button type="button" class="s" data-x="r">🎙️ ${EN()?'Try again':'Probar otra vez'}</button></div>`);
   else if(k==='nomic'){H.toast(EN()?'No microphone found. Type to me here below 💬':'No encontré micrófono. Escríbeme aquí abajo 💬');talkUI(true)}
   else if(k==='error'){say(EN()?'My feathers got tangled… try again?':'Se me enredaron las plumas… ¿probamos otra vez?',3500);talkUI(true)}
   else if(k==='ended'&&i.why==='agent')say(EN()?'We talked a lot! Tap Talk to keep going':'¡Platicamos un montón! Toca Hablar para seguir',3500)}});
 if(vS)H.track('pet_voice')}
function endAI(){try{vS&&vS.end()}catch(e){}vS=null;try{aiV&&aiV.endSession()}catch(e){}try{aiT&&aiT.endSession()}catch(e){}aiV=null;aiT=null;stopMouth()}

/* ---------- modo loro: graba tu voz y la repite aguda, sin internet ---------- */
let rec=null,recStream=null,recChunks=[],recT=0;
async function parrot(b){if(rec){stopRec();return}
 if(!navigator.mediaDevices||!window.MediaRecorder){H.toast('Tu navegador no permite grabar audio');return}
 try{recStream=await navigator.mediaDevices.getUserMedia({audio:{echoCancellation:true,noiseSuppression:true}})}catch(e){H.toast('Necesito permiso del micrófono para escucharte 🎙️');return}
 recChunks=[];rec=new MediaRecorder(recStream);rec.ondataavailable=e=>{if(e.data&&e.data.size)recChunks.push(e.data)};rec.onstop=playParrot;rec.start();
 b.classList.add('on');const pa=$('pwParrot');pa.textContent='🔴 Te escucho… toca 🦜 otra vez para terminar';pa.classList.add('on');pose('surprised');say(pick('parrot'),2000);
 clearTimeout(recT);recT=setTimeout(stopRec,6000)}
function stopRec(){clearTimeout(recT);try{rec&&rec.state!=='inactive'&&rec.stop()}catch(e){}try{recStream&&recStream.getTracks().forEach(t=>t.stop())}catch(e){}recStream=null;
 elRoot.querySelector('[data-a=parrot]').classList.remove('on');$('pwParrot').classList.remove('on')}
async function playParrot(){const r=rec;rec=null;if(!recChunks.length){pose(idlePose());return}
 try{const blob=new Blob(recChunks,{type:r&&r.mimeType||'audio/webm'}),buf=await blob.arrayBuffer(),c=ac();if(c.state==='suspended')await c.resume();
  const audio=await new Promise((ok,ko)=>c.decodeAudioData(buf,ok,ko));
  const src=c.createBufferSource();src.buffer=audio;src.playbackRate.value=1.6;
  const hp=c.createBiquadFilter();hp.type='highpass';hp.frequency.value=320;const pk=c.createBiquadFilter();pk.type='peaking';pk.frequency.value=2600;pk.gain.value=7;pk.Q.value=1.2;
  const trem=c.createGain();trem.gain.value=.85;const lfo=c.createOscillator(),lg=c.createGain();lfo.frequency.value=11;lg.gain.value=.18;lfo.connect(lg).connect(trem.gain);
  const an=c.createAnalyser();an.fftSize=256;const out=c.createGain();out.gain.value=H.sndOn()?1.4:0;
  src.connect(hp).connect(pk).connect(trem).connect(an).connect(out).connect(c.destination);lfo.start();src.start();snd('s_squawk',.4);
  const data=new Uint8Array(an.frequencyBinCount);talking=true;petEl().classList.add('talking');anPlay('talk',{loop:1});
  const loop=()=>{if(!talking)return;an.getByteTimeDomainData(data);let m=0;for(const v of data)m=Math.max(m,Math.abs(v-128));if(!AN.cur)spr(m>14?'talk':'base');requestAnimationFrame(loop)};loop();
  src.onended=()=>{lfo.stop();talking=false;petEl().classList.remove('talking');pose('happy',1400);anim('hop');H.track('pet_parrot')}}
 catch(e){pose(idlePose());H.toast('No pude repetir eso. Intenta otra vez')}}

/* ---------- paneles: tienda, vestidor, misiones, caja, premios, avisos ---------- */
let pnl='',pTab='';
function panel(k,tab){if(game)return;tray(false);talkUI(false);if(bathing)bathEnd(false);pnl=k;pTab=tab||pTab;const T={shop:'Tienda de Colmillín',ward:'Vestidor',miss:'Misiones',box:'Caja misteriosa',cal:'Regalo del día',push:'Avisos de Colmillín'};
 $('pwPT').textContent=T[k];$('pwPC').textContent=H.bal();$('pwTabs').innerHTML='';$('pwBody').innerHTML='<p class="pw-note">Cargando…</p>';$('pwPanel').classList.add('on');H.track('pet_panel',k);
 ({shop:drawShop,ward:drawWard,miss:drawMiss,box:drawBox,cal:drawCal,push:drawPush})[k]()}
function closePanel(){$('pwPanel').classList.remove('on');pnl=''}
function tabs(list,curK,fn){$('pwTabs').innerHTML=list.map(([k,l])=>`<button type="button" data-t="${k}" aria-pressed="${k===curK}">${l}</button>`).join('');
 $('pwTabs').querySelectorAll('[data-t]').forEach(b=>b.onclick=()=>{pop();fn(b.dataset.t)})}
const owned=id=>id==='explorer'||id==='arbol'||((P&&P.inv)||{})[id]>0;
const itImg=i=>`<img src="${IMG}${i.img}.webp" alt=""${i.kind==='room'?' class="rbg"':''} loading="lazy">`;
const SHOPT=[['food','🍽️ Comida'],['wear','👕 Ropa'],['room','🏠 Cuartos'],['ride','🚗 Vehículos']];
function needAcc(){H.toast('Crea tu cuenta para usar tus tokens');close(true);setTimeout(()=>H.openAcc(),450)}
function drawShop(t){t=SHOPT.some(x=>x[0]===t)?t:SHOPT.some(x=>x[0]===pTab)?pTab:'food';pTab=t;tabs(SHOPT,t,drawShop);
 const list=ITEMS.filter(i=>i.in_shop&&i.active!==false&&i.cost>0&&(t==='wear'?['hat','eyes','neck','body','back'].includes(i.kind):i.kind===t)).sort((a,b)=>a.cost-b.cost);
 const b=H.bal();
 $('pwBody').innerHTML=`<p class="pw-note">${t==='food'?'La comida se guarda en tu despensa. El mango es gratis siempre.':t==='room'?'Cámbiale el cuarto a Colmillín. ¡Metas grandes para exploradores grandes!':t==='ride'?'Los vehículos se ven en su cuarto. Son los premios más grandes.':'Todos los sombreros llevan el logo de Honduras Secreta.'} Gana tokens viendo episodios y cumpliendo misiones.</p>
  <div class="pw-grid">${list.map(i=>{const own=i.kind!=='food'&&owned(i.id),q=i.kind==='food'?((P&&P.inv)||{})[i.id]||0:0;
   return `<button type="button" class="pw-it r-${i.rarity} ${own?'on':''} ${!own&&b<i.cost?'off':''}" data-b="${i.id}"><span class="rr">${RAR[i.rarity]}</span><span class="im">${itImg(i)}</span><b>${esc(nm(i))}</b>${own?'<span class="own">✓ Lo tienes</span>':`<span class="pr"><img src="img/coin.png" alt="">${i.cost}</span>`}${q?`<span class="own">Tienes ${q}</span>`:''}</button>`}).join('')}</div>`;
 $('pwBody').querySelectorAll('[data-b]').forEach(el=>el.onclick=()=>buy(el.dataset.b,el))}
async function buy(id,el){const i=IT(id);pop();if(guest)return needAcc();
 if(i.kind!=='food'&&owned(id)){wear(i.kind,id);return}
 const b=H.bal();if(b<i.cost){H.toast(`Te faltan ${i.cost-b} tokens. Gánalos viendo episodios ▶ y con misiones 📋`);el.animate([{transform:'translateX(-6px)'},{transform:'translateX(6px)'},{transform:'none'}],{duration:260});return}
 if(!el.classList.contains('cf')){$('pwBody').querySelectorAll('.cf').forEach(x=>{x.classList.remove('cf');x.querySelector('.pr')&&(x.querySelector('.pr').innerHTML=`<img src="img/coin.png" alt="">${IT(x.dataset.b).cost}`)});
  el.classList.add('cf');const pr=el.querySelector('.pr');if(pr)pr.innerHTML='¿Comprar? Toca otra vez';setTimeout(()=>{if(el.isConnected&&el.classList.contains('cf')){el.classList.remove('cf');if(pr)pr.innerHTML=`<img src="img/coin.png" alt="">${i.cost}`}},3500);return}
 el.disabled=true;try{const d=await rpc('pet_buy',{item:id,n:1});apply(d);H.play('fanfare');snd('s_sparkle',.7);H.confetti();H.track('pet_buy',id);
  if(i.kind==='food'){H.toast(`¡${nm(i)} a la despensa!`)}else{await wear(i.kind,id,true);H.toast(`¡${nm(i)} es tuyo!`)}
  drawShop(pTab)}catch(e){H.toast(ERR(e));el.disabled=false}}
async function wear(slot,id,silent){if(guest&&id&&!['explorer','arbol'].includes(id))return needAcc();
 const prev=JSON.stringify(P.outfit);const o=Object.assign({},P.outfit);if(id)o[slot]=id;else{if(slot==='hat')o.hat='explorer';else if(slot==='room')o.room='arbol';else delete o[slot]}
 P.outfit=o;drawOutfit();pose('happy',1500);anim('hop');burstAt(.5,.3,['✨','🌟'],6);if(!silent){snd('s_sparkle',.6);say(pick('dress'))}
 if(guest){saveGuest();return}
 try{apply(await rpc('pet_wear',{slot,item:id||null}))}catch(e){P.outfit=JSON.parse(prev);drawOutfit();H.toast(ERR(e))}
 if(pnl==='ward')drawWard(pTab)}
const WT=[['hat','🎩 Sombreros'],['eyes','🕶️ Lentes'],['neck','🎀 Cuello'],['body','👕 Ropa'],['back','🦸 Capa'],['room','🏠 Cuarto'],['ride','🚗 Vehículo']];
function drawWard(t){t=WT.some(x=>x[0]===t)?t:WT.some(x=>x[0]===pTab)?pTab:'hat';pTab=t;tabs(WT,t,drawWard);
 const all=ITEMS.filter(i=>i.kind===t&&i.active!==false),mine=all.filter(i=>owned(i.id)),cur0=(P.outfit||{})[t]||(t==='hat'?'explorer':t==='room'?'arbol':'');
 $('pwBody').innerHTML=`<div class="pw-grid">${t!=='hat'&&t!=='room'?`<button type="button" class="pw-it ${!cur0?'on':''}" data-w=""><span class="im" style="font-size:40px">🚫</span><b>Nada</b></button>`:''}
  ${mine.map(i=>`<button type="button" class="pw-it r-${i.rarity} ${cur0===i.id?'on':''}" data-w="${i.id}"><span class="rr">${RAR[i.rarity]}</span><span class="im">${itImg(i)}</span><b>${esc(nm(i))}</b>${cur0===i.id?'<span class="own">✓ Puesto</span>':''}</button>`).join('')}
  ${all.filter(i=>!owned(i.id)).map(i=>`<button type="button" class="pw-it lock r-${i.rarity}" data-l="${i.id}"><span class="rr">${RAR[i.rarity]}</span><span class="im" style="filter:grayscale(1) brightness(.6)">${itImg(i)}</span><b>🔒 ${esc(nm(i))}</b></button>`).join('')}</div>
  <p class="pw-note" style="margin-top:12px">Los objetos bloqueados se compran en la tienda o salen en la caja misteriosa.</p>`;
 $('pwBody').querySelectorAll('[data-w]').forEach(el=>el.onclick=()=>{pop();wear(t,el.dataset.w)});
 $('pwBody').querySelectorAll('[data-l]').forEach(el=>el.onclick=()=>{pop();panel('shop',['hat','eyes','neck','body','back'].includes(t)?'wear':t)})}

/* misiones: diarias, semanales, especiales e invitar amigos */
let MS=[],mTab='daily';
const MTABS=[['daily','☀️ Hoy'],['weekly','📆 Semana'],['once','⭐ Especiales'],['ref','🤝 Invitar']];
const HNOFF=6*3600e3;
function resetIn(per){const n=now(),hn=n-HNOFF,day=Math.floor(hn/864e5);let next=(day+1)*864e5;if(per==='weekly'){const dow=new Date(day*864e5).getUTCDay();next=(day+((8-dow)%7||7))*864e5}
 const ms=next-hn,h=Math.floor(ms/3600e3),m=Math.floor(ms%3600e3/60e3);return h>=24?`${Math.floor(h/24)} d ${h%24} h`:`${h} h ${m} min`}
const xpOf=n=>{let r=2;try{r=+JSON.parse(H.SET.xp_rates||'{}').mission||2}catch(e){}return n*r};
const claimable=m=>!m.status&&!['photo','social','trivia','ref'].includes(m.kind)&&(m.kind==='install'?standalone():m.progress>=m.target)||(m.kind==='trivia'&&!m.status);
function mDot(){const n=MS.filter(claimable).length,d=$('pwMDot');if(d){d.hidden=!n;d.textContent=n||''}}
async function mDotRefresh(){if(guest||!H.user)return;try{MS=await rpc('missions_today');mDot()}catch(e){}}
function xpFly(n,from){if(!n)return;const r=(from||petEl()).getBoundingClientRect(),e=document.createElement('span');e.className='pw-xpf';e.textContent=`+${n} XP`;e.style.left=(r.left+r.width/2)+'px';e.style.top=(r.top)+'px';document.body.appendChild(e);setTimeout(()=>e.remove(),1500)}
function gotMission(d,el){const n=d&&d.added||0;H.setPts(d.points);$('pwPC').textContent=H.bal();if(n>0){coinFly(n,el);xpFly(xpOf(n),el);H.play('fanfare');H.confetti();setTimeout(()=>H.toast(`+${n} tokens · +${xpOf(n)} XP${d.tickets?` · +${d.tickets} 🎟️`:''}`,1),350)}}
async function drawMiss(t){t=MTABS.some(x=>x[0]===t)?t:mTab;mTab=t;tabs(MTABS,t,drawMiss);
 const warn=`<div class="pw-warn"><b>📵</b><span>No subas fotos de personas ni de tu cara: solo del lugar, la comida o tu dibujo. Las fotos solo las ven tú y el equipo de Honduras Secreta.</span></div>`;
 if(guest){$('pwBody').innerHTML=warn+'<p class="pw-note">Crea tu cuenta para cumplir misiones y ganar tokens.</p><button class="pw-big b" type="button" id="pwAcc">Crear mi cuenta</button>';$('pwAcc').onclick=needAcc;return}
 if(t==='ref')return drawRef();
 try{MS=await rpc('missions_today')}catch(e){$('pwBody').innerHTML='<p class="pw-note">No se pudieron cargar las misiones. Revisa tu conexión.</p>';return}
 mDot();if(pnl!=='miss'||mTab!==t)return;
 const L=MS.filter(m=>m.period===t),hasSoc=L.some(m=>m.kind==='social'),hasPh=L.some(m=>m.kind==='photo'),hasUp=hasPh||hasSoc;
 const row=m=>{const ti=EN()&&m.title_en?m.title_en:m.title,d=EN()&&m.descr_en?m.descr_en:m.descr,up=m.kind==='photo'||m.kind==='social',pct=Math.min(100,Math.round(m.progress/m.target*100));let btn='';
  if(m.kind==='trivia'&&m.status)btn=`<span class="pw-st ok">${(m.note||'').startsWith('ok')?'✓ ¡Correcta!':'✓ Respondida'}</span>`;
  else if(m.status==='done'||m.status==='approved')btn=`<span class="pw-st ok">✓ Cobrada</span>`;
  else if(m.status==='pending')btn=`<span class="pw-st pending">⏳ En revisión</span>`;
  else if(up)btn=`${m.kind==='social'?`<button class="pw-mbtn ghost" data-open="${m.id}" type="button">Abrir</button>`:''}<button class="pw-mbtn" data-ph="${m.id}" type="button">${m.status==='rejected'?'📸 Otra foto':m.kind==='social'?'📸 Captura':'📸 Subir foto'}</button>`;
  else if(m.kind==='trivia')btn=`<button class="pw-mbtn go" data-tv="1" type="button">Responder</button>`;
  else if(m.kind==='ref')btn=`<button class="pw-mbtn go" data-rf="1" type="button">Invitar</button>`;
  else if(claimable(m))btn=`<button class="pw-mbtn go" data-cl="${m.id}" type="button">${m.kind==='chest'?'¡Abrir cofre!':'¡Cobrar!'}</button>`;
  else btn=`<button class="pw-mbtn ghost" data-go="${m.kind}" type="button">Ir</button>`;
  const bar=!up&&m.kind!=='trivia'&&m.kind!=='ref'&&m.target>1&&!m.status;
  return `<div class="pw-m${m.kind==='chest'?' chest':''}${claimable(m)?' ready':''}"><span class="mi">${esc(m.icon||'⭐')}</span><div class="mt"><b class="notr">${esc(ti)}</b><span class="notr">${esc(d||'')}</span>${m.status==='rejected'?`<span class="pw-st no" style="display:inline-block;margin-top:4px">Rechazada${m.note?': <span class="notr">'+esc(m.note)+'</span>':''}</span>`:''}${bar?`<div class="pb"><i style="width:${pct}%"></i></div><span>${m.progress} / ${m.target}</span>`:''}${m.kind==='ref'&&m.progress?`<span>${m.progress} 🤝</span>`:''}</div>
   <div class="mb"><span class="rew"><img src="img/coin.png" alt="">+${m.points}</span>${m.tickets?`<span class="rew tk">🎟️ +${m.tickets}</span>`:''}${btn}</div></div>`};
 const done=L.filter(m=>m.status&&m.status!=='rejected').length;
 const head=t==='daily'?'☀️ Misiones de hoy':t==='weekly'?'📆 Misiones de la semana':'⭐ Misiones especiales';
 $('pwBody').innerHTML=(hasSoc?`<div class="pw-warn kid"><b>👨‍👩‍👧</b><span>Pide permiso a un adulto; las redes sociales son para mayores de 13 años. En la captura no deben verse caras ni datos personales.</span></div>`:'')+(hasPh?warn:'')+
  `<div class="pw-sec">${head} <small>${t==='once'?'una vez por cuenta':'se renueva en '+resetIn(t)}</small></div>
  <div class="pw-mprog"><div class="pb"><i style="width:${L.length?Math.round(done/L.length*100):0}%"></i></div><span>${done} / ${L.length}</span></div>
  <div class="pw-ms">${L.map(row).join('')||'<p class="pw-note">No hay misiones aquí por ahora.</p>'}</div>
  ${hasUp?`<p class="pw-note" style="margin-top:12px">Las fotos y capturas las revisa el equipo y, si cumplen, se suman tus tokens. Máximo ${H.SET.mission_photo_day||5} al día.</p>`:''}`;
 const B=$('pwBody');
 B.querySelectorAll('[data-cl]').forEach(b=>b.onclick=async()=>{b.disabled=true;const m=MS.find(x=>x.id===b.dataset.cl)||{};
  try{const d=await rpc('mission_claim',{mid:b.dataset.cl,ctx:m.kind==='install'&&standalone()?'standalone':null});if(m.kind==='chest'){b.closest('.pw-m').classList.add('open');snd('s_sparkle',.8)}gotMission(d,b);H.track('mission_claim',b.dataset.cl);setTimeout(()=>drawMiss(mTab),m.kind==='chest'?900:0)}catch(e){H.toast(ERR(e));b.disabled=false}});
 B.querySelectorAll('[data-go]').forEach(b=>b.onclick=()=>{const k=b.dataset.go;
  if(k==='episode'||k==='minutes'){close();setTimeout(()=>{location.hash='episodios'},350)}
  else if(k==='stamp'){close();setTimeout(()=>{location.hash='puntos';setTimeout(()=>$('pass')&&$('pass').scrollIntoView({behavior:'smooth'}),400)},350)}
  else if(k==='box')panel('box');else if(k==='push')panel('push');
  else if(k==='profile'){close();setTimeout(()=>H.openAcc(),450)}
  else if(k==='install')H.toast(isIOS?'En Safari toca Compartir → "Agregar a inicio" y abre la app desde ahí':'Abre el menú del navegador → "Instalar app" o "Agregar a pantalla de inicio" y ábrela desde ahí',6000);
  else if(k==='chest')H.toast('Completa las otras misiones de hoy para abrir el cofre 🧰');
  else{closePanel();tip('¡Cuida a Colmillín con los botones de abajo!')}});
 B.querySelectorAll('[data-open]').forEach(b=>b.onclick=()=>{const m=MS.find(x=>x.id===b.dataset.open)||{};const u=m.url||H.SET.youtube||H.SET.instagram||H.SET.tiktok||H.SET.facebook;if(!u)return;window.open(u,'_blank','noopener');H.track('mission_open',m.id)});
 B.querySelectorAll('[data-tv]').forEach(b=>b.onclick=trivia);
 B.querySelectorAll('[data-rf]').forEach(b=>b.onclick=()=>drawMiss('ref'));
 B.querySelectorAll('[data-ph]').forEach(b=>b.onclick=()=>pickPhoto(b.dataset.ph))}
/* selector de fotos fijo fuera de la lista: en iPhone, al volver de la galería la app se refresca y si el campo estaba dentro de la lista se perdía la foto */
let phMid=null,phIn=null;
function pickPhoto(mid){phMid=mid;if(!phIn){phIn=document.createElement('input');phIn.type='file';phIn.accept='image/*';phIn.setAttribute('aria-hidden','true');phIn.tabIndex=-1;
  phIn.style.cssText='position:fixed;left:-9999px;top:0;width:1px;height:1px;opacity:0;pointer-events:none';document.body.appendChild(phIn);
  const go=()=>{const f=phIn.files&&phIn.files[0];if(f&&phMid){const m=phMid;phMid=null;photo(m,f)}};phIn.addEventListener('change',go);phIn.addEventListener('input',go)}
 phIn.value='';phIn.click()}
/* pregunta del día */
async function trivia(){let q;try{q=await rpc('trivia_today')}catch(e){H.toast(ERR(e));return}if(!q)return;const rv=$('pwRev'),o=(EN()&&q.opts_en)||q.opts;
 const card=res=>`<div class="pw-card pw-tv" style="--r:var(--b)"><span class="rk">❓ Pregunta del día</span><h3 class="notr" style="font-size:19px">${esc(EN()&&q.q_en?q.q_en:q.q)}</h3>
  <div class="pw-tvo">${o.map((x,k)=>`<button type="button" class="notr ${res?(k===res.ans?'ok':k===res.pick?'no':''):''}" data-k="${k}" ${res?'disabled':''}>${esc(x)}</button>`).join('')}</div>
  ${res?`<p class="pw-tvr">${res.correct?'¡Correcto! 🎉':'¡Casi! La respuesta era otra.'}</p><p class="pw-note notr">${esc((EN()&&res.fact_en)||res.fact||'')}</p>`:'<p class="pw-note">Tienes un solo intento. ¡Piénsalo bien!</p>'}
  <div class="pw-bbtn"><button class="pw-big b" id="pwNo" type="button">${res?'Listo':'Cancelar'}</button></div></div>`;
 rv.innerHTML=card(q.answered?q:null);rv.classList.add('on');$('pwNo').onclick=()=>{rv.classList.remove('on');drawMiss(mTab)};
 rv.querySelectorAll('[data-k]').forEach(b=>b.onclick=async()=>{rv.querySelectorAll('[data-k]').forEach(x=>x.disabled=true);const ch=+b.dataset.k;
  try{const d=await rpc('trivia_answer',{choice:ch});rv.innerHTML=card(Object.assign({pick:ch},d));$('pwNo').onclick=()=>{rv.classList.remove('on');drawMiss(mTab)};
   if(d.correct){gotMission(d,rv.querySelector('.ok'));pose('happy',1600);say(pick('tvOk'),2800)}else{snd('s_grumpy',.4);setTimeout(()=>say(pick('tvNo'),2800),350)}H.track('trivia',d.correct?'ok':'no')}
  catch(e){H.toast(ERR(e));rv.classList.remove('on')}})}
/* invitar amigos */
async function drawRef(){if(window.HSCacao)return HSCacao.invite($('pwBody'));let r;try{r=await rpc('ref_my')}catch(e){$('pwBody').innerHTML='<p class="pw-note">No se pudo cargar tu código. Revisa tu conexión.</p>';return}if(pnl!=='miss'||mTab!=='ref')return;
 const link=`https://hondurassecreta.online/?ref=${r.code}`;
 $('pwBody').innerHTML=`<div class="pw-ref"><span class="rk">Tu código de amigo</span><b class="notr" id="pwRefC">${esc(r.code)}</b>
  <p class="pw-note notr">${EN()?`When your friend creates an account with your code, you get ${r.coins} tokens and your friend gets ${r.coins_friend}.`:`Cuando tu amigo crea su cuenta con tu código, tú ganas ${r.coins} tokens y tu amigo ${r.coins_friend}.`}</p>
  <div class="pw-bbtn"><button class="pw-big g" id="pwRefS" type="button">📤 Compartir</button><button class="pw-big b" id="pwRefK" type="button">📋 Copiar enlace</button></div>
  <p class="pw-note notr">${EN()?`Friends invited: ${r.count} · this month ${r.month} of ${r.max_month}`:`Amigos invitados: ${r.count} · este mes ${r.month} de ${r.max_month}`}</p></div>
  ${r.can_use?`<div class="pw-sec">¿Te invitó alguien? <small>solo en cuentas nuevas</small></div><form class="pw-refin" id="pwRefF"><input id="pwRefI" maxlength="6" autocomplete="off" placeholder="Código" aria-label="Código de tu amigo"><button class="pw-mbtn go">Usar</button></form>`:''}
  <div class="pw-warn"><b>👨‍👩‍👧</b><span class="notr">${EN()?`Only invite people you know, with an adult's permission. Up to ${r.max_total} friends.`:`Invita solo a personas que conoces, con permiso de un adulto. Máximo ${r.max_total} amigos.`}</span></div>`;
 const share=EN()?`Play with Colmillín in the Honduras Secreta app! Use my code ${r.code}: ${link}`:`¡Juega con Colmillín en la app de Honduras Secreta! Usa mi código ${r.code}: ${link}`;
 $('pwRefS').onclick=async()=>{H.track('ref_share');if(navigator.share){try{await navigator.share({text:share})}catch(e){}}else{try{await navigator.clipboard.writeText(share);H.toast('¡Enlace copiado!')}catch(e){}}};
 $('pwRefK').onclick=async()=>{try{await navigator.clipboard.writeText(link);H.toast('¡Enlace copiado!')}catch(e){H.toast(link,5000)}};
 if($('pwRefF'))$('pwRefF').onsubmit=async e=>{e.preventDefault();const c=$('pwRefI').value.trim().toUpperCase();if(!/^[A-Z2-9]{6}$/.test(c)){H.toast('El código tiene 6 letras o números');return}await refUse(c,true);drawRef()}}
const REFERR=m=>{m=String(m&&m.message||m||'');return /no existe/.test(m)?'Ese código no existe':/propio/.test(m)?'No puedes usar tu propio código':/Ya usaste/.test(m)?'Ya usaste un código de amigo':/cuentas nuevas/.test(m)?'El código es solo para cuentas nuevas':/confirma tu correo/.test(m)?'Primero confirma tu correo':/no es válido|ya entró/.test(m)?'Ese código no es válido para tu cuenta':'No se pudo usar el código'};
let refBusy=false;
const refEv=x=>{try{document.dispatchEvent(new CustomEvent('hs-ref',{detail:x}))}catch(e){}};
async function refUse(c,loud){if(refBusy)return false;refBusy=true;try{const d=await rpc('ref_redeem',{code:c,dev:(window.HSCacao&&HSCacao.dev())||null});H.ls.set('ref_code',null);if(d.added||d.fichas_added){if(d.added)H.setPts(d.points);H.play('fanfare');H.confetti();H.toast(EN()?`Welcome from your friend! +${d.fichas_added||d.added} tokens`:`¡Bienvenida de tu amigo! +${d.fichas_added||d.added} tokens`,1)}refEv({ok:true,d});return true}
 catch(e){const m=String(e&&e.message||e);const keep=/confirma tu correo|sesión/.test(m);if(!keep)H.ls.set('ref_code',null);refEv({ok:false,keep,err:m});if(loud)H.toast(REFERR(e));return false}finally{refBusy=false}}
try{const rc=new URLSearchParams(location.search).get('ref');if(rc&&/^[A-Za-z2-9]{6}$/.test(rc))H.ls.set('ref_code',rc.toUpperCase())}catch(e){}
/* antes de canjear solo, se pregunta si la cuenta todavía puede usar un código (así una cuenta vieja o el propio enlace no dan error) */
async function refAuto(){const c=H.ls.get('ref_code',null);if(!c||!H.user||refBusy)return;
 try{const m=await rpc('ref_my');if(!m.can_use||m.code===c){H.ls.set('ref_code',null);refEv({ok:false,keep:false,err:m.code===c?'propio':'no puede'});return}}catch(e){}
 refUse(c,false)}
setTimeout(refAuto,1500);
async function shrink(file){const url=URL.createObjectURL(file);try{const im=await new Promise((ok,ko)=>{const i=new Image();i.onload=()=>ok(i);i.onerror=ko;i.src=url});
 const s=Math.min(1,1280/Math.max(im.naturalWidth,im.naturalHeight)),c=document.createElement('canvas');c.width=Math.round(im.naturalWidth*s);c.height=Math.round(im.naturalHeight*s);c.getContext('2d').drawImage(im,0,0,c.width,c.height);
 for(const q of [.82,.7,.55]){const b=await new Promise(ok=>c.toBlob(ok,'image/jpeg',q));if(b&&b.size<1.9e6)return {b,u:c.toDataURL('image/jpeg',.5)}}throw new Error('grande')}finally{URL.revokeObjectURL(url)}}
async function photo(mid,file){if(!/^image\//.test(file.type)&&!/\.(jpe?g|png|heic|heif|webp)$/i.test(file.name||'')){H.toast('Elige una foto');return}if(!H.user){H.toast('Inicia sesión para enviar fotos');return}if(file.size>25e6){H.toast('La foto es muy pesada');return}
 H.toast('Preparando tu foto…',1500);let r;try{r=await shrink(file)}catch(e){H.toast('No pude leer esa foto. Prueba con otra');return}
 const m=MS.find(x=>x.id===mid)||{};const rv=$('pwRev');
 rv.innerHTML=`<div class="pw-card" style="--r:var(--c)"><span class="rk">Revisa tu foto</span><div class="im" style="height:auto"><img src="${r.u}" alt="" style="max-height:190px;border-radius:14px"></div><h3 class="notr" style="font-size:19px">${esc(EN()&&m.title_en?m.title_en:m.title||'')}</h3>
  <div class="pw-warn" style="text-align:left"><b>📵</b><span>${m.kind==='social'?'¿Seguro que en la captura no salen caras ni datos personales (teléfono, correo, dirección)?':'¿Seguro que no salen personas ni caras? Solo el lugar, la comida o tu dibujo.'}</span></div><div class="pw-bbtn"><button class="pw-big b" id="pwNo" type="button">Cancelar</button><button class="pw-big g" id="pwYes" type="button">Enviar</button></div></div>`;
 rv.classList.add('on');$('pwNo').onclick=()=>rv.classList.remove('on');
 $('pwYes').onclick=async()=>{$('pwYes').disabled=true;const path=`${H.user.id}/${hnDay()}_${mid}.jpg`;
  try{const {error}=await H.SB.storage.from('misiones').upload(path,r.b,{contentType:'image/jpeg',upsert:true});if(error)throw error;
   await rpc('mission_submit',{mid,path});rv.classList.remove('on');H.play('coin');H.toast('¡Enviada! El equipo la revisará pronto');H.track('mission_photo',mid);drawMiss(mTab)}
  catch(e){$('pwYes').disabled=false;H.toast(ERR(e))}}}

/* caja misteriosa */
function odds(){let o={comun:70,raro:22,epico:7,legendario:1};try{o=Object.assign(o,JSON.parse(H.SET.box_odds||'{}'))}catch(e){}const t=Object.values(o).reduce((a,b)=>a+(+b||0),0)||100;return Object.fromEntries(Object.entries(o).map(([k,v])=>[k,Math.round((+v||0)/t*1000)/10]))}
const boxCost=()=>parseInt(H.SET.box_cost||'40',10)||40;
function drawBox(){tabs([],'',()=>{});const o=odds(),c=boxCost(),b=H.bal(),left=P?P.boxes_left:0;
 $('pwBody').innerHTML=`<div class="pw-boxw"><div class="pw-box idle" id="pwBox"><span class="rays"></span><img src="${IMG}box.webp" alt="Caja misteriosa"></div>
  <p class="pw-note" style="margin:0 0 4px">Sale un objeto para Colmillín o, a veces, un boleto dorado. Si ya tenías el objeto, se convierte en tokens.</p>
  <div class="pw-odds">${Object.keys(RAR).map(k=>`<div class="r-${k}">${RAR[k]}<b>${o[k]}%</b></div>`).join('')}</div>
  <div class="pw-gold notr">🎟️ ${EN()?'<b>Golden ticket</b>: goes straight into the Roatán draw':'<b>Boleto dorado</b>: entra directo al sorteo de Roatán'}</div>
  <div class="pw-bbtn">${P&&P.free_box?`<button class="pw-big g" id="pwFree" type="button">🎁 Abrir gratis</button>`:''}<button class="pw-big" id="pwOpen" type="button" ${guest?'':left<=0?'disabled':''}>Abrir · <img src="img/coin.png" alt="">${c}</button></div>
  <p class="pw-note" style="margin-top:10px">${guest?'Crea tu cuenta para abrir cajas.':`Te quedan ${left} ${left===1?'caja':'cajas'} hoy.`} ${'Con una racha de '+(H.SET.box_free_streak||3)+' días cuidándolo, tienes una caja gratis cada día.'}<br>Las cajas se abren solo con tokens ganados gratis jugando, nunca con dinero.</p></div>`;
 const go=async free=>{if(guest)return needAcc();if(!free&&b<c){H.toast(`Te faltan ${c-b} tokens. Gánalos viendo episodios ▶ y con misiones 📋`);return}openBox(free)};
 $('pwOpen').onclick=()=>go(false);if($('pwFree'))$('pwFree').onclick=()=>go(true)}
async function openBox(free){const bx=$('pwBox');bx.classList.remove('idle');bx.classList.add('shaking');$('pwBody').querySelectorAll('button').forEach(b=>b.disabled=true);
 const dr=sx('box_drumroll');let k=0;const roll=setInterval(()=>{if(!dr)beep(300+k*25,.05,'square',.035);buzz(6);k++},110);const t0=now();let d=null,err=null;
 try{d=await rpc('pet_box',{free:!!free})}catch(e){err=e}
 await new Promise(r=>setTimeout(r,Math.max(0,1700-(now()-t0))));clearInterval(roll);
 if(err){bx.classList.remove('shaking');bx.classList.add('idle');H.toast(ERR(err));drawBox();return}
 H.track('pet_box',d.prize&&d.prize.id);
 /* 🎟️ Boleto dorado (rareza aparte, la decide el servidor): celebración grande y directo al sorteo de Roatán */
 if(d.golden){bx.classList.remove('shaking');bx.classList.add('boom');snd('s_chest',.9);buzz([30,40,60]);apply(d);setTimeout(()=>{if(window.HSBol)HSBol.celebrate(d.golden);else H.toast('🎟️ ¡Boleto dorado! '+d.golden.num);drawBox()},420);return}
 if(!reduce&&await boxVideo(d,bx))return;
 bx.classList.remove('shaking');bx.classList.add('boom');snd('s_chest',.9);buzz([30,40,60]);
 setTimeout(()=>{apply(d);reveal(d)},420)}
/* video de apertura según la rareza; la tapa se abre a los 3 s y el premio sale a los 3,5 s. Si falla, queda la animación CSS */
function boxVideo(d,bx){return new Promise(ok=>{const r=(d.prize&&d.prize.rarity)||'comun',w=document.createElement('div');w.className='pw-boxv';
 w.innerHTML=`<video muted playsinline webkit-playsinline preload="auto" poster="${IMG}extra/box_open_poster.webp" src="${IMG}extra/box_open_${r}.mp4"></video>`;
 const v=w.querySelector('video');let lid=false,done=false,started=false;
 const fin=()=>{if(done)return;done=true;bx.classList.remove('shaking');apply(d);reveal(d);buzz([30,40,60]);setTimeout(()=>{w.classList.add('out');setTimeout(()=>w.remove(),700)},900)};
 const fail=()=>{if(started)return fin();w.remove();ok(false)};
 v.addEventListener('timeupdate',()=>{if(!lid&&v.currentTime>=3){lid=true;sx('box_open')||snd('s_chest',.9);buzz(30)}if(v.currentTime>=3.5)fin()});
 v.addEventListener('ended',fin);v.addEventListener('error',fail);
 setTimeout(()=>{if(!started)fail()},2500);setTimeout(()=>{if(!done)fin()},7000);
 elRoot.appendChild(w);v.play().then(()=>{started=true;w.classList.add('on');ok(true)}).catch(fail)})}
function reveal(d){const p=d.prize,i=IT(p.id)||p,rv=$('pwRev'),wearable=SLOTS.includes(p.kind);
 rv.innerHTML=`<div class="pw-card r-${p.rarity}"><span class="rays"></span><span class="rk">${RAR[p.rarity]}</span><div class="im">${itImg(Object.assign({},i,{img:p.img,kind:p.kind}))}</div><h3>${esc(EN()&&p.name_en?p.name_en:p.name)}</h3>
  <p>${d.dup?`¡Repetido! Se convirtió en +${d.coins} tokens`:p.kind==='food'?'¡A la despensa de Colmillín!':'¡Nuevo para Colmillín!'}</p>
  <div class="pw-bbtn">${wearable&&!d.dup?`<button class="pw-big g" id="pwPut" type="button">Ponérselo</button>`:''}<button class="pw-big b" id="pwOk" type="button">¡Genial!</button></div></div>`;
 rv.classList.add('on');H.confetti();sx(d.dup?'coins_burst':'reveal_'+(p.rarity||'comun'));if(p.rarity==='legendario'||p.rarity==='epico'){H.play('fanfare');setTimeout(H.confetti,700)}if(d.dup)coinFly(d.coins);
 $('pwOk').onclick=()=>{rv.classList.remove('on');drawBox()};if($('pwPut'))$('pwPut').onclick=()=>{rv.classList.remove('on');closePanel();wear(p.kind,p.id)}}

/* calendario de 7 días */
function rewards(){return String(H.SET.login_rewards||'1,1,2,2,3,3,8').split(',').map(x=>parseInt(x,10)||1).slice(0,7)}
function drawCal(got){tabs([],'',()=>{});const r=rewards(),idx=P&&P.login_idx>=0?P.login_idx:-1;
 $('pwBody').innerHTML=`<p class="pw-note">Entra cada día a ver a Colmillín y recibe un premio. Si faltas un día, el calendario vuelve a empezar.</p>
  <div class="pw-cal">${r.map((v,k)=>`<div class="${k<idx?'got':k===idx?'got now':''} ${k===6?'big':''}">Día ${k+1}<img src="img/coin.png" alt=""><b>+${v}</b></div>`).join('')}</div>
  ${got?`<p style="text-align:center;font-weight:900;font-size:18px;margin:4px 0 14px">¡Hoy ganaste +${got} tokens!</p>`:guest?'<p class="pw-note">Crea tu cuenta para recibir los premios diarios.</p>':'<p class="pw-note">Ya recibiste el premio de hoy. ¡Vuelve mañana!</p>'}
  <div class="pw-sec">🔥 Racha de cuidados: ${P?P.streak||0:0} ${P&&P.streak===1?'día':'días'}</div>
  <p class="pw-note">Cuídalo cada día: desde 3 días seguidos ganas +1 token extra al día y una caja misteriosa gratis; desde 7 días, +2.</p>
  <button class="pw-big b" type="button" id="pwCalOk">¡Listo!</button>`;$('pwCalOk').onclick=closePanel}

/* avisos push */
const VAPID=H.VAPID;
const isIOS=/iPhone|iPad|iPod/.test(navigator.userAgent)||(/Macintosh/.test(navigator.userAgent)&&navigator.maxTouchPoints>1);
const standalone=()=>matchMedia('(display-mode: standalone)').matches||navigator.standalone===true;
async function pushSub(){try{const r=await navigator.serviceWorker.getRegistration();return r?await r.pushManager.getSubscription():null}catch(e){return null}}
async function drawPush(){tabs([],'',()=>{});const ok='serviceWorker' in navigator&&'PushManager' in window&&'Notification' in window;const sub=ok?await pushSub():null;const on=!!sub&&Notification.permission==='granted';
 $('pwBody').innerHTML=`<p class="pw-note">Colmillín te avisará cuando tenga hambre, necesite un baño o tenga una caja lista. Máximo ${H.SET.push_max_day||2} avisos al día, nunca de noche.</p>
  ${!ok?(isIOS&&!standalone()?`<div class="pw-warn"><b>📲</b><span>En iPhone los avisos funcionan solo con la app instalada: toca Compartir → "Agregar a inicio", abre la app desde tu pantalla de inicio y vuelve aquí.</span></div>`:`<div class="pw-warn"><b>🔕</b><span>Este navegador no permite avisos.</span></div>`):
  guest?'<p class="pw-note">Crea tu cuenta para recibir avisos de Colmillín.</p><button class="pw-big b" type="button" id="pwAcc">Crear mi cuenta</button>':
  Notification.permission==='denied'?`<div class="pw-warn"><b>🔕</b><span>Los avisos están bloqueados. Actívalos en los ajustes del teléfono para esta app.</span></div>`:
  `<button class="pw-big ${on?'b':'g'}" type="button" id="pwPush">${on?'🔕 Apagar avisos':'🔔 Activar avisos'}</button>`}`;
 if($('pwAcc'))$('pwAcc').onclick=needAcc;
 if($('pwPush'))$('pwPush').onclick=async()=>{const b=$('pwPush');b.disabled=true;
  try{if(on){await H.SB.rpc('push_unsubscribe',{ep:sub.endpoint});await sub.unsubscribe();H.toast('Avisos apagados');H.track('push_off')}
   else{const perm=await Notification.requestPermission();if(perm!=='granted'){H.toast('No diste permiso para los avisos');drawPush();return}
    const reg=await navigator.serviceWorker.ready;const key=Uint8Array.from(atob(VAPID.replace(/-/g,'+').replace(/_/g,'/')),c=>c.charCodeAt(0));
    const s=await reg.pushManager.subscribe({userVisibleOnly:true,applicationServerKey:key});const {error}=await H.SB.rpc('push_subscribe',{sub:s.toJSON(),lg:EN()?'en':'es'});if(error)throw error;
    H.toast('¡Listo! Colmillín te avisará 🔔');H.play('coin');H.track('push_on')}}
  catch(e){H.toast('No se pudieron activar los avisos en este teléfono')}drawPush()}}

/* ---------- abrir / cerrar ---------- */
async function open(){if(opened)return;if(!elRoot){await cssReady;build()}
 guest=!H.user;if(guest&&(!P||!P._g))loadGuest();
 if(!guest&&(!P||P._g)){const c=H.ls.get('pet_cache',null);loadGuest();P._g=null;P.streak=0;P.outfit={hat:'explorer',room:'arbol'};if(c){P.stats=c.s;P.t0=c.t;P.asleep=c.a}}
 preload(['base','talk','happy','sleep']);setTimeout(()=>preload(SPR),1200);anLoad().then(()=>{if(opened&&!busyAnim&&!talking)pose(idlePose())});
 drawAll();elRoot.classList.add('on');document.body.classList.add('petOn');opened=true;H.closeAll();
 window.HSAtras&&HSAtras.pon();
 H.track('pet_open');life();ITEMSload();sx('room_open');setTimeout(sfxPre,1500);setTimeout(ambOn,600);setTimeout(()=>{if(opened&&Math.random()<.5)sx('flirty_whistle')},2600);
 setTimeout(()=>{if(!opened)return;pose('wave',1800);anim('hop');snd('s_squawk',.5);const hr=new Date().getHours(),gk=hr>=5&&hr<12?'greetMorning':hr>=12&&hr<19?'greetAfternoon':'greetNight';say(pick(!EN()&&PHX[gk]&&Math.random()<.6?gk:'hola'),2600)},450);
 if(P.asleep)setTimeout(zzz,800);
 if(!guest){setTimeout(mDotRefresh,900);try{const d=await rpc('pet_open');apply(d);if(d.login_reward>0){setTimeout(()=>{panel('cal');drawCal(d.login_reward);coinFly(d.login_reward)},1600)}}catch(e){}}
 else if(!H.ls.get('pet_gwelcome',0)){H.ls.set('pet_gwelcome',1);setTimeout(()=>H.toast('Crea tu cuenta para ganar tokens y premios diarios'),3200)}}
/* «atrás» del teléfono (js/atras.js): cierra lo último dentro del cuarto y, si no hay nada abierto, el cuarto */
function atras(){const on=k=>{const e=$(k);return !!e&&e.classList.contains('on')},vh=$('pwVh');if(elRoot.querySelector('.pw-boxv'))return;if(on('pwRev')){$('pwRev').classList.remove('on');if(pnl==='miss')drawMiss(mTab);return}if(vh&&!vh.hidden){vh.hidden=true;return}
 if(on('pwPanel'))return closePanel();if(vS){vS.end();talkUI(false);return}if(rec)return stopRec();if(on('pwTalk')){endAI();return talkUI(false)}if(on('pwTray'))return tray(false);if(bathing)return bathEnd(false);if(game){game.alive=false;game.b.remove();game.sc.remove();game=null;return}close()}
function close(){if(!opened)return;
 opened=false;endAI();if(rec)stopRec();if(game){game.alive=false;game.b.remove();game.sc.remove();game=null}if(bathing)bathEnd(false);
 tray(false);talkUI(false);closePanel();$('pwRev').classList.remove('on');saveGuest();cache();
 elRoot.classList.remove('on');document.body.classList.remove('petOn');clearInterval(lifeT);anStop();ambOff();clearTimeout(blinkT);H.drawPts();badge();
 if(location.hash==='#colmillin')history.replaceState(history.state,'','#turismo')}
const cssReady=new Promise(ok=>{if(document.querySelector('link[href*="mascota.css"]'))return ok();const l=document.createElement('link');l.rel='stylesheet';l.href='css/mascota.css?v=8';l.onload=ok;l.onerror=ok;document.head.appendChild(l)});
let itemsLoaded=false;
async function ITEMSload(){if(itemsLoaded||!H.SB)return;try{const {data}=await H.SB.from('pet_items').select('id,kind,name,name_en,img,cost,rarity,in_shop,in_box,effect,sort,active').order('sort');if(data&&data.length){ITEMS=data;itemsLoaded=true;if(opened)drawAll()}}catch(e){}}
/* aviso en el botón de la app cuando le falta algo */
function badge(){const c=H.ls.get('pet_cache',null);let need='';if(c){const h=(now()-c.t)/3600000,s=c.s;
  if(s.hunger-4*h<35&&!c.a)need='🍽️';else if(s.clean-2.5*h<30)need='🛁';else if(s.fun-3*h<30&&!c.a)need='💛'}
 document.querySelectorAll('[data-pet-need]').forEach(e=>{e.textContent=need?(e.dataset.petNeed==='txt'?(need==='🍽️'?'¡Tiene hambre!':need==='🛁'?'¡Necesita un baño!':'¡Te extraña!'):need):'';e.hidden=!need})}
badge();setInterval(badge,60000);
window.HSPet={open,close,atras,badge,panel:(k,t)=>panel(k,t),_pose:(n)=>pose(n),_an:()=>({cur:AN.cur&&AN.cur.n,set:AN.set,lite:LITE,live:Object.keys(AN.img).filter(k=>AN.img[k].ready),mb:Math.round(Object.keys(AN.img).filter(k=>AN.img[k].ready).reduce((t,k)=>{const i=AN.img[k].src;return t+(i.width||i.naturalWidth)*(i.height||i.naturalHeight)*4},0)/1e6)}),_play:n=>{anSheet(n);return anPlay(n,{next:{n:'idle',o:{loop:1}}})},onAuth(){const g=!H.user;if(g!==guest){P=null;guest=g}if(opened){if(guest)loadGuest();else{if(!P){loadGuest();P._g=null}refresh();mDotRefresh()}drawAll()}if(!g)refAuto()}};
addEventListener('hashchange',()=>{if(location.hash==='#colmillin')open()});
})();
