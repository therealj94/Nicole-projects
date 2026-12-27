/* Honduras Secreta · Tokens y cacao de Mi Colmillín.
   "¡Cruzá, Colmillín!" (juego de cruzar Honduras casilla por casilla), Modo Reto de los otros juegos, premios de la app (tokens),
   premios de verdad (cacao, con permiso de un adulto), cambio de tokens por cacao, metas, logros, rankings e "Invita amigos".
   Solo hay dos saldos: TOKENS (para jugar y para tu Colmillín) y CACAO (para premios de verdad). Tokens → cacao en una sola dirección.
   Nada se compra con dinero. TODO el azar, los saldos y las metas los decide el servidor
   (supabase/15_cacao.sql, 16_referidos.sql, 17_referidos_boletos.sql y 18_tokens_cacao.sql). Este archivo solo dibuja. */
(()=>{
if(window.HSCacao)return;
const $=id=>document.getElementById(id);
const H=()=>window.HS;const G=()=>window.HSGames;
const EN=()=>H()&&H().LANG==='en';
const T=(es,en)=>EN()?en:es;
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
const IMG='img/cacao/',P='img/pet/';
const FI=`<img class="cc-i" src="img/coin.png" alt="">`,CA=`<img class="cc-i" src="${IMG}cacao.webp" alt="">`;
const logged=()=>!!(H()&&H().user);
const SB=()=>H().SB;
/* sin cuenta: ¡Cruzá! en modo demostración (tokens de práctica, sin premios). Solo cambia las llamadas cruza_* por un sorteo local. */
let DEMO=null;
async function rpc(fn,args){if(DEMO&&!logged()&&/^cruza_/.test(fn))return demoRpc(fn,args||{});const {data,error}=await SB().rpc(fn,args||{});if(error)throw error;return data}
function demoNag(){setTimeout(()=>toast(T('Partida de práctica: crea tu cuenta para ganar tokens y cacao de verdad','Practice game: create your account to win real tokens and cacao'),1),1800)}
function demoRpc(fn,a){const lv=(ST&&ST.lv)||{};
 if(fn==='cruza_start'){const L=lv[a.lvl];if(!L)throw new Error('Nivel no válido');if(DEMO.f<a.bet)throw new Error('No tienes tokens suficientes');
  const p=(L.reach[0]||50)/100,u=Math.max(1e-9,Math.random()),crash=Math.min(L.n,Math.floor(Math.log(u)/Math.log(p)));DEMO.f-=a.bet;
  DEMO.run={lvl:a.lvl,bet:a.bet,n:L.n,mult:L.mult,crash,step:0};return {run:'demo',lvl:a.lvl,bet:a.bet,n:L.n,mult:L.mult,fichas:DEMO.f}}
 const r=DEMO.run;if(!r)throw new Error('Partida no válida');
 const pay=k=>{const m=r.mult[k-1]||1,p=Math.floor(r.bet*m);DEMO.f+=p;DEMO.run=null;demoNag();return {payout:p,mult:m,granos:0,cacao_won:0,granos_left:0,streak:0,step:k,crash:r.crash,n:r.n,record:false,fichas:DEMO.f,cacao:0,rewards:[]}};
 if(fn==='cruza_step'){const k=a.k;if(k!==r.step+1)throw new Error('Paso no válido');
  if(k>r.crash){DEMO.run=null;demoNag();return {safe:false,step:k,crash:r.crash,n:r.n,lost:r.bet,fichas:DEMO.f,rewards:[]}}
  r.step=k;if(k>=r.n)return Object.assign(pay(k),{safe:true,done:true});return {safe:true,step:k,mult:r.mult[k-1],can:Math.floor(r.bet*r.mult[k-1])}}
 if(fn==='cruza_cash'){if(!r.step)throw new Error('Paso no válido');return pay(r.step)}
 throw new Error('No disponible en la demostración')}
const errTxt=e=>{const m=String(e&&e.message||e||'');const M=[[/sesión/,'Necesitas iniciar sesión','You need to sign in'],[/(fichas|tokens|monedas|puntos) suficientes/,'No tienes tokens suficientes','Not enough tokens'],[/Esta semana solo puedes cambiar (\d+)/,null,null],[/mayor que cero/,'Elige cuántos tokens cambiar','Choose how many tokens to exchange'],[/Cambia de (\d+) en/,null,null],[/Ya no hace falta cambiar/,'Ya no hace falta cambiar: todo son tokens','No need to exchange: everything is tokens now'],[/cambio está cerrado/,'El cambio está cerrado por ahora','Exchange is closed for now'],[/cacao suficiente/,'Todavía no tienes cacao suficiente','Not enough cacao yet'],
 [/Elige entre (\d+) y (\d+)/,null,null],[/despacio/,'Más despacio 🙂','Slow down 🙂'],[/partida abierta/,'Ya tienes una partida abierta','You already have an open game'],[/Muchas partidas/,'Muchas partidas seguidas: descansa un minuto','Many games in a row: rest a minute'],
 [/máximo de partidas/,'Llegaste al máximo de partidas de hoy','You reached today\'s game limit'],[/retos de hoy/,'Ya jugaste todos los retos de hoy: vuelve mañana','You played all of today\'s challenges: come back tomorrow'],
 [/premio de hoy/,'Ya recogiste tu premio de hoy','You already got today\'s reward'],[/contraseña/,'Un adulto debe volver a escribir la contraseña','An adult must re-enter the password'],[/agotado/,'Premio agotado por ahora','Prize sold out for now'],
 [/máximo de veces/,'Ya canjeaste este premio el máximo de veces','You already redeemed this prize the maximum times'],[/20 boletos/,'Ya tienes el máximo de 20 boletos','You already have the maximum of 20 tickets'],[/Giveaway ya cerró/,'El Giveaway ya cerró','The Giveaway is closed'],
 [/dirección/,'Escribe la dirección de entrega','Write the delivery address'],[/nombre y el teléfono/,'Escribe el nombre y el teléfono del adulto','Write the adult\'s name and phone'],[/Ya lo tienes/,'Ya lo tienes','You already have it'],
 [/solo puedes cambiar (\d+)/,null,null],[/cerrad/,'Cerrado por ahora','Closed for now']];
 for(const [re,es,en] of M){const k=m.match(re);if(k){if(es)return T(es,en);if(re.source.startsWith('Esta semana'))return T(`Esta semana solo puedes cambiar ${k[1]} cacao más`,`This week you can only get ${k[1]} more cacao`);if(re.source.startsWith('Cambia de'))return T(`Cambia de ${k[1]} en ${k[1]} tokens`,`Exchange in steps of ${k[1]} tokens`);if(re.source.startsWith('Elige'))return T(`Elige entre ${k[1]} y ${k[2]} tokens`,`Choose between ${k[1]} and ${k[2]} tokens`);return T(`Hoy solo puedes cambiar ${k[1]} tokens más`,`Today you can only exchange ${k[1]} more tokens`)}}
 return T('Algo salió mal. Inténtalo otra vez','Something went wrong. Try again')};
const toast=(m,ok)=>{try{H().toast(m,ok)}catch(e){}};
const sx=(k,v)=>{try{G()&&G().sx(k,v)}catch(e){}};
const buzz=p=>{try{navigator.vibrate&&navigator.vibrate(p)}catch(e){}};
const pop=()=>sx('ui_pop',.6);
const fmt=n=>Number(n||0).toLocaleString(EN()?'en-US':'es-HN');
const mx=m=>'×'+Number(m).toFixed(2).replace(/\.?0+$/,'');

/* id local del teléfono (al azar, no es un dato personal): el servidor solo guarda su huella, para detectar cuentas en serie en "Invita amigos" */
function dev(){try{let d=localStorage.getItem('hs_dev');if(!d||!/^[A-Za-z0-9_-]{16,64}$/.test(d)){const a=new Uint8Array(18);crypto.getRandomValues(a);d=btoa(String.fromCharCode(...a)).replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,'');localStorage.setItem('hs_dev',d)}return d}catch(e){return null}}

/* ---------- voz de Colmillín (snd/cacao/manifest.json, bajo demanda) ---------- */
let VZ=null,vz=null,vLast=0;fetch('snd/cacao/manifest.json').then(r=>r.ok?r.json():null).then(m=>VZ=m).catch(()=>{});
const sndOk=()=>H()&&(!H().sndOn||H().sndOn());
function say(k,o){o=o||{};try{if(!VZ||!VZ[k])return;const t=performance.now();if(!o.force&&t-vLast<(o.gap??2600))return;if(o.p!=null&&Math.random()>o.p)return;vLast=t;const l=VZ[k];bubble(EN()?l.en_txt:l.es_txt);
 if(!sndOk())return;if(vz)vz.pause();vz=new Audio(EN()?l.en:l.es);vz.volume=.95;vz.play().catch(()=>{})}catch(e){}}
function bubble(txt){const b=$('ccSay');if(!b)return;b.textContent=txt;b.classList.remove('on');void b.offsetWidth;b.classList.add('on');clearTimeout(bubble.t);bubble.t=setTimeout(()=>b.classList.remove('on'),2800)}

/* ---------- estado ---------- */
let ST=null;
async function load(){if(!logged()){try{ST=await rpc('fichas_state_ref',{dev:null})}catch(e){try{ST=await rpc('fichas_state')}catch(x){}}if(ST)ST.fichas=DEMO?DEMO.f:0;pills();return ST}
 try{ST=await rpc('fichas_state_ref',{dev:dev()});(ST.ref_paid||[]).filter(p=>p.me).forEach(p=>setTimeout(()=>toast(p.cacao?T(`🤝 ¡Premio de amigos! +${p.cacao} cacao`,`🤝 Friends reward! +${p.cacao} cacao`):T('🤝 ¡Desbloqueaste un premio de embajador!','🤝 You unlocked an ambassador reward!'),1),600));
  tkToast(ST.ref_tk_new);
  (ST.weekly_paid||[]).forEach(w=>setTimeout(()=>toast(T(`📆 ¡Meta de la semana! +${w.cacao} cacao`,`📆 Weekly goal! +${w.cacao} cacao`),1),900))}catch(e){console.warn(e)}
 pills();return ST}
function pills(){const s=ST||{};if(logged()&&typeof s.fichas==='number'){try{if(H().bal()!==s.fichas)H().setPts(s.fichas)}catch(e){}}
 const tk=logged()?s.fichas:(H()&&H().bal?H().bal():0);document.querySelectorAll('[data-ccf]').forEach(e=>e.textContent=fmt(e.closest('#ccRoot')&&DEMO?DEMO.f:tk));document.querySelectorAll('[data-ccc]').forEach(e=>e.textContent=fmt(s.cacao));
 const top=document.querySelector('#gmRoot .gm-top');if(top&&!$('ccTopF')&&logged()){const a=document.createElement('button');a.type='button';a.id='ccTopF';a.className='cc-pill';a.innerHTML=`${CA}<b data-ccc>${fmt(s.cacao)}</b>`;a.setAttribute('aria-label',T('Cacao: premios de verdad','Cacao: real prizes'));a.onclick=()=>{pop();shop('real')};
  const c=top.querySelector('.gm-coins');top.insertBefore(a,c)}
 const d=$('ccDot');if(d)d.hidden=!(logged()&&s.daily_ready)}

/* aviso en la app: boleto del Giveaway ganado por referidos */
function tkToast(l){(l||[]).forEach((t,i)=>setTimeout(()=>{toast(T(`🎟️ ¡Ganaste un boleto para Roatán! ${t.friends} amigos ya jugaron. Tu número: ${t.num}`,`🎟️ You won a Roatán ticket! ${t.friends} friends already played. Your number: ${t.num}`),1);buzz([10,40,10])},700+i*2600))}
const TRIP=()=>T('Sorteo de viaje a Roatán: ferry ida y vuelta, 3 días y 2 noches de hotel con desayuno incluido, y transporte ida y vuelta al aeropuerto','Roatán trip giveaway: round-trip ferry, 3 days and 2 nights at a hotel with breakfast included, and round-trip airport transfer');

/* ---------- hoja inferior propia (no se mezcla con la de juegos) ---------- */
function sheet(html,cls){let m=$('ccSheet');if(!m){m=document.createElement('div');m.id='ccSheet';m.className='cc-sheet notr';document.body.appendChild(m)}
 if(html===false){m.classList.remove('on');setTimeout(()=>{if(!m.classList.contains('on'))m.innerHTML=''},250);return}
 m.innerHTML=`<div class="cc-sh ${cls?'cc-k-'+cls:''}" role="dialog" aria-modal="true">${html}</div>`;m.classList.add('on');m.onclick=e=>{if(e.target===m||e.target.closest('[data-x]')){pop();sheet(false)}};
 const sh=m.querySelector('.cc-sh');sh.scrollTop=0;return sh}
const head=(t)=>`<div class="cc-mh"><b>${t}</b><button type="button" class="cc-mx" data-x aria-label="${T('Cerrar','Close')}">×</button></div>`;
function needAcc(){toast(T('Crea tu cuenta para jugar con tokens y ganar cacao','Create your account to play with tokens and earn cacao'));try{G()&&G().close();window.HSPet&&HSPet.close()}catch(e){}setTimeout(()=>H().openAcc(),300)}

/* ===================== ¿CÓMO FUNCIONA? ===================== */
function help(){say('ayuda',{force:1});const s=ST||{},rw=s.rewards||[],rc=(s.reto||{}).tiers||{};
 const step=(ic,t,d)=>`<li><span class="cc-hi">${ic}</span><div><b>${t}</b><span>${d}</span></div></li>`;
 sheet(head(T('¿Cómo funciona?','How does it work?'))+`
 <div class="cc-arc"><img src="${IMG}ficha_big.webp" alt=""><span>➜</span><img src="${IMG}cacao_big.webp" alt=""><span>➜</span><img src="${IMG}r_boleto.webp" alt=""></div>
 <p class="cc-lead">${T('<b>Tokens</b> para jugar y para tu Colmillín. <b>Cacao</b> para premios de verdad.','<b>Tokens</b> to play and for your Colmillín. <b>Cacao</b> for real prizes.')}</p>
 <p class="cc-key">${T(`Juntas tokens, los cambias por cacao y con 1500 cacao sacas un boleto para Roatán.`,`Collect tokens, exchange them for cacao, and with 1500 cacao you get a ticket for the Roatán trip.`)}</p>
 <ol class="cc-steps">
 ${step(FI,T('Tokens: para jugar y para tu Colmillín','Tokens: to play and for your Colmillín'),T('Los ganas viendo episodios, con el regalo del día (la racha te da más), misiones, cuidando a Colmillín, jugando, con metas, logros e invitando amigos. Sirven para ¡Cruzá!, el Modo Reto, la tienda y el vestidor de Colmillín, la caja y la ruleta. Cada partida usa mínimo 2 tokens.','You earn them by watching episodes, with the daily gift (your streak gives more), missions, caring for Colmillín, playing, goals, achievements and inviting friends. Use them in Crossing, Challenge Mode, Colmillín\'s shop and wardrobe, the box and the wheel. Each game uses at least 2 tokens.'))}
 ${step('🔄',T('Cambia tokens por cacao','Exchange tokens for cacao'),T(`${tcR()} tokens = 1 cacao${tcW()?`, hasta ${tcW()} cacao por semana`:''}. Es en una sola dirección: el cacao no vuelve a ser tokens.`,`${tcR()} tokens = 1 cacao${tcW()?`, up to ${tcW()} cacao per week`:''}. It only goes one way: cacao never turns back into tokens.`)+`<br><button type="button" class="cc-mbtn go" id="ccHTc">🔄 ${T('Cambiar ahora','Exchange now')}</button>`)}
 ${step('🦜',T('¡Cruzá, Colmillín!','Colmillín Crossing'),T('Elige nivel y cuántos tokens usar. Cada casilla sube el premio. Guarda cuando quieras: recibes tus tokens multiplicados y unos granos de cacao según qué tan lejos llegaste (10 granos = 1 cacao). Si te atropellan, pierdes esos tokens y no hay cacao. La suerte la decide el servidor al empezar.','Choose a level and how many tokens to use. Each tile raises the prize. Save whenever you want: you get your tokens multiplied plus some cacao grains depending on how far you got (10 grains = 1 cacao). If you get hit, you lose those tokens and get no cacao. Luck is decided by the server at the start.'))}
 ${step('🎯',T('Modo Reto (habilidad)','Challenge Mode (skill)'),T(`En Vuelo, Trivia, Memoria y Atrapa: elige Fácil, Medio o Hardcore. Más alto = más difícil y más premio (${mx((rc.facil||{}).m||1.4)}, ${mx((rc.medio||{}).m||2)}, ${mx((rc.hard||{}).m||3.5)}). Si cumples la meta ganas tokens y un bono de cacao. Si no, pierdes los tokens del reto. Aquí no hay suerte: depende de cómo juegas.`,`In Flight, Trivia, Memory and Catch: choose Easy, Medium or Hardcore. Higher = harder and bigger prize (${mx((rc.facil||{}).m||1.4)}, ${mx((rc.medio||{}).m||2)}, ${mx((rc.hard||{}).m||3.5)}). Reach the goal and you win tokens plus a cacao bonus. If not, you lose the challenge tokens. No luck here: it depends on how you play.`))}
 ${step(CA,T('Cacao: para premios de verdad','Cacao: for real prizes'),T('Además del cambio, ganas cacao viendo episodios completos, con misiones, con tu racha diaria, subiendo de nivel con Colmillín, con logros (superar tu récord, subir de nivel) y con metas de la semana. El cacao nunca se usa para jugar y nunca se pierde.','Besides exchanging, you also earn cacao by finishing episodes, missions, your daily streak, leveling up Colmillín, achievements (beating your record, leveling up) and weekly goals. Cacao is never used to play and is never lost.'))}
 ${step('🎁',T('Premios de cacao','Cacao prizes'),`${rw.map(r=>`${esc(EN()?r.name_en||r.name:r.name)}: <b>${fmt(r.cost)}</b> ${CA}`).join(' · ')}<br>${T('Un adulto confirma cada canje con la contraseña de la cuenta. Nosotros los regalamos: no se venden ni se cambian por dinero.','An adult confirms every redemption with the account password. We give them away: they are not sold or exchanged for money.')}`)}
 ${step('🎟️',T('Giveaway gratis','Free Giveaway'),T('El viaje a Roatán también se puede ganar gratis llegando al nivel 15 con Colmillín. Con 1500 cacao sacas un boleto extra (máximo 20 boletos por persona, más hasta 6 por invitar amigos, hasta el 29 de enero).','The Roatán trip can also be won for free by reaching level 15 with Colmillín. With 1500 cacao you get an extra ticket (max 20 tickets per person, plus up to 6 for inviting friends, until January 29).'))}
 ${step('🤝',T('Invita amigos','Invite friends'),T('Tu amigo se registra con tu código: tokens para los dos. Cuando juega 3 días o llega al nivel 3: cacao para los dos. Al nivel 10: más cacao. Con 3, 5 y 10 amigos activos ganas premios de embajador. Cada 10 amigos que juegan al menos 1 partida: 1 boleto para el sorteo de Roatán (hasta 6).','Your friend signs up with your code: tokens for both. When they play 3 days or reach level 3: cacao for both. At level 10: more cacao. With 3, 5 and 10 active friends you win ambassador rewards. Every 10 friends who play at least 1 game: 1 ticket for the Roatán giveaway (up to 6).'))}
 ${step('🛡️',T('Juego limpio','Fair play'),T('Nada se compra con dinero real: ni tokens, ni cacao. Las probabilidades están a la vista. El servidor revisa cada partida; las trampas no cuentan.','Nothing is bought with real money: no tokens, no cacao. The odds are shown. The server checks every game; cheating does not count.'))}
 </ol>
 <div class="cc-row"><button class="cc-cta" type="button" id="ccHOdds">📊 ${T('Ver probabilidades','See the odds')}</button><button class="cc-cta alt" type="button" id="ccHRules">📜 ${T('Reglas oficiales','Official rules')}</button></div>
 <button class="cc-cta big" type="button" data-x>${T('¡Entendido!','Got it!')}</button>`,'help');
 $('ccHOdds').onclick=()=>{pop();odds()};$('ccHRules').onclick=()=>{pop();rules()};$('ccHTc').onclick=()=>{pop();logged()?toCacao():needAcc()};
 if(logged()&&ST&&!ST.seen_help){rpc('fichas_seen',{what:'help'}).catch(()=>{});ST.seen_help=true}}
function rules(){sheet(head('📜 '+T('Reglas oficiales','Official rules'))+`<div class="cc-rules">${T(`
 <p><b>1. Sin compra.</b> Los tokens y el cacao no se venden ni se compran con dinero real. Se reciben gratis usando la app.</p>
 <p><b>2. Qué es cada cosa.</b> Solo hay dos saldos. Los tokens sirven para jugar en la app, cuidar y vestir a Colmillín y comprar premios digitales de la app. El cacao sirve para pedir premios físicos de bajo valor que Honduras Secreta regala y descuentos de la tienda. Los tokens se pueden cambiar por cacao (la tasa y el tope semanal se muestran en la app), en una sola dirección: el cacao no vuelve a ser tokens. Ninguno tiene valor en dinero, no se reembolsa ni se puede pasar a otra cuenta.</p>
 <p><b>3. Cómo se gana el cacao.</b> Cambiando tokens, al guardar en ¡Cruzá, Colmillín! (según las casillas avanzadas, con un máximo por partida), al cumplir un Modo Reto (con máximo por reto y por día), con episodios, misiones, racha, niveles, logros, metas semanales e invitando amigos activos.</p>
 <p><b>4. Premios.</b> Stickers, llavero o pin, boleto extra para el Giveaway y peluche, mientras haya existencias. Los precios en cacao pueden cambiar y se muestran antes de canjear. El boleto extra respeta el máximo de 20 boletos por persona y la fecha de cierre del Giveaway. Además, cada 10 amigos que entran con tu código y juegan 1 partida dan 1 boleto directo al sorteo (hasta 6; máximo total 26). Cada boleto tiene un número único al azar (como HS-482193) y el sorteo elige 1 ganador y 2 suplentes en el servidor.</p>
 <p><b>5. Permiso de un adulto.</b> Los menores de edad juegan con permiso de su madre, padre o tutor. Cada canje de un premio físico lo confirma un adulto con la contraseña de la cuenta y sus datos de contacto para la entrega, que solo ve el equipo.</p>
 <p><b>6. Verificación.</b> El equipo revisa cada pedido. Las partidas que el servidor no puede validar no cuentan. Si hay trampas, cuentas repetidas o abuso, se pueden anular saldos y pedidos.</p>
 <p><b>7. Cambios.</b> Honduras Secreta puede cambiar o terminar esta dinámica avisando en la app. El cacao ya pedido se respeta o se devuelve.</p>`,`
 <p><b>1. No purchase.</b> Tokens and cacao are not sold or bought with real money. They are received for free by using the app.</p>
 <p><b>2. What each one is.</b> There are only two balances. Tokens are for playing in the app, caring for and dressing Colmillín and buying digital in-app rewards. Cacao is for requesting low-value physical prizes that Honduras Secreta gives away and shop discounts. Tokens can be exchanged for cacao (the rate and weekly cap are shown in the app), one way only: cacao never turns back into tokens. Neither has cash value, is refundable or transferable.</p>
 <p><b>3. How cacao is earned.</b> By exchanging tokens, by saving in Colmillín Crossing (depending on tiles crossed, with a per-game maximum), completing a Challenge Mode (with per-challenge and daily maximums), episodes, missions, streak, levels, achievements, weekly goals and inviting active friends.</p>
 <p><b>4. Prizes.</b> Stickers, keychain or pin, extra Giveaway ticket and plush toy, while supplies last. Cacao prices may change and are shown before redeeming. The extra ticket respects the 20-tickets-per-person limit and the Giveaway closing date. Also, every 10 friends who join with your code and play 1 game give 1 ticket straight into the draw (up to 6; max 26 in total). Each ticket has a unique random number (like HS-482193) and the draw picks 1 winner and 2 alternates on the server.</p>
 <p><b>5. Adult permission.</b> Minors play with permission from a parent or guardian. Each physical prize redemption is confirmed by an adult with the account password and contact details for delivery, seen only by the team.</p>
 <p><b>6. Verification.</b> The team reviews every order. Games the server cannot validate do not count. Cheating, duplicate accounts or abuse may void balances and orders.</p>
 <p><b>7. Changes.</b> Honduras Secreta may change or end this program with notice in the app. Cacao already requested is honored or refunded.</p>`)}</div>
 <button class="cc-cta big" type="button" id="ccRBack">‹ ${T('Volver','Back')}</button>`,'help');$('ccRBack').onclick=()=>{pop();help()}}
function odds(){const lv=(ST||{}).lv||{},rc=(ST||{}).reto||{};const LN={facil:T('Fácil','Easy'),medio:T('Medio','Medium'),hard:'Hardcore'};
 sheet(head('📊 '+T('Probabilidades','Odds'))+`<p class="cc-note">${T('Probabilidad de llegar a cada casilla y premio en tokens. El retorno promedio de tokens es 96 % en cualquier casilla (el servidor se queda con 4 % para que los tokens no crezcan sin fin).','Chance of reaching each tile and token prize. The average token return is 96% at any tile (the server keeps 4% so tokens do not grow forever).')}</p>
 ${['facil','medio','hard'].filter(k=>lv[k]).map(k=>{const L=lv[k];return `<b class="cc-h3">${LN[k]} · ${T('mínimo','minimum')} ${L.min} ${FI}</b><div class="cc-otab">${L.mult.map((m,i)=>`<span><i>${i+1}</i><b>${mx(m)}</b><small>${L.reach[i]}%</small></span>`).join('')}</div>`}).join('')}
 <b class="cc-h3">🎯 ${T('Modo Reto','Challenge Mode')}</b><ul class="cc-list">${['facil','medio','hard'].map(k=>{const r=(rc.tiers||{})[k]||{};return `<li><span>${LN[k]}</span><b>${mx(r.m||1)} · ${T('bono','bonus')} ${T('hasta','up to')} ${r.cap||0} ${CA}</b></li>`}).join('')}</ul>
 <p class="cc-note">${T(`El reto depende de tu habilidad, no del azar. Cacao de retos: máximo ${rc.cacao_day||30} al día.`,`Challenges depend on your skill, not luck. Challenge cacao: max ${rc.cacao_day||30} per day.`)}</p>`,'help')}

/* ===================== SALA: tarjeta del juego, saldos, reto, premios ===================== */
function lobbyInject(b){if(!b||b.querySelector('.cc-lobby'))return;const s=ST||{},lg=logged();
 const w=document.createElement('section');w.className='cc-lobby notr';
 w.innerHTML=`<div class="cc-bal">${lg?`<button type="button" class="cc-bx" data-a="shop">${FI}<span><b data-ccf>${fmt(s.fichas)}</b><small>${T('tokens','tokens')}</small></span></button>
  <button type="button" class="cc-bx c" data-a="real">${CA}<span><b data-ccc>${fmt(s.cacao)}</b><small>${T('cacao','cacao')}</small></span></button>
  <button type="button" class="cc-bx d" data-a="daily">🎁<span><b>${s.daily_ready?T('¡Lista!','Ready!'):'✓'}</b><small>${T('del día','daily')}</small></span>${s.daily_ready?'<i class="dot"></i>':''}</button>`:''}
  <button type="button" class="cc-bx h" data-a="help">❓<span><b>${T('¿Cómo','How')}</b><small>${T('funciona?','it works')}</small></span></button></div>
 <button type="button" class="cc-card" data-a="cruza"><img src="${IMG}portada.webp" alt=""><span class="cc-cbt"><b>¡Cruzá, Colmillín!</b><span>${T('Cruza Honduras casilla por casilla. ¡Guarda a tiempo!','Cross Honduras tile by tile. Save in time!')}</span></span><span class="cc-new">${T('NUEVO','NEW')}</span></button>
 <div class="cc-rt"><b>🎯 ${T('Modo Reto','Challenge Mode')}</b><span>${T('Gana tokens y cacao con tu habilidad','Win tokens and cacao with your skill')}</span>
  <div class="cc-rg">${[['vuelo','🦜'],['trivia','❓'],['memoria','🃏'],['atrapa','🫓']].map(([g,i])=>`<button type="button" data-rt="${g}">${i}<small>${esc(gName(g))}</small></button>`).join('')}</div></div>
 ${lg?`<div class="cc-rowb"><button type="button" class="cc-link" data-a="shop">✨ ${T('Premios','Prizes')}</button><button type="button" class="cc-link" data-a="ex">🔄 ${T('Tokens → cacao','Tokens → cacao')}</button><button type="button" class="cc-link" data-a="inv">🤝 ${T('Invita amigos','Invite friends')}</button><button type="button" class="cc-link" data-a="rank">🏆 ${T('Ranking','Ranking')}</button></div>`:''}`;
 const hero=b.querySelector('.gm-hero');(hero||b.firstChild)&&(hero?hero.after(w):b.prepend(w));
 w.onclick=e=>{const a=e.target.closest('[data-a]'),r=e.target.closest('[data-rt]');if(r){pop();return retoPick(r.dataset.rt)}if(!a)return;pop();const k=a.dataset.a;
  if(k==='cruza')return openCruza();if(k==='help')return help();if(!lg)return needAcc();if(k==='daily')return daily();if(k==='shop')return shop('app');if(k==='real')return shop('real');if(k==='ex')return toCacao();if(k==='inv')return inviteSheet();if(k==='rank')return board('mult','medio')};
 pills();if(lg&&ST&&!ST.seen_help)setTimeout(help,500)}
const GN={vuelo:['Vuelo','Flight'],trivia:['Trivia','Trivia'],memoria:['Memoria','Memory'],atrapa:['Atrapa','Catch']};
const gName=g=>GN[g]?(EN()?GN[g][1]:GN[g][0]):g;
document.addEventListener('hs-lobby',e=>{lobbyInject(e.detail);if(!ST||Date.now()-(load.t||0)>15000){load.t=Date.now();load().then(()=>{const b=document.querySelector('#gmBody .cc-lobby');if(b){b.remove();lobbyInject(e.detail)}})}});
document.addEventListener('hs-reto',()=>load());

/* premio del día */
async function daily(){if(!ST||!ST.daily_ready){toast(T('Ya recogiste tu premio de hoy. ¡Vuelve mañana!','You already got today\'s reward. Come back tomorrow!'));return}
 try{const r=await rpc('fichas_daily');sx('daily_reward');buzz([20,40,20]);G()&&G().confetti();say('diario',{force:1});
  sheet(head('🎁 '+T('Premio del día','Daily reward'))+`<div class="cc-win"><img src="${P}c_happy_h.webp" alt=""><div class="cc-wrow"><span>${FI}+${r.fichas_added}</span><span>${CA}+${r.cacao_added}</span></div>
  <p>${T(`Racha de ${r.streak} ${r.streak===1?'día':'días'}`,`${r.streak}-day streak`)} 🔥${r.welcome?`<br>${T(`¡Incluye ${r.welcome} tokens de bienvenida!`,`Includes ${r.welcome} welcome tokens!`)}`:''}${r.streak_bonus?`<br>${T(`¡Bono de racha: +${r.streak_bonus} cacao!`,`Streak bonus: +${r.streak_bonus} cacao!`)}`:''}</p>
  <p class="cc-note">${T('Vuelve mañana: la racha te da más tokens y más cacao.','Come back tomorrow: your streak gives more tokens and cacao.')}</p></div><button class="cc-cta big" type="button" id="ccDGo">🦜 ${T('¡A jugar!','Let\'s play!')}</button>`);
  $('ccDGo').onclick=()=>{sheet(false);openCruza()};await load();refreshLobby()}catch(e){toast(errTxt(e))}}
function refreshLobby(){const b=$('gmBody');if(b&&!b.hidden){const o=b.querySelector('.cc-lobby');if(o){o.remove();lobbyInject(b)}}}

/* cambiar tokens por cacao (una sola dirección; tasa y tope semanal en el servidor: 18_tokens_cacao.sql) */
const TC=()=>(ST&&ST.tc)||{rate:10,week:150,on:true};
const tcR=()=>TC().rate||10,tcW=()=>TC().week||0;
function rid(){try{return crypto.randomUUID().replace(/-/g,'')}catch(e){return Date.now().toString(36)+Math.random().toString(36).slice(2,12)}}
async function toCacao(){if(!logged())return needAcc();await load();const s=ST||{},c=TC(),rate=c.rate||10,tk=s.fichas||0,left=c.left==null?Infinity:c.left;
 const max=Math.max(0,Math.floor(Math.min(tk,left*rate)/rate)*rate);let v=Math.min(max,Math.max(rate,Math.floor(max/2/rate)*rate));const req=rid();
 const cap=c.week?T(`Esta semana: ${fmt(c.used||0)} de ${fmt(c.week)} cacao`,`This week: ${fmt(c.used||0)} of ${fmt(c.week)} cacao`):T('Sin tope semanal','No weekly cap');
 sheet(head('🔄 '+T('Cambiar tokens por cacao','Exchange tokens for cacao'))+`
  <div class="cc-tcf"><span>${FI}<b>Tokens</b></span><i>➜</i><span>${CA}<b>Cacao</b></span><i>➜</i><span><img class="cc-i" src="${IMG}r_boleto.webp" alt=""><b>${T('1500 = boleto Roatán','1500 = Roatán ticket')}</b></span></div>
  <p class="cc-lead c"><b>${rate} tokens = 1 cacao</b></p>
  <p class="cc-note c">${T(`Tienes ${fmt(tk)} tokens y ${fmt(s.cacao)} cacao · ${cap}. Es en una sola dirección: el cacao no vuelve a ser tokens.`,`You have ${fmt(tk)} tokens and ${fmt(s.cacao)} cacao · ${cap}. It only goes one way: cacao never turns back into tokens.`)}</p>
  ${c.on===false?`<p class="cc-lead">${T('El cambio está cerrado por ahora.','Exchange is closed for now.')}</p>`:max<rate?`<p class="cc-lead">${left<1?T('Ya cambiaste el máximo de esta semana. ¡El lunes puedes cambiar más!','You reached this week\'s maximum. You can exchange more on Monday!'):T(`Necesitas al menos ${rate} tokens. ¡Juega, mira episodios y cuida a Colmillín!`,`You need at least ${rate} tokens. Play, watch episodes and care for Colmillín!`)}</p>`:`
  <div class="cc-ex"><div>${FI}<b id="ccExC">${fmt(v)}</b></div><span>➜</span><div>${CA}<b id="ccExF">${fmt(v/rate)}</b></div></div>
  <input type="range" id="ccExR" min="${rate}" max="${max}" step="${rate}" value="${v}" aria-label="${T('Tokens a cambiar','Tokens to exchange')}">
  <div class="cc-chips">${[rate*10,rate*50,rate*150].filter(x=>x<max).map(x=>`<button type="button" data-v="${x}">${fmt(x)}</button>`).join('')}<button type="button" data-v="${max}">${T('Todo','All')}</button></div>
  <button class="cc-cta big" type="button" id="ccExGo">🔄 ${T('Cambiar','Exchange')}</button>`}
  <p class="cc-note c">${T('Precios: sticker 300 · llavero 800 · boleto Roatán 1500 · peluche 3000 cacao.','Prices: sticker 300 · keychain 800 · Roatán ticket 1500 · plush 3000 cacao.')}</p>`,'shop');
 const r=$('ccExR');if(!r)return;const set=x=>{v=x;r.value=x;$('ccExC').textContent=fmt(v);$('ccExF').textContent=fmt(v/rate)};r.oninput=()=>set(+r.value);
 document.querySelectorAll('#ccSheet [data-v]').forEach(b=>b.onclick=()=>{pop();set(+b.dataset.v)});
 $('ccExGo').onclick=async()=>{const b=$('ccExGo');b.disabled=true;try{const x=await rpc('tokens_to_cacao',{tokens:v,req});sx('coins_burst');buzz([20,40,20]);G()&&G().confetti();
  toast(`+${x.added} cacao 🍫`,1);try{H().setPts(x.tokens)}catch(e){}await load();sheet(false);refreshLobby();try{H().drawPts()}catch(e){}}catch(e){toast(errTxt(e));b.disabled=false}}}

/* ===================== PREMIOS ===================== */
const ITEMN=it=>EN()?it.name_en||it.name:it.name;
const LOCAL_IT={t_embajador:['Embajador catracho','Catracho ambassador'],p_embajador:['Sombrero de embajador','Ambassador hat'],f_embajador:['Marco de embajador','Ambassador frame']};
async function shop(tab){if(!logged())return needAcc();if(!ST)await load();const s=ST||{};
 const tabs=[['real','🍫 '+T('Con cacao','With cacao')],['app','✨ '+T('Con tokens','With tokens')],['orders','📦 '+T('Mis pedidos','My orders')+((s.orders||[]).some(o=>o.new)?' •':'')]];
 const top=head(T('Premios','Prizes'))+`<div class="cc-seg">${tabs.map(([k,l])=>`<button type="button" data-t="${k}" aria-pressed="${k===tab}">${l}</button>`).join('')}</div>`;
 let body='';
 if(tab==='real'){const rw=s.rewards||[];
  body=`<div class="cc-balr">${CA}<b>${fmt(s.cacao)}</b> ${T('cacao','cacao')}<small>${s.granos?` + ${s.granos} ${T('granos','grains')}`:''}</small></div>
  <button type="button" class="cc-cta alt" id="ccToC">🔄 ${T('Cambiar tokens por cacao','Exchange tokens for cacao')} · ${tcR()} = 1 ${CA}</button>
  <p class="cc-note">${T('Premios que regala Honduras Secreta. Un adulto confirma cada canje.','Prizes Honduras Secreta gives away. An adult confirms every redemption.')}</p>
  <div class="cc-rw">${rw.map(r=>{const pc=Math.min(100,Math.round((s.cacao||0)/r.cost*100)),can=(s.cacao||0)>=r.cost&&s.real_on&&(r.stock==null||r.stock>0);
   return `<div class="cc-rwi"><img src="${esc(r.img||IMG+'cacao_big.webp')}" alt="" loading="lazy"><div><b>${esc(EN()?r.name_en||r.name:r.name)}</b><span>${esc(EN()?r.descr_en||r.descr:r.descr)}</span>
   <div class="cc-pb"><i style="width:${pc}%"></i></div><small>${fmt(Math.min(s.cacao||0,r.cost))} / ${fmt(r.cost)} ${CA}${r.stock!=null&&r.stock<=0?' · '+T('agotado','sold out'):''}</small></div>
   <button type="button" class="cc-mbtn${can?' go':''}" data-rd="${esc(r.id)}" ${can?'':'disabled'}>${can?T('Canjear','Redeem'):`${pc}%`}</button></div>`}).join('')}</div>
  <p class="cc-note c">🎟️ ${T('El Giveaway del viaje también se gana gratis al llegar al nivel 15 con Colmillín.','The trip Giveaway can also be won for free by reaching level 15 with Colmillín.')}</p>`}
 else if(tab==='app'){let items=[];try{const {data}=await SB().from('fichas_items').select('*').order('sort');items=data||[]}catch(e){}
  const inv=new Set(s.inv||[]);(s.inv||[]).filter(k=>LOCAL_IT[k]&&!items.some(i=>i.id===k)).forEach(k=>items.push({id:k,kind:k[0]==='t'?'title':k[0]==='f'?'frame':'pet',name:LOCAL_IT[k][0],name_en:LOCAL_IT[k][1],icon:k==='p_embajador'?'hat_cc_embajador':'🤝',cost:0,descr:T('Premio de embajador','Ambassador reward'),descr_en:'Ambassador reward'}));
  const KN={title:T('Títulos','Titles'),frame:T('Marcos','Frames'),pet:T('Para Colmillín','For Colmillín'),trophy:T('Trofeo','Trophy')};
  body=`<div class="cc-balr">${FI}<b>${fmt(s.fichas)}</b> ${T('tokens','tokens')}</div><button type="button" class="cc-cta alt" id="ccToC">🔄 ${T('Cambiar tokens por cacao','Exchange tokens for cacao')}</button><p class="cc-note">${T('Premios dentro de la app. Los títulos y marcos salen junto a tu apodo en los rankings.','In-app rewards. Titles and frames show next to your nickname in the rankings.')}</p>
  ${['pet','title','frame','trophy'].map(k=>{const L=items.filter(i=>i.kind===k);if(!L.length)return '';return `<b class="cc-h3">${KN[k]}</b><div class="cc-it">${L.map(i=>{const has=inv.has(i.id),eq=(k==='title'&&s.title===i.id)||(k==='frame'&&s.frame===i.id);
   const ic=/^(hat|acc|bg)_/.test(i.icon||'')?`<img src="${P}${esc(i.icon)}.webp" alt="" loading="lazy">`:`<span class="cc-ie">${esc(i.icon||'⭐')}</span>`;
   return `<div class="cc-iti${has?' has':''}${k==='frame'?' fr-'+esc(i.id):''}">${ic}<b>${esc(ITEMN(i))}</b><small>${esc(EN()?i.descr_en||i.descr:i.descr)}</small>
   ${has?(k==='title'||k==='frame'?`<button type="button" class="cc-mbtn${eq?'':' go'}" data-eq="${k}:${eq?'':esc(i.id)}">${eq?T('Quitar','Remove'):T('Usar','Use')}</button>`:`<span class="cc-own">✓ ${T('Tuyo','Yours')}</span>`)
   :`<button type="button" class="cc-mbtn${(s.fichas||0)>=i.cost?' go':''}" data-buy="${esc(i.id)}" ${(s.fichas||0)>=i.cost?'':'disabled'}>${fmt(i.cost)} ${FI}</button>`}</div>`}).join('')}</div>`}).join('')}`}
 else{const os=s.orders||[];const SN={pendiente:['⏳ Pendiente','⏳ Pending'],preparando:['📦 Preparando','📦 Preparing'],enviado:['🚚 Enviado','🚚 Shipped'],entregado:['✅ Entregado','✅ Delivered'],cancelado:['↩️ Cancelado (cacao devuelto)','↩️ Cancelled (cacao refunded)']};
  const rn=id=>{const r=(s.rewards||[]).find(x=>x.id===id);return r?(EN()?r.name_en||r.name:r.name):id};
  body=os.length?`<ul class="cc-list ord">${os.map(o=>`<li class="${o.new?'new':''}"><span><b>${esc(rn(o.reward))}</b><small>${new Date(o.at).toLocaleDateString(EN()?'en-US':'es-HN')} · ${fmt(o.cost)} ${CA}${o.note?' · '+esc(o.note):''}</small></span><b class="ost ${o.status}">${(SN[o.status]||[o.status,o.status])[EN()?1:0]}</b></li>`).join('')}</ul>`
   :`<p class="cc-lead">${T('Todavía no tienes pedidos.','No orders yet.')}</p>`;
  if(os.some(o=>o.new))rpc('fichas_seen',{what:'orders'}).then(()=>{(ST.orders||[]).forEach(o=>o.new=false)}).catch(()=>{})}
 const sh=sheet(top+body,'shop');
 sh.querySelectorAll('[data-t]').forEach(b=>b.onclick=()=>{pop();shop(b.dataset.t)});const tcb=$('ccToC');if(tcb)tcb.onclick=()=>{pop();toCacao()};
 sh.querySelectorAll('[data-rd]').forEach(b=>b.onclick=()=>{pop();redeem((s.rewards||[]).find(r=>r.id===b.dataset.rd))});
 sh.querySelectorAll('[data-buy]').forEach(b=>b.onclick=async()=>{b.disabled=true;try{await rpc('fichas_buy',{item:b.dataset.buy});sx('buy');G()&&G().confetti();toast(T('¡Es tuyo! ✨','It\'s yours! ✨'),1);await load();try{window.HSPet&&HSPet.reload&&HSPet.reload()}catch(e){}shop('app')}catch(e){toast(errTxt(e));b.disabled=false}});
 sh.querySelectorAll('[data-eq]').forEach(b=>b.onclick=async()=>{const [k,v]=b.dataset.eq.split(':');try{await rpc('fichas_equip',{kind:k,item:v||null});await load();shop('app')}catch(e){toast(errTxt(e))}})}

/* canje con permiso de un adulto: vuelve a escribir la contraseña (inicio de sesión nuevo) y el servidor revisa que sea reciente */
function redeem(r){if(!r)return;const fis=r.kind==='fisico',email=(H().user&&H().user.email)||'';
 sheet(head('🎁 '+esc(EN()?r.name_en||r.name:r.name))+`<div class="cc-rdh"><img src="${esc(r.img)}" alt=""><div><b>${fmt(r.cost)} ${CA}</b><span>${esc(EN()?r.descr_en||r.descr:r.descr)}</span></div></div>
 <div class="cc-adult">👨‍👩‍👧 <b>${T('Pídele a un adulto que complete esto','Ask an adult to complete this')}</b></div>
 <form class="cc-form" id="ccRdF" autocomplete="off">
  <label>${T('Nombre del adulto responsable','Responsible adult\'s name')}<input name="a" maxlength="80" required></label>
  <label>${T('Teléfono del adulto','Adult\'s phone')}<input name="p" maxlength="20" inputmode="tel" required pattern="[+0-9 ()-]{7,20}"></label>
  ${fis?`<label>${T('Dirección de entrega (ciudad, colonia, referencias)','Delivery address (city, neighborhood, landmarks)')}<textarea name="d" maxlength="300" rows="2" required></textarea></label>`:''}
  <label>${T('Contraseña de la cuenta','Account password')} <small class="notr">${esc(email)}</small><input name="pw" type="password" required autocomplete="current-password"></label>
  <label class="cc-chk"><input type="checkbox" name="ok" required> <span>${T('Soy mayor de edad, soy responsable de esta cuenta y autorizo este canje. Entiendo que el premio es un regalo de Honduras Secreta y no tiene valor en dinero.','I am an adult, responsible for this account, and I authorize this redemption. I understand the prize is a gift from Honduras Secreta with no cash value.')}</span></label>
  <p class="cc-err" id="ccRdE"></p><button class="cc-cta big">${T('Confirmar canje','Confirm redemption')}</button></form>
 <p class="cc-note c">${T('Los datos de entrega solo los ve el equipo de Honduras Secreta para enviar el premio.','Delivery details are only seen by the Honduras Secreta team to send the prize.')}</p>`,'shop');
 $('ccRdF').onsubmit=async e=>{e.preventDefault();const f=e.target,er=$('ccRdE'),btn=f.querySelector('button');er.textContent='';btn.disabled=true;
  try{const {error}=await SB().auth.signInWithPassword({email,password:f.pw.value});if(error){er.textContent=T('Contraseña incorrecta','Wrong password');btn.disabled=false;return}
   const x=await rpc('cacao_redeem',{rid:r.id,adult:f.a.value,phone:f.p.value,addr:fis?f.d.value:null,accept:f.ok.checked});
   sx('reveal_legendario');G()&&G().confetti();say('cacao',{force:1});await load();
   sheet(head('🎉 '+T('¡Canje listo!','Redemption done!'))+`<div class="cc-win"><img src="${esc(r.img)}" alt=""><p>${x.status==='entregado'?T('¡Tu boleto extra ya está en tu cuenta!','Your extra ticket is already in your account!'):T('Recibimos tu pedido. Te avisaremos aquí cuando cambie de estado.','We got your order. We will let you know here when its status changes.')}</p></div><button class="cc-cta big" type="button" id="ccOk">📦 ${T('Mis pedidos','My orders')}</button>`);
   $('ccOk').onclick=()=>shop('orders')}catch(x){er.textContent=errTxt(x);btn.disabled=false}}}

/* ===================== RANKING SEMANAL ===================== */
const FRC={f_jade:'#2e9b6a',f_carnaval:'#ff4fa3',f_cacao:'#d9a54a',f_embajador:'#1f6fd1'};
const TITN={t_cipote:['Cipote valiente','Brave kid'],t_catracho:['Catracho de oro','Golden catracho'],t_rapidito:['Rey del rapidito','Rapidito king'],t_copan:['Leyenda de Copán','Copán legend'],t_embajador:['Embajador catracho','Catracho ambassador']};
async function board(what,lvl){const tabs=[['mult:facil',T('Fácil','Easy')],['mult:medio',T('Medio','Medium')],['mult:hard','Hardcore'],['cacao:',T('Cacao','Cacao')]];
 const hd=head('🏆 '+T('Ranking de la semana','Weekly ranking'))+`<div class="cc-seg">${tabs.map(([k,l])=>`<button type="button" data-b="${k}" aria-pressed="${k===what+':'+(what==='mult'?lvl:'')}">${l}</button>`).join('')}</div>`;
 sheet(hd+`<p class="cc-note c">${T('Cargando…','Loading…')}</p>`,'rank');let d=null;try{d=await rpc('fichas_board',{what,lvl,n:30})}catch(e){}
 const rows=(d&&d.top||[]).map(r=>`<li class="${r.me?'me':''}"><span class="p">${r.pos<=3?['🥇','🥈','🥉'][r.pos-1]:'#'+r.pos}</span><img src="${window.avImg?avImg(r.av):'img/hero.jpg'}" alt="" style="${r.frame&&FRC[r.frame]?`outline:3px solid ${FRC[r.frame]}`:''}" onerror="this.src='img/pet/avatar.webp'"><span class="n">${esc(r.nick)}${r.trophy?' 🏆':''}${r.title&&TITN[r.title]?`<small>${esc(TITN[r.title][EN()?1:0])}</small>`:''}</span><b>${what==='mult'?mx(r.v):fmt(r.v)+' '+CA}</b></li>`).join('');
 const sh=sheet(hd+`<p class="cc-note c">${what==='mult'?T('Mejor multiplicador guardado esta semana','Best multiplier saved this week'):T('Cacao ganado jugando esta semana','Cacao earned playing this week')}</p><ol class="cc-rk">${rows||`<li class="emp">${T('Nadie todavía. ¡Sé el primero!','Nobody yet. Be the first!')}</li>`}</ol>
  ${d&&d.me&&d.me.pos>30?`<p class="cc-note c">${T(`Vas #${d.me.pos}`,`You are #${d.me.pos}`)}</p>`:''}<p class="cc-note c">${T('Solo se muestran apodos.','Only nicknames are shown.')}</p>`,'rank');
 sh.querySelectorAll('[data-b]').forEach(b=>b.onclick=()=>{pop();const [w,l]=b.dataset.b.split(':');board(w,l||'medio')})}

/* ===================== INVITA AMIGOS ===================== */
async function invite(box){if(!logged()){box.innerHTML=`<p class="cc-lead">${T('Crea tu cuenta para invitar amigos.','Create your account to invite friends.')}</p>`;return}
 box.innerHTML=`<p class="cc-note c">${T('Cargando…','Loading…')}</p>`;let r;try{r=await rpc('ref_status',{dev:dev()})}catch(e){box.innerHTML=`<p class="cc-note">${T('No se pudo cargar. Revisa tu conexión.','Could not load. Check your connection.')}</p>`;return}
 (r.paid||[]).filter(p=>p.me&&p.cacao).forEach(p=>toast(T(`🤝 +${p.cacao} cacao por tu amigo`,`🤝 +${p.cacao} cacao for your friend`),1));
 const k=r.tk||{per:10,max:6,won:0,prog:0,valid:0,nums:[]};tkToast(k.new);
 const c=r.cfg||{},link=`https://hondurassecreta.online/?ref=${r.code}`;
 const msg=T(`🦜 ¡Vení a jugar con Colmillín en Honduras Secreta! Cruzá Honduras, hacé retos y ganá premios. Entrá con mi código ${r.code} y los dos ganamos tokens: ${link}`,`🦜 Come play with Colmillín in Honduras Secreta! Cross Honduras, take challenges and win prizes. Join with my code ${r.code} and we both get tokens: ${link}`);
 const st=(ok,t)=>`<i class="${ok?'yes':''}">${ok?'✓':'○'}</i>${t}`;
 box.innerHTML=`<div class="cc-inv"><img src="${P}c_wave_h.webp" alt=""><div><span>${T('Tu código','Your code')}</span><b class="notr">${esc(r.code)}</b></div></div>
 <div class="cc-shr"><a class="cc-cta wa" href="https://wa.me/?text=${encodeURIComponent(msg)}" target="_blank" rel="noopener">💬 WhatsApp</a><button type="button" class="cc-cta" id="ccIS">📤 ${T('Compartir','Share')}</button><button type="button" class="cc-cta alt" id="ccIC">📋 ${T('Copiar enlace','Copy link')}</button></div>
 <div class="cc-tk"><div class="cc-tkh"><span>🏝️</span><div><b>${T(`Cada ${k.per} amigos que juegan = 1 boleto`,`Every ${k.per} friends who play = 1 ticket`)}</b><small>${esc(TRIP())}</small></div></div>
 ${k.won>=k.max?`<p class="cc-tkp"><b>${T('¡Llegaste al máximo de boletos por referidos!','You reached the maximum referral tickets!')}</b></p>`:k.open===false?`<p class="cc-tkp"><b>${T('El Giveaway ya cerró','The Giveaway is closed')}</b></p>`:
 `<p class="cc-tkp"><b>${k.prog}/${k.per}</b> ${T('para tu próximo boleto','for your next ticket')}</p><div class="cc-pb tk" role="progressbar" aria-valuemin="0" aria-valuemax="${k.per}" aria-valuenow="${k.prog}"><i style="width:${Math.min(100,k.prog/k.per*100)}%"></i></div>`}
 <p class="cc-tkn">🎟️ ${T('Boletos por referidos','Referral tickets')}: <b>${k.won}/${k.max}</b>${(k.nums||[]).length?` · <span class="notr">${k.nums.map(n=>`<span class="cc-tkx">${esc(n)}</span>`).join(' ')}</span>`:''}</p>
 <small class="cc-tks">${T(`Cuenta cuando tu amigo entra con tu código y termina 1 partida de cualquier juego. El boleto entra solo al sorteo, aparte de los 20 por nivel y cacao (máximo 26). Hasta el 29 de enero, 11:59 p. m.`,`It counts when your friend joins with your code and finishes 1 game of any kind. The ticket goes straight into the draw, apart from the 20 from levels and cacao (max 26). Until January 29, 11:59 p.m.`)}</small></div>
 <b class="cc-h3">${T('Así ganan los dos','How you both win')}</b>
 <ol class="cc-stg"><li><span>1</span><div><b>${T('Se registra con tu código','Signs up with your code')}</b><small>${T(`${c.fichas_inv||20} tokens para ti y ${c.fichas_friend||20} para tu amigo`,`${c.fichas_inv||20} tokens for you and ${c.fichas_friend||20} for your friend`)}</small></div></li>
 <li><span>2</span><div><b>${T(`Juega ${c.active_days||3} días o llega al nivel ${c.active_lvl||3}`,`Plays ${c.active_days||3} days or reaches level ${c.active_lvl||3}`)}</b><small>${c.cacao_act_inv||20} ${CA} ${T('para ti','for you')} · ${c.cacao_act_friend||15} ${CA} ${T('para tu amigo','for your friend')}</small></div></li>
 <li><span>3</span><div><b>${T('Llega al nivel 10','Reaches level 10')}</b><small>${c.cacao_l10_inv||40} ${CA} ${T('para ti','for you')} · ${c.cacao_l10_friend||25} ${CA} ${T('para tu amigo','for your friend')}</small></div></li></ol>
 <b class="cc-h3">${T('Metas de embajador','Ambassador goals')} · ${r.active} ${T('activos','active')}</b>
 <div class="cc-gl">${(r.goals||[]).map(g=>`<div class="${g.done?'yes':''}"><b>${g.n} 🤝</b><img src="${g.item==='p_embajador'?P+'hat_cc_embajador.webp':IMG+'cacao.webp'}" alt=""><small>${g.item==='t_embajador'?T('Título «Embajador catracho»','“Catracho ambassador” title'):g.item==='p_embajador'?T('Sombrero exclusivo','Exclusive hat'):T(`Marco + ${g.cacao} cacao`,`Frame + ${g.cacao} cacao`)}</small><div class="cc-pb"><i style="width:${Math.min(100,r.active/g.n*100)}%"></i></div></div>`).join('')}</div>
 <b class="cc-h3">${T('Amigos que entraron con tu código','Friends who joined with your code')} (${(r.friends||[]).length})</b>${k.pending?`<p class="cc-note">${T(`${k.pending} todavía no han jugado. Puedes recordarles (1 vez al día cada uno, ${k.nudges_left} recordatorios más hoy).`,`${k.pending} have not played yet. You can remind them (once a day each, ${k.nudges_left} more reminders today).`)}</p>`:''}
 ${(r.friends||[]).length?`<ul class="cc-fr">${r.friends.map(f=>`<li class="${f.blocked?'bl':''}"><img src="${window.avImg?avImg(f.av):'img/hero.jpg'}" alt="" onerror="this.src='img/pet/avatar.webp'"><span><b>${esc(f.nick)}</b><small>${f.blocked?T('No cuenta para premios (revisión automática)','Does not count for rewards (automatic check)'):
  `${st(true,T('Registro','Sign-up'))} ${st(f.active,T(`Activo (${Math.min(f.days,c.active_days||3)}/${c.active_days||3} días · nivel ${f.lvl})`,`Active (${Math.min(f.days,c.active_days||3)}/${c.active_days||3} days · level ${f.lvl})`))} ${st(f.l10,T('Nivel 10','Level 10'))}${f.waiting?` · ${T('premio la próxima semana','reward next week')}`:''}`}</small></span>${f.cacao?`<b>+${f.cacao} ${CA}</b>`:''}${f.blocked?'':`<div class="cc-frs"><em class="${f.played?'ok':'wait'}">${f.played?T('✅ Ya jugó','✅ Already played'):T('⏳ Le falta jugar','⏳ Has not played yet')}</em>${f.played?'':!f.push?`<small class="np">${T('No tiene avisos activados','Notifications are off')}</small>`:f.nudged?`<small class="np">${T('Ya le recordaste hoy','Reminded today')}</small>`:`<button type="button" class="cc-mbtn nd" data-nd="${f.rid}">🔔 ${T('Recordarle','Remind')}</button>`}</div>`}</li>`).join('')}</ul>`:`<p class="cc-note">${T('Todavía no has invitado a nadie. ¡Comparte tu código!','You have not invited anyone yet. Share your code!')}</p>`}
 ${r.can_use?`<b class="cc-h3">${T('¿Te invitó alguien?','Did someone invite you?')}</b><form class="cc-form row" id="ccIF"><input id="ccII" maxlength="6" autocomplete="off" placeholder="${T('Código','Code')}" aria-label="${T('Código de tu amigo','Your friend\'s code')}"><button class="cc-mbtn go">${T('Usar','Use')}</button></form>`:''}
 ${r.me_friend?`<p class="cc-note">${T('Entraste con el código de un amigo','You joined with a friend\'s code')}: ${r.me_friend.blocked?T('no cuenta para premios.','does not count for rewards.'):`${st(true,'')} ${st(r.me_friend.active,T('activo','active'))} ${st(r.me_friend.l10,T('nivel 10','level 10'))}`}</p>`:''}
 <div class="cc-warn">👨‍👩‍👧 ${T(`Invita solo a personas que conoces, con permiso de un adulto. Los tokens y el cacao se dan por máximo ${c.week_max||2} amigos por semana (los demás esperan); los boletos cuentan a todos tus amigos que juegan. Las cuentas repetidas o desde el mismo teléfono no cuentan.`,`Only invite people you know, with an adult's permission. Tokens and cacao are given for up to ${c.week_max||2} friends per week (the rest wait); tickets count all your friends who play. Duplicate accounts or accounts from the same phone do not count.`)}</div>`;
 say('invita',{p:.6});
 $('ccIS').onclick=async()=>{try{H().track('ref_share')}catch(e){}if(navigator.share){try{await navigator.share({title:'Honduras Secreta',text:msg,url:link})}catch(e){}}else{try{await navigator.clipboard.writeText(msg);toast(T('¡Mensaje copiado!','Message copied!'))}catch(e){}}};
 box.querySelectorAll('[data-nd]').forEach(b=>b.onclick=async()=>{pop();b.disabled=true;try{await rpc('ref_nudge',{rid:+b.dataset.nd});toast(T('🔔 ¡Listo! Le mandamos un aviso','🔔 Done! We sent them a reminder'),1);
  const s=document.createElement('small');s.className='np';s.textContent=T('Ya le recordaste hoy','Reminded today');b.replaceWith(s)}catch(x){const m=String(x.message||'');b.disabled=false;
  toast(/avisos activados/.test(m)?T('No tiene avisos activados','Notifications are off'):/recordaste/.test(m)?T('Ya le recordaste hoy','You already reminded them today'):/máximo/.test(m)?T('Llegaste al máximo de recordatorios de hoy','You reached today\'s reminder limit'):/ya jugó/.test(m)?T('Tu amigo ya jugó','Your friend already played'):errTxt(x))}});
 $('ccIC').onclick=async()=>{try{await navigator.clipboard.writeText(link);toast(T('¡Enlace copiado!','Link copied!'))}catch(e){toast(link,5000)}};
 const f=$('ccIF');if(f)f.onsubmit=async e=>{e.preventDefault();const v=$('ccII').value.trim().toUpperCase();if(!/^[A-Z2-9]{6}$/.test(v)){toast(T('El código tiene 6 letras o números','The code has 6 letters or numbers'));return}
  try{const d=await rpc('ref_redeem',{code:v,dev:dev()});if(d.added)H().setPts(d.points);toast(d.fichas_added?T(`¡Bienvenida! +${d.fichas_added} tokens`,`Welcome! +${d.fichas_added} tokens`):T('Código usado','Code used'),1);load();invite(box)}catch(x){toast(String(x.message||'').includes('propio')?T('No puedes usar tu propio código','You cannot use your own code'):String(x.message||'').includes('Ya usaste')?T('Ya usaste un código de amigo','You already used a friend\'s code'):T('Ese código no se puede usar','That code cannot be used'))}}}
function inviteSheet(){const sh=sheet(head('🤝 '+T('Invita amigos','Invite friends'))+'<div id="ccInvB"></div>','inv');invite($('ccInvB'))}

/* ===================== MODO RETO ===================== */
const TIER=[['facil',T('Fácil','Easy'),'🟢'],['medio',T('Medio','Medium'),'🟠'],['hard','Hardcore','🔴']];
function goalTxt(g,k,rc){const c=((rc.games||{})[g]||{})[k]||{};const MEML=[null,[4,45,12],[6,60,16],[8,80,20],[10,100,24],[12,120,28],[12,105,26],[12,95,25],[12,85,24]];
 if(g==='vuelo')return T(`Haz ${c.goal} puntos empezando en la zona ${(c.zb||0)+1} (más rápido y más angosto)`,`Score ${c.goal} starting in zone ${(c.zb||0)+1} (faster and narrower)`);
 if(g==='atrapa')return T(`Junta ${18+(c.lv||1)*7} puntos en 40 s sin perder las 3 vidas (más rápido, más piedras)`,`Get ${18+(c.lv||1)*7} points in 40 s without losing all 3 lives (faster, more rocks)`);
 if(g==='memoria'){const m=MEML[c.lv||1];return T(`${m[0]} parejas en ${m[1]} s con máximo ${m[2]} movimientos`,`${m[0]} pairs in ${m[1]} s with max ${m[2]} moves`)}
 if(g==='trivia')return T(`Acierta ${c.need} de 5 preguntas difíciles, ${c.tl} s por pregunta${c.need>=5?' · un error y pierdes':''}`,`Get ${c.need} of 5 hard questions right, ${c.tl} s each${c.need>=5?' · one mistake and you lose':''}`);return ''}
async function retoPick(g){if(!logged())return needAcc();if(!ST)await load();const s=ST||{},rc=s.reto||{},tiers=rc.tiers||{};let tier='facil',bet=(tiers.facil||{}).min||2;
 say('retoPick',{p:.7});
 const draw=()=>{const t=tiers[tier]||{},prize=Math.ceil(bet*(t.m||1)),left=Math.max(0,(rc.cacao_day||30)-(s.reto_cacao_today||0)),ca=Math.max(0,Math.min(t.cap||0,Math.floor(bet*(t.c||0)),left)),rl=Math.max(0,(rc.day_max||10)-(s.reto_today||0));
  const sh=sheet(head(`🎯 ${T('Modo Reto','Challenge Mode')} · ${esc(gName(g))}`)+`
  <div class="cc-tiers">${TIER.map(([k,l,ic])=>{const x=tiers[k]||{};return `<button type="button" data-k="${k}" aria-pressed="${k===tier}" class="t-${k}"><b>${ic} ${l}</b><span>${mx(x.m||1)}</span><small>${T('mín.','min')} ${x.min} ${FI}</small></button>`}).join('')}</div>
  <div class="cc-goal">🎯 ${esc(goalTxt(g,tier,rc))}</div>
  <div class="cc-bet"><button type="button" data-d="-1" aria-label="${T('Menos','Less')}">−</button><div>${FI}<b>${bet}</b><small>${T('tokens en juego','tokens in play')}</small></div><button type="button" data-d="1" aria-label="${T('Más','More')}">+</button></div>
  <div class="cc-prz"><span>${T('Si cumples','If you make it')}</span><b>${FI} ${prize}</b><b>${CA} +${ca}</b></div>
  <p class="cc-note c">${T(`Si no cumples, pierdes los ${bet} tokens. Tienes ${fmt(s.fichas)} tokens · retos hoy: ${rl} · cacao de retos hoy: ${s.reto_cacao_today||0}/${rc.cacao_day||30}`,`If you miss, you lose the ${bet} tokens. You have ${fmt(s.fichas)} tokens · challenges left today: ${rl} · challenge cacao today: ${s.reto_cacao_today||0}/${rc.cacao_day||30}`)}</p>
  <button type="button" class="cc-cta big" id="ccRGo" ${(s.fichas||0)<bet||!rl?'disabled':''}>${(s.fichas||0)<bet?T('Te faltan tokens','Not enough tokens'):!rl?T('Vuelve mañana','Come back tomorrow'):T('¡Acepto el reto!','I accept the challenge!')}</button>
  ${(s.fichas||0)<bet?`<button type="button" class="cc-cta alt" id="ccRGet">🎁 ${T('Conseguir tokens','Get tokens')}</button>`:''}
  <p class="cc-note c">${T('Sin azar: la meta la fija el servidor y revisa tu puntaje.','No luck involved: the server sets the goal and checks your score.')}</p>`,'reto');
  sh.querySelectorAll('[data-k]').forEach(b=>b.onclick=()=>{pop();tier=b.dataset.k;const x=tiers[tier]||{};bet=Math.max(x.min||2,Math.min(x.max||20,bet));if(tier==='hard')say('hard',{force:1});draw()});
  sh.querySelectorAll('[data-d]').forEach(b=>b.onclick=()=>{const x=tiers[tier]||{},st=bet>=10?5:bet>=6?2:1;bet=Math.max(x.min||2,Math.min(x.max||20,bet+(+b.dataset.d)*st));sx('coin',.3);draw()});
  const gt=$('ccRGet');if(gt)gt.onclick=()=>{pop();getFichas()};
  $('ccRGo').onclick=async()=>{const b=$('ccRGo');b.disabled=true;try{const r=await rpc('reto_start',{g,tier,bet});s.fichas=r.fichas;pills();sheet(false);sx('streak_up',.7);
   if(!G())return;if(!document.querySelector('#gmRoot.on'))G().open();setTimeout(()=>G().reto(g,{run:r.run,cfg:r.cfg}),document.querySelector('#gmRoot.on')?0:400)}catch(e){toast(errTxt(e));b.disabled=false}}};
 draw()}
function retoBlock(x,g){if(!x||x.error&&!x.game)return `<div class="cc-rres ko">${T('Este reto no se pudo validar. Revisa tu conexión.','This challenge could not be validated. Check your connection.')}</div>`;
 setTimeout(()=>{if(x.win){say('retoWin',{force:1});sx('reveal_epico');G()&&G().confetti()}else say('retoLose',{force:1,p:.8});load()},500);
 if(!x.ok)return `<div class="cc-rres ko">⚠️ ${T('El servidor no pudo validar este puntaje, así que no cuenta. Perdiste los tokens del reto.','The server could not validate this score, so it does not count. You lost the challenge tokens.')}</div>`;
 return x.win?`<div class="cc-rres yes"><b>✅ ${T('¡Reto cumplido!','Challenge complete!')}</b><span>${FI}+${x.payout} · ${CA}+${x.cacao_won}</span><small>${T('Saldo','Balance')}: ${fmt(x.fichas)} ${FI} · ${fmt(x.cacao)} ${CA}</small></div>`
  :`<div class="cc-rres ko"><b>❌ ${T('Reto no cumplido','Challenge missed')}</b><span>${T(`Perdiste ${x.bet} tokens`,`You lost ${x.bet} tokens`)}</span><small>${T('¡La práctica en el modo normal es gratis!','Practicing in normal mode is free!')}</small></div>`}
function getFichas(){const s=ST||{};sheet(head('🎁 '+T('Conseguir tokens','Get tokens'))+`<ul class="cc-list">
 <li><span>🎁 ${T('Premio del día','Daily reward')}</span>${s.daily_ready?`<button class="cc-mbtn go" type="button" id="ccGD">+${s.daily_amt}</button>`:'<b>✓</b>'}</li>
 <li><span>📺 ${T('Ver un episodio completo','Watch a full episode')}</span><b>+3 ${FI}</b></li><li><span>⭐ ${T('Misiones','Missions')}</span><b>+2 ${FI}</b></li>
 <li><span>📱 ${T('Seguir cada red social (una vez, con captura)','Follow each social network (once, with a screenshot)')}</span><b>+15 ${FI}</b></li><li><span>🐾 ${T('Cuidar a Colmillín','Care for Colmillín')}</span><b>+2 ${FI}</b></li>
 <li><span>🤝 ${T('Invitar amigos','Invite friends')}</span><button class="cc-mbtn go" type="button" id="ccGI">${T('Invitar','Invite')}</button></li></ul>`);
 const d=$('ccGD');if(d)d.onclick=daily;$('ccGI').onclick=inviteSheet}

/* ===================== ¡CRUZÁ, COLMILLÍN! ===================== */
const ZN=[
 {es:'Bulevar de Tegucigalpa',en:'Tegucigalpa boulevard',bg:'bg_tegus',ob:['s_bus','s_moto'],mus:'colonial',road:'#4a4f5a',v:'z0'},
 {es:'Río Plátano',en:'Río Plátano',bg:'bg_platano',ob:['s_log','s_croc'],mus:'selva',road:'#2f7d8f',v:'z1'},
 {es:'Roatán',en:'Roatán',bg:'bg_roatan',ob:['s_boat'],mus:'caribe',road:'#1aa3c8',v:'z2'},
 {es:'Copán Ruinas',en:'Copán Ruins',bg:'bg_copan',ob:['s_ball'],mus:'ruinas',road:'#9b8467',v:'z3'},
 {es:'Carnaval de La Ceiba',en:'La Ceiba carnival',bg:'bg_ceiba',ob:['s_float'],mus:'caribe',road:'#7b3fa0',v:'z4'}];
const IM={};function img(src){if(!IM[src]){const i=new Image();i.decoding='async';i.src=src;IM[src]=i}return IM[src]}
const ok=i=>i&&i.complete&&i.naturalWidth>0;
let CZ=null;
function openCruza(){if(!logged()){if(!ST||!ST.lv){load().then(()=>{if(ST&&ST.lv)openCruza();else toast(T('Revisa tu conexión e inténtalo otra vez','Check your connection and try again'))});return}
  if(!DEMO||DEMO.f<2){DEMO={f:100,run:null};}ST.fichas=DEMO.f;ST.seen_help=!!localStorage.getItem('cc_help_g');localStorage.setItem('cc_help_g','1');
  toast(T('Modo práctica: juegas con 100 tokens de práctica. Crea tu cuenta para ganar de verdad','Practice mode: you play with 100 practice tokens. Create your account to win for real'),1)}
 try{G()&&G().warm()}catch(e){}ZN.forEach(z=>{img(IMG+z.bg+'.webp');z.ob.forEach(o=>img(IMG+o+'.webp'))});['c_happy_h','c_surprised_h','c_dizzy_h','c_wave_h'].forEach(n=>img(P+n+'.webp'));
 if(CZ)CZ.stop();const root=document.createElement('div');root.id='ccRoot';root.className='cc-root notr';root.setAttribute('role','dialog');root.setAttribute('aria-modal','true');root.setAttribute('aria-label','¡Cruzá, Colmillín!');
 root.innerHTML=`<canvas class="cc-cv"></canvas><div class="cc-top"><button type="button" class="cc-x" id="ccX" aria-label="${T('Volver','Back')}">‹</button><b>¡Cruzá, Colmillín!</b><span class="cc-pill">${FI}<b data-ccf>${fmt((ST||{}).fichas)}</b>${CA}<b data-ccc>${fmt((ST||{}).cacao)}</b></span><button type="button" class="cc-x" id="ccQ" aria-label="${T('¿Cómo funciona?','How does it work?')}">?</button></div>
 <div class="cc-zone" id="ccZone"><b></b></div><div class="cc-hud" id="ccHud" hidden><span id="ccHm">×1</span><small id="ccHs"></small></div>
 <div class="cc-bot" id="ccBot"></div><div class="cc-say" id="ccSay"></div>`;
 document.body.appendChild(root);document.body.classList.add('ccOn');requestAnimationFrame(()=>root.classList.add('on'));
 CZ=Cruza(root);$('ccX').onclick=()=>{pop();CZ.back()};$('ccQ').onclick=()=>{pop();help()};
 if(!logged()){const d=document.createElement('button');d.type='button';d.className='cc-demo';d.innerHTML=T('🎮 Práctica · <b>Crea tu cuenta</b> y guarda lo que ganas','🎮 Practice · <b>Create your account</b> to keep what you win');d.onclick=()=>{pop();closeCruza();try{G()&&G().close()}catch(e){}setTimeout(()=>H().openAcc(),300)};root.appendChild(d)}
 if(ST&&!ST.seen_help)setTimeout(help,400)}

function Cruza(root){const cv=root.querySelector('canvas'),x=cv.getContext('2d'),bot=$('ccBot');let W=0,Hh=0,dpr=1,raf=0,last=0,alive=true;
 const fit=()=>{dpr=Math.min(2,devicePixelRatio||1);W=root.clientWidth;Hh=root.clientHeight;cv.width=Math.round(W*dpr);cv.height=Math.round(Hh*dpr);cv.style.width=W+'px';cv.style.height=Hh+'px';x.setTransform(dpr,0,0,dpr,0,0)};fit();addEventListener('resize',fit);
 const s=ST||{};const LV=s.lv||{};let lvl=localStorage.getItem('cc_lvl')||'facil';if(!LV[lvl])lvl='facil';let bet=Math.max((LV[lvl]||{}).min||2,+(localStorage.getItem('cc_bet')||0)||((LV[lvl]||{}).min||2));
 let R=null,step=0,mode='setup',busy=false,lastStep=0,lane=[],cam=0,camT=0,bird={k:0,hop:0,t:0,from:0,to:0,sq:0,dead:0,x:0},parts=[],floats=[],hitObj=null,crashAt=null,shake=0,zoneShown=-1,bannerT=0,tt=0;
 const LH=()=>Math.max(78,Math.min(118,Hh/7.2));
 const N=()=>R?R.n:(LV[lvl]||{}).n||16;
 const zOf=k=>Math.min(4,Math.max(0,Math.floor((Math.max(1,k)-1)*5/N())));
 const mults=()=>R?R.mult:(LV[lvl]||{}).mult||[];
 const gran=k=>{const L=LV[lvl]||{};return Math.max(0,Math.min(Math.floor((L.cap||1)*10*k),Math.floor(bet*(L.t||0)*k)))};
 /* carriles: tráfico decorativo. El resultado NO depende de esto: lo decide el servidor */
 function mkLanes(){lane=[];const n=N(),hard=lvl==='hard'?1.35:lvl==='medio'?1.15:1;for(let k=0;k<=n+2;k++){const z=ZN[zOf(k)],dir=k%2?1:-1;lane.push({k,z,dir,v:(60+Math.random()*70+k*3)*hard,objs:[],next:Math.random()*1.5,stop:false})}}
 function spawnIn(l,force){const z=l.z,spr=z.ob[Math.floor(Math.random()*z.ob.length)],h=LH()*.72,im=img(IMG+spr+'.webp'),w=ok(im)?h*im.naturalWidth/im.naturalHeight:h*1.6;
  const o={spr,w:Math.min(w,W*.55),h,x:l.dir>0?-w-10:W+10};if(force){o.x=l.dir>0?W/2-o.w*1.9:W/2+o.w*.9;o.hit=true}l.objs.push(o);return o}
 mkLanes();
 const laneY=k=>Hh*.68-(k*LH())+cam;
 function drawBg(){const z0=zOf(Math.max(1,bird.k||1));x.fillStyle='#2d6b3a';x.fillRect(0,0,W,Hh);
  const lh=LH(),first=Math.floor((cam-Hh*.32)/lh)-2,lastK=Math.min(lane.length+3,first+Math.ceil(Hh/lh)+4);
  for(let k=first;k<=lastK;k++){const l=lane[Math.max(0,Math.min(lane.length-1,k))],y=laneY(k)-lh/2;const im=img(IMG+l.z.bg+'.webp');
   if(ok(im)){const sw=im.naturalWidth,sh=sw*lh/W,sy=((((k+9)*sh*1.37)%(im.naturalHeight-sh))+(im.naturalHeight-sh))%(im.naturalHeight-sh);x.drawImage(im,0,sy,sw,sh,0,y,W,lh+1)}else{x.fillStyle=k%2?'#3f7f48':'#4b8c52';x.fillRect(0,y,W,lh+1)}
   if(k>0&&k<=N()){x.fillStyle=l.z.road;x.globalAlpha=.42;x.fillRect(0,y+lh*.12,W,lh*.76);x.globalAlpha=1;x.fillStyle='rgba(255,255,255,.55)';for(let i=0;i<W;i+=38)x.fillRect(i+(k%2)*19,y+lh*.5-1.5,18,3)}
   if(k<=0||k>N()){x.fillStyle='rgba(255,255,255,.22)';x.fillRect(0,y,W,lh)}}
  return z0}
 function drawPads(){const lh=LH(),m=mults();for(let k=1;k<=N();k++){const y=laneY(k);if(y<-lh||y>Hh+lh)continue;const passed=k<=step,cur=k===step+1&&mode==='play',boom=crashAt===k;
  const r=lh*.36;x.beginPath();x.ellipse(W/2,y+lh*.05,r*1.25,r*.85,0,0,Math.PI*2);x.fillStyle=boom?'#d9372b':passed?'#f4b10e':cur?'#fff':'rgba(255,255,255,.82)';x.fill();x.lineWidth=3;x.strokeStyle=passed?'#a8740a':cur?'#cb194e':'rgba(0,0,0,.18)';x.stroke();
  x.fillStyle=passed?'#5a3b00':boom?'#fff':'#20304a';x.font=`900 ${Math.round(lh*.22)}px Nunito,system-ui`;x.textAlign='center';x.textBaseline='middle';x.fillText(mx(m[k-1]||1),W/2,y+lh*.02);
  const g=gran(k);if(g>=1){x.font=`800 ${Math.round(lh*.13)}px Nunito,system-ui`;x.fillStyle=passed?'#5a3b00':'#6b4a2b';x.fillText((g>=10?(g/10).toFixed(g%10?1:0):'·'+g)+(g>=10?' 🍫':' g'),W/2,y+lh*.25)}}
  const yF=laneY(N()+1);if(yF>-lh){x.font=`900 ${Math.round(lh*.26)}px Nunito,system-ui`;x.fillStyle='#fff';x.textAlign='center';x.fillText('🏁 '+T('¡Meta!','Finish!'),W/2,yF)}}
 function drawObjs(dt){const lh=LH();for(const l of lane){const y=laneY(l.k);const vis=y>-lh*1.5&&y<Hh+lh*1.5;if(l.k===0||l.k>N())continue;
  l.stop=l.k===bird.k&&!bird.dead&&mode!=='setup';
  if(vis||l.objs.length){l.next-=dt;if(l.next<=0&&vis&&!l.stop){spawnIn(l);l.next=1.6+Math.random()*2.2}}
  for(const o of l.objs){let v=l.v*l.dir*(o.hit?2.6:1);
   if(l.stop&&!o.hit){const front=l.dir>0?o.x+o.w:o.x,lim=l.dir>0?W/2-lh*.75:W/2+lh*.75;if((l.dir>0&&front<lim&&front+v*dt>=lim)||(l.dir<0&&front>lim&&front+v*dt<=lim))v=0;else if(l.dir>0?front>=lim-1&&front<W/2:front<=lim+1&&front>W/2)v=0}
   o.x+=v*dt;if(!vis)continue;const im=img(IMG+o.spr+'.webp');const yy=y-o.h*.55;
   if(ok(im)){if(l.dir<0){x.save();x.translate(o.x+o.w,yy);x.scale(-1,1);x.drawImage(im,0,0,o.w,o.h);x.restore()}else x.drawImage(im,o.x,yy,o.w,o.h)}else{x.fillStyle='#c33';x.fillRect(o.x,yy,o.w,o.h)}}
  l.objs=l.objs.filter(o=>o.x>-o.w-40&&o.x<W+o.w+40)}
  if(lane[bird.k]&&lane[bird.k].stop&&!bird.dead){const y=laneY(bird.k);x.font=`${Math.round(lh*.26)}px system-ui`;x.textAlign='center';x.fillText('🚧',W/2-lh*.95,y+lh*.12);x.fillText('🚧',W/2+lh*.95,y+lh*.12)}}
 function drawBird(dt){const lh=LH();let y;bird.t+=dt;
  if(bird.hop>0){bird.hop=Math.max(0,bird.hop-dt/.36);const p=1-bird.hop,e=p<.5?2*p*p:1-Math.pow(-2*p+2,2)/2;y=laneY(bird.from)+(laneY(bird.to)-laneY(bird.from))*e-Math.sin(p*Math.PI)*lh*.55;if(bird.hop===0){bird.k=bird.to;bird.sq=1}}
  else y=laneY(bird.k);
  let sx_=1,sy_=1;if(bird.hop>0){const p=1-bird.hop;sx_=p<.15?1.18:.88;sy_=p<.15?.82:1.14}else if(bird.sq>0){bird.sq=Math.max(0,bird.sq-dt*5);sx_=1+.22*bird.sq;sy_=1-.2*bird.sq}else if(!bird.dead){sy_=1+Math.sin(bird.t*4)*.025;sx_=2-sy_}
  if(bird.dead){bird.dead=Math.min(1,bird.dead+dt*2);sx_=1.35;sy_=.45}
  const s=lh*1.05,im=img(P+(bird.dead?'c_dizzy_h':bird.hop>0?'c_surprised_h':'c_happy_h')+'.webp');x.save();x.translate(W/2+bird.x,y+lh*.18);x.scale(sx_,sy_);
  x.fillStyle='rgba(0,0,0,.18)';x.beginPath();x.ellipse(0,0,s*.32,s*.08,0,0,Math.PI*2);x.fill();if(ok(im))x.drawImage(im,-s/2,-s*.95,s,s);x.restore();return y}
 function burst(cx,cy,n,cols,sp){for(let i=0;i<n;i++){const a=Math.random()*6.28,v=(sp||220)*(.4+Math.random());parts.push({x:cx,y:cy,vx:Math.cos(a)*v,vy:Math.sin(a)*v-120,l:.8+Math.random()*.5,c:cols[i%cols.length],r:3+Math.random()*4})}}
 function drawParts(dt){for(const q of parts){q.vy+=520*dt;q.x+=q.vx*dt;q.y+=q.vy*dt;q.l-=dt;x.globalAlpha=Math.max(0,Math.min(1,q.l*2));x.fillStyle=q.c;x.fillRect(q.x-q.r/2,q.y-q.r/2,q.r,q.r)}x.globalAlpha=1;parts=parts.filter(q=>q.l>0);
  for(const f of floats){f.y-=60*dt;f.l-=dt;x.globalAlpha=Math.min(1,f.l*2);x.font=`900 ${f.sz||24}px Nunito,system-ui`;x.textAlign='center';x.lineWidth=5;x.strokeStyle='#5a1630';x.strokeText(f.t,f.x,f.y);x.fillStyle=f.c||'#fff';x.fillText(f.t,f.x,f.y)}x.globalAlpha=1;floats=floats.filter(f=>f.l>0)}
 function frame(ts){if(!alive)return;raf=requestAnimationFrame(frame);const dt=Math.min(.033,(ts-(last||ts))/1000);last=ts;tt+=dt;
  camT=Math.max(0,(bird.hop>0?bird.to:bird.k)*LH()-LH()*.2);cam+=(camT-cam)*Math.min(1,dt*6);
  if(shake>0)shake=Math.max(0,shake-dt*40);x.save();if(shake)x.translate((Math.random()-.5)*shake,(Math.random()-.5)*shake);
  drawBg();drawPads();drawObjs(dt);const by=drawBird(dt);
  if(hitObj&&!bird.dead&&Math.abs(hitObj.x+hitObj.w/2-W/2)<hitObj.w*.45){bird.dead=.01;shake=16;sx('ball_hit',.9);sx('tail_ouch',.7);buzz([50,30,80]);burst(W/2,by,28,['#cb194e','#ff8a00','#f4b10e','#2f7fd1']);hitObj=null;setTimeout(()=>lostUI(),650)}
  drawParts(dt);x.restore();
  const z=zOf(Math.max(1,bird.hop>0?bird.to:bird.k));if(z!==zoneShown&&mode!=='setup'){zoneShown=z;zoneBanner(z)}}
 raf=requestAnimationFrame(frame);
 function zoneBanner(i){const z=ZN[i],e=$('ccZone');e.querySelector('b').textContent='📍 '+(EN()?z.en:z.es);e.classList.remove('on');void e.offsetWidth;e.classList.add('on');try{G()&&G().music(z.mus)}catch(e){}if(i>0)sx('streak_up',.5);say(z.v,{gap:1200})}
 function hud(){const h=$('ccHud');if(mode==='setup'){h.hidden=true;return}h.hidden=false;const m=step?mults()[step-1]:1;$('ccHm').textContent=mx(m);
  const g=gran(step);$('ccHs').innerHTML=step?`${FI}${Math.floor(bet*m)} · ${CA}${(g/10).toFixed(1)}`:T(`${bet} tokens en juego`,`${bet} tokens in play`)}
 /* --- pantalla de preparación --- */
 function setup(){mode='setup';R=null;step=0;crashAt=null;bird={k:0,hop:0,t:0,from:0,to:0,sq:0,dead:0,x:0};cam=0;mkLanes();hud();const s=ST||{},L=LV[lvl]||{};bet=Math.max(L.min||2,Math.min(s.bet_max||100,bet));
  const LN={facil:[T('Fácil','Easy'),'🟢'],medio:[T('Medio','Medium'),'🟠'],hard:['Hardcore','🔴']};
  const max=(L.mult||[]).slice(-1)[0]||1,gl=(s.goals||[]);
  bot.className='cc-bot setup';bot.innerHTML=`<div class="cc-lvls">${['facil','medio','hard'].filter(k=>LV[k]).map(k=>{const Q=LV[k];return `<button type="button" data-l="${k}" aria-pressed="${k===lvl}" class="t-${k}"><b>${LN[k][1]} ${LN[k][0]}</b><span>${Q.n} ${T('casillas','tiles')} · ${T('hasta','up to')} ${mx(Q.mult[Q.n-1])}</span><small>${T('1.ª casilla','1st tile')}: ${Q.reach[0]}% · ${T('mín.','min')} ${Q.min} ${FI}</small></button>`}).join('')}</div>
  <div class="cc-bet"><button type="button" data-d="-1" aria-label="${T('Menos','Less')}">−</button><div>${FI}<b>${bet}</b><small>${T('tokens en juego','tokens in play')}</small></div><button type="button" data-d="1" aria-label="${T('Más','More')}">+</button></div>
  <div class="cc-chips">${[L.min||2,5,10,20,50].filter((v,i,a)=>a.indexOf(v)===i&&v>=(L.min||2)).map(v=>`<button type="button" data-v="${v}" aria-pressed="${v===bet}">${v}</button>`).join('')}</div>
  <p class="cc-note c">${T(`Premio máximo: ${FI}${Math.floor(bet*max)} + ${CA}${(gran(L.n)/10).toFixed(1)} · Tienes ${fmt(s.fichas)} tokens`,`Top prize: ${FI}${Math.floor(bet*max)} + ${CA}${(gran(L.n)/10).toFixed(1)} · You have ${fmt(s.fichas)} tokens`)}</p>
  <button type="button" class="cc-cta big go" id="ccGo" ${(s.fichas||0)<bet?'disabled':''}>${(s.fichas||0)<bet?T('Te faltan tokens','Not enough tokens'):'🦜 '+T('¡A cruzar!','Let\'s cross!')}</button>
  <div class="cc-rowb">${(s.fichas||0)<bet?`<button type="button" class="cc-link" data-a="get">🎁 ${T('Conseguir tokens','Get tokens')}</button>`:''}<button type="button" class="cc-link" data-a="odds">📊 ${T('Probabilidades','Odds')}</button><button type="button" class="cc-link" data-a="goals">🎯 ${T('Metas','Goals')} ${gl.filter(g=>g.done).length}/${gl.length}</button><button type="button" class="cc-link" data-a="rank">🏆 ${T('Ranking','Ranking')}</button></div>`;
  bot.onclick=e=>{const b=e.target.closest('button');if(!b)return;
   if(b.dataset.l){pop();lvl=b.dataset.l;localStorage.setItem('cc_lvl',lvl);if(lvl==='hard')say('hard',{force:1});setup();return}
   if(b.dataset.d){const st=bet>=20?5:bet>=10?2:1;bet+=(+b.dataset.d)*st;sx('coin',.3);localStorage.setItem('cc_bet',bet);setup();return}
   if(b.dataset.v){bet=+b.dataset.v;sx('coin',.3);localStorage.setItem('cc_bet',bet);setup();return}
   if(b.id==='ccGo'){start();return}const a=b.dataset.a;pop();if(a==='odds')odds();if(a==='rank')board('mult',lvl);if(a==='goals')goals();if(a==='get')getFichas()}}
 function goals(){const s=ST||{},A={primer_cobro:['Primer premio guardado','First prize saved',5],tegus:['Saliste de Tegus','Left Tegus',5],racha5:['Racha de 5','5 streak',15],valiente:['×5 en Hardcore','×5 on Hardcore',20],honduras:['Cruzaste toda Honduras','Crossed all of Honduras',25],leyenda:['Leyenda Hardcore','Hardcore legend',100],retador:['Primer reto cumplido','First challenge done',10],hardcore:['Reto Hardcore','Hardcore challenge',30]};const has=new Set(s.ach||[]);
  sheet(head('🎯 '+T('Metas y logros','Goals and achievements'))+`<b class="cc-h3">${T('Metas de hoy','Today\'s goals')} · +${s.goal_amt||5} ${FI} ${T('cada una','each')}</b><ul class="cc-list">${(s.goals||[]).map(g=>`<li class="${g.done?'yes':''}"><span>${g.done?'✅':'⬜'} ${esc(EN()?g.en:g.es)}</span><b>${g.prog}/${g.n}</b></li>`).join('')}</ul>
  <b class="cc-h3">${T('Metas de la semana (cacao)','Weekly goals (cacao)')}</b><ul class="cc-list">${(s.weekly||[]).map(w=>`<li class="${w.done?'yes':''}"><span>${w.done?'✅':'⬜'} ${{dias5:T('Recoge el premio del día 5 días','Collect the daily reward 5 days'),misiones8:T('Completa 8 misiones','Complete 8 missions'),episodios3:T('Mira 3 episodios completos','Watch 3 full episodes')}[w.id]||w.id}</span><b>${w.prog}/${w.n} · +${w.cacao} ${CA}</b></li>`).join('')}</ul>
  <b class="cc-h3">${T('Logros','Achievements')}</b><div class="cc-ach">${Object.entries(A).map(([k,a])=>`<span class="${has.has(k)?'on':''}"><b>${has.has(k)?'🏅':'🔒'}</b>${EN()?a[1]:a[0]}<small>+${a[2]} ${FI}</small></span>`).join('')}</div>
  <p class="cc-note c">${T(`Mejor racha guardando: ${s.best_streak||0}`,`Best saving streak: ${s.best_streak||0}`)}</p>`)}
 async function start(){if(busy)return;busy=true;const b=$('ccGo');if(b)b.disabled=true;
  try{R=await rpc('cruza_start',{lvl,bet});ST.fichas=R.fichas;pills();mode='play';step=0;crashAt=null;mkLanes();zoneShown=-1;say('start',{force:1});sx('streak_up',.5);playUI()}catch(e){toast(errTxt(e));if(b)b.disabled=false}busy=false}
 function playUI(){hud();const m=mults(),can=step?Math.floor(bet*m[step-1]):0,g=gran(step),nx=m[step]||m[m.length-1];
  bot.className='cc-bot pl';bot.innerHTML=`<button type="button" class="cc-cta big save" id="ccCash" ${step?'':'disabled'}>💰 ${T('Guardar','Save')} ${step?`<b>${FI}${can}</b><small>+${(g/10).toFixed(1)} ${CA}</small>`:''}</button>
  <button type="button" class="cc-cta big jump" id="ccJump">🦜 ${T('¡Saltá!','Jump!')} <b>${mx(nx)}</b><small>${step+1}/${N()}</small></button>`;
  $('ccJump').onclick=jump;$('ccCash').onclick=cash}
 async function jump(){if(busy||mode!=='play'||bird.hop>0)return;const now=performance.now();if(now-lastStep<380)return;busy=true;lastStep=now;const k=step+1;
  $('ccJump').disabled=true;$('ccCash').disabled=true;bird.from=bird.k;bird.to=k;bird.hop=1;sx('wing',.6);buzz(10);
  let r;const ask=()=>rpc('cruza_step',{run:R.run,k});try{try{r=await ask()}catch(e){if(!/despacio/.test(e.message||''))throw e;await new Promise(o=>setTimeout(o,420));r=await ask()}lastStep=performance.now()}catch(e){toast(errTxt(e));bird.hop=0;bird.to=bird.k;busy=false;playUI();return}
  if(!r.safe){crashAt=k;mode='lost';const l=lane[k];hitObj=spawnIn(l,true);setTimeout(()=>{if(hitObj){hitObj.x=W/2-hitObj.w/2;}},900);R.lost=r;busy=false;try{ST.fichas=r.fichas;pills()}catch(e){};(r.rewards||[]).forEach(rw=>rwToast(rw));return}
  const wait=()=>new Promise(o=>{const c=()=>bird.hop>0?requestAnimationFrame(c):o();c()});await wait();
  step=k;sx('coin',.7);floats.push({x:W/2,y:laneY(k)-LH()*.5,t:mx(r.mult||mults()[k-1]),l:1,sz:26,c:'#f4b10e'});burst(W/2,laneY(k),8,['#f4b10e','#fff']);
  if(r.done){busy=false;return winUI(r,true)}
  if(k>=3&&Math.random()<.35)say(Math.random()<.5?'uno':'guarda',{p:.8});busy=false;playUI()}
 async function cash(){if(busy||mode!=='play'||!step)return;busy=true;$('ccCash').disabled=true;$('ccJump').disabled=true;
  try{const r=await rpc('cruza_cash',{run:R.run});winUI(r,false)}catch(e){toast(errTxt(e));busy=false;playUI()}busy=false}
 function rwToast(rw){setTimeout(()=>toast(rw.type==='goal'?T(`🎯 ¡Meta del día! +${rw.fichas} tokens`,`🎯 Daily goal! +${rw.fichas} tokens`):T(`🏅 ¡Logro desbloqueado! +${rw.fichas} tokens`,`🏅 Achievement unlocked! +${rw.fichas} tokens`),1),1200)}
 function winUI(r,full){mode='won';crashAt=r.crash<r.n?r.crash+1:null;sx('coins_burst');buzz([30,40,30]);G()&&G().confetti();burst(W/2,laneY(step),60,['#f4b10e','#fff','#2f7fd1','#cb194e'],360);
  if(full)say('meta',{force:1});else if(r.record)say('record',{force:1});else if((r.streak||0)>=3)say('racha',{force:1});else say('cobro',{force:1,p:.8});
  (r.rewards||[]).forEach(rwToast);ST.fichas=r.fichas;ST.cacao=r.cacao;pills();
  const gl=r.granos_left||0;bot.className='cc-bot res';bot.innerHTML=`<div class="cc-res yes"><b class="h">${full?T('¡Cruzaste toda Honduras!','You crossed all of Honduras!'):r.record?T('¡Nuevo récord!','New record!'):T('¡Guardado!','Saved!')}</b>
  <div class="cc-wrow"><span>${FI}+${r.payout}</span><span>${mx(r.mult)}</span><span>${CA}${r.cacao_won?'+'+r.cacao_won:''}${r.granos?`<small> +${r.granos} ${r.granos===1?T('grano','grain'):T('granos','grains')}</small>`:(r.cacao_won?'':'+0')}</span></div>
  <small>${T(`Granos juntados: ${gl}/10 (10 granos = 1 cacao)`,`Grains collected: ${gl}/10 (10 grains = 1 cacao)`)}${r.streak>1?' · 🔥 '+T(`racha ${r.streak}`,`streak ${r.streak}`):''}${!full&&r.crash<r.n?' · '+T(`el peligro estaba en la casilla ${r.crash+1}`,`danger was on tile ${r.crash+1}`):''}</small></div>
  <button type="button" class="cc-cta big go" id="ccAg">↻ ${T('Otra vez','Again')} · ${bet} ${FI}</button><button type="button" class="cc-cta alt" id="ccCh">⚙️ ${T('Cambiar nivel o tokens','Change level or tokens')}</button>`;
  $('ccAg').onclick=()=>{pop();if((ST.fichas||0)<bet){setup();return}bird={k:0,hop:0,t:0,from:0,to:0,sq:0,dead:0,x:0};cam=0;start()};$('ccCh').onclick=()=>{pop();setup()};load()}
 function lostUI(){if(!alive)return;const r=R&&R.lost||{},m=mults(),went=step?m[step-1]:0;say('poquito',{force:1});sx('game_over',.7);
  bot.className='cc-bot res';bot.innerHTML=`<div class="cc-res ko"><b class="h">${T('¡Púchica, por poquito!','Oh no, so close!')}</b><span>${T(`Perdiste ${bet} tokens`,`You lost ${bet} tokens`)}${went?` · ${T('ibas por','you were at')} ${mx(went)}`:''}</span>
  <small>${step?T(`Llegaste a la casilla ${step} de ${N()}. ¡La próxima guardá antes!`,`You reached tile ${step} of ${N()}. Next time save earlier!`):T('¡Te atropellaron en la primera casilla! A veces pasa: ¡probá otra vez!','Hit on the very first tile! It happens: try again!')}</small></div>
  <button type="button" class="cc-cta big go" id="ccAg">↻ ${T('Otra vez','Again')} · ${bet} ${FI}</button><button type="button" class="cc-cta alt" id="ccCh">⚙️ ${T('Cambiar nivel o tokens','Change level or tokens')}</button>`;
  $('ccAg').onclick=()=>{pop();if((ST.fichas||0)<bet){setup();return}bird={k:0,hop:0,t:0,from:0,to:0,sq:0,dead:0,x:0};cam=0;start()};$('ccCh').onclick=()=>{pop();setup()};load()}
 /* partida abierta (se cerró la app a medio camino): se retoma */
 const op=s.open;if(op&&LV[op.lvl]){lvl=op.lvl;bet=op.bet;R={run:op.run,n:op.n,mult:LV[op.lvl].mult};step=op.step;bird.k=step;mode='play';mkLanes();playUI();toast(T('Retomamos tu partida','Resuming your game'))}else setup();
 return {stop(){alive=false;cancelAnimationFrame(raf);removeEventListener('resize',fit)},back(){if(mode==='play'&&step>0){if(!confirm(T('¿Salir? Tu partida se guardará sola en la casilla donde vas.','Leave? Your game will be saved automatically at your current tile.')))return}
  closeCruza()},get mode(){return mode},get step(){return step},get busy(){return busy||bird.hop>0},_jump:jump,_cash:cash,_start:start,_set(l,b){lvl=l;bet=b;setup()}}}
function closeCruza(){if(CZ)CZ.stop();CZ=null;const r=$('ccRoot');if(r){r.classList.remove('on');setTimeout(()=>r.remove(),250)}document.body.classList.remove('ccOn');try{G()&&G().music('sala')}catch(e){}load().then(refreshLobby)}

/* ---------- tarjeta en el inicio ---------- */
function injectHome(){const a=$('gmHome2')||$('gmHome')||document.querySelector('.pcard[data-pet]');if(!a||$('ccHome'))return !!$('ccHome');
 const b=document.createElement('button');b.type='button';b.id='ccHome';b.className='pcard cc-home notr';
 b.innerHTML=`<span class="pim cc-hico"><img src="${IMG}cacao.webp" alt=""></span><span><b>¡Cruzá, Colmillín!</b><span>${T('Juega, gana cacao y cámbialo por premios de verdad','Play, earn cacao and trade it for real prizes')}</span></span><span class="go">›</span><b class="dot" id="ccDot" hidden></b>`;
 b.onclick=()=>{try{H().play&&H().play('tap')}catch(e){}if(G()){G().open();setTimeout(openCruza,350)}else openCruza()};a.after(b);return true}
function boot(){if(!H()){setTimeout(boot,300);return}
 const tryHome=()=>{if(!injectHome())setTimeout(tryHome,800)};tryHome();load();
 /* el enlace ?ref= ya lo guarda mascota.js; si hay sesión y código pendiente, se usa con el id del teléfono */
 if(location.hash==='#cruza')setTimeout(()=>{G()&&G().open();setTimeout(openCruza,400)},700)}
window.HSCacao={open:openCruza,close:closeCruza,help,shop,retoPick,retoBlock,invite,inviteSheet,board,daily,exchange:toCacao,toCacao,dev,load,get state(){return ST},get cz(){return CZ}};
boot();
})();
