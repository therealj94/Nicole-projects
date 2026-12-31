/* Honduras Secreta · «¡Cruzá, Colmillín!» (pantalla del juego).
   Colmillín cruza Honduras de IZQUIERDA a DERECHA, casilla por casilla, por carriles verticales (vista desde arriba).
   El servidor decide en secreto en qué casilla está el peligro (15_cacao.sql: cruza_start / cruza_step / cruza_cash);
   este archivo solo dibuja y anima. Saldos, tokens y cacao, ayuda, probabilidades y ranking vienen de js/cacao.js (HSCacao).
   Dibujo en <canvas> con imágenes precargadas y transform; sin filtros animados (60 fps en teléfonos). */
(()=>{
if(window.HSCruza)return;
const $=id=>document.getElementById(id);
const H=()=>window.HS,G=()=>window.HSGames,C=()=>window.HSCacao,X=()=>(window.HSCacao&&HSCacao._)||{};
const EN=()=>H()&&H().LANG==='en';
const T=(es,en)=>EN()?en:es;
const fmt=n=>Number(n||0).toLocaleString(EN()?'en-US':'es-HN');
const m2=m=>'×'+Number(m||1).toFixed(2);
const RM=matchMedia('(prefers-reduced-motion: reduce)').matches;
const IMG='img/cruza/',TKI='img/coin.png',CAI='img/cacao/cacao.webp';
const TK=`<img class="cz-i" src="${TKI}" alt="">`,CA=`<img class="cz-i" src="${CAI}" alt="">`;
const logged=()=>!!(H()&&H().user);
const ST=()=>(C()&&C().state)||{};
const demo=()=>!!(X().demo&&X().demo());
async function rpc(fn,a){if(X().rpc)return X().rpc(fn,a);const {data,error}=await H().SB.rpc(fn,a||{});if(error)throw error;return data}
const errTxt=e=>X().errTxt?X().errTxt(e):T('Algo salió mal. Inténtalo otra vez','Something went wrong. Try again');
const toast=(m,ok)=>{try{H().toast(m,ok)}catch(e){}};
const sx=(k,v)=>{try{G()&&G().sx(k,v)}catch(e){}};
const buzz=p=>{try{navigator.vibrate&&navigator.vibrate(p)}catch(e){}};
const pop=()=>sx('ui_pop',.6);
const pills=()=>{try{X().pills&&X().pills()}catch(e){}};

/* ---------- voz de Colmillín (snd/cacao) ---------- */
let VZ=null,vz=null,vLast=0;
function say(k,o){o=o||{};try{if(!VZ){fetch('snd/cacao/manifest.json').then(r=>r.ok?r.json():null).then(m=>{VZ=m}).catch(()=>{});return}if(!VZ[k])return;
 const t=performance.now();if(!o.force&&t-vLast<(o.gap??2600))return;if(o.p!=null&&Math.random()>o.p)return;vLast=t;const l=VZ[k];bubble(EN()?l.en_txt:l.es_txt);
 if(H()&&H().sndOn&&!H().sndOn())return;if(vz)vz.pause();vz=new Audio(EN()?l.en:l.es);vz.volume=.95;vz.play().catch(()=>{})}catch(e){}}
function bubble(txt){const b=$('czSay');if(!b)return;b.textContent=txt;b.classList.remove('on');void b.offsetWidth;b.classList.add('on');clearTimeout(bubble.t);bubble.t=setTimeout(()=>b.classList.remove('on'),2800)}

/* ---------- imágenes ---------- */
const IM={};function img(n){const src=n.includes('/')?n:IMG+'cz_'+n+'.webp';if(!IM[src]){const i=new Image();i.decoding='async';i.src=src;IM[src]=i}return IM[src]}
const ok=i=>i&&i.complete&&i.naturalWidth>0;
/* zonas: superficie (r_), acera (s_), casilla (p_) y obstáculos que bajan por los carriles */
const ZN=[
 {id:'tegus',es:'Bulevar de Tegucigalpa',en:'Tegucigalpa boulevard',ob:['bus','taxi','moto','chicken'],mus:'colonial',v:'z0',sp:1},
 {id:'platano',es:'Río Plátano',en:'Río Plátano',ob:['log','croc','canoe'],water:1,mus:'selva',v:'z1',sp:.8},
 {id:'roatan',es:'Roatán',en:'Roatán',ob:['boat','canoe','boat'],water:1,mus:'caribe',v:'z2',sp:.95},
 {id:'copan',es:'Copán Ruinas',en:'Copán Ruins',ob:['moto','moto','taxi'],mus:'ruinas',v:'z3',sp:.9,dim:.16},
 {id:'ceiba',es:'Carnaval de La Ceiba',en:'La Ceiba carnival',ob:['float','chicken','bus'],mus:'caribe',v:'z4',sp:.85}];
const POSES=['c_idle','c_jump','c_land','c_yay','c_dizzy'];
function preload(){POSES.forEach(img);img('barrier');img('p_warn');img(TKI);
 ZN.forEach((z,i)=>setTimeout(()=>{img('s_'+z.id);img('r_'+z.id);img('p_'+z.id);z.ob.forEach(o=>img('v_'+o))},i*120))}

/* sprites hechos una vez: brillo de la casilla, sombra suave */
function spr(w,h,fn){const c=document.createElement('canvas');c.width=w;c.height=h;fn(c.getContext('2d'),w,h);return c}
const GLOW=spr(128,128,(g,w)=>{const r=g.createRadialGradient(64,64,10,64,64,64);r.addColorStop(0,'rgba(255,230,120,.95)');r.addColorStop(.55,'rgba(255,200,60,.45)');r.addColorStop(1,'rgba(255,190,40,0)');g.fillStyle=r;g.fillRect(0,0,w,w)});
const SHADOW=spr(64,32,(g)=>{const r=g.createRadialGradient(32,16,2,32,16,32);r.addColorStop(0,'rgba(0,0,0,.42)');r.addColorStop(1,'rgba(0,0,0,0)');g.fillStyle=r;g.setTransform(1,0,0,.5,0,8);g.beginPath();g.arc(32,16,32,0,7);g.fill()});

let CZ=null;
function open(){const s=ST();if(!s.lv){C()&&C().load().then(()=>{if(ST().lv)open();else toast(T('Revisa tu conexión e inténtalo otra vez','Check your connection and try again'))});return}
 try{G()&&G().warm()}catch(e){}if(!VZ)say('_');preload();
 if(CZ)CZ.stop();const old=$('ccRoot');if(old)old.remove();
 const root=document.createElement('div');root.id='ccRoot';root.className='cz-root notr';root.setAttribute('role','dialog');root.setAttribute('aria-modal','true');root.setAttribute('aria-label','¡Cruzá, Colmillín!');
 root.innerHTML=`<div class="cz-stage" id="czStage"><canvas class="cz-cv"></canvas>
  <div class="cz-top"><button type="button" class="cz-ib" id="czBack" aria-label="${T('Volver','Back')}">‹</button>
   <button type="button" class="cz-bal" id="czBal" aria-label="${T('Tus tokens y tu cacao','Your tokens and cacao')}">${TK}<b data-ccf>${fmt(s.fichas)}</b><i></i>${CA}<b data-ccc>${fmt(s.cacao)}</b></button>
   <button type="button" class="cz-ib cz-rk" id="czRank" aria-label="${T('Ranking','Ranking')}">🏆</button><button type="button" class="cz-ib" id="czMenu" aria-label="${T('Más opciones','More options')}">⋯</button></div>
  <div class="cz-prize" id="czPrize" hidden><small id="czPl">${T('Premio','Prize')}</small><b>${TK}<span id="czPv">0</span></b><i id="czPm">×1.00</i></div>
  <div class="cz-zone" id="czZone"></div><div class="cz-say" id="czSay"></div><div class="cz-res" id="czRes" hidden></div>
  ${demo()?`<button type="button" class="cz-demo" id="czDemo">🎮 ${T('Práctica · <b>Crea tu cuenta</b> para ganar de verdad','Practice · <b>Create your account</b> to win for real')}</button>`:''}</div>
 <div class="cz-panel" id="czPanel"></div>`;
 document.body.appendChild(root);document.body.classList.add('ccOn');requestAnimationFrame(()=>root.classList.add('on'));
 CZ=Game(root);
 $('czBack').onclick=()=>{pop();CZ.back()};$('czMenu').onclick=()=>{pop();menu()};$('czRank').onclick=()=>{pop();C().board('mult')};$('czBal').onclick=()=>{pop();if(logged()&&C().toCacao)C().toCacao()};
 const d=$('czDemo');if(d)d.onclick=()=>{pop();close();try{G()&&G().close()}catch(e){}setTimeout(()=>H().openAcc(),300)};
 if(!s.seen_help&&C().help)setTimeout(()=>C().help(),450)}
function close(){if(CZ)CZ.stop();CZ=null;const r=$('ccRoot');if(r){r.classList.remove('on');setTimeout(()=>r.remove(),260)}document.body.classList.remove('ccOn');try{G()&&G().music('sala')}catch(e){}
 try{X().closed&&X().closed()}catch(e){}}

/* ⋯ : todo lo secundario en un solo lugar */
function menu(){const sh=X().sheet,hd=X().head;if(!sh){C()&&C().help();return}const s=ST(),gl=s.goals||[];
 const it=(a,ic,t,d)=>`<button type="button" class="cz-mi" data-a="${a}"><span>${ic}</span><b>${t}</b><small>${d||''}</small></button>`;
 sh(hd('¡Cruzá, Colmillín!')+`<div class="cz-menu">
  ${it('help','❓',T('¿Cómo se juega?','How to play'),T('Reglas en 1 minuto','Rules in 1 minute'))}
  ${it('odds','📊',T('Probabilidades','Odds'),T('Premio y chance de cada casilla','Prize and chance of each tile'))}
  ${it('goals','🎯',T('Metas y logros','Goals and achievements'),gl.length?`${gl.filter(g=>g.done).length}/${gl.length} ${T('hoy','today')}`:'')}
  ${it('rank','🏆',T('Ranking','Ranking'),T('Los mejores y tu puesto','The best and your place'))}
  ${it('get','🎁',T('Conseguir tokens','Get tokens'),T('Gratis: premio del día, episodios…','Free: daily reward, episodes…'))}
  ${logged()?it('cacao','🍫',T('Tokens → cacao','Tokens → cacao'),T('Cacao para premios de verdad','Cacao for real prizes')):''}</div>`,'help');
 document.querySelectorAll('#ccSheet .cz-mi').forEach(b=>b.onclick=()=>{pop();const a=b.dataset.a,c=C(),x=X();
  if(a==='help')c.help();if(a==='odds')x.odds?x.odds():c.help();if(a==='goals')goals();if(a==='rank')c.board('mult');if(a==='get')getTokens();if(a==='cacao')c.toCacao()})}
function getTokens(){if(!logged()&&X().needAcc)return X().needAcc();if(X().getFichas)X().getFichas();else C().help()}
function goals(){const sh=X().sheet,hd=X().head;if(!sh)return;const s=ST(),esc=x=>String(x??'').replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';');
 const A={primer_cobro:['Primer premio guardado','First prize saved',5],tegus:['Saliste de Tegus','Left Tegus',5],racha5:['Racha de 5','5 streak',15],valiente:['×5 en Hardcore','×5 on Hardcore',20],honduras:['Cruzaste toda Honduras','Crossed all of Honduras',25],leyenda:['Leyenda Hardcore','Hardcore legend',100],retador:['Primer reto cumplido','First challenge done',10],hardcore:['Reto Hardcore','Hardcore challenge',30]};const has=new Set(s.ach||[]);
 sh(hd('🎯 '+T('Metas y logros','Goals and achievements'))+`<b class="cc-h3">${T('Metas de hoy','Today\'s goals')} · +${s.goal_amt||5} ${TK} ${T('cada una','each')}</b><ul class="cc-list">${(s.goals||[]).map(g=>`<li class="${g.done?'yes':''}"><span>${g.done?'✅':'⬜'} ${esc(EN()?g.en:g.es)}</span><b>${g.prog}/${g.n}</b></li>`).join('')}</ul>
 <b class="cc-h3">${T('Metas de la semana (cacao)','Weekly goals (cacao)')}</b><ul class="cc-list">${(s.weekly||[]).map(w=>`<li class="${w.done?'yes':''}"><span>${w.done?'✅':'⬜'} ${{dias5:T('Recoge el premio del día 5 días','Collect the daily reward 5 days'),misiones8:T('Completa 8 misiones','Complete 8 missions'),episodios3:T('Mira 3 episodios completos','Watch 3 full episodes')}[w.id]||esc(w.id)}</span><b>${w.prog}/${w.n} · +${w.cacao} ${CA}</b></li>`).join('')}</ul>
 <b class="cc-h3">${T('Logros','Achievements')}</b><div class="cc-ach">${Object.entries(A).map(([k,a])=>`<span class="${has.has(k)?'on':''}"><b>${has.has(k)?'🏅':'🔒'}</b>${EN()?a[1]:a[0]}<small>+${a[2]} ${TK}</small></span>`).join('')}</div>
 <p class="cc-note c">${T(`Mejor racha guardando: ${s.best_streak||0}`,`Best saving streak: ${s.best_streak||0}`)}</p>`)}

/* ======================================================================= */
function Game(root){
 const stage=$('czStage'),cv=stage.querySelector('canvas'),x=cv.getContext('2d'),panel=$('czPanel');
 let W=0,SH=0,dpr=1,LW=100,PD=80,PY=0,BH=100,raf=0,last=0,alive=true,tt=0;
 const s0=ST(),LV=s0.lv||{};
 let lvl=localStorage.getItem('cc_lvl')||'facil';if(!LV[lvl])lvl='facil';
 let bet=Math.max((LV[lvl]||{}).min||2,+(localStorage.getItem('cc_bet')||0)||((LV[lvl]||{}).min||2));
 let R=null,step=0,mode='setup',busy=false,lastStep=0,crashAt=0,result=null;
 /* 🎟️ boleto dorado en una casilla: el servidor elige la casilla al azar (no depende de dónde está el peligro) y lo valida al llegar */
 let GD=null;const BO=()=>window.HSBol;
 const N=()=>R?R.n:(LV[lvl]||{}).n||16;
 const mults=()=>R?R.mult:(LV[lvl]||{}).mult||[];
 const zOf=k=>Math.min(4,Math.max(0,Math.floor((Math.max(1,k)-1)*5/N())));
 const gran=k=>{const L=LV[lvl]||{};return Math.max(0,Math.min(Math.floor((L.cap||1)*10*k),Math.floor(bet*(L.t||0)*k)))};
 /* mundo: acera de salida | carriles (con camellón al cambiar de zona) | acera de llegada */
 let SW=0,MW=0,lx=[],cam=0,camT=0,world=0;
 function layout(){const n=N();SW=LW*1.25;MW=LW*.62;lx=[];let xx=0;for(let k=1;k<=n;k++){if(k>1&&zOf(k)!==zOf(k-1))xx+=MW;lx[k]=xx;xx+=LW}world=xx}
 const cxk=k=>k<=0?-SW*.5:k>N()?world+SW*.5:lx[k]+LW/2;
 /* carriles: tráfico de adorno. El resultado NO depende de esto: lo decide el servidor */
 let lanes=[],bird,parts=[],texts=[],shake=0,zoneShown=-1,bars={},prizeShown=0,coinsFly=0,fps={n:0,t:0,v:0,min:99};
 function resetBird(){bird={k:0,from:0,to:0,t:1,hop:0,land:0,pose:'c_idle',dead:0,yay:0,x:cxk(0)}}
 function mkLanes(){const n=N(),f=lvl==='hard'?1.3:lvl==='medio'?1.12:1;lanes=[];for(let k=0;k<=n;k++){const z=ZN[zOf(k)];lanes.push({k,z,v:(.55+Math.random()*.45)*f*z.sp,objs:[],next:Math.random()*1.4,hold:false})}bars={}}
 /* columnas pre-dibujadas por zona (superficie y acera), a la altura del escenario: por cuadro solo drawImage */
 let COL={};
 function col(kind,z,w){const key=kind+z.id+'_'+Math.round(w);let c=COL[key];if(c&&c.ready)return c;
  const src=img((kind==='r'?'r_':'s_')+z.id);if(!c){c=document.createElement('canvas');COL[key]=c}
  c.width=Math.max(1,Math.round(w*dpr));c.height=Math.max(1,Math.round(SH*dpr));const g=c.getContext('2d');
  if(ok(src)){const sc=c.width/src.naturalWidth,th=src.naturalHeight*sc;for(let y=0;y<c.height;y+=th-1)g.drawImage(src,0,y,c.width,th);
   if(kind==='r'&&z.dim){g.fillStyle=`rgba(40,24,10,${z.dim})`;g.fillRect(0,0,c.width,c.height)}c.ready=true}
  else{g.fillStyle=kind==='r'?(z.water?'#2b9aa8':'#6d6a66'):'#c9a77c';g.fillRect(0,0,c.width,c.height)}
  return c}
 function fit(){dpr=Math.min(2,devicePixelRatio||1);W=stage.clientWidth;SH=stage.clientHeight;cv.width=Math.round(W*dpr);cv.height=Math.round(SH*dpr);cv.style.width=W+'px';cv.style.height=SH+'px';
  LW=Math.round(Math.max(84,Math.min(150,Math.min(W/3.3,SH*.3))));PD=LW*.8;PY=SH*.58;BH=LW*1.08;COL={};layout();if(bird)bird.x=cxk(bird.k);cam=camT=camFor()}
 let rvl=0,rvT=0;/* revelado al guardar: casillas seguras hasta el peligro */
 const camFor=()=>{if(rvl&&crashAt){const k=Math.min(crashAt,N());const tgt=cxk(k)-W*.62;const base=cxk(bird.k)-W*.3;return Math.max(-SW-6,Math.min(world+SW-W+6,rvl>=2?Math.max(base,tgt):base))}const bx=bird?(bird.t<1?cxk(bird.from)+(cxk(bird.to)-cxk(bird.from))*ease(bird.t):cxk(bird.k)):cxk(0);return Math.max(-SW-6,Math.min(world+SW-W+6,bx-W*.3))};
 const ease=p=>p<.5?2*p*p:1-Math.pow(-2*p+2,2)/2;
 /* ---------------- dibujo ---------------- */
 function drawWorld(){const n=N(),x0=cam,x1=cam+W;
  // acera de salida y de llegada
  const zs=ZN[zOf(1)],ze=ZN[zOf(n)];
  if(-SW<x1&&0>x0){const c=col('s',zs,SW+40);x.drawImage(c,-SW-40-cam,0,SW+40,SH)}
  if(world<x1){x.save();x.translate(world-cam+W+SW,0);x.scale(-1,1);const c=col('s',ze,W+SW);x.drawImage(c,0,0,W+SW,SH);x.restore();finish(world-cam)}
  if(-SW-40>x0){x.fillStyle='#b78a5c';x.fillRect(0,0,-SW-40-cam,SH)}
  for(let k=1;k<=n;k++){const L=lx[k]-cam;if(L>W||L+LW<0){continue}const z=ZN[zOf(k)];
   if(k>1&&zOf(k)!==zOf(k-1)){const c=col('s',z,MW);x.save();x.translate(L,0);x.scale(-1,1);x.drawImage(c,0,0,MW,SH);x.restore()}
   x.drawImage(col('r',z,LW),L,0,LW,SH);
   // líneas entre carriles (en el agua, más suaves)
   if(k>1&&zOf(k)===zOf(k-1)){x.fillStyle=z.water?'rgba(255,255,255,.22)':'rgba(255,255,255,.85)';const dh=SH*.07,gp=SH*.06;for(let y=-((tt*0)%(dh+gp));y<SH;y+=dh+gp)x.fillRect(L-2,y,4,dh)}}
  // si la acera de salida es más ancha que la pantalla
 }
 function finish(L){// meta: franja a cuadros + bandera
  const s=10;for(let y=0;y<SH;y+=s)for(let i=0;i<2;i++){x.fillStyle=((y/s|0)+i)%2?'#fff':'#222';x.fillRect(L+4+i*s,y,s,s)}
  x.font=`800 ${Math.round(LW*.26)}px "Baloo 2",Nunito,sans-serif`;x.textAlign='center';x.textBaseline='middle';x.lineWidth=5;x.strokeStyle='rgba(60,20,40,.85)';x.fillStyle='#ffd54a';
  const t=T('¡META!','FINISH!');x.strokeText(t,L+SW*.55,PY-PD*1.05);x.fillText(t,L+SW*.55,PY-PD*1.05)}
 /* boleto dorado encima de los carros, sobre su casilla */
 function drawGold(){if(!GD||GD.got||!BO()||mode!=='play')return;const cx=lx[GD.cell]+LW/2-cam;if(cx<-PD||cx>W+PD)return;BO().drawTicket(x,cx,PY+Math.sin(tt*4)*5,PD*.36,tt)}
 function drawPads(){const m=mults(),n=N();for(let k=1;k<=n;k++){const cx=lx[k]+LW/2-cam;if(cx<-PD||cx>W+PD)continue;const z=ZN[zOf(k)];
   const passed=k<=step&&!(crashAt===k),cur=mode==='play'&&k===step+1,boom=crashAt===k,safeR=rvl&&mode==='won'&&k>step&&k<crashAt&&(tt-rvT)>(k-step)*.28,boomR=boom&&(!rvl||(tt-rvT)>(crashAt-step)*.28),im=img(boom&&boomR?'p_warn':'p_'+z.id);
   if(passed||cur){const gs=cur?PD*(1.55+Math.sin(tt*5)*.08):PD*1.35;x.globalAlpha=cur?.9:.55;x.drawImage(GLOW,cx-gs/2,PY-gs/2,gs,gs);x.globalAlpha=1}
   const sc=cur?1+Math.sin(tt*5)*.03:1,d=PD*sc;
   if(ok(im))x.drawImage(im,cx-d/2,PY-d/2,d,d);else{x.fillStyle='#555';x.beginPath();x.arc(cx,PY,d/2,0,7);x.fill()}
   if(passed){x.globalAlpha=.28;x.fillStyle='#ffc21a';x.beginPath();x.arc(cx,PY,d*.36,0,7);x.fill();x.globalAlpha=1}
   if(safeR){x.globalAlpha=.42;x.fillStyle='#29c46a';x.beginPath();x.arc(cx,PY,d*.5,0,7);x.fill();x.globalAlpha=1}
   if(boomR&&mode==='won'){const pu=1+Math.sin(tt*8)*.06;x.globalAlpha=.55;x.fillStyle='#e0262f';x.beginPath();x.arc(cx,PY,d*.56*pu,0,7);x.fill();x.globalAlpha=1;x.lineWidth=6;x.strokeStyle='#ff4d4d';x.beginPath();x.arc(cx,PY,d*.56*pu,0,7);x.stroke()}
   const t=m2(m[k-1]);let fs=Math.round(PD*.25);x.font=`800 ${fs}px "Baloo 2",Nunito,sans-serif`;const tw=x.measureText(t).width,mx=d*.66;if(tw>mx){fs=Math.floor(fs*mx/tw);x.font=`800 ${fs}px "Baloo 2",Nunito,sans-serif`}
   x.textAlign='center';x.textBaseline='middle';const ty=PY+fs*.06;
   x.fillStyle='rgba(0,0,0,.55)';x.fillText(t,cx,ty+2);           // grabado: sombra
   x.lineWidth=Math.max(3,fs*.16);x.strokeStyle='rgba(25,18,12,.85)';x.strokeText(t,cx,ty);
   x.fillStyle=passed?'#ffd54a':boom?'#fff':'#ffffff';x.fillText(t,cx,ty);
   if(safeR||(boomR&&mode==='won')){const lb=safeR?T('✔ seguro','✔ safe'):T('💥 ¡AQUÍ!','💥 HERE!');const f2=Math.round(PD*.2);x.font=`800 ${f2}px "Baloo 2",Nunito,sans-serif`;const w2=x.measureText(lb).width+f2;const y2=PY+d*.62;
    x.fillStyle=safeR?'#1f9d55':'#d4202a';x.beginPath();x.roundRect?x.roundRect(cx-w2/2,y2,w2,f2*1.5,f2*.75):x.rect(cx-w2/2,y2,w2,f2*1.5);x.fill();x.fillStyle='#fff';x.fillText(lb,cx,y2+f2*.78)}}}
 function drawBars(dt){const bi=img('barrier');for(const k in bars){const b=bars[k];b.t=Math.min(1,b.t+dt*3.2);const L=lx[k]-cam;if(L>W||L+LW<0)continue;
   const p=b.t,e=p<1?1-Math.pow(1-p,3)*Math.cos(p*9)*1:1,w=LW*.96*Math.max(0,Math.min(1.08,e)),h=w*.16,y=PY-PD*.78;
   if(ok(bi)&&w>2)x.drawImage(bi,L+LW*.02,y-h/2,w,h)}}
 function laneStopY(){return PY-PD*.78-LW*.12}
 function spawn(l,hit){const z=l.z,nm='v_'+z.ob[Math.floor(Math.random()*z.ob.length)],im=img(nm),w=LW*(nm==='v_moto'||nm==='v_canoe'?.6:nm==='v_float'?.8:.72),h=ok(im)?w*im.naturalHeight/im.naturalWidth:w*2;
  const o={nm,w,h,y:-h-10,v:SH*l.v*(hit?3.2:1),hit:!!hit};l.objs.push(o);return o}
 function drawLanes(dt){const n=N();for(let k=1;k<=n;k++){const l=lanes[k];if(!l)continue;const L=lx[k]-cam,vis=L<W+LW&&L+LW>-LW;
   const blocked=!!bars[k]||l.hold;
   if(vis&&!blocked&&!l.crash){l.next-=dt;if(l.next<=0){spawn(l);l.next=(1.1+Math.random()*1.9)/(lvl==='hard'?1.25:1)}}
   let prevTop=1e9;const stopY=laneStopY();
   for(const o of l.objs){let v=o.v;
    if(o.hit){if(o.y+o.h>=PY-BH*.15&&!o.bumped){o.bumped=true;impact(k)}if(o.bumped){v=0}}
    else if(blocked){const lim=Math.min(stopY,prevTop-8);if(o.y+o.h<=lim+1){if(o.y+o.h+v*dt>lim)v=Math.max(0,(lim-(o.y+o.h))/dt)}else v*=2.4}
    o.y+=v*dt;o.vv=v;if(!blocked&&!o.hit)prevTop=1e9;else prevTop=o.y;
    if(!vis)continue;const im=img(o.nm),cx=L+LW/2;
    x.globalAlpha=.9;x.drawImage(SHADOW,cx-o.w*.62,o.y+o.h*.1,o.w*1.24,o.h*.95);x.globalAlpha=1;
    if(ok(im)){if(v>SH*.9&&!RM){x.globalAlpha=.16;x.drawImage(im,cx-o.w/2,o.y-v*.03,o.w,o.h);x.globalAlpha=.08;x.drawImage(im,cx-o.w/2,o.y-v*.06,o.w,o.h);x.globalAlpha=1}
     x.drawImage(im,cx-o.w/2,o.y,o.w,o.h)}else{x.fillStyle='#c33';x.fillRect(cx-o.w/2,o.y,o.w,o.h)}}
   l.objs=l.objs.filter(o=>o.y<SH+40)}}
 function impact(k){bird.dead=.01;bird.pose='c_dizzy';shake=16;sx('ball_hit',.9);setTimeout(()=>sx('tail_ouch',.7),120);buzz([60,40,90]);
  const bx=cxk(k)-cam;burst(bx,PY-BH*.5,26,['#ffd54a','#fff','#ff6b8f','#5ac8fa'],300,'star');texts.push({t:T('¡PUM!','BONK!'),x:bx,y:PY-BH*1.15,l:1,s:LW*.36,c:'#ff4d6d',pop:0});
  setTimeout(()=>lostUI(),750)}
 function drawBird(dt){const bx0=cxk(bird.from),bx1=cxk(bird.to);let bx,by=PY+PD*.12,lift=0,sxx=1,syy=1;
  if(bird.t<1){bird.t=Math.min(1,bird.t+dt/.46);const p=bird.t,e=ease(p);bx=bx0+(bx1-bx0)*e;lift=Math.sin(p*Math.PI)*LW*.62;
   if(p<.12){sxx=1.12;syy=.88}else{sxx=.93;syy=1.09}bird.pose='c_jump';if(bird.t>=1){bird.k=bird.to;bird.land=1;landFx()}}
  else bx=cxk(bird.k);
  if(bird.t>=1&&bird.land>0){bird.land=Math.max(0,bird.land-dt*4.5);const q=bird.land;sxx=1+.2*q;syy=1-.18*q;if(!bird.dead&&!bird.yay)bird.pose=q>.35?'c_land':'c_idle'}
  else if(bird.t>=1&&!bird.dead){const b=Math.sin(tt*3.2)*.022;syy=1+b;sxx=1-b;if(!bird.yay)bird.pose='c_idle'}
  if(bird.yay){bird.pose='c_yay';lift=Math.abs(Math.sin(tt*7))*LW*.18}
  if(bird.dead){bird.dead=Math.min(1,bird.dead+dt*3);const q=1-bird.dead;sxx=1+.25*q;syy=1-.25*q}
  const sx_=bx-cam;bird.x=bx;
  const sh=PD*(.7-lift/LW*.35);x.globalAlpha=.85;x.drawImage(SHADOW,sx_-sh/2,by-sh*.18,sh,sh*.36);x.globalAlpha=1;
  const im=img(bird.pose),h=BH,w=ok(im)?h*im.naturalWidth/im.naturalHeight:h*.7;
  x.save();x.translate(sx_,by-lift);x.scale(sxx,syy);if(ok(im))x.drawImage(im,-w*.44,-h,w,h);x.restore();
  if(bird.dead){for(let i=0;i<4;i++){const a=tt*4+i*1.57;x.font=`${Math.round(LW*.17)}px system-ui`;x.textAlign='center';x.fillText('⭐',sx_+Math.cos(a)*LW*.32,by-h*1.02+Math.sin(a)*LW*.08)}}
  // etiqueta amarilla con el multiplicador actual
  if(step>0&&mode!=='setup'&&!bird.dead){const t=m2(mults()[step-1]);x.font=`800 ${Math.round(LW*.17)}px "Baloo 2",Nunito,sans-serif`;const tw=x.measureText(t).width+LW*.16,th=LW*.24,tx=Math.max(tw/2+6,sx_-w*.42-tw*.45),ty=by-lift-h*.9;
   x.fillStyle='rgba(60,30,0,.55)';rr(tx-tw/2,ty-th/2+3,tw,th,th/2);x.fill();x.fillStyle='#ffc21a';rr(tx-tw/2,ty-th/2,tw,th,th/2);x.fill();x.lineWidth=2.5;x.strokeStyle='#7a4a00';x.stroke();
   x.fillStyle='#4a2a00';x.textAlign='center';x.textBaseline='middle';x.fillText(t,tx,ty+1)}}
 function rr(a,b,w,h,r){x.beginPath();x.moveTo(a+r,b);x.arcTo(a+w,b,a+w,b+h,r);x.arcTo(a+w,b+h,a,b+h,r);x.arcTo(a,b+h,a,b,r);x.arcTo(a,b,a+w,b,r);x.closePath()}
 function landFx(){const bx=cxk(bird.k)-cam;for(let i=0;i<8;i++){const a=Math.PI+Math.random()*Math.PI;parts.push({x:bx,y:PY+PD*.15,vx:Math.cos(a)*90,vy:Math.sin(a)*40,l:.45,r:4+Math.random()*5,c:'rgba(255,255,255,.7)',g:0,dust:1})}}
 function burst(cx,cy,n,cols,sp,kind){for(let i=0;i<n;i++){const a=Math.random()*6.28,v=(sp||220)*(.35+Math.random());parts.push({x:cx,y:cy,vx:Math.cos(a)*v,vy:Math.sin(a)*v-140,l:.8+Math.random()*.6,c:cols[i%cols.length],r:3+Math.random()*4,g:600,star:kind==='star'&&i%3===0})}}
 const COIN=img(TKI);
 function coinRain(n,tx,ty){for(let i=0;i<n;i++){parts.push({coin:1,x:bird.x-cam+(Math.random()-.5)*LW*.5,y:PY-BH*.6+(Math.random()-.5)*LW*.4,vx:(Math.random()-.5)*260,vy:-200-Math.random()*220,l:1.6,d:.35+i*.035,tx,ty,r:LW*.17,sp:Math.random()*6})}}
 function drawFx(dt){const keep=[];for(const q of parts){q.l-=dt;if(q.l<=0)continue;
   if(q.coin){if(q.d>0){q.d-=dt;q.vy+=520*dt;q.x+=q.vx*dt;q.y+=q.vy*dt}else{q.x+=(q.tx-q.x)*Math.min(1,dt*7);q.y+=(q.ty-q.y)*Math.min(1,dt*7);if(Math.abs(q.tx-q.x)+Math.abs(q.ty-q.y)<14){if(!q.done){q.done=1;coinsFly++;if(coinsFly%3===0)sx('coin',.35)}continue}}
    const s=q.r,cs=Math.abs(Math.cos(tt*8+q.sp));if(ok(COIN))x.drawImage(COIN,q.x-s*cs/2,q.y-s/2,s*cs,s);keep.push(q);continue}
   q.vy+=(q.g??520)*dt;q.x+=q.vx*dt;q.y+=q.vy*dt;x.globalAlpha=Math.max(0,Math.min(1,q.l*2));
   if(q.dust){x.fillStyle=q.c;x.beginPath();x.arc(q.x,q.y,q.r*(1.6-q.l),0,7);x.fill()}else if(q.star){x.font=`${Math.round(q.r*4)}px system-ui`;x.textAlign='center';x.fillText('⭐',q.x,q.y)}else{x.fillStyle=q.c;x.fillRect(q.x-q.r/2,q.y-q.r/2,q.r,q.r*1.6)}
   keep.push(q)}x.globalAlpha=1;parts=keep;
  texts=texts.filter(f=>{f.l-=dt;f.pop=Math.min(1,f.pop+dt*7);if(f.l<=0)return false;const sc=f.pop<1?.4+.75*Math.sin(f.pop*Math.PI/2)*1.1:1;
   x.save();x.translate(f.x,f.y-(1-f.l)*24);x.scale(sc,sc);x.globalAlpha=Math.min(1,f.l*2.5);x.font=`800 ${Math.round(f.s)}px "Baloo 2",Nunito,sans-serif`;x.textAlign='center';x.textBaseline='middle';
   x.lineJoin='round';x.lineWidth=f.s*.2;x.strokeStyle='#3a1630';x.strokeText(f.t,0,0);x.fillStyle=f.c||'#fff';x.fillText(f.t,0,0);x.restore();x.globalAlpha=1;return true})}
 function frame(ts){if(!alive)return;raf=requestAnimationFrame(frame);const dt=Math.min(.034,(ts-(last||ts))/1000);last=ts;tt+=dt;
  fps.n++;fps.t+=dt;if(fps.t>=1){fps.v=fps.n/fps.t;if(tt>2)fps.min=Math.min(fps.min,fps.v);fps.n=0;fps.t=0}
  camT=camFor();cam+=(camT-cam)*Math.min(1,dt*(RM?20:5.5));
  x.setTransform(dpr,0,0,dpr,0,0);if(shake>0){shake=Math.max(0,shake-dt*38);x.translate((Math.random()-.5)*shake,(Math.random()-.5)*shake)}
  drawWorld();drawPads();drawBars(dt);drawLanes(dt);drawGold();drawBird(dt);drawFx(dt);
  const z=zOf(Math.max(1,bird.t<1?bird.to:bird.k));if(z!==zoneShown&&mode==='play'){zoneShown=z;zoneBanner(z)}}
 function zoneBanner(i){const z=ZN[i],e=$('czZone');e.textContent='📍 '+(EN()?z.en:z.es);e.classList.remove('on');void e.offsetWidth;e.classList.add('on');try{G()&&G().music(z.mus)}catch(err){}if(i>0)sx('streak_up',.5);say(z.v,{gap:1200})}
 /* ---------------- premio arriba (contador animado) ---------------- */
 function prize(show,val,m,label){const p=$('czPrize');if(!p)return;p.hidden=!show;if(!show)return;$('czPm').textContent=m2(m);$('czPl').textContent=label||T('Premio','Prize');
  const from=prizeShown,to=val,t0=performance.now(),el=$('czPv');prizeShown=to;p.classList.remove('bump');void p.offsetWidth;if(to>from)p.classList.add('bump');
  const tick=()=>{const q=Math.min(1,(performance.now()-t0)/450),v=Math.round(from+(to-from)*(1-Math.pow(1-q,3)));el.textContent=fmt(v);if(q<1&&alive)requestAnimationFrame(tick)};tick()}
 /* ---------------- panel de abajo (siempre el mismo orden) ---------------- */
 const LN={facil:T('Fácil','Easy'),medio:T('Medio','Medium'),hard:'Hardcore'};
 function chips(){const L=LV[lvl]||{},mn=L.min||2,mxB=ST().bet_max||100;return [mn,Math.max(mn,10),Math.max(mn,25)].filter((v,i,a)=>a.indexOf(v)===i&&v<=mxB)}
 function ui(){const s=ST(),L=LV[lvl]||{},play=mode==='play',has=(s.fichas||0)>=bet,m=mults();
  const can=step?Math.floor(bet*m[step-1]):0,nx=m[step]||m[m.length-1];
  panel.className='cz-panel '+(play?'is-play':'is-setup');
  panel.innerHTML=`<div class="cz-tabs" role="tablist">${['facil','medio','hard'].filter(k=>LV[k]).map(k=>`<button type="button" role="tab" data-l="${k}" aria-selected="${k===lvl}" ${play?'disabled':''}><b>${LN[k]}</b><small>${T('hasta','up to')} ${m2(LV[k].mult[LV[k].n-1]).replace('.00','')}</small></button>`).join('')}</div>
  <div class="cz-betrow"><button type="button" class="cz-rb" data-d="-1" aria-label="${T('Menos','Less')}" ${play?'disabled':''}>−</button>
   <div class="cz-bet">${TK}<b>${bet}</b><small>${T('tokens','tokens')}</small></div>
   <button type="button" class="cz-rb" data-d="1" aria-label="${T('Más','More')}" ${play?'disabled':''}>+</button>
   <div class="cz-chips">${chips().map(v=>`<button type="button" data-v="${v}" aria-pressed="${v===bet}" ${play?'disabled':''}>${v}</button>`).join('')}</div></div>
  <div class="cz-act">${play?`<button type="button" class="cz-save" id="czSave" ${step?'':'disabled'}><span>💰 ${T('Guardar','Save')}</span><b>${step?`${m2(m[step-1])} = ${fmt(can)}`:'—'}</b></button>`:''}
   <button type="button" class="cz-main ${play?'jump':has?'go':'get'}" id="czMain">${play?`<span>🦜 ${T('¡Saltá!','Jump!')}</span><b>${m2(nx)} · ${step+1}/${N()}</b>`:has?`<span>${result?'↻ '+T('¡Otra vez!','Again!'):'▶ '+T('¡Jugar!','Play!')}</span><b>${fmt(bet)} ${T('tokens','tokens')}</b>`:`<span>🎁 ${T('Conseguir tokens','Get tokens')}</span><b>${T('Tienes','You have')} ${fmt(s.fichas)}</b>`}</button></div>`;
  panel.onclick=e=>{const b=e.target.closest('button');if(!b||b.disabled)return;
   if(b.dataset.l){pop();lvl=b.dataset.l;localStorage.setItem('cc_lvl',lvl);bet=Math.max((LV[lvl]||{}).min||2,bet);if(lvl==='hard')say('hard',{force:1});newRound();return}
   if(b.dataset.d){const st=bet>=50?10:bet>=20?5:bet>=10?2:1,L2=LV[lvl]||{};bet=Math.max(L2.min||2,Math.min(ST().bet_max||100,bet+(+b.dataset.d)*st));sx('coin',.3);localStorage.setItem('cc_bet',bet);ui();return}
   if(b.dataset.v){bet=+b.dataset.v;sx('coin',.3);localStorage.setItem('cc_bet',bet);ui();return}
   if(b.id==='czSave')return cash();
   if(b.id==='czMain'){if(mode==='play')return jump();if((ST().fichas||0)<bet){pop();if(demo()&&X().needAcc)return X().needAcc();return getTokens()}return start()}};
  if(mode==='setup')prize(false)}
 /* nuevo tablero (cambio de nivel o partida nueva) */
 function newRound(){rvl=0;R=null;step=0;crashAt=0;result=null;mode='setup';resetBird();layout();mkLanes();cam=camFor();$('czRes').hidden=true;bird.yay=0;ui()}
 /* ---------------- servidor ---------------- */
 async function start(){if(busy)return;busy=true;const b=$('czMain');if(b)b.disabled=true;
  rvl=0;if(result||step){R=null;step=0;crashAt=0;result=null;resetBird();$('czRes').hidden=true}
  GD=null;try{R=await rpc('cruza_start',{lvl,bet});const s=ST();s.fichas=R.fichas;pills();mode='play';step=0;crashAt=0;layout();mkLanes();resetBird();zoneShown=-1;prizeShown=0;
   if(logged()&&BO()&&R.run){const rid=R.run;BO().roll(rid,'cruza').then(d=>{if(d&&d.hit&&R&&R.run===rid&&mode==='play'){GD={run:rid,cell:d.cell,got:false};BO().hint($('czStage'));bubble(T('🎟️ ¡Hay un boleto dorado en el camino!','🎟️ There is a golden ticket on the way!'))}}).catch(()=>{})}
   say('start',{force:1});sx('streak_up',.5);buzz(15);prize(true,0,1);ui()}catch(e){toast(errTxt(e));if(b)b.disabled=false}busy=false}
 async function jump(){if(busy||mode!=='play'||bird.t<1)return;const now=performance.now();if(now-lastStep<380)return;busy=true;lastStep=now;const k=step+1;
  const bj=$('czMain'),bs=$('czSave');if(bj)bj.disabled=true;if(bs)bs.disabled=true;
  const l=lanes[k];if(l)l.hold=true;bird.from=bird.k;bird.to=k;bird.t=0;sx('wing',.6);buzz(12);
  texts.push({t:T('¡HOP!','HOP!'),x:cxk(k)-camFor()+LW*.15,y:PY-BH*1.25,l:.75,s:LW*.42,c:'#fff',pop:0});
  let r;const ask=()=>rpc('cruza_step',{run:R.run,k});
  try{try{r=await ask()}catch(e){if(!/despacio/.test(e.message||''))throw e;await new Promise(o=>setTimeout(o,420));r=await ask()}lastStep=performance.now()}
  catch(e){toast(errTxt(e));if(l)l.hold=false;bird.t=1;bird.to=bird.k;bird.from=bird.k;busy=false;ui();return}
  await new Promise(o=>{const c=()=>bird.t<1&&alive?requestAnimationFrame(c):o();c()});
  if(!r.safe){crashAt=k;mode='lost';R.lost=r;if(l){l.hold=false;l.crash=true;l.objs=l.objs.filter(o=>o.y>PY);spawn(l,true)}busy=false;
   try{ST().fichas=r.fichas;pills()}catch(e){}(r.rewards||[]).forEach(rwToast);return}
  step=k;bars[k]={t:0};if(l)l.hold=false;sx('coin',.7);buzz(8);
  if(GD&&!GD.got&&k===GD.cell){GD.got=true;const g0=GD;burst(cxk(k)-cam,PY-PD*.6,24,['#ffd54a','#fff','#f4b10e'],260);try{BO().caught()}catch(e){}BO().claim(g0.run).then(d=>{BO().celebrate(d)}).catch(e=>toast(BO().err(e)))}
  const m=r.mult||mults()[k-1];prize(true,Math.floor(bet*m),m);burst(cxk(k)-cam,PY,10,['#ffd54a','#fff'],180);
  if(r.done){busy=false;return winUI(r,true)}
  if(k>=3&&Math.random()<.35)say(Math.random()<.5?'uno':'guarda',{p:.8});busy=false;ui()}
 async function cash(){if(busy||mode!=='play'||!step||bird.t<1)return;busy=true;const bj=$('czMain'),bs=$('czSave');if(bj)bj.disabled=true;if(bs)bs.disabled=true;
  try{const r=await rpc('cruza_cash',{run:R.run});winUI(r,false)}catch(e){toast(errTxt(e));busy=false;ui()}busy=false}
 function rwToast(rw){setTimeout(()=>toast(rw.type==='goal'?T(`🎯 ¡Meta del día! +${rw.fichas} tokens`,`🎯 Daily goal! +${rw.fichas} tokens`):T(`🏅 ¡Logro desbloqueado! +${rw.fichas} tokens`,`🏅 Achievement unlocked! +${rw.fichas} tokens`),1),1300)}
 function hudTarget(){const r=$('czBal').getBoundingClientRect(),c=cv.getBoundingClientRect();return [r.left-c.left+22,r.top-c.top+r.height/2]}
 function winUI(r,full){mode='won';result='won';crashAt=0;bird.yay=1;try{window.HSFiesta&&HSFiesta.gana(stage,{arriba:1,z:2,dur:2.6})}catch(e){}sx('coins_burst');buzz([30,40,30]);try{G()&&G().confetti()}catch(e){}
  const [tx,ty]=hudTarget();coinRain(Math.min(24,8+Math.round((r.payout||0)/3)),tx,ty);burst(bird.x-cam,PY-BH*.5,40,['#ffd54a','#fff','#2f7fd1','#cb194e'],340);
  if(full)say('meta',{force:1});else if(r.record)say('record',{force:1});else if((r.streak||0)>=3)say('racha',{force:1});else say('cobro',{force:1,p:.8});
  (r.rewards||[]).forEach(rwToast);const s=ST();s.fichas=r.fichas;s.cacao=r.cacao;setTimeout(pills,900);
  prize(true,r.payout,r.mult,T('¡Ganaste!','You won!'));
  const ca=r.cacao_won?`+${r.cacao_won} ${CA}`:'',gr=r.granos?`+${r.granos} ${r.granos===1?T('grano','grain'):T('granos','grains')} ${CA}`:'';
  res(`<b class="h">${full?T('¡Cruzaste Honduras!','You crossed Honduras!'):r.record?T('¡Nuevo récord!','New record!'):T('¡Guardado!','Saved!')}</b>
   <div class="big">+${fmt(r.payout)} ${TK}</div><div class="sub">${m2(r.mult)}${ca?' · '+ca:gr?' · '+gr:''}${(r.streak||0)>1?' · 🔥 '+r.streak:''}</div>
   ${!full&&r.crash<r.n?`<small>${r.crash+1===step+1?T('😱 ¡La siguiente era la roja! Guardaste justo a tiempo','😱 The next one was red! You saved just in time'):T(`😮 ¡Podías saltar ${r.crash-step} casilla${r.crash-step>1?'s':''} más! El peligro estaba en la ${r.crash+1}`,`😮 You could have jumped ${r.crash-step} more tile${r.crash-step>1?'s':''}! Danger was on tile ${r.crash+1}`)}</small>`:''}`,'yes');
  if(!full&&r.crash<r.n){crashAt=r.crash+1;rvT=tt;rvl=1;setTimeout(()=>{if(mode==='won')rvl=2},700);sx&&setTimeout(()=>{try{if(mode==='won')sx('game_over',.35)}catch(e){}},700+(crashAt-step)*280)}
  ui();C()&&C().load()}
 function lostUI(){if(!alive)return;const m=mults(),went=step?m[step-1]:0;say('poquito',{force:1});sx('game_over',.7);result='lost';mode='lost';
  prize(false);
  res(`<b class="h">${T('¡Púchica, por poquito!','Oh no, so close!')}</b><div class="big ko">−${fmt(bet)} ${TK}</div>
   <small>${step?T(`Llegaste a la casilla ${step} de ${N()}. ¡La próxima guardá antes!`,`You reached tile ${step} of ${N()}. Save earlier next time!`):T('¡En la primera casilla! A veces pasa.','On the very first tile! It happens.')}</small>`,'ko');
  ui();C()&&C().load().then(()=>{if(alive&&mode!=='play')ui()})}
 function res(html,cls){const e=$('czRes');e.className='cz-res '+cls;e.innerHTML=html;e.hidden=false;e.classList.remove('on');void e.offsetWidth;e.classList.add('on');
  if(cls!=='ko'&&!demo()&&window.HSRank)HSRank.puesto({g:'cruza'}).then(q=>{if(q&&alive&&e.innerHTML&&mode==='won'&&!e.querySelector('.cz-pu')){const p=document.createElement('small');p.className='cz-pu';p.textContent=T(`🏆 Tu puesto: ${q.pos} de ${q.total}`,`🏆 Your place: ${q.pos} of ${q.total}`);e.appendChild(p)}});
  clearTimeout(res.t);res.t=setTimeout(()=>{if(e&&mode!=='play')e.classList.add('min')},2600);e.onclick=()=>e.classList.add('min')}
 /* ---------------- arranque ---------------- */
 resetBird();layout();mkLanes();fit();addEventListener('resize',fit);
 const key=e=>{if(!alive||document.querySelector('#ccSheet.on')||window.HSRank&&HSRank.on)return;if(e.code==='Space'||e.code==='Enter'||e.code==='ArrowRight'){e.preventDefault();const b=$('czMain');if(b&&!b.disabled)b.click()}else if(e.key==='g'||e.key==='G'||e.code==='ArrowDown'){const b=$('czSave');if(b&&!b.disabled)b.click()}};addEventListener('keydown',key);
 const ro=window.ResizeObserver?new ResizeObserver(()=>fit()):null;if(ro)ro.observe(stage);
 /* partida abierta (se cerró la app a medio camino): se retoma */
 const op=s0.open;if(op&&LV[op.lvl]&&!demo()){lvl=op.lvl;bet=op.bet;R={run:op.run,n:op.n,mult:LV[op.lvl].mult};step=op.step;layout();mkLanes();resetBird();bird.k=bird.from=bird.to=step;for(let k=1;k<=step;k++)bars[k]={t:1};mode='play';cam=camFor();prize(true,step?Math.floor(bet*mults()[step-1]):0,step?mults()[step-1]:1);ui();toast(T('Retomamos tu partida','Resuming your game'))}
 else ui();
 raf=requestAnimationFrame(frame);
 return {stop(){alive=false;cancelAnimationFrame(raf);removeEventListener('resize',fit);removeEventListener('keydown',key);if(ro)ro.disconnect()},
  back(){if(mode==='play'&&step>0){if(!confirm(T('¿Salir? Tu partida se guarda sola en la casilla donde vas.','Leave? Your game is saved automatically at your current tile.')))return}close()},
  get lvl(){return lvl},get mode(){return mode},get step(){return step},get busy(){return busy||bird.t<1},get fps(){return fps},refresh(){if(mode!=='play')ui()},
  _jump:jump,_cash:cash,_start:start,_set(l,b){lvl=l;bet=b;newRound()}}}

window.HSCruza={open,close,menu,get cz(){return CZ}};
})();
