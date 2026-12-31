/* Honduras Secreta · "Invita amigos" a la vista (orden 32).
   - Tarjeta grande en el inicio (debajo del Giveaway) y arriba en Premios; accesos en Más y en el perfil; #invitar abre la pantalla.
   - La pantalla y todo lo del servidor viven en js/cacao.js (HSCacao.invite / refInfo); aquí solo se dibuja y se guía.
   - Quien abre un enlace ?ref=: bienvenida con el apodo de quien invitó (RPC ref_inviter, solo el apodo), cuenta con el código
     ya puesto y, al canjearse el código, directo a jugar 1 partida. Al validarse la partida: confeti y "Ya cuentas para tu amigo".
   - body.refOn mientras dura ese flujo: el tour espera para no encimarse. */
(()=>{
if(window.HSInv)return;
const H=()=>window.HS,C=()=>window.HSCacao,G=()=>window.HSGames;
const $=id=>document.getElementById(id);
const EN=()=>H()&&H().LANG==='en',T=(es,en)=>EN()?en:es;
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const P='img/pet/';
const lsg=(k,d)=>{try{const v=localStorage.getItem('hs_'+k);return v?JSON.parse(v):d}catch(e){return d}};
const lss=(k,v)=>{try{localStorage.setItem('hs_'+k,JSON.stringify(v))}catch(e){}};
const tap=()=>{try{H().play('tap')}catch(e){}};
const toast=(m,ok)=>{try{H().toast(m,ok)}catch(e){}};
const logged=()=>!!(H()&&H().user);
const urlRef=(()=>{try{const c=new URLSearchParams(location.search).get('ref');return c&&/^[A-Za-z2-9]{6}$/.test(c)?c.toUpperCase():null}catch(e){return null}})();
if(urlRef){lss('ref_code',urlRef);document.body.classList.add('refOn')}
const refEnd=()=>document.body.classList.remove('refOn');

/* ---------- pantalla ---------- */
function open(){tap();if(location.hash==='#invitar')try{history.replaceState(null,'',location.pathname+location.search)}catch(e){}
 if(!C()){toast(T('Cargando…','Loading…'));setTimeout(()=>C()&&open(),900);return}
 try{H().closeAll()}catch(e){}try{H().track('inv_open')}catch(e){}C().inviteSheet()}
function goAcc(m){try{H().closeAll()}catch(e){}if(C())C()._.sheet(false);setTimeout(()=>{H().openAcc();const b=document.querySelector(`#seg [data-m="${m||'new'}"]`);if(b&&b.getAttribute('aria-pressed')!=='true')b.click()},250)}

/* ---------- tarjeta (inicio y Premios) ---------- */
let DATA=null,uid=null,busy=false;
function cardHtml(){const lg=logged(),r=lg&&DATA&&DATA._u===H().user.id?DATA:null,k=r&&r.tk;
 let pg='';
 if(lg&&k){pg=k.won>=k.max?`<div class="ivc-pg"><span>🎉 <b>${T('¡Tienes los 6 boletos por amigos!','You have all 6 friend tickets!')}</b></span></div>`
  :k.open===false?'':`<div class="ivc-pg"><span><b>${k.prog}/${k.per}</b> ${T('para tu próximo boleto','for your next ticket')}</span><span>🎟️ <b>${k.won}/${k.max}</b></span></div><div class="ivc-bar" role="progressbar" aria-valuemin="0" aria-valuemax="${k.per}" aria-valuenow="${k.prog}"><i style="width:${Math.max(4,Math.min(100,k.prog/k.per*100))}%"></i></div>`}
 else if(lg)pg=`<div class="ivc-pg"><span>${T('Cargando tu progreso…','Loading your progress…')}</span></div><div class="ivc-bar"><i style="width:4%"></i></div>`;
 const btn=!lg?`<button type="button" class="iv-wa" data-iv-acc>✨ ${T('Crea tu cuenta para obtener tu enlace','Create your account to get your link')}</button>`
  :r?`<a class="iv-wa" data-iv-wa href="${C().waUrl(r)}" target="_blank" rel="noopener"><span>💬</span>${T('Enviar por WhatsApp','Send on WhatsApp')}</a>`
  :`<button type="button" class="iv-wa" data-iv-open><span>💬</span>${T('Enviar por WhatsApp','Send on WhatsApp')}</button>`;
 const fr=r?(r.friends||[]).filter(f=>!f.blocked):[],ok=fr.filter(f=>f.played).length;
 return `<span class="ivc-tag">🤝 ${T('INVITA AMIGOS','INVITE FRIENDS')}</span>
 <div class="ivc-top"><img src="${P}c_wave_h.webp" alt=""><div><b>${T('Invita amigos y gana boletos para Roatán','Invite friends and win Roatán tickets')}</b><small>${T('Cada 10 amigos que juegan 1 partida = 1 boleto 🎟️','Every 10 friends who play 1 game = 1 ticket 🎟️')}</small></div></div>
 ${pg}${btn}<span class="ivc-more">${!lg?T('Así funciona ›','How it works ›'):fr.length?T(`Mis amigos: ${ok} ✅ · ${fr.length-ok} ⏳ ›`,`My friends: ${ok} ✅ · ${fr.length-ok} ⏳ ›`):T('Ver cómo funciona y mis amigos ›','See how it works and my friends ›')}</span>`}
function draw(){['homeInv','przInv'].forEach(id=>{const box=$(id);if(!box)return;let c=box.querySelector('.ivc');
 if(!c){c=document.createElement('div');c.className='ivc notr';c.setAttribute('role','button');c.tabIndex=0;c.id=id==='homeInv'?'ivcHome':'ivcPrz';box.appendChild(c);
  c.onclick=e=>{const t=e.target;if(t.closest('[data-iv-wa]')){try{H().track('ref_wa','card')}catch(x){}return}
   if(t.closest('[data-iv-acc]')){tap();e.preventDefault();goAcc('new');return}open()};
  c.onkeydown=e=>{if(e.key==='Enter'&&e.target===c)open()}}
 c.innerHTML=cardHtml()})}
async function refresh(force){if(!logged()||!C()||busy)return;busy=true;try{DATA=await C().refInfo(force)}catch(e){}finally{busy=false}draw()}
document.addEventListener('hs-refinfo',e=>{DATA=e.detail;draw()});
document.addEventListener('click',e=>{if(e.target.closest&&e.target.closest('#langBtn,#langRow'))setTimeout(draw,90)});
document.addEventListener('visibilitychange',()=>{if(!document.hidden)refresh()});
/* cambia la sesión: se vuelve a dibujar (index.html no avisa, así que se revisa cada poco) */
setInterval(()=>{const u=logged()?H().user.id:null;if(u!==uid){uid=u;DATA=null;draw();if(u)setTimeout(()=>refresh(true),600)}},1200);

/* ---------- amigo que llega con ?ref= ---------- */
let stage='';
async function welcome(){if(!urlRef)return;
 const t0=Date.now();while((!H()||!H().SB||!C())&&Date.now()-t0<8000)await new Promise(r=>setTimeout(r,200));
 await new Promise(r=>setTimeout(r,1300));/* que la sesión guardada termine de cargar */
 if(!H()||!C()){refEnd();return}
 if(logged()){stage='wait';setTimeout(()=>{if(stage==='wait'){stage='';refEnd()}},15000);return}/* ya tiene cuenta: mascota.js canjea el código solo (o lo ignora) */
 let nick=null;try{const {data}=await H().SB.rpc('ref_inviter',{code:urlRef});if(data&&data.ok)nick=data.nick||null}catch(e){}
 if(logged())return;
 stage='welcome';try{H().track('ref_welcome',urlRef)}catch(e){}
 const S=C()._;
 const sh=S.sheet(S.head('🎉 '+T('¡Bienvenido!','Welcome!'))+`<div class="ivw"><img class="ivw-pet" src="${P}c_happy_h.webp" alt="">
  <h3>${nick?T(`¡Tu amigo/a <span class="notr">${esc(nick)}</span> te invitó! 🎉`,`Your friend <span class="notr">${esc(nick)}</span> invited you! 🎉`):T('¡Un amigo te invitó! 🎉','A friend invited you! 🎉')}</h3>
  <p>${T('Crea tu cuenta y juega 1 partida para ganar tokens de bienvenida.','Create your account and play 1 game to get welcome tokens.')}</p>
  <ol class="ivw-st"><li><i>✍️</i>${T('Crea tu cuenta','Create your account')}</li><li><i>🎮</i>${T('Juega 1 partida','Play 1 game')}</li><li><i>🎁</i>${T('¡Ganan los dos!','You both win!')}</li></ol>
  <p class="ivw-code">🤝 ${T('Código de tu amigo','Your friend\'s code')}: <b class="notr">${esc(urlRef)}</b> ✓</p>
  <button type="button" class="iv-wa" id="ivwGo">✨ ${T('Crear mi cuenta','Create my account')}</button>
  <button type="button" class="cc-cta alt" id="ivwIn">${T('Ya tengo cuenta','I already have an account')}</button>
  <p class="cc-note c">${T('La cuenta la crea una persona adulta. Es gratis.','An adult creates the account. It is free.')}</p></div>`,'ivw');
 $('ivwGo').onclick=()=>{stage='acc';try{H().track('ref_welcome_go')}catch(e){}goAcc('new')};
 $('ivwIn').onclick=()=>{stage='acc';goAcc('in')};
 const m=$('ccSheet');if(m){const ob=new MutationObserver(()=>{if(!m.classList.contains('on')){ob.disconnect();if(stage==='welcome'){stage='';refEnd()}}});ob.observe(m,{attributes:true,attributeFilter:['class']})}
 void sh}
function playPrompt(){const S=C()&&C()._;if(!S)return;stage='play';
 try{H().closeAll()}catch(e){}try{window.HSPet&&HSPet.close&&document.body.classList.contains('petOn')&&HSPet.close()}catch(e){}
 S.sheet(S.head('🎮 '+T('¡Ya casi!','Almost there!'))+`<div class="ivw"><img class="ivw-pet" src="${P}c_point_h.webp" alt="">
  <h3>${T('¡Juega 1 partida y ayuda a tu amigo!','Play 1 game and help your friend!')}</h3>
  <p>${T('Atrapa la comida de Colmillín: dura 40 segundos. Al terminar, cuenta para tu amigo.','Catch Colmillín\'s food: it lasts 40 seconds. When you finish, it counts for your friend.')}</p>
  <button type="button" class="iv-wa" id="ivpGo">▶ ${T('¡Jugar ahora!','Play now!')}</button>
  <button type="button" class="cc-cta alt" id="ivpLater">${T('Más tarde','Later')}</button></div>`,'ivw');
 $('ivpGo').onclick=()=>{tap();S.sheet(false);try{H().track('ref_play_go')}catch(e){}if(G())G().open('atrapa');else toast(T('Cargando…','Loading…'))};
 $('ivpLater').onclick=()=>{S.sheet(false);stage='';refEnd()}}
document.addEventListener('hs-ref',e=>{const x=e.detail||{};
 if(x.ok){lss('ref_play',1);DATA=null;setTimeout(playPrompt,900)}
 else if(!x.keep&&stage==='wait'){stage='';refEnd()}});
document.addEventListener('hs-game',e=>{const x=e.detail||{};if(!x.ok||!lsg('ref_play',0)||!C())return;
 setTimeout(async()=>{let r=null;try{r=await C().refInfo(true)}catch(err){}const mf=r&&r.me_friend;if(!mf||!mf.played)return;lss('ref_play',0);stage='';refEnd();
  const S=C()._;try{(G()&&G().confetti?G():H()).confetti()}catch(err){}try{G()&&G().sx('reveal_legendario')}catch(err){}
  S.sheet(S.head('🎉 '+T('¡Listo!','Done!'))+`<div class="ivw"><img class="ivw-pet" src="${P}c_happy_h.webp" alt="">
   <h3>${mf.blocked?T('¡Muy bien jugado!','Great game!'):T('¡Listo! Ya cuentas para tu amigo','Done! You now count for your friend')}</h3>
   <p>${T('Ahora invita tú también y gana boletos para Roatán.','Now invite your friends too and win Roatán tickets.')}</p>
   <button type="button" class="iv-wa" id="ivdInv">🤝 ${T('Invitar a mis amigos','Invite my friends')}</button>
   <button type="button" class="cc-cta alt" data-x>${T('Seguir jugando','Keep playing')}</button></div>`,'ivw');
  $('ivdInv').onclick=()=>{try{G()&&G().close()}catch(err){}open()}},1400)});

/* ---------- arranque ---------- */
function boot(){if(!H()){setTimeout(boot,300);return}draw();welcome();
 if(location.hash==='#invitar')setTimeout(open,800)}
addEventListener('hashchange',()=>{if(location.hash==='#invitar')open()});
window.HSInv={open,refresh,draw,get data(){return DATA}};
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',boot);else boot();
})();
