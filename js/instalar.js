/* 📲 «Descargar app»: franja o botón arriba, instalador real cuando el navegador lo ofrece y, si no, pasos con dibujos para cada caso.
   No sale si ya está abierta como app ni si se acaba de instalar. La ✕ de la franja la esconde 3 días; en Más siempre queda. */
(()=>{const H=window.HS;if(!H||window.HSInst)return;
const $=i=>document.getElementById(i),T=(e,n)=>H.LANG==='en'?n:e,UA=navigator.userAgent,ls=H.ls,DIAS=3*864e5;
const app=()=>matchMedia('(display-mode: standalone)').matches||matchMedia('(display-mode: minimal-ui)').matches||navigator.standalone===true;
const ios=/iPhone|iPad|iPod/.test(UA)||/Macintosh/.test(UA)&&navigator.maxTouchPoints>1,ipad=ios&&!/iPhone|iPod/.test(UA),and=/Android/.test(UA);
/* navegador que viene dentro de otra app: ahí no se puede instalar */
const red=/Instagram/.test(UA)?'instagram':/FBAN|FBAV|FB_IAB|FBIOS/.test(UA)?'facebook':/musical_ly|Bytedance|TikTok|trill/i.test(UA)?'tiktok':
 /Snapchat|Twitter|Pinterest|LinkedInApp|WhatsApp/i.test(UA)||/ Line\//.test(UA)||and&&/; wv\)/.test(UA)||ios&&!/Safari\//.test(UA)?'otra':'';
const caso=red?'inapp':ios?(/CriOS/.test(UA)?'chrome':/FxiOS|EdgiOS|OPiOS|OPT\/|DuckDuckGo|GSA\//.test(UA)?'otro':'safari'):and?(/SamsungBrowser/.test(UA)?'samsung':/Firefox/.test(UA)?'firefox':'android'):'pc';
const plat=()=>red||(ios?'iphone-'+caso:caso);
let ev=window.HS_bip||null,vio=0,donde='',abierta=0;

/* ---------- dibujos (trazos propios, sin marcas) ---------- */
const COMP='<path d="M-6-3h-3V9H9V-3H6M0 3V-11M-5-6l5-5 5 5" fill="none" stroke="#0b63c9" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>',
 MAS='<rect x="-9" y="-9" width="18" height="18" rx="4.5" fill="none" stroke="#0b63c9" stroke-width="2.4"/><path d="M0-4.5v9M-4.5 0h9" stroke="#0b63c9" stroke-width="2.6" stroke-linecap="round"/>',
 PV='<circle cy="-6" r="2.3" fill="#0b63c9"/><circle r="2.3" fill="#0b63c9"/><circle cy="6" r="2.3" fill="#0b63c9"/>',PH='<circle cx="-6" r="2.3" fill="#0b63c9"/><circle r="2.3" fill="#0b63c9"/><circle cx="6" r="2.3" fill="#0b63c9"/>',
 RY='<path d="M-7-5H7M-7 0H7M-7 5H7" stroke="#0b63c9" stroke-width="2.4" stroke-linecap="round"/>',COP='<rect x="-8" y="-5" width="11" height="13" rx="2.5" fill="none" stroke="#0b63c9" stroke-width="2.2"/><path d="M-3-8H5a3 3 0 0 1 3 3V4" fill="none" stroke="#0b63c9" stroke-width="2.2" stroke-linecap="round"/>',
 BRU='<circle r="9" fill="none" stroke="#0b63c9" stroke-width="2.2"/><path d="M4-4 1.5 1.5-4 4-1.5-1.5Z" fill="#0b63c9"/>';
/* teléfono con el botón señalado en su lugar real (x,y en 92×92) */
const tel=(x,y,ic)=>`<svg viewBox="0 0 92 92" aria-hidden="true"><rect x="20" y="3" width="52" height="86" rx="10" fill="#14204a"/><rect x="24" y="8" width="44" height="76" rx="6" fill="#fff"/><rect x="24" y="19" width="44" height="54" fill="#dff1ff"/><path d="M24 73V58l12-13 10 10 8-8 14 14v12Z" fill="#3fb96b"/><circle cx="57" cy="31" r="5" fill="#ffd23f"/><rect x="28" y="${y<46?11:76}" width="24" height="5" rx="2.5" fill="#dfe4ef"/><circle cx="${x}" cy="${y}" r="16" fill="#fff" stroke="#ff5a36" stroke-width="3.5"/><g transform="translate(${x} ${y})">${ic}</g></svg>`;
/* renglón de un menú, señalado */
const fila=ic=>`<svg viewBox="0 0 92 92" aria-hidden="true"><rect x="4" y="8" width="84" height="76" rx="12" fill="#fff" stroke="#dfe4ef" stroke-width="2"/><rect x="14" y="18" width="42" height="6" rx="3" fill="#dfe4ef"/><rect x="14" y="68" width="50" height="6" rx="3" fill="#dfe4ef"/><rect x="6" y="30" width="80" height="32" rx="9" fill="#fff6d8" stroke="#ff5a36" stroke-width="3.5"/><g transform="translate(24 46)">${ic}</g><rect x="42" y="40" width="34" height="5" rx="2.5" fill="#14204a"/><rect x="42" y="49" width="22" height="5" rx="2.5" fill="#8a91a8"/></svg>`;
const listo=t=>`<svg viewBox="0 0 92 92" aria-hidden="true"><rect x="4" y="8" width="84" height="76" rx="12" fill="#fff" stroke="#dfe4ef" stroke-width="2"/><image href="img/icon-192.png" x="14" y="40" width="34" height="34"/><rect x="54" y="48" width="26" height="5" rx="2.5" fill="#dfe4ef"/><rect x="54" y="58" width="18" height="5" rx="2.5" fill="#dfe4ef"/><rect x="36" y="13" width="48" height="21" rx="10.5" fill="#0b63c9" stroke="#ff5a36" stroke-width="3"/><text x="60" y="27.5" font-size="11" font-weight="900" text-anchor="middle" fill="#fff" font-family="Nunito,sans-serif">${t}</text></svg>`;

const enlace=()=>{const r=String(ls.get('ref_code','')||'');return 'https://hondurassecreta.online/'+(/^[A-Z2-9]{6}$/.test(r)?'?ref='+r:'')};
function pasos(){
 const ini=T('Agregar a inicio','Add to Home Screen'),fin=[listo(T('Agregar','Add')),T('Tocá «Agregar»','Tap “Add”'),T('Listo: Honduras Secreta queda con tus otras apps.','Done: Honduras Secreta sits with your other apps.')];
 if(caso==='safari')return[[ipad?tel(60,14,COMP):tel(46,76,COMP),T('Tocá el botón Compartir','Tap the Share button'),ipad?T('Está arriba, a la derecha.','It is at the top right.'):T('Está abajo, en la barra de Safari. Si no lo ves, tocá primero los tres puntos •••','It is at the bottom, in Safari’s bar. If you don’t see it, tap the three dots ••• first')],
  [fila(MAS),T('Elegí «Agregar a inicio»','Choose “Add to Home Screen”'),T('Bajá un poquito en la lista. Si no sale, tocá «Ver más».','Scroll down the list a little. If it is not there, tap “View More”.')],fin];
 if(caso==='chrome'||caso==='otro')return[[tel(62,14,COMP),T('Tocá el botón Compartir','Tap the Share button'),caso==='chrome'?T('Está arriba, a la derecha, junto a la dirección de la página.','It is at the top right, next to the page address.'):T('Está junto a la dirección de la página o en el menú del navegador.','It is next to the page address or in the browser menu.')],
  [fila(MAS),T('Elegí «Agregar a inicio»','Choose “Add to Home Screen”'),T('Bajá en la lista. Si no aparece, abrí esta página en Safari.','Scroll down the list. If it is not there, open this page in Safari.')],fin];
 if(caso==='samsung')return[[tel(62,76,RY),T('Tocá el menú ☰','Tap the ☰ menu'),T('Está abajo, a la derecha.','It is at the bottom right.')],
  [fila(MAS),T('Elegí «Agregar página a»','Choose “Add page to”'),T('Después tocá «Pantalla de inicio».','Then tap “Home screen”.')],fin];
 return[[tel(62,14,PV),T('Tocá el menú ⋮','Tap the ⋮ menu'),T('Está arriba, a la derecha.','It is at the top right.')],
  [fila(MAS),T('Elegí «Instalar app»','Choose “Install app”'),T('También puede decir «Agregar a pantalla principal».','It may also say “Add to Home screen”.')],
  [listo(T('Instalar','Install')),T('Tocá «Instalar»','Tap “Install”'),T('Listo: Honduras Secreta queda con tus otras apps.','Done: Honduras Secreta sits with your other apps.')]]}
function pasosRed(){const nav=ios?'Safari':'Chrome';return[
 [tel(62,14,PH),T('Tocá los tres puntos •••','Tap the three dots •••'),T('Casi siempre están arriba, a la derecha.','They are usually at the top right.')],
 [fila(BRU),ios?T('Elegí «Abrir en Safari»','Choose “Open in Safari”'):T('Elegí «Abrir en Chrome»','Choose “Open in Chrome”'),T('También puede decir «Abrir en navegador externo».','It may also say “Open in external browser”.')],
 [fila(COP),T('¿No sale? Copiá el enlace','Not there? Copy the link'),T(`Abrí ${nav} y pegalo arriba.`,`Open ${nav} and paste it at the top.`)]]}

async function copiar(b){const u=enlace(),i=$('inUrl');let ok=false;try{await navigator.clipboard.writeText(u);ok=true}catch(e){try{i.focus();i.setSelectionRange(0,99);ok=document.execCommand('copy')}catch(x){}}
 if(ok){b.textContent=T('✓ Enlace copiado','✓ Link copied');clearTimeout(copiar.t);copiar.t=setTimeout(()=>{b.textContent=T('Copiar enlace','Copy link')},2500)}else{i.focus();i.select();H.toast(T('Mantené el dedo sobre el enlace para copiarlo','Press and hold the link to copy it'))}
 H.track('install_inapp','copiar:'+plat())}
function qr(){const pon=()=>{const e=$('inQr');if(!e)return;const q=qrcode(0,'M');q.addData(enlace());q.make();const n=q.getModuleCount(),m=2;let d='';for(let y=0;y<n;y++)for(let x=0;x<n;x++)if(q.isDark(y,x))d+=`M${x+m} ${y+m}h1v1h-1z`;
  e.innerHTML=`<svg class="in-qr" viewBox="0 0 ${n+m*2} ${n+m*2}" role="img" aria-label="${T('Código QR para abrir Honduras Secreta','QR code to open Honduras Secreta')}" shape-rendering="crispEdges"><path fill="#fff" d="M0 0h99v99H0z"/><path fill="#14204a" d="${d}"/></svg>`};
 if(window.qrcode)return pon();const s=document.createElement('script');s.src='js/qrcode.min.js';s.onload=pon;document.head.appendChild(s)}
function pinta(){const c=$('inCu'),li=L=>`<ol class="in-ps">${L.map((p,k)=>`<li>${p[0]}<div><b><span class="in-n">${k+1}</span>${p[1]}</b><small>${p[2]}</small></div></li>`).join('')}</ol>`,url=`<input class="in-url" id="inUrl" readonly value="${enlace()}" aria-label="${T('Enlace de la app','App link')}">`;
 const ya=ev&&!red?`<button class="btn rainbow in-bt" type="button" id="inYa">${T('Instalar ahora','Install now')}</button>`:'';
 $('hT').textContent=red?T('Abrila en tu navegador','Open it in your browser'):T('Descargá la app','Get the app');
 if(red)c.innerHTML=`<p class="in-p">${T('Estás dentro de otra app y desde aquí no se puede instalar. Son dos toques:','You are inside another app and it can’t be installed from here. It takes two taps:')}</p>${li(pasosRed())}<button class="btn rainbow in-bt" type="button" id="inCp">${T('Copiar enlace','Copy link')}</button>${url}`;
 else if(caso==='pc')c.innerHTML=`<p class="in-p">${T('Apuntá la cámara de tu teléfono al código y abrí la página ahí para instalarla.','Point your phone camera at the code and open the page there to install it.')}</p><div id="inQr"></div>${url}${ya.replace(/Instalar ahora|Install now/,T('Instalar en esta computadora','Install on this computer'))}`;
 else c.innerHTML=`<p class="in-p">${T('Es gratis y no necesitás la tienda de apps.','It is free and you don’t need the app store.')+(ya?'':T(' Tres toques:',' Three taps:'))}</p>${ya||li(pasos())}`;
 if(caso==='pc'&&!red)qr();
 if($('inCp'))$('inCp').onclick=e=>copiar(e.currentTarget);if($('inUrl'))$('inUrl').onclick=e=>e.currentTarget.select();
 if($('inYa'))$('inYa').onclick=()=>pide()}
async function pide(){const e=ev;if(!e)return false;ev=window.HS_bip=null;let r='';try{await e.prompt();r=(await e.userChoice).outcome}catch(x){r='error'}
 H.track('install_choice',r+':'+donde);if(r==='accepted'){ls.set('instOk',Date.now());H.closeAll()}else if($('sHow').classList.contains('on'))pinta();pon();return r!=='error'}
async function abre(d){donde=d||'mas';H.play('tap');H.track('install_tap',donde+':'+plat());
 if(app())return H.toast(T('¡Ya la tenés abierta como app! 🎉','You already have it open as an app! 🎉'));
 if(ev&&!red&&await pide())return;
 hoja()}
function hoja(){pinta();H.openS('sHow');abierta=1;$('sHow').querySelector('.box').scrollTop=0;
 if(red)H.track('install_inapp',red+':'+donde);else if(ios)H.track('install_ios',caso+':'+donde)}

/* ---------- franja y botón ---------- */
const libre=()=>!app()&&!ls.get('instOk',0);
function pon(){const L=libre();$('inTop').hidden=!L;$('inFr').hidden=!(L&&Date.now()-ls.get('instNo',0)>DIAS)}
$('inTop').onclick=()=>abre('barra');$('inGo').onclick=()=>abre('franja');$('howBtn').onclick=()=>abre('mas');
$('inX').onclick=()=>{ls.set('instNo',Date.now());pon();H.play('tap');H.track('install_close','franja:'+plat())};
new MutationObserver(()=>{if(abierta&&!$('sHow').classList.contains('on')){abierta=0;H.track('install_close','hoja:'+plat())}}).observe($('sHow'),{attributes:true,attributeFilter:['class']});
/* se cuenta «visto» una vez por visita y solo cuando de verdad se ve: sin portada, juego ni hoja encima */
const ver=setInterval(()=>{if(vio||document.hidden)return;const e=[$('inGo'),$('inTop')].find(x=>x.offsetParent);if(!e)return;const r=e.getBoundingClientRect(),t=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);
 if(t&&(t===e||e.contains(t))){vio=1;clearInterval(ver);let s=0;try{s=sessionStorage.getItem('hs_instV');sessionStorage.setItem('hs_instV','1')}catch(x){}if(!s)H.track('install_show',(e.id==='inTop'?'barra:':'franja:')+plat())}},900);
/* si el navegador vuelve a ofrecer instalarla es que ya no está instalada */
addEventListener('beforeinstallprompt',e=>{e.preventDefault();ev=window.HS_bip=e;ls.set('instOk',0);pon();if($('sHow').classList.contains('on')&&!red)pinta()});
if(ev)ls.set('instOk',0);
addEventListener('appinstalled',()=>{ls.set('instOk',Date.now());ev=window.HS_bip=null;if($('sHow').classList.contains('on'))H.closeAll();pon();H.track('app_installed');H.toast(T('¡App instalada! 🎉','App installed 🎉'))});
try{matchMedia('(display-mode: standalone)').addEventListener('change',pon)}catch(e){}
document.addEventListener('visibilitychange',()=>{if(!document.hidden)pon()});
pon();window.HSInst={abre,pon,caso,red,app};
})();
