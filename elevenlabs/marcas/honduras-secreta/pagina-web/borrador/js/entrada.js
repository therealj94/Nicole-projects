/* 🚪 entrada para personas nuevas: primera partida de Vuelo sin cuenta, su puesto, guardarla al registrarse y el inicio con Ruta Catracha primero.
   El puntaje lo valida el servidor (guest_start / guest_end / guest_claim); si esas funciones no están, todo sigue y simplemente no se ofrece guardarlo. */
(()=>{const H=window.HS;if(!H||window.HSEnt)return;const $=i=>document.getElementById(i),T=(e,n)=>H.LANG==='en'?n:e,ls=H.ls,K='gvuelo';
const rpc=async(f,a)=>{const {data,error}=await H.SB.rpc(f,a||{});if(error)throw error;return data};
const guardado=()=>{const x=ls.get(K,null);if(x&&Date.parse(x.vence)<Date.now()){ls.set(K,null);return null}return x};
let tk=null,desde=null,clm=null;
/* al empezar y al terminar un vuelo sin cuenta */
const ini=()=>{tk=H.SB?rpc('guest_start',{g:'vuelo'}).then(r=>r&&r.ticket).catch(()=>null):null;return null};
async function fin(score,lvl){const p=tk;tk=null;const t=p&&await p;if(!t||score<1)return null;
 try{const r=await rpc('guest_end',{ticket:t,score,lvl});if(!r||!r.ok)return null;const g=guardado();if(!g||r.score>g.score)ls.set(K,{t,score:r.score,vence:r.vence,pos:r.pos,total:r.total});return r}catch(e){return null}}
/* pasa el puntaje a la cuenta en cuanto hay sesión */
function guarda(){const g=guardado();if(!g||!H.user||clm)return clm;
 return clm=rpc('guest_claim',{ticket:g.t}).then(r=>{if(!r||!r.ok)throw Error('Partida no válida');ls.set(K,null);H.track('guest_save_ok',r.score);return r})
 .catch(e=>{const m=String(e&&e.message||e);if(/ya guardó|otra cuenta|venció|no válida|no sumó/i.test(m)){ls.set(K,null);return {no:/ya guardó/i.test(m)?T('Tu cuenta ya tenía un puntaje guardado. ¡Seguí jugando para superarlo!','Your account already had a saved score. Keep playing to beat it!'):T('Ese puntaje ya no se pudo guardar. ¡Jugá otra vez!','That score could no longer be saved. Play again!')}}return {no:T('No hubo conexión. Lo intentamos otra vez cuando volvás a abrir la app.','No connection. We’ll try again next time you open the app.')}}).finally(()=>{clm=null})}
/* pantalla final del vuelo sin cuenta */
function final(o,res,again){const c=o.querySelector('.gm-rc');if(!c)return;const n=res.score;H.track('guest_end',String(n));
 c.querySelectorAll('.gm-note,.gm-rowb,[data-again],.gm-puesto,.gm-rw').forEach(e=>e.remove());
 const d=document.createElement('div');c.appendChild(d);
 const pinta=r=>{const g=guardado(),pu=r&&r.pos?`<p class="ent-p">🏆 ${T(`Quedarías en el puesto ${r.pos} de ${r.total}`,`You would be number ${r.pos} of ${r.total}`)}</p>`:'';
  const mej=g&&g.score>n;
  d.innerHTML=pu+(g?`<button class="gm-cta big" type="button" data-gu>💾 ${mej?T(`Guardar mi mejor puntaje: ${g.score}`,`Save my best score: ${g.score}`):T('Guardar mi puntaje','Save my score')}</button><button class="ent-2" type="button" data-ag>↻ ${T('Jugar otra vez','Play again')}</button>`
   :`<button class="gm-cta big" type="button" data-ag>↻ ${T('Jugar otra vez','Play again')}</button><button class="ent-2" type="button" data-cr>${T('Crear mi cuenta gratis','Create my free account')}</button>`)+`<div class="gm-rowb"><button class="gm-link" type="button" data-ma>🎮 ${T('Ver más juegos','See more games')}</button></div>`;
  d.querySelector('[data-ag]').onclick=()=>{o.classList.remove('on');again()};d.querySelector('[data-ma]').onclick=casa;
  const b=d.querySelector('[data-gu]');if(b)b.onclick=()=>registro(c,d);const cr=d.querySelector('[data-cr]');if(cr)cr.onclick=()=>registro(c,d);(b||d.querySelector('[data-ag]')).focus({preventScroll:true})};
 if(res.inv&&n>0){d.innerHTML=`<p class="ent-p">${T('Viendo tu puesto…','Checking your place…')}</p>`;let ya=0;const va=r=>{if(!ya){ya=1;if(d.isConnected)pinta(r)}};res.inv.then(va);setTimeout(()=>va(null),4000)}else pinta(null)}
function casa(){H.play('tap');H.track('mas_juegos');HSGames.close();location.hash='turismo';scrollTo({top:0,behavior:'instant'})}
/* registro corto, encima del resultado */
function registro(c,d){const g=guardado();H.play('tap');H.track(g?'guest_save_tap':'guest_acc_tap',String(g?g.score:0));desde={c,d};document.body.classList.add('regOn');H.openAcc();
 const s=$('sAcc');s.classList.add('pt');$('aT').textContent=g?T('Guardá tu puntaje','Save your score'):T('Creá tu cuenta gratis','Create your account');$('aT').nextElementSibling.textContent=g?T(`${g.score} puntos en Vuelo. Elegí un apodo y listo.`,`${g.score} points in Flight. Pick a nickname and you’re done.`):T('Tus próximos puntajes quedan guardados con tu apodo.','Your next scores will be saved under your nickname.');
 const m=new MutationObserver(()=>{if(!s.classList.contains('on')){m.disconnect();document.body.classList.remove('regOn');if(!H.user)desde=null;setTimeout(()=>{s.classList.remove('pt');$('aT').textContent='¡Guarda tus premios!';$('aT').nextElementSibling.textContent='Crea tu cuenta para no perder tus tokens, tu cacao y tus cupones.'},350)}});m.observe(s,{attributes:true,attributeFilter:['class']})}
/* al entrar con la cuenta: cierra la hoja y confirma en la misma pantalla. Devuelve si ya se encargó */
function listo(){const x=desde;desde=null;const p=guarda();if(!x){if(p)p.then(r=>{if(r&&r.ok)H.toast(T(`Tu vuelo de ${r.score} puntos quedó guardado${r.pos?`: puesto ${r.pos}`:''}`,`Your ${r.score}-point flight is saved${r.pos?`: number ${r.pos}`:''}`))});return false}
 H.closeAll();const b=x.d.querySelector('[data-gu],[data-cr]');if(b)b.remove();const e=document.createElement('p');e.className='ent-ok';e.setAttribute('role','status');e.textContent=T('Guardando…','Saving…');x.d.prepend(e);const q=x.d.querySelector('.ent-p');if(q)q.remove();
 (p||Promise.resolve(null)).then(r=>{e.textContent=r&&r.ok?T(`✓ Guardado: ${r.score} puntos`,`✓ Saved: ${r.score} points`)+(r.pos?T(`. Vas en el puesto ${r.pos} de ${r.total}`,`. You are number ${r.pos} of ${r.total}`):''):r&&r.no||T('Tu cuenta está lista.','Your account is ready.')});return true}

/* ---------- inicio ---------- */
function ruta(){const box=$('homePlay');if(!box||$('entR'))return;const b=document.createElement('button');b.type='button';b.id='entR';b.className='ent-r notr';
 const tx=()=>{b.innerHTML=`<span><b>Colmillín: Ruta Catracha</b><small>${T('Una aventura por Honduras en lancha, mototaxi y volando','An adventure across Honduras by boat, mototaxi and flight')}</small></span><i>▶</i>`};tx();
 b.onclick=()=>{H.play('tap');H.track('inicio_ruta');HSGames.open('ruta')};box.before(b);$('langBtn').addEventListener('click',()=>setTimeout(tx,60))}
if(H.SB)rpc('ruta_state').then(r=>{if(r&&r.on)ruta()}).catch(()=>{});
if(window.HS_nuevo){const m=document.querySelector('.pcard.hmain'),t=[...document.querySelectorAll('section[data-v=turismo] .hs-t')].pop();if(m&&t)t.before(m)}
window.HSEnt={origen:()=>desde?'vuelo':null,ini,fin,final,guarda,listo};if(H.user)listo();
})();
