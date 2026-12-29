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
 pills();if(Date.now()-(load.tk||0)>20000){load.tk=Date.now();rpc('lvl_state').then(d=>{if(ST&&d){ST.tk_in=d.tickets_in||0;ST.tickets=d.tickets??ST.tickets;pills()}}).catch(()=>{})}return ST}
const tkN=()=>{const s=ST||{};return (s.tickets||0)+(s.tk_in||0)};
function pills(){const s=ST||{};if(logged()&&typeof s.fichas==='number'){try{if(H().bal()!==s.fichas)H().setPts(s.fichas)}catch(e){}}
 const tk=logged()?s.fichas:(H()&&H().bal?H().bal():0);document.querySelectorAll('[data-ccf]').forEach(e=>e.textContent=fmt(e.closest('#ccRoot')&&DEMO?DEMO.f:tk));document.querySelectorAll('[data-ccc]').forEach(e=>e.textContent=fmt(s.cacao));const nt=logged()?tkN():0;document.querySelectorAll('[data-cctk]').forEach(e=>e.textContent=fmt(nt));document.querySelectorAll('[data-cctkw]').forEach(e=>e.textContent=nt===1?'boleto':'boletos');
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
 <p class="cc-key">${T(`Juntas tokens, los cambias por cacao y con 3000 cacao sacas un boleto para el sorteo de Roatán.`,`Collect tokens, exchange them for cacao, and with 3000 cacao you get a ticket for the Roatán trip draw.`)}</p>
 <ol class="cc-steps">
 ${step(FI,T('Tokens: para jugar y para tu Colmillín','Tokens: to play and for your Colmillín'),T('Los ganas viendo episodios, con el regalo del día (la racha te da más), misiones, cuidando a Colmillín, jugando, con metas, logros e invitando amigos. Sirven para ¡Cruzá!, el Modo Reto, la tienda y el vestidor de Colmillín, la caja y la ruleta. Cada partida usa mínimo 2 tokens.','You earn them by watching episodes, with the daily gift (your streak gives more), missions, caring for Colmillín, playing, goals, achievements and inviting friends. Use them in Crossing, Challenge Mode, Colmillín\'s shop and wardrobe, the box and the wheel. Each game uses at least 2 tokens.'))}
 ${step('🔄',T('Cambia tokens por cacao','Exchange tokens for cacao'),T(`${tcR()} tokens = 1 cacao${tcW()?`, hasta ${tcW()} cacao por semana`:''}. Es en una sola dirección: el cacao no vuelve a ser tokens.`,`${tcR()} tokens = 1 cacao${tcW()?`, up to ${tcW()} cacao per week`:''}. It only goes one way: cacao never turns back into tokens.`)+`<br><button type="button" class="cc-mbtn go" id="ccHTc">🔄 ${T('Cambiar ahora','Exchange now')}</button>`)}
 ${step('🦜',T('¡Cruzá, Colmillín!','Colmillín Crossing'),T('Elige nivel y cuántos tokens usar. Cada casilla sube el premio. Guarda cuando quieras: recibes tus tokens multiplicados y unos granos de cacao según qué tan lejos llegaste (10 granos = 1 cacao). Si te atropellan, pierdes esos tokens y no hay cacao. La suerte la decide el servidor al empezar.','Choose a level and how many tokens to use. Each tile raises the prize. Save whenever you want: you get your tokens multiplied plus some cacao grains depending on how far you got (10 grains = 1 cacao). If you get hit, you lose those tokens and get no cacao. Luck is decided by the server at the start.'))}
 ${step('🎯',T('Modo Reto (habilidad)','Challenge Mode (skill)'),T(`En Vuelo, Trivia, Memoria y Atrapa: elige Fácil, Medio o Hardcore. Más alto = más difícil y más premio (${mx((rc.facil||{}).m||1.4)}, ${mx((rc.medio||{}).m||2)}, ${mx((rc.hard||{}).m||3.5)}). Si cumples la meta ganas tokens y un bono de cacao. Si no, pierdes los tokens del reto. Aquí no hay suerte: depende de cómo juegas.`,`In Flight, Trivia, Memory and Catch: choose Easy, Medium or Hardcore. Higher = harder and bigger prize (${mx((rc.facil||{}).m||1.4)}, ${mx((rc.medio||{}).m||2)}, ${mx((rc.hard||{}).m||3.5)}). Reach the goal and you win tokens plus a cacao bonus. If not, you lose the challenge tokens. No luck here: it depends on how you play.`))}
 ${step(CA,T('Cacao: para premios de verdad','Cacao: for real prizes'),T('Además del cambio, ganas cacao viendo episodios completos, con misiones, con tu racha diaria, subiendo de nivel con Colmillín, con logros (superar tu récord, subir de nivel) y con metas de la semana. El cacao nunca se usa para jugar y nunca se pierde.','Besides exchanging, you also earn cacao by finishing episodes, missions, your daily streak, leveling up Colmillín, achievements (beating your record, leveling up) and weekly goals. Cacao is never used to play and is never lost.'))}
 ${step('🎁',T('Premios de cacao','Cacao prizes'),`${rw.map(r=>`${esc(EN()?r.name_en||r.name:r.name)}: <b>${fmt(r.cost)}</b> ${CA}`).join(' · ')}<br>${T('Un adulto confirma cada canje con la contraseña de la cuenta. Nosotros los regalamos: no se venden ni se cambian por dinero.','An adult confirms every redemption with the account password. We give them away: they are not sold or exchanged for money.')}`)}
 ${step('🎟️',T('Giveaway gratis','Free Giveaway'),T('El viaje a Roatán también se puede ganar gratis llegando al nivel 15 con Colmillín. Con 3000 cacao sacas un boleto extra (máximo 20 boletos por persona, más hasta 6 por invitar amigos, hasta el 29 de enero).','The Roatán trip can also be won for free by reaching level 15 with Colmillín. With 3000 cacao you get an extra ticket (max 20 tickets per person, plus up to 6 for inviting friends, until January 29).'))}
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
 <p><b>4. Premios.</b> Stickers, llavero o pin, boleto extra para el Giveaway y peluche, mientras haya existencias. Los precios en cacao pueden cambiar y se muestran antes de canjear. El boleto extra respeta el máximo de 20 boletos por persona y la fecha de cierre del Giveaway. Además, cada 10 amigos que entran con tu código y juegan 1 partida dan 1 boleto directo al sorteo (hasta 6). También hay boletos por fotos (hasta 4) y dorados (hasta 5); el máximo total es 35 por persona. Cada boleto tiene un número único al azar (como HS-482193) y el sorteo elige 1 ganador y 2 suplentes en el servidor.</p>
 <p><b>5. Permiso de un adulto.</b> Los menores de edad juegan con permiso de su madre, padre o tutor. Cada canje de un premio físico lo confirma un adulto con la contraseña de la cuenta y sus datos de contacto para la entrega, que solo ve el equipo.</p>
 <p><b>6. Verificación.</b> El equipo revisa cada pedido. Las partidas que el servidor no puede validar no cuentan. Si hay trampas, cuentas repetidas o abuso, se pueden anular saldos y pedidos.</p>
 <p><b>7. Cambios.</b> Honduras Secreta puede cambiar o terminar esta dinámica avisando en la app. El cacao ya pedido se respeta o se devuelve.</p>`,`
 <p><b>1. No purchase.</b> Tokens and cacao are not sold or bought with real money. They are received for free by using the app.</p>
 <p><b>2. What each one is.</b> There are only two balances. Tokens are for playing in the app, caring for and dressing Colmillín and buying digital in-app rewards. Cacao is for requesting low-value physical prizes that Honduras Secreta gives away and shop discounts. Tokens can be exchanged for cacao (the rate and weekly cap are shown in the app), one way only: cacao never turns back into tokens. Neither has cash value, is refundable or transferable.</p>
 <p><b>3. How cacao is earned.</b> By exchanging tokens, by saving in Colmillín Crossing (depending on tiles crossed, with a per-game maximum), completing a Challenge Mode (with per-challenge and daily maximums), episodes, missions, streak, levels, achievements, weekly goals and inviting active friends.</p>
 <p><b>4. Prizes.</b> Stickers, keychain or pin, extra Giveaway ticket and plush toy, while supplies last. Cacao prices may change and are shown before redeeming. The extra ticket respects the 20-tickets-per-person limit and the Giveaway closing date. Also, every 10 friends who join with your code and play 1 game give 1 ticket straight into the draw (up to 6). There are also photo tickets (up to 4) and golden tickets (up to 5); the total maximum is 35 per person. Each ticket has a unique random number (like HS-482193) and the draw picks 1 winner and 2 alternates on the server.</p>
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
 <button type="button" class="gm-card star cc-gcard" data-a="cruza" style="--k:#e0245e"><span class="gm-ci" style="background-image:url('img/cruza/cz_icono.webp')"></span><span class="gm-cb"><b>¡Cruzá, Colmillín!</b><span>${T('Cruza Honduras casilla por casilla. ¡Guarda a tiempo!','Cross Honduras tile by tile. Save in time!')}</span></span><span class="cc-new">${T('NUEVO','NEW')}</span><span class="gm-pl">▶</span></button>
 <div class="cc-rt"><b>🎯 ${T('Modo Reto','Challenge Mode')}</b><span>${T('Gana tokens y cacao con tu habilidad','Win tokens and cacao with your skill')}</span>
  <div class="cc-rg">${[['vuelo','🦜'],['trivia','❓'],['memoria','🃏'],['atrapa','🫓']].concat(window.HSGames&&HSGames.ruta?[['ruta','🗺️']]:[]).map(([g,i])=>`<button type="button" data-rt="${g}">${i}<small>${esc(gName(g))}</small></button>`).join('')}</div></div>
 ${lg?`<div class="cc-rowb"><button type="button" class="cc-link" data-a="shop">✨ ${T('Premios','Prizes')}</button><button type="button" class="cc-link" data-a="ex">🔄 ${T('Tokens → cacao','Tokens → cacao')}</button><button type="button" class="cc-link" data-a="inv">🤝 ${T('Invita amigos','Invite friends')}</button><button type="button" class="cc-link" data-a="rank">🏆 ${T('Ranking','Ranking')}</button></div>`:''}`;
 const hero=b.querySelector('.gm-hero');(hero||b.firstChild)&&(hero?hero.after(w):b.prepend(w));
 w.onclick=e=>{const a=e.target.closest('[data-a]'),r=e.target.closest('[data-rt]');if(r){pop();return retoPick(r.dataset.rt)}if(!a)return;pop();const k=a.dataset.a;
  if(k==='cruza')return openCruza();if(k==='help')return help();if(!lg)return needAcc();if(k==='daily')return daily();if(k==='shop')return shop('app');if(k==='real')return shop('real');if(k==='ex')return toCacao();if(k==='inv')return inviteSheet();if(k==='rank')return board('mult','medio')};
 pills();if(lg&&ST&&!ST.seen_help)setTimeout(help,500)}
const GN={vuelo:['Vuelo','Flight'],trivia:['Trivia','Trivia'],memoria:['Memoria','Memory'],atrapa:['Atrapa','Catch'],ruta:['Ruta','Route']};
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
  <div class="cc-tcf"><span>${FI}<b>Tokens</b></span><i>➜</i><span>${CA}<b>Cacao</b></span><i>➜</i><span><img class="cc-i" src="${IMG}r_boleto.webp" alt=""><b>${T('3000 = boleto Roatán','3000 = Roatán ticket')}</b></span></div>
  <p class="cc-lead c"><b>${rate} tokens = 1 cacao</b></p>
  <p class="cc-note c">${T(`Tienes ${fmt(tk)} tokens y ${fmt(s.cacao)} cacao · ${cap}. Es en una sola dirección: el cacao no vuelve a ser tokens.`,`You have ${fmt(tk)} tokens and ${fmt(s.cacao)} cacao · ${cap}. It only goes one way: cacao never turns back into tokens.`)}</p>
  ${c.on===false?`<p class="cc-lead">${T('El cambio está cerrado por ahora.','Exchange is closed for now.')}</p>`:max<rate?`<p class="cc-lead">${left<1?T('Ya cambiaste el máximo de esta semana. ¡El lunes puedes cambiar más!','You reached this week\'s maximum. You can exchange more on Monday!'):T(`Necesitas al menos ${rate} tokens. ¡Juega, mira episodios y cuida a Colmillín!`,`You need at least ${rate} tokens. Play, watch episodes and care for Colmillín!`)}</p>`:`
  <div class="cc-ex"><div>${FI}<b id="ccExC">${fmt(v)}</b></div><span>➜</span><div>${CA}<b id="ccExF">${fmt(v/rate)}</b></div></div>
  <input type="range" id="ccExR" min="${rate}" max="${max}" step="${rate}" value="${v}" aria-label="${T('Tokens a cambiar','Tokens to exchange')}">
  <div class="cc-chips">${[rate*10,rate*50,rate*150].filter(x=>x<max).map(x=>`<button type="button" data-v="${x}">${fmt(x)}</button>`).join('')}<button type="button" data-v="${max}">${T('Todo','All')}</button></div>
  <button class="cc-cta big" type="button" id="ccExGo">🔄 ${T('Cambiar','Exchange')}</button>`}
  <p class="cc-note c">${T('Precios: boleto del sorteo de Roatán 3000 · peluche 1500 · llavero 800 · sticker 300 cacao.','Prices: Roatán draw ticket 3000 · plush 1500 · keychain 800 · sticker 300 cacao.')}</p>`,'shop');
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
 if(tab==='real'){const all=(s.rewards||[]).slice().sort((a,b)=>(b.kind==='boleto')-(a.kind==='boleto')||(a.sort||0)-(b.sort||0)),top=all.find(r=>r.kind==='boleto'),rw=all.filter(r=>r!==top);
  body=`<div class="cc-balr">${CA}<b>${fmt(s.cacao)}</b> ${T('cacao','cacao')}<small>${s.granos?` + ${s.granos} ${T('granos','grains')}`:''}</small></div>
  <button type="button" class="cc-cta alt" id="ccToC">🔄 ${T('Cambiar tokens por cacao','Exchange tokens for cacao')} · ${tcR()} = 1 ${CA}</button>
  <p class="cc-note">${T('Premios que regala Honduras Secreta. Un adulto confirma cada canje.','Prizes Honduras Secreta gives away. An adult confirms every redemption.')}</p>
  ${top?(()=>{const r=top,pc=Math.min(100,Math.round((s.cacao||0)/r.cost*100)),can=(s.cacao||0)>=r.cost&&s.real_on;return `<div class="cc-top"><span class="cc-toptag">🏆 ${T('Premio top','Top prize')}</span>
   <div class="cc-toph"><img src="${esc(r.img||IMG+'r_boleto.webp')}" alt=""><div><b>${T('Sorteo del viaje a Roatán','Roatán trip draw')}</b><span>${T('Sorteo el 30 de enero','Draw on January 30')}</span></div></div>
   <ul><li>⛴️ ${T('Ferry ida y vuelta','Round-trip ferry')}</li><li>🏨 ${T('3 días y 2 noches de hotel con desayuno','3 days and 2 nights at a hotel with breakfast')}</li><li>🚐 ${T('Transporte ida y vuelta al aeropuerto','Round-trip airport transfers')}</li></ul>
   <p class="cc-topb">${T('Compra boletos con cacao: más boletos, más chances','Buy tickets with cacao: more tickets, more chances')}</p>
   <div class="cc-topf"><span>🎟️ ${T('Tienes','You have')} <b>${fmt(tkN())}</b> ${tkN()===1?T('boleto','ticket'):T('boletos','tickets')}</span><span>${fmt(r.cost)} ${CA} = 1 ${T('boleto','ticket')}</span></div>
   <div class="cc-pb"><i style="width:${pc}%"></i></div><small class="cc-topn">${fmt(Math.min(s.cacao||0,r.cost))} / ${fmt(r.cost)} ${CA} · ${T('máximo 20 boletos, hasta el 29 de enero','max 20 tickets, until January 29')}</small>
   <button type="button" class="cc-cta${can?' go':''}" data-rd="${esc(r.id)}" ${can?'':'disabled'}>${can?'🎟️ '+T('Comprar boleto','Buy ticket'):`${T('Llevas','You have')} ${pc}%`}</button></div>`})():''}
  ${window.HSBol?'<div id="ccWays" style="margin:12px 0"></div>':''}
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
 const sh=sheet(top+body,'shop');try{const wy=document.getElementById('ccWays');if(wy&&window.HSBol)HSBol.ways(wy)}catch(e){}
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

/* ===================== INVITA AMIGOS =====================
   Un solo lugar para el estado de referidos (ref_status): lo usan esta pantalla y las tarjetas de js/invitar.js. */
let REF=null,REFt=0;
const refLink=r=>`https://hondurassecreta.online/?ref=${r.code}`;
const refMsg=r=>T(`¡Hola! 🦜 Te invito a Honduras Secreta: juega con Colmillín, gana premios y participa por un viaje a Roatán. Entra aquí 👉 ${refLink(r)}`,`Hi! 🦜 I'm inviting you to Honduras Secreta: play with Colmillín, win prizes and enter to win a trip to Roatán. Join here 👉 ${refLink(r)}`);
const waUrl=r=>'https://wa.me/?text='+encodeURIComponent(refMsg(r));
async function refInfo(force){if(!logged())return null;if(!force&&REF&&REF._u===H().user.id&&Date.now()-REFt<30000)return REF;
 const r=await rpc('ref_status',{dev:dev()});r._u=H().user.id;REF=r;REFt=Date.now();
 (r.paid||[]).filter(p=>p.me&&p.cacao).forEach(p=>toast(T(`🤝 +${p.cacao} cacao por tu amigo`,`🤝 +${p.cacao} cacao for your friend`),1));
 const k=r.tk||{};tkToast(k.new);
 /* aviso en la app cuando un amigo nuevo ya jugó (el push lo manda el servidor) */
 try{const key='hs_refv_'+r._u,old=localStorage.getItem(key);if(old!==null&&(k.valid||0)>+old&&!(k.new||[]).length)setTimeout(()=>toast(k.won>=k.max?T('🎮 ¡Un amigo jugó con tu código!','🎮 A friend played with your code!'):T(`🎮 ¡Un amigo jugó con tu código! Vas ${k.prog}/${k.per} para tu próximo boleto`,`🎮 A friend played with your code! You are at ${k.prog}/${k.per} for your next ticket`),1),400);localStorage.setItem(key,k.valid||0)}catch(e){}
 try{document.dispatchEvent(new CustomEvent('hs-refinfo',{detail:r}))}catch(e){}return r}
async function shareRef(r){try{H().track('ref_share')}catch(e){}const msg=refMsg(r),link=refLink(r);
 if(navigator.share){try{await navigator.share({title:'Honduras Secreta',text:msg})}catch(e){}}else{try{await navigator.clipboard.writeText(msg);toast(T('¡Mensaje copiado!','Message copied!'))}catch(e){toast(link,5000)}}}
async function copyRef(r){const link=refLink(r);try{await navigator.clipboard.writeText(link);toast(T('¡Enlace copiado!','Link copied!'))}catch(e){toast(link,5000)}}
const STEPS=()=>[[P+'c_talk_h.webp','💬',T('Envía tu enlace','Send your link')],[P+'c_wave_h.webp','✍️',T('Tu amigo crea su cuenta','Your friend signs up')],[P+'c_happy_h.webp','🎮',T('Juega 1 partida → ¡cuenta para ti!','Plays 1 game → it counts for you!')]];
const stepsHtml=()=>`<ol class="iv-steps">${STEPS().map(([im,ic,t],i)=>`<li><span class="iv-n">${i+1}</span><span class="iv-pic"><img src="${im}" alt=""><i>${ic}</i></span><b>${t}</b></li>`).join('')}</ol>`;
async function invite(box){
 if(!logged()){box.innerHTML=`<div class="iv-hero"><img src="${P}c_wave_h.webp" alt=""><div><b>${T('Invita amigos y gana boletos para Roatán','Invite friends and win Roatán tickets')}</b><small>${T('Crea tu cuenta para obtener tu enlace','Create your account to get your link')}</small></div></div>
  ${stepsHtml()}<button type="button" class="cc-cta big iv-acc" id="ccIA">✨ ${T('Crear mi cuenta','Create my account')}</button>`;
  $('ccIA').onclick=()=>{pop();sheet(false);try{G()&&G().close();window.HSPet&&HSPet.close()}catch(e){}setTimeout(()=>H().openAcc(),250)};return}
 box.innerHTML=`<p class="cc-note c">${T('Cargando…','Loading…')}</p>`;let r;try{r=await refInfo(true)}catch(e){box.innerHTML=`<p class="cc-note">${T('No se pudo cargar. Revisa tu conexión.','Could not load. Check your connection.')}</p>`;return}
 const k=r.tk||{per:10,max:6,won:0,prog:0,valid:0,nums:[]};
 const c=r.cfg||{},link=refLink(r);
 const st=(ok,t)=>`<i class="${ok?'yes':''}">${ok?'✓':'○'}</i>${t}`;
 box.innerHTML=`<div class="iv-hero"><img src="${P}c_wave_h.webp" alt=""><div><b>${T('Invita amigos y gana boletos para Roatán','Invite friends and win Roatán tickets')}</b><small>${T('Tu código','Your code')}: <span class="notr iv-code">${esc(r.code)}</span></small></div></div>
 <a class="iv-wa" id="ccIW" href="${waUrl(r)}" target="_blank" rel="noopener"><span>💬</span>${T('Enviar por WhatsApp','Send on WhatsApp')}</a>
 <div class="cc-shr"><button type="button" class="cc-cta" id="ccIS">📤 ${T('Compartir','Share')}</button><button type="button" class="cc-cta alt" id="ccIC">📋 ${T('Copiar enlace','Copy link')}</button></div>
 <p class="iv-link notr">${esc(link)}</p>
 ${stepsHtml()}
 <div class="cc-tk"><div class="cc-tkh"><span>🏝️</span><div><b>${T(`Cada ${k.per} amigos que juegan = 1 boleto`,`Every ${k.per} friends who play = 1 ticket`)}</b><small>${esc(TRIP())}</small></div></div>
 ${k.won>=k.max?`<p class="cc-tkp"><b>${T('¡Llegaste al máximo de boletos por referidos!','You reached the maximum referral tickets!')}</b></p>`:k.open===false?`<p class="cc-tkp"><b>${T('El Giveaway ya cerró','The Giveaway is closed')}</b></p>`:
 `<p class="cc-tkp"><b>${k.prog}/${k.per}</b> ${T('para tu próximo boleto','for your next ticket')}</p><div class="cc-pb tk" role="progressbar" aria-valuemin="0" aria-valuemax="${k.per}" aria-valuenow="${k.prog}"><i style="width:${Math.min(100,k.prog/k.per*100)}%"></i></div>`}
 <p class="cc-tkn">🎟️ ${T('Boletos por amigos','Friend tickets')}: <b>${k.won}/${k.max}</b>${(k.nums||[]).length?` · <span class="notr">${k.nums.map(n=>`<span class="cc-tkx">${esc(n)}</span>`).join(' ')}</span>`:''}</p>
 <small class="cc-tks">${T(`Cuenta cuando tu amigo entra con tu enlace y termina 1 partida de cualquier juego. El boleto entra solo al sorteo, aparte de los 20 por nivel y cacao. Hasta el 29 de enero, 11:59 p. m.`,`It counts when your friend joins with your link and finishes 1 game of any kind. The ticket goes straight into the draw, apart from the 20 from levels and cacao. Until January 29, 11:59 p.m.`)}</small></div>
 <b class="cc-h3">${T('Tus amigos','Your friends')} (${(r.friends||[]).length})</b>${k.pending?`<p class="cc-note">${T(`${k.pending} todavía no han jugado. Puedes recordarles (1 vez al día cada uno, ${k.nudges_left} recordatorios más hoy).`,`${k.pending} have not played yet. You can remind them (once a day each, ${k.nudges_left} more reminders today).`)}</p>`:''}
 ${(r.friends||[]).length?`<ul class="cc-fr">${r.friends.map(f=>`<li class="${f.blocked?'bl':''}"><img src="${window.avImg?avImg(f.av):'img/hero.jpg'}" alt="" onerror="this.src='img/pet/avatar.webp'"><span><b>${esc(f.nick)}</b><small>${f.blocked?T('No cuenta para premios (revisión automática)','Does not count for rewards (automatic check)'):
  `${st(true,T('Registro','Sign-up'))} ${st(f.active,T(`Activo (${Math.min(f.days,c.active_days||3)}/${c.active_days||3} días · nivel ${f.lvl})`,`Active (${Math.min(f.days,c.active_days||3)}/${c.active_days||3} days · level ${f.lvl})`))} ${st(f.l10,T('Nivel 10','Level 10'))}${f.waiting?` · ${T('premio la próxima semana','reward next week')}`:''}`}</small></span>${f.cacao?`<b>+${f.cacao} ${CA}</b>`:''}${f.blocked?'':`<div class="cc-frs"><em class="${f.played?'ok':'wait'}">${f.played?T('✅ Ya jugó','✅ Already played'):T('⏳ Falta jugar','⏳ Has not played yet')}</em>${f.played?'':!f.push?`<small class="np">${T('No tiene avisos activados','Notifications are off')}</small>`:f.nudged?`<small class="np">${T('Ya le recordaste hoy','Reminded today')}</small>`:`<button type="button" class="cc-mbtn nd" data-nd="${f.rid}">🔔 ${T('Recordarle','Remind')}</button>`}</div>`}</li>`).join('')}</ul>`:`<p class="cc-note">${T('Todavía no has invitado a nadie. ¡Envía tu enlace por WhatsApp!','You have not invited anyone yet. Send your link on WhatsApp!')}</p>`}
 <b class="cc-h3">${T('Así ganan los dos','How you both win')}</b>
 <ol class="cc-stg"><li><span>1</span><div><b>${T('Se registra con tu código','Signs up with your code')}</b><small>${T(`${c.fichas_inv||20} tokens para ti y ${c.fichas_friend||20} para tu amigo`,`${c.fichas_inv||20} tokens for you and ${c.fichas_friend||20} for your friend`)}</small></div></li>
 <li><span>2</span><div><b>${T(`Juega ${c.active_days||3} días o llega al nivel ${c.active_lvl||3}`,`Plays ${c.active_days||3} days or reaches level ${c.active_lvl||3}`)}</b><small>${c.cacao_act_inv||20} ${CA} ${T('para ti','for you')} · ${c.cacao_act_friend||15} ${CA} ${T('para tu amigo','for your friend')}</small></div></li>
 <li><span>3</span><div><b>${T('Llega al nivel 10','Reaches level 10')}</b><small>${c.cacao_l10_inv||40} ${CA} ${T('para ti','for you')} · ${c.cacao_l10_friend||25} ${CA} ${T('para tu amigo','for your friend')}</small></div></li></ol>
 <b class="cc-h3">${T('Metas de embajador','Ambassador goals')} · ${r.active} ${T('activos','active')}</b>
 <div class="cc-gl">${(r.goals||[]).map(g=>`<div class="${g.done?'yes':''}"><b>${g.n} 🤝</b><img src="${g.item==='p_embajador'?P+'hat_cc_embajador.webp':IMG+'cacao.webp'}" alt=""><small>${g.item==='t_embajador'?T('Título «Embajador catracho»','“Catracho ambassador” title'):g.item==='p_embajador'?T('Sombrero exclusivo','Exclusive hat'):T(`Marco + ${g.cacao} cacao`,`Frame + ${g.cacao} cacao`)}</small><div class="cc-pb"><i style="width:${Math.min(100,r.active/g.n*100)}%"></i></div></div>`).join('')}</div>
 ${r.can_use?`<b class="cc-h3">${T('¿Te invitó alguien?','Did someone invite you?')}</b><form class="cc-form row" id="ccIF"><input id="ccII" maxlength="6" autocomplete="off" placeholder="${T('Código','Code')}" aria-label="${T('Código de tu amigo','Your friend\'s code')}"><button class="cc-mbtn go">${T('Usar','Use')}</button></form>`:''}
 ${r.me_friend?`<p class="cc-note">${T('Entraste con el código de un amigo','You joined with a friend\'s code')}: ${r.me_friend.blocked?T('no cuenta para premios.','does not count for rewards.'):`${st(true,'')} ${st(r.me_friend.active,T('activo','active'))} ${st(r.me_friend.l10,T('nivel 10','level 10'))}`}</p>`:''}
 <div class="cc-warn">👨‍👩‍👧 ${T(`Invita solo a personas que conoces, con permiso de un adulto. Los tokens y el cacao se dan por máximo ${c.week_max||2} amigos por semana (los demás esperan); los boletos cuentan a todos tus amigos que juegan. Las cuentas repetidas o desde el mismo teléfono no cuentan.`,`Only invite people you know, with an adult's permission. Tokens and cacao are given for up to ${c.week_max||2} friends per week (the rest wait); tickets count all your friends who play. Duplicate accounts or accounts from the same phone do not count.`)}</div>`;
 say('invita',{p:.6});
 $('ccIW').onclick=()=>{try{H().track('ref_wa')}catch(e){}};
 $('ccIS').onclick=()=>shareRef(r);$('ccIC').onclick=()=>copyRef(r);
 box.querySelectorAll('[data-nd]').forEach(b=>b.onclick=async()=>{pop();b.disabled=true;try{await rpc('ref_nudge',{rid:+b.dataset.nd});toast(T('🔔 ¡Listo! Le mandamos un aviso','🔔 Done! We sent them a reminder'),1);
  const s=document.createElement('small');s.className='np';s.textContent=T('Ya le recordaste hoy','Reminded today');b.replaceWith(s)}catch(x){const m=String(x.message||'');b.disabled=false;
  toast(/avisos activados/.test(m)?T('No tiene avisos activados','Notifications are off'):/recordaste/.test(m)?T('Ya le recordaste hoy','You already reminded them today'):/máximo/.test(m)?T('Llegaste al máximo de recordatorios de hoy','You reached today\'s reminder limit'):/ya jugó/.test(m)?T('Tu amigo ya jugó','Your friend already played'):errTxt(x))}});
 const f=$('ccIF');if(f)f.onsubmit=async e=>{e.preventDefault();const v=$('ccII').value.trim().toUpperCase();if(!/^[A-Z2-9]{6}$/.test(v)){toast(T('El código tiene 6 letras o números','The code has 6 letters or numbers'));return}
  try{const d=await rpc('ref_redeem',{code:v,dev:dev()});if(d.added)H().setPts(d.points);toast(d.fichas_added?T(`¡Bienvenida! +${d.fichas_added} tokens`,`Welcome! +${d.fichas_added} tokens`):T('Código usado','Code used'),1);try{document.dispatchEvent(new CustomEvent('hs-ref',{detail:{ok:true,d}}))}catch(x){}load();invite(box)}catch(x){toast(String(x.message||'').includes('propio')?T('No puedes usar tu propio código','You cannot use your own code'):String(x.message||'').includes('Ya usaste')?T('Ya usaste un código de amigo','You already used a friend\'s code'):T('Ese código no se puede usar','That code cannot be used'))}}}
function inviteSheet(){const sh=sheet(head('🤝 '+T('Invita amigos','Invite friends'))+'<div id="ccInvB"></div>','inv');invite($('ccInvB'));return sh}

/* ===================== MODO RETO ===================== */
const TIER=[['facil',T('Fácil','Easy'),'🟢'],['medio',T('Medio','Medium'),'🟠'],['hard','Hardcore','🔴']];
function goalTxt(g,k,rc){const c=((rc.games||{})[g]||{})[k]||{};const MEML=[null,[4,45,12],[6,60,16],[8,80,20],[10,100,24],[12,120,28],[12,105,26],[12,95,25],[12,85,24]];
 if(g==='ruta'){const r=((window.HSGames&&HSGames.rutaReto)||{})[k]||{goal:'…'};return T(`Haz ${r.goal} puntos en la Ruta Catracha, modo Infinito`,`Score ${r.goal} in Ruta Catracha, Endless mode`)}
 if(g==='vuelo')return T(`Haz ${c.goal} puntos empezando en la zona ${(c.zb||0)+1} (más rápido y más angosto)`,`Score ${c.goal} starting in zone ${(c.zb||0)+1} (faster and narrower)`);
 if(g==='atrapa')return T(`Junta ${18+(c.lv||1)*7} puntos en 40 s sin perder las 3 vidas (más rápido, más piedras)`,`Get ${18+(c.lv||1)*7} points in 40 s without losing all 3 lives (faster, more rocks)`);
 if(g==='memoria'){const m=MEML[c.lv||1];return T(`${m[0]} parejas en ${m[1]} s con máximo ${m[2]} movimientos`,`${m[0]} pairs in ${m[1]} s with max ${m[2]} moves`)}
 if(g==='trivia')return T(`Acierta ${c.need} de 5 preguntas difíciles, ${c.tl} s por pregunta${c.need>=5?' · un error y pierdes':''}`,`Get ${c.need} of 5 hard questions right, ${c.tl} s each${c.need>=5?' · one mistake and you lose':''}`);return ''}
async function retoPick(g){if(!logged())return needAcc();if(!ST)await load();const s=ST||{},rc=s.reto||{},tiers=rc.tiers||{};let tier='facil',bet=(tiers.facil||{}).min||2;
 say('retoPick',{p:.7});
 const draw=()=>{const t=tiers[tier]||{},prize=Math.ceil(bet*(t.m||1)),left=Math.max(0,(rc.cacao_day||30)-(s.reto_cacao_today||0)),ca=Math.max(0,Math.min(t.cap||0,Math.floor(bet*(t.c||0)),left)),rl=rc.day_max>0?Math.max(0,rc.day_max-(s.reto_today||0)):Infinity;
  const sh=sheet(head(`🎯 ${T('Modo Reto','Challenge Mode')} · ${esc(gName(g))}`)+`
  <div class="cc-tiers">${TIER.map(([k,l,ic])=>{const x=tiers[k]||{};return `<button type="button" data-k="${k}" aria-pressed="${k===tier}" class="t-${k}"><b>${ic} ${l}</b><span>${mx(x.m||1)}</span><small>${T('mín.','min')} ${x.min} ${FI}</small></button>`}).join('')}</div>
  <div class="cc-goal">🎯 ${esc(goalTxt(g,tier,rc))}</div>
  <div class="cc-bet"><button type="button" data-d="-1" aria-label="${T('Menos','Less')}">−</button><div>${FI}<b>${bet}</b><small>${T('tokens en juego','tokens in play')}</small></div><button type="button" data-d="1" aria-label="${T('Más','More')}">+</button></div>
  <div class="cc-prz"><span>${T('Si cumples','If you make it')}</span><b>${FI} ${prize}</b><b>${CA} +${ca}</b></div>
  <p class="cc-note c">${T(`Si no cumples, pierdes los ${bet} tokens. Tienes ${fmt(s.fichas)} tokens${rl<Infinity?` · retos hoy: ${rl}`:''} · cacao de retos hoy: ${s.reto_cacao_today||0}/${rc.cacao_day||30}`,`If you miss, you lose the ${bet} tokens. You have ${fmt(s.fichas)} tokens${rl<Infinity?` · challenges left today: ${rl}`:''} · challenge cacao today: ${s.reto_cacao_today||0}/${rc.cacao_day||30}`)}</p>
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

/* ===================== ¡CRUZÁ, COLMILLÍN! =====================
   El juego vive en js/cruza.js (HSCruza). Aquí solo se prepara el modo práctica sin cuenta y se abre. */
let CZ=null;
function openCruza(){if(!window.HSCruza){toast(T('Cargando el juego…','Loading the game…'));setTimeout(()=>window.HSCruza&&openCruza(),900);return}
 if(!logged()){if(!ST||!ST.lv){load().then(()=>{if(ST&&ST.lv)openCruza();else toast(T('Revisa tu conexión e inténtalo otra vez','Check your connection and try again'))});return}
  if(!DEMO||DEMO.f<2){DEMO={f:100,run:null};}ST.fichas=DEMO.f;ST.seen_help=!!localStorage.getItem('cc_help_g');localStorage.setItem('cc_help_g','1');
  toast(T('Modo práctica: juegas con 100 tokens de práctica. Crea tu cuenta para ganar de verdad','Practice mode: you play with 100 practice tokens. Create your account to win for real'),1)}
 HSCruza.open();CZ=HSCruza.cz}
function closeCruza(){if(window.HSCruza)HSCruza.close();CZ=null}

/* ---------- tarjeta en el inicio ---------- */
function injectHome(){const a=$('gmHome2')||$('gmHome')||document.querySelector('.pcard[data-pet]');if(!a||$('ccHome'))return !!$('ccHome');
 const b=document.createElement('button');b.type='button';b.id='ccHome';b.className='pcard cc-home notr';
 b.innerHTML=`<span class="pim cc-hico"><img src="img/cruza/cz_icono.webp" alt=""></span><span><b>¡Cruzá, Colmillín!</b><span>${T('Juega, gana cacao y cámbialo por premios de verdad','Play, earn cacao and trade it for real prizes')}</span></span><span class="go">›</span><b class="dot" id="ccDot" hidden></b>`;
 b.onclick=()=>{try{H().play&&H().play('tap')}catch(e){}if(G()){G().open();setTimeout(openCruza,350)}else openCruza()};a.after(b);return true}
function boot(){if(!H()){setTimeout(boot,300);return}
 const tryHome=()=>{if(!injectHome())setTimeout(tryHome,800)};tryHome();load();
 /* el enlace ?ref= ya lo guarda mascota.js; si hay sesión y código pendiente, se usa con el id del teléfono */
 if(location.hash==='#cruza')setTimeout(()=>{G()&&G().open();setTimeout(openCruza,400)},700)}
window.HSCacao={_:{rpc,errTxt,pills,sheet,head,say,odds,getFichas,needAcc,demo:()=>!!DEMO&&!logged(),closed:()=>load().then(refreshLobby)},open:openCruza,close:closeCruza,help,shop,retoPick,retoBlock,invite,inviteSheet,refInfo,refMsg,refLink,waUrl,shareRef,copyRef,board,daily,exchange:toCacao,toCacao,dev,load,get state(){return ST},get cz(){return window.HSCruza?HSCruza.cz:CZ}};
boot();
})();
