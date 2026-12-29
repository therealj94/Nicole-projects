/* Honduras Secreta · Niveles de Colmillín y "Premios de verdad".
   La XP, los niveles, los boletos y los sorteos los decide el servidor (lvl_*, prize_*). Este archivo solo dibuja. */
(()=>{
if(window.HSLvl)return;
const $=id=>document.getElementById(id);
const H=()=>window.HS;
const EN=()=>H()&&H().LANG==='en';
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
const T=(es,en)=>EN()&&en?en:es;
let ST=null,LV=[],ITEMS=[],PR=[],RULES='',root=null,tab='road',busy=false,shown=0,lastCoins=null;

/* ---------- sonido (snd/pet/manifest.json) ---------- */
let SM=null;fetch('snd/pet/manifest.json').then(r=>r.ok?r.json():null).then(m=>{SM=m}).catch(()=>{});
function sx(k,v){try{if(!H()||!H().sndOn()||!SM||!SM[k])return;const f=SM[k].files;const a=new Audio(f[Math.floor(Math.random()*f.length)]);a.volume=Math.min(1,(SM[k].vol||.8)*(v||1));a.play().catch(()=>{})}catch(e){}}
const buzz=p=>{try{navigator.vibrate&&navigator.vibrate(p)}catch(e){}};

/* ---------- datos ---------- */
const nm=l=>l?(EN()&&l.name_en?l.name_en:l.name):'';
const tier=n=>n>=30?'dia':n>=20?'oro':n>=10?'plata':n>=5?'bronce':'base';
const TIER={base:'',bronce:'Bronce',plata:'Plata',oro:'Oro',dia:'Diamante'};
async function loadStatic(){const S=H()&&H().SB;if(!S)return;
 const [a,b,c]=await Promise.all([S.from('pet_levels').select('*').order('lvl'),S.from('pet_items').select('id,kind,name,name_en,img,min_level,in_shop,active').order('sort'),S.from('prize_rules').select('body').eq('id',1).maybeSingle()]);
 LV=a.data||[];ITEMS=(b.data||[]).filter(i=>i.active!==false);RULES=(c.data&&c.data.body)||''}
async function loadState(){const h=H();if(!h||!h.SB)return null;if(!h.user){ST=null;return null}
 try{const {data,error}=await h.SB.rpc('lvl_state');if(error)throw error;ST=data}catch(e){}return ST}
async function loadPrizes(){try{const {data}=await H().SB.rpc('prize_list');PR=data||[]}catch(e){PR=[]}}
const lvl=()=>ST?ST.level:1;
const pct=()=>{if(!ST)return 0;if(ST.max)return 100;return Math.max(0,Math.min(100,(ST.xp-ST.xp_from)/Math.max(1,ST.xp_to-ST.xp_from)*100))};
const unlocksAt=n=>ITEMS.filter(i=>i.min_level===n&&n>1);

/* ---------- chip de nivel y botón en el cuarto ---------- */
function inject(){const pet=$('pet');if(!pet)return;
 const ttl=pet.querySelector('.pw-top');
 if(ttl&&!$('lvChip')){const b=document.createElement('button');b.type='button';b.id='lvChip';b.className='lv-chip';b.setAttribute('aria-label','Mi nivel: ver el camino de niveles');
  b.innerHTML='<span class="lv-badge" id="lvChipN">1</span><span class="lv-meta"><span class="lv-nm" id="lvChipNm">Pichón</span><span class="lv-bar"><i id="lvChipBar"></i></span></span>';
  b.onclick=()=>{pop();open('road')};pet.appendChild(b)}
 /* el nivel se abre tocando el chip de arriba (antes había además un botón "Niveles" repetido al costado) */
 const token=$('pwCoinN');if(token&&!token.dataset.lv){token.dataset.lv=1;new MutationObserver(()=>{const v=token.textContent;if(v!==lastCoins){lastCoins=v;sched()}}).observe(token,{childList:true,characterData:true,subtree:true})}
 const body=$('pwBody');if(body&&!body.dataset.lv){body.dataset.lv=1;new MutationObserver(lockShop).observe(body,{childList:true});
  body.addEventListener('click',e=>{const it=e.target.closest('.pw-it.lv-lock');if(!it)return;e.stopPropagation();e.preventDefault();const n=+it.dataset.lvn;buzz(20);
   it.animate([{transform:'translateX(-6px)'},{transform:'translateX(6px)'},{transform:'none'}],{duration:260});H().toast(T(`Se desbloquea en el nivel ${n} 🔒`,`Unlocks at level ${n} 🔒`))},true)}
 drawChip()}
function drawChip(){if(!$('lvChip'))return;const n=lvl(),l=LV.find(x=>x.lvl===n);$('lvChipN').textContent=n;$('lvChipNm').textContent=H()&&H().user?nm(l)||'Pichón':T('Crea tu cuenta','Create your account');
 $('lvChip').className='lv-chip t-'+tier(n);requestAnimationFrame(()=>{$('lvChipBar').style.width=pct()+'%'});
 $('lvChip').classList.toggle('lv-dot',!!(H()&&H().user&&ST&&(ST.gift_boxes>0||(ST.wins||[]).some(w=>w.status==='ganador'&&!w.claimed))))}
function lockShop(){const body=$('pwBody');if(!body)return;const n=lvl();
 body.querySelectorAll('.pw-it[data-b]').forEach(el=>{const it=ITEMS.find(i=>i.id===el.dataset.b);const need=it?it.min_level||1:1;
  const lock=need>n&&!el.classList.contains('on');el.classList.toggle('lv-lock',lock);el.dataset.lvn=need;
  let tag=el.querySelector('.lv-lk');if(lock&&!tag){tag=document.createElement('span');tag.className='lv-lk';el.appendChild(tag)}if(tag){if(lock){tag.textContent=T(`🔒 Nivel ${need}`,`🔒 Level ${need}`)}else tag.remove()}})}

let schT=0;function sched(){clearTimeout(schT);schT=setTimeout(refresh,700)}
async function refresh(){if(busy)return;busy=true;try{const prev=ST&&ST.level;await loadState();drawChip();lockShop();
  if(ST&&ST.level>ST.seen_level&&shown<ST.level){shown=ST.level;levelUp(ST.seen_level,ST.level)}
  else if(prev&&ST&&ST.xp>0&&root&&root.classList.contains('on'))draw()}finally{busy=false}}

/* ---------- pantalla principal ---------- */
function build(){root=document.createElement('div');root.id='lvRoot';root.setAttribute('role','dialog');root.setAttribute('aria-modal','true');root.setAttribute('aria-label','Niveles y sorteos');
 root.innerHTML=`<div class="lv-top"><button class="lv-x" id="lvX" type="button" aria-label="Volver">‹</button><b class="lv-ttl">Niveles y sorteos</b><span class="lv-tk" id="lvTk" title="Mis boletos">🎟️ <span id="lvTkN">0</span></span></div>
 <nav class="lv-tabs" id="lvTabs"><button type="button" data-t="road">🗺️ <span>Camino</span></button><button type="button" data-t="prizes">🏆 <span>Sorteos</span></button><button type="button" data-t="tickets">🎟️ <span>Mis boletos</span></button></nav>
 <div class="lv-body" id="lvBody"></div><div class="lv-modal" id="lvModal"></div>`;
 document.body.appendChild(root);
 $('lvX').onclick=close;$('lvTabs').onclick=e=>{const b=e.target.closest('[data-t]');if(!b)return;pop();tab=b.dataset.t;draw()};
 addEventListener('keydown',e=>{if(e.key==='Escape'&&root.classList.contains('on')){if($('lvModal').classList.contains('on'))modal(false);else close()}},true)}
async function open(t){if(!root)build();tab=t||tab;root.classList.add('on');document.body.classList.add('lvOn');$('lvBody').innerHTML='<p class="lv-note">Cargando…</p>';
 try{H().track('lvl_open',tab)}catch(e){}
 if(!LV.length)await loadStatic();await Promise.all([loadState(),loadPrizes()]);draw()}
function close(){if(!root)return;root.classList.remove('on');document.body.classList.remove('lvOn');modal(false)}
function draw(){if(!root)return;$('lvTabs').querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.t===tab));$('lvTkN').textContent=ST?ST.tickets:0;
 const b=$('lvBody');b.scrollTop=0;if(tab==='prizes')drawPrizes(b);else if(tab==='tickets')drawTickets(b);else drawRoad(b)}

function hero(){const n=lvl(),l=LV.find(x=>x.lvl===n)||{},nx=LV.find(x=>x.lvl===n+1);const g=H().user;
 return `<section class="lv-hero t-${tier(n)}"><div class="lv-medal"><span class="lv-ico">${esc(l.icon||'🥚')}</span><b>${n}</b></div>
  <div class="lv-hi"><span class="lv-k"><span>Nivel</span> ${n}${TIER[tier(n)]?` · <span>${TIER[tier(n)]}</span>`:''}</span><h2>${esc(nm(l)||'Pichón')}</h2>
  <div class="lv-xp"><i style="width:${pct()}%"></i></div>
  <div class="lv-xpt">${g?(ST&&ST.max?'<span>¡Nivel máximo!</span>':`<b>${ST?ST.xp-ST.xp_from:0}</b> / ${ST?ST.xp_to-ST.xp_from:30} XP · <span>siguiente</span>: ${esc(nm(nx))}`):'<span>Crea tu cuenta para subir de nivel</span>'}</div>
  ${g?`<div class="lv-today"><span>Hoy</span> <b>${ST?Math.min(ST.today,ST.cap):0}</b> / ${ST?ST.cap:150} XP</div>`:''}</div>
  <img class="lv-pet" src="img/pet/c_happy.webp" alt=""></section>
  ${!g?'<button class="lv-cta" type="button" id="lvAcc">Crear mi cuenta</button>':''}
  ${ST&&ST.gift_boxes>0?`<button class="lv-gift" type="button" id="lvGift"><img src="img/pet/box.webp" alt=""><span><b>Cajas de regalo</b><span class="lv-sub"><span>Tienes</span> ${ST.gift_boxes} · <span>¡Ábrela gratis!</span></span></span><span class="lv-go">🎁</span></button>`:''}
  ${winBanner()}`}
function winBanner(){const w=ST&&(ST.wins||[]).find(x=>x.status==='ganador'&&!x.claimed);if(!w)return '';
 return `<button class="lv-win" type="button" data-claim="${w.id}"><span class="lv-go">🏆</span><span><b>¡Ganaste un premio!</b><span class="lv-sub">${esc(EN()&&w.title_en?w.title_en:w.title)}</span></span><span class="lv-pill">Reclamar</span></button>`}
const HOW=[['🍗','Cuidar a Colmillín'],['🔥','Racha de días'],['▶️','Ver episodios'],['📋','Misiones'],['🛂','Sellos del pasaporte'],['📅','Entrar cada día']];
const ZONES=[[1,'Tegucigalpa','#2f7fd1'],[6,'Lago de Yojoa','#2aa58f'],[10,'Copán Ruinas','#c98a1b'],[14,'Islas de la Bahía','#169bd5'],[18,'Pico Bonito','#2f9a4a'],[23,'Trujillo y el Caribe','#1f78c4'],[26,'La Mosquitia','#3c8a2e']];
function drawRoad(b){const n=lvl();
 const rows=LV.map((l,i)=>{const st=l.lvl<n?'done':l.lvl===n?'cur':'lock';const side=i%2?'r':'l';const z=ZONES.filter(z=>z[0]===l.lvl)[0];
  const un=unlocksAt(l.lvl),pz=PR.filter(p=>p.min_level===l.lvl);
  const rw=[l.coins?`<span class="rw c"><img src="img/coin.png" alt="">${l.coins}</span>`:'',l.tickets?`<span class="rw t">🎟️ ${l.tickets}</span>`:'',l.gift_boxes?'<span class="rw g">🎁</span>':''].join('');
  return `${z?`<div class="lv-zone" style="--z:${z[2]}"><span>📍 ${esc(z[1])}</span></div>`:''}
  <div class="lv-node ${st} ${side}" data-l="${l.lvl}"><div class="lv-dot"><span class="ico">${esc(l.icon)}</span><b>${l.lvl}</b>${st==='cur'?'<img class="lv-me" src="img/pet/avatar.webp" alt="">':''}${st==='lock'?'<i class="lk">🔒</i>':''}</div>
   <div class="lv-card"><b class="lv-cn">${esc(nm(l))}</b><span class="lv-cx">${l.xp} XP</span><div class="lv-rw">${rw}</div>
   ${un.length?`<div class="lv-un">${un.map(i=>`<span class="u" title="${esc(EN()&&i.name_en?i.name_en:i.name)}"><img src="img/pet/${esc(i.img)}.webp" alt="" loading="lazy"></span>`).join('')}<span class="ul">Se desbloquea</span></div>`:''}
   ${l.perk?`<p class="lv-pk">${esc(EN()&&l.perk_en?l.perk_en:l.perk)}</p>`:''}
   ${pz.map(p=>`<button type="button" class="lv-pz" data-pz="${p.id}">🏆 <span>${esc(EN()&&p.title_en?p.title_en:p.title)}</span></button>`).join('')}</div></div>`}).join('');
 b.innerHTML=hero()+`<div class="lv-how"><b class="lv-h3">Cómo gana experiencia</b><div class="lv-chips">${HOW.map(([i,t])=>`<span>${i} <span>${t}</span></span>`).join('')}</div><p class="lv-note">Hay un tope de XP por día para que todos avancen parejo. Al subir de nivel ganas tokens, cajas de regalo, boletos para los sorteos y desbloqueas cosas nuevas en la tienda.</p></div>
  <div class="lv-road"><svg class="lv-path" aria-hidden="true"></svg>${rows}<div class="lv-end">👑 <span>¡Leyenda de Honduras!</span></div></div>`;
 wire(b);requestAnimationFrame(()=>{roadPath(b);const c=b.querySelector('.lv-node.cur');if(c&&n>2)c.scrollIntoView({block:'center',behavior:reduce?'auto':'smooth'})})}
function roadPath(b){const road=b.querySelector('.lv-road'),svg=road&&road.querySelector('svg');if(!svg)return;const R=road.getBoundingClientRect();
 const pts=[...road.querySelectorAll('.lv-dot')].map(d=>{const r=d.getBoundingClientRect();return [r.left-R.left+r.width/2,r.top-R.top+r.height/2]});if(pts.length<2)return;
 svg.setAttribute('viewBox',`0 0 ${R.width} ${road.scrollHeight}`);svg.style.height=road.scrollHeight+'px';
 let d=`M${pts[0][0]},${pts[0][1]}`;for(let i=1;i<pts.length;i++){const [x0,y0]=pts[i-1],[x1,y1]=pts[i],my=(y0+y1)/2;d+=` C${x0},${my} ${x1},${my} ${x1},${y1}`}
 const cur=Math.max(0,lvl()-1);let dd=`M${pts[0][0]},${pts[0][1]}`;for(let i=1;i<=Math.min(cur,pts.length-1);i++){const [x0,y0]=pts[i-1],[x1,y1]=pts[i],my=(y0+y1)/2;dd+=` C${x0},${my} ${x1},${my} ${x1},${y1}`}
 svg.innerHTML=`<path d="${d}" class="p0"/><path d="${d}" class="p1"/>${cur?`<path d="${dd}" class="p2"/>`:''}`}
addEventListener('resize',()=>{if(root&&root.classList.contains('on')&&tab==='road')roadPath($('lvBody'))});

/* ---------- premios de verdad ---------- */
const KIND={vuelo:'✈️ Vuelo',tour:'🧭 Tour',hotel:'🏨 Hotel',experiencia:'🌋 Experiencia',producto:'🎁 Producto',otro:'⭐ Premio'};
const STS={proximamente:'Próximamente',abierto:'Participa ya',cerrado:'Cerrado, pronto el sorteo',sorteado:'Sorteado',entregado:'Entregado'};
function drawPrizes(b){const n=lvl();
 const cards=PR.map(p=>{const ok=n>=p.min_level,open=p.status==='abierto'&&(!p.ends_at||p.ends_at>=H().hnDay()),t=EN()&&p.title_en?p.title_en:p.title,d=EN()&&p.descr_en?p.descr_en:p.descr;
  return `<article class="lv-prize s-${p.status}${p.is_example?' ex':''}" data-pid="${p.id}"><div class="lv-pi" style="background-image:url('${esc(p.img||'img/hero.jpg')}')">
   ${p.is_example?'<span class="lv-ex">EJEMPLO</span>':''}<span class="lv-kind">${KIND[p.kind]||KIND.otro}</span><span class="lv-st">${STS[p.status]||''}</span></div>
   <div class="lv-pb"><h3>${esc(t)}</h3>${d?`<p>${esc(d)}</p>`:''}
   <dl><div><dt>Nivel</dt><dd>${ok?'✅':'🔒'} ${p.min_level}</dd></div><div><dt>Disponibles</dt><dd>${p.stock}</dd></div><div><dt>Aliado</dt><dd>${p.partner_url?`<a href="${esc(p.partner_url)}" target="_blank" rel="noopener">${esc(p.partner||'')}</a>`:esc(p.partner||'—')}</dd></div><div><dt>Fecha límite</dt><dd>${p.ends_at?new Date(p.ends_at+'T12:00').toLocaleDateString(EN()?'en-US':'es-HN',{day:'numeric',month:'short',year:'numeric'}):'<span>Por anunciar</span>'}</dd></div></dl>
   <div class="lv-pf"><span class="lv-mine">🎟️ <b>${p.mine}</b> <span>tuyos</span>${p.ref?` <small class="notr">(${p.ref} ${T('por amigos','from friends')})</small>`:''} · ${p.people} <span>participan</span></span>
   ${open?(H().user?(ok?`<button class="lv-in" type="button" data-enter="${p.id}" ${ST&&ST.tickets>0?'':'disabled'}>Meter boleto</button>`:`<span class="lv-need">🔒 <span>Llega al nivel</span> ${p.min_level}</span>`):'<button class="lv-in" type="button" data-acc="1">Crear mi cuenta</button>'):''}</div></div></article>`}).join('');
 b.innerHTML=`<section class="lv-ph"><b>🏆 <span>Sorteos</span></b><p>Vuelos, tours, hoteles y experiencias en Honduras con nuestros aliados. Gana boletos subiendo de nivel y con misiones especiales, y mételos en el premio que más te guste.</p>
  <div class="lv-chips"><span>🎟️ <span>Tienes</span> <b>${ST?ST.tickets:0}</b></span><span>💸 <span>Nada se compra con dinero</span></span><span>👨‍👩‍👧 <span>Lo reclama un adulto</span></span></div></section>
  ${winBanner()}<div class="lv-prizes">${cards||'<p class="lv-note">Muy pronto anunciaremos los primeros premios.</p>'}</div>
  <p class="lv-note">Si quien gana es menor de edad, el premio lo reclama su madre, padre o un adulto responsable. Los premios marcados como EJEMPLO todavía no existen: muestran cómo se verán.</p>
  <button class="lv-link" type="button" id="lvRules">📜 Bases del sorteo</button>`;
 wire(b)}
function drawTickets(b){const n=lvl();const next=LV.filter(l=>l.tickets>0&&l.lvl>n).slice(0,3);
 b.innerHTML=`<section class="lv-tkh"><div class="lv-big">🎟️<b>${ST?ST.tickets:0}</b></div><div><b class="lv-h3">Mis boletos</b><p class="lv-note"><span>En premios</span>: ${ST?ST.tickets_in:0}</p></div></section>
  <b class="lv-h3">Cómo ganar boletos</b><ul class="lv-list">${next.map(l=>`<li><span class="ico">${esc(l.icon)}</span><span><b><span>Nivel</span> ${l.lvl}</b> · ${esc(nm(l))}</span><span class="rw t">+${l.tickets} 🎟️</span></li>`).join('')}
  <li><span class="ico">📋</span><span><b>Misiones especiales</b> · <span>las semanales marcadas con 🎟️</span></span><span class="rw t">+1 🎟️</span></li>
  <li class="notr"><span class="ico">🤝</span><span><b>${T('Invita amigos','Invite friends')}</b> · ${T('cada 10 amigos que juegan, directo al sorteo de Roatán (hasta 6)','every 10 friends who play, straight into the Roatán draw (up to 6)')}</span><span class="rw t">+1 🎟️</span></li>
  <li class="notr"><span class="ico">🍫</span><span><b>${T('Canje de cacao','Cacao exchange')}</b> · ${T('en Premios de cacao','in Cacao prizes')}</span><span class="rw t">+1 🎟️</span></li>
  <li class="notr"><span class="ico">📸</span><span><b>${T('Honduras en fotos','Honduras in photos')}</b> · ${T('5 fotos aprobadas, directo al sorteo de Roatán (hasta 4)','5 approved photos, straight into the Roatán draw (up to 4)')}</span><span class="rw t">+1 🎟️</span></li>
  <li class="notr"><span class="ico">🌟</span><span><b>${T('Boleto dorado','Golden ticket')}</b> · ${T('escondido en juegos y en la caja misteriosa (hasta 5)','hidden in games and the mystery box (up to 5)')}</span><span class="rw t">+1 🎟️</span></li></ul>
  <div id="lvWays" class="notr" style="margin:10px 0 14px"></div>
  <b class="lv-h3 notr">${T('Mis números de boleto','My ticket numbers')}</b><ul class="lv-list lv-nums notr" id="lvNums"><li><span class="lv-note">${T('Cargando…','Loading…')}</span></li></ul>
  <b class="lv-h3">Historial</b><ul class="lv-list" id="lvHist"><li><span class="lv-note">Cargando…</span></li></ul>
  ${(ST&&ST.wins||[]).length?`<b class="lv-h3">Mis premios</b><ul class="lv-list">${ST.wins.map(w=>`<li><span class="ico">🏆</span><span><b>${esc(EN()&&w.title_en?w.title_en:w.title)}</b><br><span class="lv-note">${{ganador:'Por reclamar',reclamado:'Reclamado, te contactaremos',entregado:'Entregado'}[w.status]||''}</span></span>${w.status==='ganador'&&!w.claimed?`<button class="lv-in" type="button" data-claim="${w.id}">Reclamar</button>`:''}</li>`).join('')}</ul>`:''}
  <button class="lv-link" type="button" id="lvRules">📜 Bases del sorteo</button>`;
 wire(b);if(window.HSBol)HSBol.ways($('lvWays'));if(H().user)H().SB.from('ticket_log').select('amount,reason,created_at').order('created_at',{ascending:false}).limit(30).then(({data})=>{drawNums();const el=$('lvHist');if(!el)return;
  el.innerHTML=(data||[]).map(x=>`<li><span class="ico">${x.amount>0?'➕':'➖'}</span><span>${esc(x.reason.replace(/^Nivel /,T('Nivel ','Level ')).replace(/^Misión /,T('Misión ','Mission ')).replace(/^Referidos: (\d+) amigos.*$/,(m,a)=>T(`Referidos: ${a} amigos jugaron (directo al sorteo)`,`Referrals: ${a} friends played (straight into the draw)`)).replace(/^Fotos: (\d+) sellos.*$/,(m,a)=>T(`📸 Fotos: ${a} sellos (directo al sorteo)`,`📸 Photos: ${a} stamps (straight into the draw)`)).replace(/^Boleto dorado: (\w+).*$/,(m,a)=>T(`🌟 Boleto dorado · ${goldWhere(a)} (directo al sorteo)`,`🌟 Golden ticket · ${goldWhere(a)} (straight into the draw)`)).replace(/^Canje de cacao cancelado$/,T('Canje de cacao cancelado','Cacao exchange cancelled')).replace(/^Canje de cacao$/,T('Canje de cacao','Cacao exchange')).replace(/^Premio (\d+)$/,(m,a)=>{const p=PR.find(q=>String(q.id)===a);return p?(EN()&&p.title_en?p.title_en:p.title):m}))}<br><span class="lv-note">${new Date(x.created_at).toLocaleDateString(EN()?'en-US':'es-HN',{day:'numeric',month:'short'})}</span></span><b class="rw ${x.amount>0?'t':''}">${x.amount>0?'+':''}${x.amount}</b></li>`).join('')||'<li><span class="lv-note">Todavía no tienes boletos. ¡Sube a nivel 5!</span></li>'})}
/* números de boleto (ticket_nums_mine en 17_referidos_boletos.sql): cada boleto tiene un número único al azar */
const GW={vuelo:['Vuelo','Flight'],atrapa:['Atrapa','Catch'],memoria:['Memoria','Memory'],trivia:['Trivia','Trivia'],cruza:['¡Cruzá!','Crossing'],caja:['Caja misteriosa','Mystery box'],ruta:['Ruta Catracha','Ruta Catracha']};
const goldWhere=k=>{const g=GW[k];return g?T(g[0],g[1]):k};
const SRC={nivel:['🧭','Nivel','Level'],misiones:['📋','Misión','Mission'],juegos:['🎮','Juegos','Games'],cacao:['🍫','Cacao','Cacao'],referidos:['🤝','Referidos','Referrals'],fotos:['📸','Fotos (5 sellos)','Photos (5 stamps)'],dorado:['🌟','Boleto dorado','Golden ticket'],otro:['⭐','Otro','Other']};
function drawNums(){if(!H().user)return;H().SB.rpc('ticket_nums_mine').then(({data,error})=>{const el=$('lvNums');if(!el)return;if(error){el.innerHTML=`<li><span class="lv-note">${T('No se pudo cargar','Could not load')}</span></li>`;return}
 const L=(data&&data.list)||[];el.innerHTML=L.map(x=>{const s=SRC[x.src]||SRC.otro;const where=x.prize?(x.prize===data.giveaway?T('En el sorteo de Roatán','In the Roatán draw'):(EN()&&x.title_en?x.title_en:x.title)||T('En un premio','In a prize')):T('En tu bolsa: mételo en un premio','In your bag: enter it in a prize');
  return `<li><span class="ico">${s[0]}</span><span><b class="lv-num">${esc(x.num)}</b><br><span class="lv-note">${T(s[1],s[2])}${x.src==='nivel'&&/\d+/.test(x.reason||'')?' '+x.reason.match(/\d+/)[0]:x.src==='dorado'&&/:\s*(\w+)/.test(x.reason||'')?' · '+goldWhere(x.reason.match(/:\s*(\w+)/)[1]):''} · ${where}</span></span></li>`}).join('')||`<li><span class="lv-note">${T('Cuando ganes boletos, aquí verás sus números.','When you win tickets, their numbers will show here.')}</span></li>`})}
function wire(b){b.querySelectorAll('[data-pz]').forEach(x=>x.onclick=()=>{tab='prizes';draw();setTimeout(()=>{const c=b.querySelector(`[data-pid="${x.dataset.pz}"]`);if(c){c.scrollIntoView({block:'center'});c.classList.add('hl')}},60)});
 b.querySelectorAll('[data-enter]').forEach(x=>x.onclick=()=>enter(+x.dataset.enter,x));
 b.querySelectorAll('[data-claim]').forEach(x=>x.onclick=()=>claim(+x.dataset.claim));
 b.querySelectorAll('[data-acc],#lvAcc').forEach(x=>x.onclick=()=>{close();try{window.HSPet&&HSPet.close()}catch(e){}setTimeout(()=>H().openAcc(),400)});
 const r=b.querySelector('#lvRules');if(r)r.onclick=rules;const g=b.querySelector('#lvGift');if(g)g.onclick=gift}
const ERRM=e=>{const m=String(e&&e.message||e||'');const k=m.match(/(Se desbloquea en el nivel \d+|No tienes boletos suficientes|Máximo \d+ boletos por persona en este premio|Ya cerró la participación|Este premio todavía no recibe boletos|Debes aceptar las bases del sorteo|Escribe el nombre completo del adulto responsable|Escribe un teléfono válido|No tienes cajas de regalo)/);return k?k[1]:T('Algo salió mal. Inténtalo otra vez','Something went wrong. Try again')};
async function enter(pid,btn){const p=PR.find(x=>x.id===pid);if(!p)return;pop();
 if(!btn.classList.contains('cf')){btn.classList.add('cf');btn.textContent=T('¿Meter 1 boleto? Toca otra vez','Enter 1 ticket? Tap again');setTimeout(()=>{if(btn.isConnected){btn.classList.remove('cf');btn.textContent=T('Meter boleto','Enter ticket')}},3500);return}
 btn.disabled=true;try{const {data,error}=await H().SB.rpc('prize_enter',{pid,n:1});if(error)throw error;ST=data;sx('coin');buzz([10,30,10]);
  const r=btn.getBoundingClientRect();burst(r.left+r.width/2,r.top,['🎟️','✨','⭐'],10);H().toast(T('¡Boleto adentro! Mucha suerte 🍀','Ticket in! Good luck 🍀'));await loadPrizes();draw();drawChip()}
 catch(e){H().toast(ERRM(e));btn.disabled=false}}
function modal(html){const m=$('lvModal');if(html===false){m.classList.remove('on');return}m.innerHTML=`<div class="lv-sheet">${html}</div>`;m.classList.add('on');m.onclick=e=>{if(e.target===m||e.target.closest('[data-x]'))modal(false)}}
function rules(){pop();modal(`<div class="lv-mh"><b>📜 <span>Bases del sorteo</span></b><button type="button" class="lv-mx" data-x aria-label="Cerrar">×</button></div><div class="lv-rules notr">${esc(RULES||'—').replace(/\n/g,'<br>')}</div>`)}
function claim(did){const w=(ST.wins||[]).find(x=>x.id===did);if(!w)return;pop();
 modal(`<div class="lv-mh"><b>🏆 <span>Reclamar premio</span></b><button type="button" class="lv-mx" data-x aria-label="Cerrar">×</button></div>
 <p class="lv-note"><b>${esc(EN()&&w.title_en?w.title_en:w.title)}</b></p><p class="lv-note">El premio lo reclama un adulto responsable (mamá, papá o tutor). Te contactaremos por teléfono para coordinar la entrega con el aliado.</p>
 <form id="lvClaim" class="lv-form"><label><span>Nombre completo del adulto</span><input name="a" required minlength="5" maxlength="80" autocomplete="name"></label>
 <label><span>Teléfono del adulto</span><input name="p" required inputmode="tel" maxlength="30" autocomplete="tel" placeholder="+504 9999-9999"></label>
 <label class="ck"><input type="checkbox" name="k" required> <span>Soy el adulto responsable y acepto las bases del sorteo</span></label>
 <button type="button" class="lv-link" id="lvR2">📜 Leer las bases</button><p class="lv-err" id="lvCe"></p><button class="lv-in big">Enviar</button></form>`);
 $('lvR2').onclick=rules;$('lvClaim').onsubmit=async e=>{e.preventDefault();const f=e.target,b=f.querySelector('.big');b.disabled=true;
  try{const {data,error}=await H().SB.rpc('prize_claim',{did,adult:f.a.value,phone:f.p.value,accept:f.k.checked});if(error)throw error;ST=data;modal(false);H().toast(T('¡Listo! Te contactaremos pronto 📞','Done! We will contact you soon 📞'));draw();drawChip()}
  catch(x){$('lvCe').textContent=ERRM(x);b.disabled=false}}}
async function gift(){pop();const g=$('lvGift');if(g)g.disabled=true;sx('box_drumroll');
 modal(`<div class="lv-rev"><img class="lv-box" src="img/pet/box.webp" alt=""><p class="lv-note">Abriendo…</p></div>`);
 try{const [{data,error}]=await Promise.all([H().SB.rpc('lvl_gift_box'),new Promise(r=>setTimeout(r,reduce?0:1400))]);if(error)throw error;
  const p=data.prize,R={comun:'Común',raro:'Raro',epico:'Épico',legendario:'Legendario'};sx(p.rarity==='legendario'?'reveal_legendario':p.rarity==='epico'?'reveal_epico':'box_open');buzz([20,40,20]);
  if(ST)ST.gift_boxes=data.gift_boxes;if(data.points!=null)H().setPts(data.points);
  modal(`<div class="lv-rev r-${p.rarity}"><div class="lv-rays"></div><span class="lv-rar">${R[p.rarity]||''}</span><img class="lv-prz" src="img/pet/${esc(p.img)}.webp" alt=""><h3>${esc(EN()&&p.name_en?p.name_en:p.name)}</h3>
   <p class="lv-note">${data.dup?T(`¡Repetido! Se convirtió en +${data.coins} tokens`,`Duplicate! It turned into +${data.coins} tokens`):T('¡Ya está en tu vestidor o despensa!','It is now in your wardrobe or pantry!')}</p><button type="button" class="lv-in big" data-x>¡Genial!</button></div>`);
  confetti();draw();drawChip()}
 catch(e){modal(false);H().toast(ERRM(e));if(g)g.disabled=false}}

/* ---------- ¡Subiste de nivel! ---------- */
function levelUp(from,to){const tr=document.getElementById('tour');if(tr&&tr.classList.contains('on')){setTimeout(()=>levelUp(from,to),1500);return}shown=to;const l=LV.find(x=>x.lvl===to)||{lvl:to,name:'',icon:'⭐'};const span=LV.filter(x=>x.lvl>from&&x.lvl<=to);
 const tokens=span.reduce((a,x)=>a+x.coins,0),tk=span.reduce((a,x)=>a+x.tickets,0),gb=span.reduce((a,x)=>a+x.gift_boxes,0);
 const un=ITEMS.filter(i=>i.min_level>from&&i.min_level<=to&&i.min_level>1);
 const PH=['¡Qué macizo! ¡Estoy más fuerte!','¡Vamos por más aventuras, maje!','¡Puchica, qué nivelazo!','¡Honduras nos espera!','¡Gracias por cuidarme tanto!'];
 const o=document.createElement('div');o.className='lv-up';o.setAttribute('role','dialog');o.setAttribute('aria-label','Subiste de nivel');
 o.innerHTML=`<div class="lv-rays"></div><div class="lv-uc"><span class="lv-uk">¡Subiste de nivel!</span>
  <div class="lv-medal big t-${tier(to)}"><span class="lv-ico">${esc(l.icon)}</span><b>${to}</b></div><h2>${esc(nm(l))}</h2>
  <div class="lv-up-pet"><img src="img/pet/c_happy.webp" alt=""><span class="lv-bub">${esc(PH[to%PH.length])}</span></div>
  <div class="lv-rw big">${tokens?`<span class="rw c"><img src="img/coin.png" alt="">+${tokens}</span>`:''}${tk?`<span class="rw t">🎟️ +${tk}</span>`:''}${gb?`<span class="rw g">🎁 +${gb}</span>`:''}</div>
  ${un.length?`<b class="lv-h3">Desbloqueaste</b><div class="lv-un big">${un.map(i=>`<span class="u"><img src="img/pet/${esc(i.img)}.webp" alt=""><small>${esc(EN()&&i.name_en?i.name_en:i.name)}</small></span>`).join('')}</div>`:''}
  ${l.perk?`<p class="lv-pk">${esc(EN()&&l.perk_en?l.perk_en:l.perk)}</p>`:''}
  <div class="lv-ub"><button type="button" class="lv-in big" data-ok>¡Genial!</button><button type="button" class="lv-link" data-road>Ver mi camino</button></div></div>`;
 document.body.appendChild(o);requestAnimationFrame(()=>o.classList.add('on'));sx(to%5===0?'reveal_legendario':'streak_up');setTimeout(()=>sx('coins_burst',.8),700);buzz([30,60,30,60,80]);confetti();
 try{window.HSPet&&HSPet._pose&&HSPet._pose('happy')}catch(e){}try{H().track('lvl_up',String(to))}catch(e){}
 const done=()=>{o.classList.remove('on');setTimeout(()=>o.remove(),350);H().SB.rpc('lvl_seen',{l:to}).then(()=>{if(ST)ST.seen_level=to})};
 o.querySelector('[data-ok]').onclick=()=>{pop();done()};o.querySelector('[data-road]').onclick=()=>{done();open('road')}}
function confetti(){if(reduce)return;const w=document.createElement('div');w.className='lv-conf';const C=['#f4b10e','#cb194e','#2f7fd1','#41924a','#ff8a00','#8e44ad','#fff'];
 for(let k=0;k<110;k++){const i=document.createElement('i');i.style.cssText=`left:${Math.random()*100}%;background:${C[k%7]};animation-duration:${1.8+Math.random()*1.8}s;animation-delay:${Math.random()*.5}s;--r:${Math.random()*900-450}deg;--x:${(Math.random()-.5)*160}px`;w.appendChild(i)}
 document.body.appendChild(w);setTimeout(()=>w.remove(),4600)}
function burst(x,y,chs,n){if(reduce)return;for(let k=0;k<n;k++){const e=document.createElement('span');e.className='lv-fx';e.textContent=chs[k%chs.length];e.style.left=x+'px';e.style.top=y+'px';document.body.appendChild(e);
 e.animate([{transform:'translate(-50%,0) scale(.4)',opacity:1},{transform:`translate(${(Math.random()-.5)*180-50}%,${-80-Math.random()*90}px) scale(1.2)`,opacity:0}],{duration:900+Math.random()*400,easing:'cubic-bezier(.2,.7,.3,1)'}).onfinish=()=>e.remove()}}
function pop(){sx('ui_pop',.6)}

/* ---------- arranque: espera a que exista el cuarto de Colmillín ---------- */
function watchPet(){const pet=$('pet');if(!pet)return false;inject();
 new MutationObserver(()=>{if(pet.classList.contains('on')){inject();sched()}}).observe(pet,{attributes:true,attributeFilter:['class']});
 if(pet.classList.contains('on'))sched();return true}
function boot(){if(!H()){setTimeout(boot,300);return}loadStatic().then(()=>{drawChip();lockShop()});
 if(!watchPet()){const mo=new MutationObserver(()=>{if(watchPet())mo.disconnect()});mo.observe(document.body,{childList:true})}
 setInterval(()=>{const p=$('pet');if(p&&p.classList.contains('on')&&!document.hidden)sched()},45000);
 if(location.hash==='#niveles')setTimeout(()=>open('road'),600);if(location.hash==='#premios')setTimeout(()=>open('prizes'),600)}
window.HSLvl={open,close,refresh,get state(){return ST}};
boot();
})();
