/* Honduras Secreta · Más formas de ganar boletos para el sorteo del viaje a Roatán (supabase/23_fotos_boletos_dorados.sql).
   1) 📸 Honduras en fotos: subes fotos de comida hondureña o lugares de Honduras; cada foto aprobada = 1 sello; 5 sellos = 1 boleto.
   2) 🎟️ Boleto dorado: escondido en los juegos y en la caja misteriosa. El SERVIDOR decide si aparece y lo valida al reclamarlo.
   Además: el resumen "Formas de ganar boletos" (cacao, amigos, fotos y dorados) para Premios, Mis boletos y el inicio.
   Este archivo solo dibuja: los sellos, los boletos, los topes y el azar los decide el servidor. */
(()=>{
if(window.HSBol)return;
const $=id=>document.getElementById(id);
const H=()=>window.HS;
const EN=()=>!!(H()&&H().LANG==='en');
const T=(es,en)=>EN()?en:es;
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
const P='img/pet/';
const SB=()=>H()&&H().SB;const logged=()=>!!(H()&&H().user);
async function rpc(fn,a){const {data,error}=await SB().rpc(fn,a||{});if(error)throw error;return data}
const buzz=p=>{try{navigator.vibrate&&navigator.vibrate(p)}catch(e){}};
const toast=(m,k)=>{try{H().toast(m,k)}catch(e){}};
const sndOk=()=>{try{return H().sndOn()}catch(e){return true}};
const tap=()=>{try{H().play('tap')}catch(e){}};

/* ---------- voz de Colmillín (snd/boletos/manifest.json) ---------- */
let VZ=null,vz=null;fetch('snd/boletos/manifest.json').then(r=>r.ok?r.json():null).then(m=>{VZ=m}).catch(()=>{});
function say(k,bub){const v=VZ&&VZ[k];if(!v)return '';const txt=EN()?v.en_txt:v.es_txt;if(bub)bub.textContent=txt;
 if(sndOk()){try{if(vz)vz.pause();vz=new Audio(EN()?v.en:v.es);vz.volume=.95;vz.play().catch(()=>{})}catch(e){}}return txt}
const fanfare=()=>{try{if(sndOk()){const a=new Audio('snd/fanfare.mp3');a.volume=.75;a.play().catch(()=>{})}}catch(e){}};

/* ---------- estilos ---------- */
const CSS=`
body.boOn .toast{z-index:99}
.bo-scr{position:fixed;inset:0;z-index:70;display:flex;flex-direction:column;background:linear-gradient(180deg,#0f6e8c 0%,#12856f 52%,#f2a531 140%);color:#fff;font-family:Nunito,system-ui,sans-serif;
 opacity:0;pointer-events:none;transform:translateY(16px);transition:opacity .22s,transform .22s;height:100vh;height:100dvh}
.bo-scr.on{opacity:1;pointer-events:auto;transform:none}
.bo-top{display:flex;align-items:center;gap:10px;padding:calc(10px + env(safe-area-inset-top)) 14px 8px;flex:none}
.bo-x{width:42px;height:42px;border-radius:50%;border:0;background:#fff3;color:#fff;font-size:28px;font-weight:900;line-height:1;cursor:pointer}
.bo-ttl{font-size:19px;font-weight:900;flex:1}
.bo-body{flex:1;overflow:auto;padding:4px 14px calc(26px + env(safe-area-inset-bottom));-webkit-overflow-scrolling:touch}
.bo-body>*{max-width:620px;margin-left:auto;margin-right:auto}
.bo-hero{display:flex;align-items:center;gap:10px;background:#ffffff1f;border-radius:22px;padding:12px}
.bo-hero img{width:84px;height:84px;object-fit:contain;flex:none;animation:boBob 2.4s ease-in-out infinite}
.bo-hero b{display:block;font-size:18px;line-height:1.15}.bo-hero p{margin:4px 0 0;font-size:13.5px;line-height:1.35;opacity:.95}
.bo-card{background:#fff;color:#20303a;border-radius:20px;padding:14px;margin-top:12px;box-shadow:0 10px 24px #0003}
.bo-card h3{margin:0 0 8px;font-size:16px;font-weight:900}
.bo-warn{display:flex;gap:10px;align-items:flex-start;background:#fff4d6;color:#6b4300;border:2px solid #f4b10e;border-radius:16px;padding:10px 12px;margin-top:12px;font-size:13.5px;font-weight:800;line-height:1.35}
.bo-warn b{font-size:22px;line-height:1}
.bo-stamps{display:flex;gap:7px;justify-content:center;margin:6px 0 8px}
.bo-stamps i{width:46px;height:46px;border-radius:50%;border:3px dashed #c9d6dd;display:grid;place-items:center;font-style:normal;font-size:22px;color:#c9d6dd;background:#f6fafc}
.bo-stamps i.on{border:3px solid #e6408f;background:radial-gradient(circle at 35% 30%,#ffd6ea,#ff8cc2);color:#fff;animation:boStamp .5s cubic-bezier(.3,1.6,.5,1) both}
.bo-bar{height:12px;border-radius:99px;background:#e8eef2;overflow:hidden}.bo-bar i{display:block;height:100%;border-radius:99px;background:linear-gradient(90deg,#e6408f,#f4b10e);transition:width .6s}
.bo-prog{display:flex;justify-content:space-between;align-items:center;font-size:13.5px;font-weight:900;margin:8px 0 4px;gap:8px}
.bo-prog span{color:#5a6b75;font-weight:800}
.bo-ideas{display:flex;gap:9px;overflow-x:auto;padding:4px 2px 8px;scroll-snap-type:x mandatory}
.bo-idea{flex:0 0 132px;scroll-snap-align:start;border:0;border-radius:18px;padding:12px 10px;background:linear-gradient(160deg,#fff,#fff1f7);color:#20303a;box-shadow:0 4px 12px #0002;text-align:left;cursor:pointer;font-family:inherit}
.bo-idea span{font-size:30px;display:block}.bo-idea b{display:block;font-size:13.5px;line-height:1.2;margin-top:4px}.bo-idea small{display:block;font-size:11.5px;color:#6a7b85;margin-top:3px;font-weight:800}
.bo-idea.on{outline:3px solid #e6408f}
.bo-seg{display:flex;gap:8px;margin:4px 0 10px}.bo-seg button{flex:1;min-height:46px;border-radius:14px;border:2px solid #d7e2e8;background:#f6fafc;font:900 15px Nunito,system-ui;color:#20303a;cursor:pointer}
.bo-seg button[aria-pressed=true]{border-color:#12856f;background:#e3f6ef;color:#0b5e4c}
.bo-f label{display:block;font-size:13px;font-weight:900;margin:8px 0 3px;color:#3a4b55}
.bo-f input[type=text]{width:100%;box-sizing:border-box;min-height:44px;border:2px solid #d7e2e8;border-radius:12px;padding:8px 12px;font:700 15px Nunito,system-ui}
.bo-ck{display:flex!important;gap:8px;align-items:flex-start;font-weight:800!important;font-size:12.5px!important;line-height:1.35}.bo-ck input{width:20px;height:20px;flex:none;margin:0}
.bo-f .bo-pick,.bo-pick{display:grid;place-items:center;gap:4px;margin-top:10px;min-height:120px;border:3px dashed #9fc3d2;border-radius:18px;background:#f2f9fc;color:#0f6e8c;font-weight:900;cursor:pointer;text-align:center;padding:10px;position:relative;overflow:hidden}
.bo-pick span{font-size:34px}.bo-pick img{max-width:100%;max-height:260px;border-radius:12px;display:block}
.bo-go{width:100%;min-height:52px;margin-top:12px;border:0;border-radius:16px;background:linear-gradient(90deg,#e6408f,#f47b20);color:#fff;font:900 17px Nunito,system-ui;cursor:pointer;box-shadow:0 6px 16px #e6408f55}
.bo-go:disabled{opacity:.5;box-shadow:none}
.bo-go.sec{background:#fff;color:#0f6e8c;border:2px solid #0f6e8c;box-shadow:none}
.bo-note{font-size:12.5px;color:#5a6b75;line-height:1.4;margin:8px 0 0}.bo-scr .bo-note.w{color:#fff;opacity:.92}
.bo-err{color:#b3262a;font-weight:900;font-size:13.5px;min-height:1em;margin:6px 0 0}
.bo-gal{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}
.bo-ph{position:relative;aspect-ratio:1;border-radius:14px;overflow:hidden;background:#e8eef2 center/cover no-repeat;display:grid;place-items:center;font-size:26px}
.bo-ph em{position:absolute;left:5px;right:5px;bottom:5px;font-style:normal;font-size:10.5px;font-weight:900;border-radius:99px;padding:3px 6px;text-align:center;background:#fffd;color:#20303a}
.bo-ph em.p{background:#fff3d6;color:#8a5a00}.bo-ph em.a{background:#d9f5e3;color:#0b6a1a}.bo-ph em.r{background:#fde8e8;color:#b3262a}
.bo-ph small{position:absolute;top:5px;left:5px;right:5px;font-size:10px;font-weight:900;color:#fff;text-shadow:0 1px 3px #000a;line-height:1.15}
.bo-acc{text-align:center}
/* resumen de formas de ganar boletos */
.bo-ways{background:#fff;color:#20303a;border-radius:20px;padding:14px;box-shadow:0 8px 22px #0002;font-family:Nunito,system-ui,sans-serif;text-align:left}
.bo-ways>b{display:block;font-size:16px;font-weight:900;margin-bottom:2px}.bo-ways>small{display:block;font-size:12px;color:#5a6b75;font-weight:800;margin-bottom:6px}
.bo-w{display:grid;grid-template-columns:38px 1fr auto;gap:2px 10px;align-items:center;padding:9px 0;border-top:1px solid #edf2f5}
.bo-w>span{grid-row:span 2;font-size:26px;text-align:center}.bo-w b{font-size:14px;line-height:1.2}.bo-w em{font-style:normal;font-weight:900;font-size:14px;color:#0f6e8c;white-space:nowrap}
.bo-w small{grid-column:2/4;font-size:12px;color:#5a6b75;line-height:1.3;font-weight:700}
.bo-w .bo-bar{grid-column:2/4;height:8px;margin-top:3px}
.bo-w button{grid-column:2/4;justify-self:start;margin-top:5px;border:0;border-radius:99px;padding:7px 14px;background:#e6408f;color:#fff;font:900 13px Nunito,system-ui;cursor:pointer}
.bo-w.full em{color:#1f9d55}
.bo-tot{display:flex;justify-content:space-between;gap:8px;margin-top:6px;padding-top:9px;border-top:2px solid #edf2f5;font-weight:900;font-size:14px}
.bo-hint{display:flex;align-items:center;gap:8px;margin:10px 0 0;padding:9px 12px;border-radius:14px;background:linear-gradient(90deg,#fff7d1,#ffe9a8);color:#7a5200;font:900 13px Nunito,system-ui;cursor:pointer;border:0;width:100%;text-align:left}
.bo-hint i{font-style:normal;font-size:20px;animation:boWig 2.6s ease-in-out infinite}
.bo-chip{position:absolute;left:50%;top:calc(64px + env(safe-area-inset-top));transform:translate(-50%,-10px);z-index:8;pointer-events:none;background:#000a;color:#ffe08a;font:900 12.5px Nunito,system-ui;padding:6px 12px;border-radius:99px;opacity:0;transition:opacity .4s,transform .4s;white-space:nowrap}
.bo-chip.on{opacity:1;transform:translate(-50%,0)}
#czStage .bo-chip{top:calc(118px + env(safe-area-inset-top))}
.bo-homec{display:flex;align-items:center;gap:10px;width:100%;margin:10px 0 0;padding:12px 14px;border:0;border-radius:20px;cursor:pointer;text-align:left;color:#5a3a00;font-family:Nunito,system-ui,sans-serif;
 background:linear-gradient(110deg,#fff3c4,#ffd76a 60%,#ffc23d);box-shadow:0 8px 20px #f4b10e44;position:relative;overflow:hidden}
.bo-homec::after{content:"";position:absolute;top:0;left:-60%;width:40%;height:100%;background:linear-gradient(100deg,transparent,#fff8,transparent);animation:boShine 3.4s ease-in-out infinite}
.bo-homec>.ic{font-size:32px;flex:none}.bo-homec>.tx{flex:1;min-width:0}.bo-homec b{display:block;font-size:15.5px;font-weight:900;line-height:1.2}.bo-homec small{display:block;font-size:12.5px;font-weight:800;opacity:.9;margin-top:2px}
.bo-homec .go{margin-left:auto;font-size:24px;font-weight:900}
/* hoja inferior */
.bo-sheet{position:fixed;inset:0;z-index:91;background:#0009;display:flex;align-items:flex-end;justify-content:center;opacity:0;pointer-events:none;transition:opacity .2s}
.bo-sheet.on{opacity:1;pointer-events:auto}
.bo-sh{width:100%;max-width:560px;max-height:88vh;max-height:88dvh;overflow:auto;background:#f3f7f9;border-radius:24px 24px 0 0;padding:14px 14px calc(18px + env(safe-area-inset-bottom));transform:translateY(30px);transition:transform .25s;font-family:Nunito,system-ui,sans-serif;color:#20303a}
.bo-sheet.on .bo-sh{transform:none}
.bo-shh{display:flex;align-items:center;justify-content:space-between;margin-bottom:10px}.bo-shh b{font-size:18px;font-weight:900}
.bo-shh button{width:38px;height:38px;border-radius:50%;border:0;background:#dfe8ed;font-size:22px;font-weight:900;cursor:pointer}
.bo-row{display:flex;gap:8px;margin-top:10px}.bo-row .bo-go{margin-top:0;font-size:15px}
/* celebración */
.bo-cel{position:fixed;inset:0;z-index:96;display:grid;place-items:center;background:radial-gradient(circle at 50% 40%,#5b3a00ee,#1a0f00f2);color:#fff;font-family:Nunito,system-ui,sans-serif;
 opacity:0;transition:opacity .3s;overflow:hidden;padding:18px}
.bo-cel.on{opacity:1}
.bo-cel.foto{background:radial-gradient(circle at 50% 40%,#0f6e8cf0,#06303cf5)}
.bo-rays{position:absolute;left:50%;top:38%;width:180vmax;height:180vmax;margin:-90vmax 0 0 -90vmax;background:repeating-conic-gradient(#ffd54a33 0 10deg,transparent 10deg 20deg);animation:boSpin 14s linear infinite;pointer-events:none}
.bo-cel.foto .bo-rays{background:repeating-conic-gradient(#ffffff22 0 10deg,transparent 10deg 20deg)}
.bo-cc{position:relative;text-align:center;max-width:420px;width:100%}
.bo-kick{display:block;font-size:30px;font-weight:900;letter-spacing:.02em;color:#ffd54a;text-shadow:0 3px 0 #a86a00,0 6px 18px #000a;animation:boPop .6s cubic-bezier(.3,1.6,.5,1) both}
.bo-cel.foto .bo-kick{color:#fff;text-shadow:0 3px 0 #0a4c60,0 6px 18px #000a;font-size:26px}
.bo-3d{perspective:700px;margin:16px auto 8px;width:250px;height:130px}
.bo-tk{width:250px;height:130px;border-radius:16px;position:relative;transform-style:preserve-3d;animation:boTurn 2.6s cubic-bezier(.25,.8,.3,1) both,boFloat 3s 2.6s ease-in-out infinite;
 background:linear-gradient(115deg,#a86a00 0%,#ffd54a 22%,#fff6c2 34%,#f4b10e 48%,#ffe17a 62%,#b97a00 100%);box-shadow:0 0 40px #ffd54acc,0 14px 30px #0008;color:#5a3a00;display:flex;flex-direction:column;align-items:center;justify-content:center}
.bo-tk::before,.bo-tk::after{content:"";position:absolute;top:50%;width:26px;height:26px;margin-top:-13px;border-radius:50%;background:#2a1a00}
.bo-tk::before{left:-13px}.bo-tk::after{right:-13px}
.bo-tk i{font-style:normal;font-size:32px;line-height:1}.bo-tk b{font-size:20px;font-weight:900;letter-spacing:.06em}.bo-tk small{font:900 15px ui-monospace,Menlo,monospace;letter-spacing:.08em;margin-top:2px;background:#fff8;padding:2px 10px;border-radius:99px}
.bo-tk .sh{position:absolute;inset:0;border-radius:16px;background:linear-gradient(100deg,transparent 30%,#fff9 45%,transparent 60%);background-size:250% 100%;animation:boGlint 2.2s ease-in-out infinite}
.bo-stampbig{font-size:84px;margin:12px auto 0;width:140px;height:140px;border-radius:50%;display:grid;place-items:center;background:radial-gradient(circle at 35% 30%,#ffd6ea,#e6408f);box-shadow:0 0 40px #ff8cc2aa;animation:boStampIn .8s cubic-bezier(.3,1.6,.5,1) both}
.bo-pet{display:flex;align-items:flex-end;justify-content:center;gap:6px;margin-top:6px}
.bo-pet img{width:96px;height:96px;object-fit:contain;animation:boHop .9s ease-in-out infinite}
.bo-bub{background:#fff;color:#20303a;border-radius:18px 18px 18px 4px;padding:9px 12px;font-weight:900;font-size:14.5px;max-width:230px;text-align:left;box-shadow:0 6px 16px #0005;margin-bottom:40px}
.bo-sub{font-size:14.5px;font-weight:800;line-height:1.4;margin:8px 0 0;opacity:.95}
.bo-mine{background:#fff;color:#20303a;border-radius:18px;padding:10px 12px;margin-top:12px;text-align:left;max-height:180px;overflow:auto}
.bo-mine b{display:block;font-size:14px;margin-bottom:4px}
.bo-mine li{list-style:none;display:flex;justify-content:space-between;gap:8px;padding:5px 0;border-top:1px solid #edf2f5;font-size:13px;font-weight:800}
.bo-mine li code{font:900 13.5px ui-monospace,Menlo,monospace}.bo-mine li.new{background:#fff3c4;border-radius:8px;padding:5px 6px;animation:boPop .6s both}
.bo-mine ul{margin:0;padding:0}
.bo-conf{position:absolute;inset:0;pointer-events:none}.bo-conf i{position:absolute;top:-12px;width:9px;height:14px;border-radius:2px;animation:boFall linear forwards}
/* integraciones en juegos, caja y ¡Cruzá! */
.pw-gold{width:100%;box-sizing:border-box;margin:-4px 0 10px;padding:8px 10px;border-radius:14px;background:linear-gradient(110deg,#fff3c4,#ffd76a);color:#6b4300;font-size:12.5px;font-weight:800;text-align:center;border:2px solid #f4b10e}
.gm-mc.gm-gold .bk{background:linear-gradient(120deg,#a86a00,#ffd54a 35%,#fff6c2 50%,#f4b10e 65%,#b97a00);border-color:#fff6c2;box-shadow:0 0 18px #ffd54acc}
.gm-mc.gm-gold .bk b,.gm-mc.gm-gold .fr b:first-child{font-size:30px;line-height:1}
.gm-mc.gm-gold .fr{background:linear-gradient(160deg,#fff6c2,#ffd54a);color:#6b4300;border-color:#f4b10e;gap:4px}
.gm-mc.gm-gold .fr b{color:#6b4300;font-size:11px}
.gm-goldq{animation:boPop .5s both}
.gm-goldt{text-align:center;font:900 20px 'Baloo 2',Nunito,sans-serif;color:#ffd54a;text-shadow:0 2px 0 #8a5a00,0 4px 12px #0008;margin:4px 0}
.gm-goldh{text-align:center;font-size:13px;font-weight:800;margin:0 0 10px;opacity:.95}
.gm-goldq .gm-q{background:linear-gradient(160deg,#fffbe6,#ffe9a8);box-shadow:0 0 22px #ffd54a99}
#gmGoldHint{margin:10px auto 0;max-width:620px}
@keyframes boSpin{to{transform:rotate(360deg)}}
@keyframes boTurn{0%{transform:scale(.2) rotateY(0) rotateZ(-20deg);opacity:0}25%{opacity:1}100%{transform:scale(1) rotateY(1080deg) rotateZ(-4deg)}}
@keyframes boFloat{0%,100%{transform:rotateZ(-4deg) translateY(0)}50%{transform:rotateZ(3deg) translateY(-8px)}}
@keyframes boGlint{0%{background-position:150% 0}100%{background-position:-50% 0}}
@keyframes boPop{0%{transform:scale(.3);opacity:0}100%{transform:none;opacity:1}}
@keyframes boStamp{0%{transform:scale(2.2) rotate(-30deg);opacity:0}100%{transform:none;opacity:1}}
@keyframes boStampIn{0%{transform:scale(3) rotate(-25deg);opacity:0}100%{transform:rotate(-8deg);opacity:1}}
@keyframes boHop{0%,100%{transform:translateY(0)}50%{transform:translateY(-10px)}}
@keyframes boBob{0%,100%{transform:translateY(0) rotate(-3deg)}50%{transform:translateY(-5px) rotate(3deg)}}
@keyframes boWig{0%,80%,100%{transform:rotate(0)}85%{transform:rotate(-14deg)}90%{transform:rotate(14deg)}95%{transform:rotate(-8deg)}}
@keyframes boShine{0%,55%{left:-60%}100%{left:130%}}
@keyframes boFall{to{transform:translate(var(--x),110vh) rotate(var(--r))}}
@media(prefers-reduced-motion:reduce){.bo-rays,.bo-tk,.bo-tk .sh,.bo-pet img,.bo-hero img,.bo-homec::after,.bo-hint i{animation:none!important}}
@media(max-height:700px){.bo-3d{margin:8px auto 4px}.bo-pet img{width:76px;height:76px}.bo-bub{margin-bottom:26px}.bo-mine{max-height:120px}.bo-kick{font-size:25px}}
`;
const st=document.createElement('style');st.textContent=CSS;document.head.appendChild(st);

/* ---------- estado ---------- */
let ST=null,stP=null;
async function loadState(){if(!SB())return null;try{ST=await rpc('bol_state');}catch(e){}if(ST&&ST.news&&ST.news.length)news(ST.news);return ST}
function state(){if(!stP)stP=loadState().finally(()=>setTimeout(()=>{stP=null},4000));return stP}
const open_=()=>!ST||ST.open!==false;

/* ---------- avisos: foto aprobada / rechazada ---------- */
function news(L){L=L||[];const ok=L.filter(n=>n.status==='approved'),no=L.filter(n=>n.status!=='approved');
 /* varias aprobadas a la vez: una sola celebración con el total */
 if(ok.length)setTimeout(()=>celebrateFoto(ok.length===1?ok[0]:{count:ok.length,cacao:ok.reduce((a,n)=>a+(n.cacao||0),0)}),400);
 no.slice(0,2).forEach((n,i)=>setTimeout(()=>{toast(T(`📸 Tu foto no fue aprobada${n.note?': '+n.note:''}`,`📸 Your photo was not approved${n.note?': '+n.note:''}`));buzz([20,30,20])},(ok.length?2600:400)+i*3200))}

/* ---------- confeti propio (encima de todo) ---------- */
function conf(el,n){if(reduce)return;const w=document.createElement('div');w.className='bo-conf';const C=['#ffd54a','#e6408f','#2f7fd1','#41924a','#ff8a00','#fff','#f4b10e'];
 for(let k=0;k<(n||120);k++){const i=document.createElement('i');i.style.cssText=`left:${Math.random()*100}%;background:${C[k%7]};animation-duration:${1.8+Math.random()*2}s;animation-delay:${Math.random()*.7}s;--r:${Math.random()*900-450}deg;--x:${(Math.random()-.5)*180}px`;w.appendChild(i)}
 el.appendChild(w);setTimeout(()=>w.remove(),5200)}

/* ---------- celebración: boleto dorado ---------- */
async function celebrate(d){if(!d||!d.num)return;document.body.classList.add('boOn');
 const box=d.kind==='caja';const o=document.createElement('div');o.className='bo-cel notr';o.setAttribute('role','dialog');o.setAttribute('aria-label',T('Boleto dorado','Golden ticket'));
 o.innerHTML=`<div class="bo-rays"></div><div class="bo-cc"><span class="bo-kick">${T('¡BOLETO DORADO!','GOLDEN TICKET!')}</span>
  <div class="bo-3d"><div class="bo-tk"><span class="sh"></span><i>🎟️</i><b>${T('BOLETO DORADO','GOLDEN TICKET')}</b><small>${esc(d.num)}</small></div></div>
  <div class="bo-pet"><img src="${P}c_surprised_h.webp" alt=""><span class="bo-bub"></span></div>
  <p class="bo-sub">${box?T('¡Salió de la caja misteriosa!','It came out of the mystery box!')+' ':''}${T('Tu boleto entró directo al sorteo del viaje a Roatán. Sorteo el 30 de enero.','Your ticket went straight into the Roatán trip draw. Draw on January 30.')}<br><small>${T(`Boletos dorados: ${d.n||1}/${d.max||5}`,`Golden tickets: ${d.n||1}/${d.max||5}`)}</small></p>
  <div class="bo-mine" hidden><b>🎟️ ${T('Mis boletos','My tickets')}</b><ul></ul></div>
  <div class="bo-row"><button type="button" class="bo-go sec" data-tk>🎟️ ${T('Mis boletos','My tickets')}</button><button type="button" class="bo-go" data-ok>${T('¡Genial!','Awesome!')}</button></div></div>`;
 document.body.appendChild(o);requestAnimationFrame(()=>o.classList.add('on'));
 const bub=o.querySelector('.bo-bub');bub.textContent=T('¡BOLETO DORADO! ¡Te acercas a Roatán!','GOLDEN TICKET! You are getting closer to Roatán!');
 fanfare();buzz([40,40,40,40,120]);conf(o,140);setTimeout(()=>conf(o,90),1300);setTimeout(()=>{say(box?'caja':'dorado',bub);o.querySelector('.bo-pet img').src=P+'c_happy_h.webp'},700);
 try{H().track&&H().track('golden_ticket',d.kind||'')}catch(e){}
 /* después del giro, "Mis boletos" con el número nuevo */
 setTimeout(async()=>{try{const m=await rpc('ticket_nums_mine');const L=(m&&m.list)||[];const mine=o.querySelector('.bo-mine');if(!mine.isConnected)return;
  mine.querySelector('ul').innerHTML=L.slice().sort((a,b)=>(b.num===d.num)-(a.num===d.num)||String(b.at).localeCompare(String(a.at))).slice(0,8).map(x=>`<li class="${x.num===d.num?'new':''}"><code>${esc(x.num)}</code><span>${srcName(x.src)}</span></li>`).join('');mine.hidden=false}catch(e){}},reduce?100:2700);
 const done=()=>{o.classList.remove('on');setTimeout(()=>o.remove(),320);if(!document.querySelector('.bo-cel,.bo-scr.on'))document.body.classList.remove('boOn');ST=null;state().then(refreshWays)};
 o.querySelector('[data-ok]').onclick=()=>{tap();done()};
 o.querySelector('[data-tk]').onclick=()=>{tap();done();openTickets()}}
function openTickets(){if(window.HSLvl){HSLvl.open('tickets')}else location.hash='#premios'}

/* ---------- celebración: foto aprobada ---------- */
function celebrateFoto(n){document.body.classList.add('boOn');const o=document.createElement('div');o.className='bo-cel foto notr';o.setAttribute('role','dialog');
 o.innerHTML=`<div class="bo-rays"></div><div class="bo-cc"><span class="bo-kick">${n.count>1?T(`¡${n.count} fotos aprobadas! 📸`,`${n.count} photos approved! 📸`):T('¡Tu foto fue aprobada! 📸','Your photo was approved! 📸')}</span>
  <div class="bo-stampbig">📸</div><p class="bo-sub"><b>+${n.count||1} ${(n.count||1)>1?T('sellos','stamps'):T('sello','stamp')}</b>${n.cacao?` · +${n.cacao} cacao`:''}${n.title?`<br>${esc(n.title)}`:''}</p>
  <div class="bo-pet"><img src="${P}c_happy_h.webp" alt=""><span class="bo-bub"></span></div>
  <p class="bo-sub" data-prog></p>
  <div class="bo-row"><button type="button" class="bo-go sec" data-more>📸 ${T('Subir otra','Upload another')}</button><button type="button" class="bo-go" data-ok>${T('¡Genial!','Awesome!')}</button></div></div>`;
 document.body.appendChild(o);requestAnimationFrame(()=>o.classList.add('on'));const bub=o.querySelector('.bo-bub');
 bub.textContent=T('¡Púchica, qué foto más bonita! ¡Ganaste un sello!','Wow, what an awesome photo! You got a stamp!');
 setTimeout(()=>say('foto',bub),500);fanfare();try{window.HSCacao&&HSCacao.load&&HSCacao.load()}catch(e){}buzz([30,40,60]);conf(o,90);
 rpc('bol_state').then(s=>{ST=s;const f=s&&s.fotos;if(!f)return;const el=o.querySelector('[data-prog]');
  el.textContent=f.n>=f.max?T(`¡Ya tienes el máximo de ${f.max} boletos por fotos! Gracias por mostrar Honduras.`,`You already have the maximum of ${f.max} photo tickets! Thanks for showing Honduras.`):T(`${f.prog}/${f.per} para tu próximo boleto · Boletos por fotos: ${f.n}/${f.max}`,`${f.prog}/${f.per} for your next ticket · Photo tickets: ${f.n}/${f.max}`);refreshWays();
  /* si con esta foto completó los sellos, mostramos el boleto nuevo */
  if(f.n>0&&f.sellos-(n.count||1)<f.n*f.per)rpc('ticket_nums_mine').then(m=>{const L=((m&&m.list)||[]).filter(x=>x.src==='fotos').sort((a,b)=>String(b.at).localeCompare(String(a.at)));if(!L.length||!o.isConnected)return;
   el.insertAdjacentHTML('beforebegin',`<div class="bo-3d" style="height:110px"><div class="bo-tk" style="height:110px"><span class="sh"></span><i>📸</i><b>${T('¡BOLETO PARA ROATÁN!','ROATÁN TICKET!')}</b><small>${esc(L[0].num)}</small></div></div>`);fanfare();conf(o,120)}).catch(()=>{})}).catch(()=>{});
 const done=()=>{o.classList.remove('on');setTimeout(()=>o.remove(),320);if(!document.querySelector('.bo-cel,.bo-scr.on'))document.body.classList.remove('boOn')};
 o.querySelector('[data-ok]').onclick=()=>{tap();done()};o.querySelector('[data-more]').onclick=()=>{tap();done();openFotos()}}

/* ---------- nombres de las fuentes de boletos ---------- */
const SRCN={nivel:['🧭 Nivel','🧭 Level'],misiones:['📋 Misión','📋 Mission'],juegos:['🎮 Juegos','🎮 Games'],cacao:['🍫 Cacao','🍫 Cacao'],referidos:['🤝 Amigos','🤝 Friends'],fotos:['📸 Fotos','📸 Photos'],dorado:['🌟 Boleto dorado','🌟 Golden ticket'],otro:['⭐ Otro','⭐ Other']};
const srcName=s=>(SRCN[s]||SRCN.otro)[EN()?1:0];

/* ---------- resumen: todas las formas de ganar boletos ---------- */
function waysHTML(s){const g=!s||s.guest;const pct=(n,m)=>m?Math.min(100,Math.round(n/m*100)):0;
 const row=(ic,ttl,n,max,sub,extra,full)=>`<div class="bo-w${!g&&n>=max?' full':''}"><span>${ic}</span><b>${ttl}</b><em>${g?`${T('máx.','max')} ${max}`:`${n}/${max}${n>=max?' ✓':''}`}</em><small>${sub}</small>${g?'':`<div class="bo-bar"><i style="width:${pct(n,max)}%"></i></div>`}${extra||''}</div>`;
 const b=s&&s.base||{n:0,max:20},r=s&&s.ref||{n:0,max:6,per:10,valid:0},f=s&&s.fotos||{n:0,max:4,per:5,prog:0,sellos:0},d=s&&s.gold||{n:0,max:5,day:1};
 const fmax=f.max!=null?f.max:4,dmax=d.max!=null?d.max:5;
 return `<div class="bo-ways notr"><b>🎟️ ${T('Formas de ganar boletos para Roatán','Ways to win Roatán tickets')}</b><small>${T('Más boletos = más chances. Todo gratis, nada se compra con dinero.','More tickets = more chances. All free, nothing is bought with money.')}${s&&s.open===false?' · '+T('El Giveaway ya cerró','The Giveaway is closed'):' · '+T('Hasta el 29 de enero','Until January 29')}</small>
  ${row('🍫',T('Comprar con cacao','Buy with cacao'),b.n,b.max||20,T('3000 cacao = 1 boleto. El máximo de 20 incluye los de nivel, misiones y juegos.','3000 cacao = 1 ticket. The max of 20 includes level, mission and game tickets.'))}
  ${row('🤝',T('Invitar amigos','Invite friends'),r.n,r.max||6,g?T(`Cada ${r.per||10} amigos que juegan = 1 boleto`,`Every ${r.per||10} friends who play = 1 ticket`):T(`Cada ${r.per||10} amigos que juegan = 1 boleto · llevas ${r.valid||0} amigos`,`Every ${r.per||10} friends who play = 1 ticket · ${r.valid||0} friends so far`))}
  ${row('📸',T('Honduras en fotos','Honduras in photos'),f.n,fmax,g?T(`Cada foto aprobada = 1 sello. ${f.per||5} sellos = 1 boleto.`,`Each approved photo = 1 stamp. ${f.per||5} stamps = 1 ticket.`):f.n>=fmax?T('¡Llegaste al máximo de boletos por fotos!','You reached the max of photo tickets!'):T(`${f.prog}/${f.per} ${'sellos'} para tu próximo boleto${f.pending?` · ${f.pending} ${f.pending===1?'foto en revisión':'fotos en revisión'}`:''}`,`${f.prog}/${f.per} stamps for your next ticket${f.pending?` · ${f.pending} ${f.pending===1?'photo in review':'photos in review'}`:''}`),
   `<button type="button" data-bofotos>📸 ${T('Subir una foto','Upload a photo')}</button>`)}
  ${row('🌟',T('Boletos dorados','Golden tickets'),d.n,dmax,T(`Escondidos en los juegos, ¡Cruzá! y la caja misteriosa. Máximo ${d.day||1} al día.`,`Hidden in the games, Crossing and the mystery box. Up to ${d.day||1} a day.`))}
  ${g?'':`<div class="bo-tot"><span>${T('En el sorteo de Roatán','In the Roatán draw')}</span><span>🎟️ ${s.in_giveaway||0}</span></div>`}
  <button type="button" class="bo-hint" data-bohint><i>🎟️</i><span>${T('Hay boletos dorados escondidos…','There are golden tickets hidden…')}</span></button></div>`}
const SLOTS=new Set();
function wire(el){el.querySelectorAll('[data-bofotos]').forEach(b=>b.onclick=e=>{e.stopPropagation();tap();closeSheet();openFotos()});
 el.querySelectorAll('[data-bohint]').forEach(b=>b.onclick=e=>{e.stopPropagation();const bub=document.createElement('span');say('pista',bub);toast('🎟️ '+(bub.textContent||T('Hay boletos dorados escondidos en los juegos y en la caja misteriosa…','Golden tickets are hidden in the games and the mystery box…')))})}
/* pinta el resumen dentro de un elemento (Premios, Mis boletos, hoja del inicio) */
function ways(el){if(!el)return;SLOTS.add(el);el.innerHTML=waysHTML(ST);wire(el);if(logged()||!ST)state().then(()=>{if(el.isConnected){el.innerHTML=waysHTML(ST);wire(el)}})}
function refreshWays(){SLOTS.forEach(el=>{if(!el.isConnected){SLOTS.delete(el);return}el.innerHTML=waysHTML(ST);wire(el)})}

/* ---------- hoja del inicio ---------- */
let sh=null;
function sheet(){if(!sh){sh=document.createElement('div');sh.className='bo-sheet notr';sh.onclick=e=>{if(e.target===sh||e.target.closest('[data-x]'))closeSheet()};document.body.appendChild(sh)}
 sh.innerHTML=`<div class="bo-sh"><div class="bo-shh"><b>🏝️ ${T('Boletos para Roatán','Roatán tickets')}</b><button type="button" data-x aria-label="${T('Cerrar','Close')}">×</button></div><div data-w></div>
  <div class="bo-row"><button type="button" class="bo-go sec" data-tk>🎟️ ${T('Mis boletos','My tickets')}</button><button type="button" class="bo-go" data-gm>🎮 ${T('Jugar','Play')}</button></div></div>`;
 ways(sh.querySelector('[data-w]'));sh.querySelector('[data-tk]').onclick=()=>{tap();closeSheet();if(!logged())return H().openAcc();openTickets()};
 sh.querySelector('[data-gm]').onclick=()=>{tap();closeSheet();if(window.HSGames)HSGames.open();else location.hash='#juegos'};
 requestAnimationFrame(()=>sh.classList.add('on'))}
function closeSheet(){if(sh)sh.classList.remove('on')}
function injectHome(){const box=$('homePrize');if(!box||$('boHome'))return !!$('boHome');const b=document.createElement('button');b.type='button';b.id='boHome';b.className='bo-homec notr';
 b.innerHTML=`<span class="ic">📸</span><span class="tx"><b>${T('¡Nuevo! Más boletos para Roatán','New! More Roatán tickets')}</b><small>${T('Sube fotos de Honduras y busca boletos dorados escondidos','Upload photos of Honduras and find hidden golden tickets')}</small></span><span class="go">›</span>`;
 b.onclick=()=>{tap();sheet()};box.appendChild(b);return true}

/* ---------- 📸 Honduras en fotos ---------- */
const IDEAS=[['baleada','🫓','comida','Una baleada','A baleada'],['catarata','🏞️','lugar','Una catarata','A waterfall'],['mercado','🧺','lugar','Un mercado','A market'],
 ['plato','🍲','comida','Tu plato catracho favorito','Your favorite Honduran dish'],['atardecer','🌅','lugar','Un atardecer hondureño','A Honduran sunset']];
let FS=null,root=null,blob=null,cat='comida',idea=null,sending=false;
function build(){root=document.createElement('div');root.id='boFotos';root.className='bo-scr notr';root.setAttribute('role','dialog');root.setAttribute('aria-modal','true');
 root.innerHTML=`<div class="bo-top"><button class="bo-x" type="button" data-x aria-label="${T('Volver','Back')}">‹</button><b class="bo-ttl"></b></div><div class="bo-body" id="boFB"></div>`;
 document.body.appendChild(root);root.querySelector('[data-x]').onclick=closeFotos;
 addEventListener('keydown',e=>{if(e.key==='Escape'&&root.classList.contains('on'))closeFotos()})}
async function openFotos(){if(!root)build();root.querySelector('.bo-ttl').textContent=T('📸 Honduras en fotos','📸 Honduras in photos');
 root.classList.add('on');document.body.classList.add('boOn');try{H().track&&H().track('fotos_open','')}catch(e){}
 try{if(location.hash!=='#fotos')history.replaceState(null,'','#fotos')}catch(e){}
 draw();if(logged()){try{FS=await rpc('photo_state');if(FS.news&&FS.news.length)news(FS.news)}catch(e){FS=FS||null}draw()}}
function closeFotos(){if(!root)return;root.classList.remove('on');if(!document.querySelector('.bo-cel'))document.body.classList.remove('boOn');if(location.hash==='#fotos')try{history.replaceState(null,'',location.pathname+location.search)}catch(e){};ST=null;state().then(refreshWays)}
function stamps(i){const per=i.per||5,on=i.n>=i.max?per:i.prog||0;return `<div class="bo-stamps" aria-label="${on}/${per}">${Array.from({length:per},(_,k)=>`<i class="${k<on?'on':''}" style="animation-delay:${k*90}ms">${k<on?'📸':k+1}</i>`).join('')}</div>`}
function draw(){const b=$('boFB');if(!b)return;const i=(FS&&FS.info)||{per:5,max:4,day:3,cacao:20,n:0,prog:0,today:0,sellos:0};const full=i.n>=i.max;
 const hero=`<section class="bo-hero"><img src="${P}c_wave_h.webp" alt=""><div><b>${T('¡Muéstrame Honduras!','Show me Honduras!')}</b><p>${T(`Sube una foto de comida hondureña o de un lugar de Honduras. Cada foto aprobada = 1 sello 📸 y +${i.cacao} cacao. ${i.per} sellos = 1 boleto para el sorteo de Roatán (hasta ${i.max}).`,`Upload a photo of Honduran food or a place in Honduras. Each approved photo = 1 📸 stamp and +${i.cacao} cacao. ${i.per} stamps = 1 Roatán draw ticket (up to ${i.max}).`)}</p></div></section>`;
 const warn=`<div class="bo-warn" role="note"><b>📵</b><span>${T('No subas fotos de personas ni de niños, ni datos personales; solo comida o lugares.','Do not upload photos of people or children, or personal information; only food or places.')}</span></div>`;
 if(!logged()){b.innerHTML=hero+warn+`<div class="bo-card bo-acc"><h3>${T('Crea tu cuenta para subir fotos','Create your account to upload photos')}</h3><p class="bo-note">${T('Las fotos solo las ven tú y el equipo de Honduras Secreta.','Only you and the Honduras Secreta team see the photos.')}</p><button type="button" class="bo-go" id="boAcc">${T('Crear mi cuenta','Create my account')}</button></div>`;
  $('boAcc').onclick=()=>{closeFotos();setTimeout(()=>H().openAcc(),300)};return}
 const prog=`<div class="bo-card"><h3>📸 ${T('Mis sellos','My stamps')}</h3>${stamps(i)}
  <div class="bo-prog"><b>${full?T('¡Máximo de boletos por fotos!','Max photo tickets reached!'):T(`${i.prog}/${i.per} para tu próximo boleto`,`${i.prog}/${i.per} for your next ticket`)}</b><span>🎟️ ${i.n}/${i.max}</span></div>
  <div class="bo-bar" role="progressbar" aria-valuemin="0" aria-valuemax="${i.per}" aria-valuenow="${full?i.per:i.prog}"><i style="width:${full?100:Math.round((i.prog||0)/i.per*100)}%"></i></div>
  <p class="bo-note">${T(`Sellos en total: ${i.sellos} · En revisión: ${i.pending||0} · Hoy: ${i.today}/${i.day} fotos`,`Total stamps: ${i.sellos} · In review: ${i.pending||0} · Today: ${i.today}/${i.day} photos`)}${FS&&FS.open===false?' · '+T('El Giveaway ya cerró: los sellos ya no dan boletos.','The Giveaway is closed: stamps no longer give tickets.'):''}</p></div>`;
 const ideas=`<div class="bo-card"><h3>🎯 ${T('Retos de fotos','Photo challenges')}</h3><div class="bo-ideas">${IDEAS.map(([k,ic,c,es,en])=>`<button type="button" class="bo-idea${idea===k?' on':''}" data-idea="${k}" data-cat="${c}"><span>${ic}</span><b>${EN()?en:es}</b><small>${c==='comida'?T('🍽️ Comida','🍽️ Food'):T('🏞️ Lugar','🏞️ Place')}</small></button>`).join('')}</div></div>`;
 const left=i.day-i.today;
 const form=`<div class="bo-card bo-f" id="boForm"><h3>⬆️ ${T('Subir foto','Upload photo')}</h3>
  <div class="bo-seg" role="group"><button type="button" data-cat="comida" aria-pressed="${cat==='comida'}">🍽️ ${T('Comida','Food')}</button><button type="button" data-cat="lugar" aria-pressed="${cat==='lugar'}">🏞️ ${T('Lugar','Place')}</button></div>
  <label for="boTi">${cat==='comida'?T('Nombre del plato (opcional)','Name of the dish (optional)'):T('Nombre del lugar (opcional)','Name of the place (optional)')}</label><input type="text" id="boTi" maxlength="60" autocomplete="off" placeholder="${cat==='comida'?T('Ej.: Baleada con todo','E.g.: Baleada with everything'):T('Ej.: Cataratas de Pulhapanzak','E.g.: Pulhapanzak Falls')}">
  <label for="boCi">${T('Ciudad (opcional)','City (optional)')}</label><input type="text" id="boCi" maxlength="40" autocomplete="off" placeholder="${T('Ej.: La Ceiba','E.g.: La Ceiba')}">
  <label class="bo-pick" id="boPick" for="boFile"><span>📷</span><b>${T('Toca para tomar o elegir una foto','Tap to take or choose a photo')}</b><small>${T('JPG, PNG o HEIC · la reducimos en tu teléfono','JPG, PNG or HEIC · we shrink it on your phone')}</small></label>
  <input type="file" id="boFile" accept="image/jpeg,image/png,image/webp,image/heic,image/heif,image/*" hidden>
  <label class="bo-ck"><input type="checkbox" id="boOk"> <span>${T('Confirmo que en la foto no hay personas, niños ni datos personales.','I confirm there are no people, children or personal information in the photo.')}</span></label>
  <label class="bo-ck"><input type="checkbox" id="boSh"> <span>${T('(Opcional) Permiso para mostrar mi foto en una galería de Honduras Secreta en el futuro, sin mi nombre.','(Optional) Permission to show my photo in a future Honduras Secreta gallery, without my name.')}</span></label>
  <p class="bo-err" id="boErr"></p><button type="button" class="bo-go" id="boSend" disabled>${left>0?T('Enviar foto','Send photo'):T('Ya subiste las fotos de hoy','You already uploaded today\'s photos')}</button>
  <p class="bo-note">${T(`Puedes subir ${i.day} fotos por día. Solo las ven tú y el equipo de Honduras Secreta: nunca son públicas.`,`You can upload ${i.day} photos a day. Only you and the Honduras Secreta team see them: they are never public.`)}</p></div>`;
 const gal=`<div class="bo-card"><h3>🖼️ ${T('Mis fotos','My photos')}</h3><div class="bo-gal" id="boGal">${(FS&&FS.list||[]).length?'':`<p class="bo-note" style="grid-column:1/-1">${T('Todavía no subes fotos. ¡Empieza con un reto!','You have not uploaded photos yet. Start with a challenge!')}</p>`}</div></div>`;
 b.innerHTML=hero+warn+prog+ideas+form+gal+`<p class="bo-note w">${T('Al aprobarse, recibes un aviso y Colmillín te felicita. Las fotos rechazadas no dan sello. Los boletos por fotos entran solos al sorteo de Roatán, aparte de los 20 por cacao.','When approved, you get a notice and Colmillín congratulates you. Rejected photos give no stamp. Photo tickets go straight into the Roatán draw, apart from the 20 from cacao.')}</p>`;
 if(blob)preview();wireForm(left);gallery()}
function wireForm(left){const b=$('boFB');
 b.querySelectorAll('[data-idea]').forEach(x=>x.onclick=()=>{tap();idea=x.dataset.idea;cat=x.dataset.cat;const ti=$('boTi').value,ci=$('boCi').value;draw();$('boTi').value=ti;$('boCi').value=ci;
  const f=$('boForm');f.scrollIntoView({behavior:reduce?'auto':'smooth',block:'start'})});
 b.querySelectorAll('.bo-seg [data-cat]').forEach(x=>x.onclick=()=>{tap();cat=x.dataset.cat;if(idea&&IDEAS.find(q=>q[0]===idea)[2]!==cat)idea=null;const ti=$('boTi').value,ci=$('boCi').value;draw();$('boTi').value=ti;$('boCi').value=ci});
 $('boFile').onchange=async e=>{const f=e.target.files&&e.target.files[0];e.target.value='';if(!f)return;$('boErr').textContent='';
  if(!/^image\//.test(f.type)&&!/\.(jpe?g|png|webp|heic|heif)$/i.test(f.name)){$('boErr').textContent=T('Ese archivo no es una foto','That file is not a photo');return}
  if(f.size>25*1024*1024){$('boErr').textContent=T('La foto es muy pesada (máximo 25 MB)','The photo is too big (max 25 MB)');return}
  $('boPick').innerHTML=`<span>⏳</span><b>${T('Preparando la foto…','Preparing the photo…')}</b>`;
  try{blob=await shrink(f);preview()}catch(x){blob=null;$('boErr').textContent=T('No pudimos abrir esa foto. Prueba con otra (JPG o PNG).','We could not open that photo. Try another one (JPG or PNG).');draw()}};
 const sync=()=>{const s=$('boSend');if(s)s.disabled=!blob||!$('boOk').checked||left<=0||sending};
 $('boOk').onchange=sync;sync();$('boSend').onclick=send}
function preview(){const p=$('boPick');if(!p||!blob)return;const u=URL.createObjectURL(blob);p.innerHTML=`<img src="${u}" alt="${T('Vista previa','Preview')}"><small>${T('Toca para cambiarla','Tap to change it')} · ${Math.round(blob.size/1024)} KB</small>`;const s=$('boSend');if(s)s.disabled=!$('boOk').checked||sending}
/* reduce en el teléfono a ~1600 px de lado, JPG; el lienzo quita los datos EXIF (incluida la ubicación GPS) */
async function shrink(file){let bmp=null;try{bmp=await createImageBitmap(file,{imageOrientation:'from-image'})}catch(e){bmp=null}
 if(!bmp){bmp=await new Promise((ok,ko)=>{const i=new Image();i.onload=()=>ok(i);i.onerror=ko;i.src=URL.createObjectURL(file)})}
 const w0=bmp.width||bmp.naturalWidth,h0=bmp.height||bmp.naturalHeight;if(!w0||!h0)throw new Error('img');if(w0<320&&h0<320)throw new Error('small');
 const k=Math.min(1,1600/Math.max(w0,h0)),w=Math.round(w0*k),h=Math.round(h0*k);const c=document.createElement('canvas');c.width=w;c.height=h;const g=c.getContext('2d');g.fillStyle='#fff';g.fillRect(0,0,w,h);g.drawImage(bmp,0,0,w,h);
 for(const q of [.85,.75,.62,.5]){const b=await new Promise(ok=>c.toBlob(ok,'image/jpeg',q));if(b&&b.size<=2.8*1024*1024)return b}throw new Error('big')}
const rnd=n=>{const a='abcdefghijkmnpqrstuvwxyz23456789';const v=crypto.getRandomValues(new Uint8Array(n));return [...v].map(x=>a[x%a.length]).join('')};
async function send(){if(sending||!blob)return;const s=$('boSend'),e=$('boErr');e.textContent='';sending=true;s.disabled=true;s.textContent=T('Subiendo…','Uploading…');
 const day=H().hnDay?H().hnDay():new Intl.DateTimeFormat('en-CA',{timeZone:'America/Tegucigalpa'}).format(new Date());const path=`${H().user.id}/${day}_${rnd(12)}.jpg`;
 try{const {error}=await SB().storage.from('fotos').upload(path,blob,{contentType:'image/jpeg',upsert:false});if(error)throw error;
  FS=await rpc('photo_submit',{path,cat,title:$('boTi').value||null,city:$('boCi').value||null,idea:idea?(IDEAS.find(q=>q[0]===idea)||[])[3]||null:null,share:$('boSh').checked});
  blob=null;idea=null;sending=false;try{H().play('coin')}catch(x){}buzz([10,30,10]);toast(T('📸 ¡Foto enviada! El equipo la revisará pronto','📸 Photo sent! The team will review it soon'));try{H().track&&H().track('fotos_send',cat)}catch(x){}
  draw();setTimeout(()=>{const g=$('boGal');g&&g.scrollIntoView({behavior:reduce?'auto':'smooth',block:'center'})},200)}
 catch(x){sending=false;const m=String(x&&x.message||x||'');
  e.textContent=/Máximo \d+ fotos/.test(m)?T('Ya subiste el máximo de fotos de hoy. ¡Vuelve mañana!','You already uploaded the max photos today. Come back tomorrow!'):/cerradas/.test(m)?T('Las fotos están cerradas por ahora','Photos are closed for now'):/row-level|policy|Unauthorized|403/i.test(m)?T('No se pudo subir: ya subiste muchas fotos hoy o la sesión venció.','Could not upload: too many photos today or your session expired.'):T('No se pudo enviar. Revisa tu conexión e inténtalo otra vez.','Could not send. Check your connection and try again.');
  s.disabled=false;s.textContent=T('Enviar foto','Send photo')}}
const STN={pending:['⏳ Pendiente','⏳ Pending','p'],approved:['✅ Aprobada','✅ Approved','a'],rejected:['❌ Rechazada','❌ Rejected','r']};
async function gallery(){const g=$('boGal');const L=(FS&&FS.list)||[];if(!g||!L.length)return;const paths=L.map(x=>x.path).filter(Boolean);let urls={};
 if(paths.length){try{const {data}=await SB().storage.from('fotos').createSignedUrls(paths,3600);(data||[]).forEach(x=>{if(x.signedUrl)urls[x.path]=x.signedUrl})}catch(e){}}
 if(!g.isConnected)return;g.innerHTML=L.map(x=>{const s=STN[x.status]||STN.pending,u=x.path&&urls[x.path];return `<div class="bo-ph" ${u?`style="background-image:url('${esc(u)}')"`:''} title="${esc(x.note||'')}">${u?'':x.cat==='comida'?'🍽️':'🏞️'}<small>${esc(x.title||x.idea||'')}</small><em class="${s[2]}">${EN()?s[1]:s[0]}</em></div>`}).join('');
 const rj=L.filter(x=>x.status==='rejected'&&x.note).slice(0,2);if(rj.length)g.insertAdjacentHTML('afterend',`<p class="bo-note">${rj.map(x=>`❌ ${esc(x.title||x.idea||T('Foto','Photo'))}: ${esc(x.note)}`).join('<br>')}</p>`)}

/* ---------- 🎟️ boleto dorado: el servidor decide y valida ---------- */
async function roll(run,g){if(!logged()||!run)return {hit:false};try{const d=await rpc('golden_roll',{run,g});return d||{hit:false}}catch(e){return {hit:false}}}
async function claim(run,ans){const d=await rpc('golden_claim',ans==null?{run}:{run,ans});ST=null;if(d&&d.ok===false)throw new Error(d.error||'No');return d}
const ERR=e=>{const m=String(e&&e.message||e||'');return /máximo de boletos dorados/.test(m)?T('Ya llegaste al máximo de boletos dorados por hoy. ¡Vuelve mañana!','You reached the golden ticket limit for today. Come back tomorrow!'):/Respuesta incorrecta/.test(m)?T('¡Casi! Esa no era la respuesta del boleto dorado','So close! That was not the golden ticket answer'):/cerró/.test(m)?T('El Giveaway ya cerró','The Giveaway is closed'):/validada/.test(m)?T('La partida no se pudo validar: el boleto dorado no cuenta','The game could not be validated: the golden ticket does not count'):T('No se pudo reclamar el boleto dorado','The golden ticket could not be claimed')};
/* dibujo del boleto dorado en un lienzo (Vuelo, Atrapa, ¡Cruzá!) */
function drawTicket(x,cx,cy,s,t){x.save();x.translate(cx,cy);x.rotate(Math.sin((t||0)*3)*.18);const sc=1+Math.sin((t||0)*6)*.06;x.scale(sc,sc);
 const w=s*1.7,h=s,r=s*.18;const g=x.createRadialGradient(0,0,s*.2,0,0,s*1.6);g.addColorStop(0,'rgba(255,230,120,.85)');g.addColorStop(1,'rgba(255,200,40,0)');x.fillStyle=g;x.beginPath();x.arc(0,0,s*1.6,0,6.3);x.fill();
 const lg=x.createLinearGradient(-w/2,-h/2,w/2,h/2);lg.addColorStop(0,'#b97a00');lg.addColorStop(.3,'#ffd54a');lg.addColorStop(.45,'#fff6c2');lg.addColorStop(.6,'#f4b10e');lg.addColorStop(1,'#a86a00');
 x.fillStyle=lg;x.strokeStyle='#7a4d00';x.lineWidth=Math.max(1.5,s*.06);x.beginPath();x.moveTo(-w/2+r,-h/2);x.lineTo(w/2-r,-h/2);x.quadraticCurveTo(w/2,-h/2,w/2,-h/2+r);x.lineTo(w/2,-h*.14);x.arc(w/2,0,h*.14,-Math.PI/2,Math.PI/2,true);x.lineTo(w/2,h/2-r);x.quadraticCurveTo(w/2,h/2,w/2-r,h/2);
 x.lineTo(-w/2+r,h/2);x.quadraticCurveTo(-w/2,h/2,-w/2,h/2-r);x.lineTo(-w/2,h*.14);x.arc(-w/2,0,h*.14,Math.PI/2,-Math.PI/2,true);x.lineTo(-w/2,-h/2+r);x.quadraticCurveTo(-w/2,-h/2,-w/2+r,-h/2);x.closePath();x.fill();x.stroke();
 x.fillStyle='#6b4300';x.font=`900 ${Math.round(s*.42)}px Nunito,system-ui,sans-serif`;x.textAlign='center';x.textBaseline='middle';x.fillText('🎟️',0,-h*.05);
 x.fillStyle='rgba(255,255,255,.9)';for(let k=0;k<3;k++){const a=(t||0)*2+k*2.1,rr=s*1.05;x.beginPath();x.arc(Math.cos(a)*rr,Math.sin(a)*rr*.7,s*.07,0,6.3);x.fill()}
 x.restore()}
/* pista sutil al empezar a jugar */
function hint(host){if(!logged()||!open_()||!host)return;const k='hs_bo_hint',n=+(sessionStorage.getItem(k)||0);if(n>=3)return;sessionStorage.setItem(k,n+1);
 const c=document.createElement('div');c.className='bo-chip notr';c.textContent=T('🎟️ Hay boletos dorados escondidos…','🎟️ There are golden tickets hidden…');host.appendChild(c);
 requestAnimationFrame(()=>c.classList.add('on'));setTimeout(()=>{c.classList.remove('on');setTimeout(()=>c.remove(),500)},3200)}
/* chispa al atraparlo en pantalla (la celebración grande sale al validar) */
function caught(){try{H().play('coin')}catch(e){}buzz([20,30,20,30,60]);const v=VZ&&VZ.dorado;if(v&&sndOk()){try{const a=new Audio('snd/s_sparkle.mp3');a.volume=.8;a.play().catch(()=>{})}catch(e){}}}

/* ---------- arranque ---------- */
function boot(){if(!H()){setTimeout(boot,300);return}
 const tryHome=()=>{if(!injectHome())setTimeout(tryHome,900)};tryHome();
 /* avisos de fotos revisadas: al entrar, al volver a la app y cada 2 minutos */
 let last=0;const tick=()=>{if(!logged()||document.hidden||Date.now()-last<20000)return;last=Date.now();state().then(refreshWays)};
 setTimeout(tick,4000);setInterval(tick,120000);document.addEventListener('visibilitychange',tick);
 /* al iniciar sesión: avisos pendientes y resumen al día */
 let uid=null;setInterval(()=>{const u=H().user&&H().user.id;if(u!==uid){uid=u;ST=null;stP=null;last=0;if(u)setTimeout(tick,1500);else refreshWays()}},2000);
 if(location.hash==='#fotos')setTimeout(openFotos,800);addEventListener('hashchange',()=>{if(location.hash==='#fotos'&&!(root&&root.classList.contains('on')))openFotos()});
 document.addEventListener('click',e=>{if(e.target.closest&&e.target.closest('#langBtn'))setTimeout(()=>{const h=$('boHome');if(h){h.remove();injectHome()}refreshWays();if(root&&root.classList.contains('on'))draw()},120)})}
window.HSBol={openFotos,closeFotos,ways,waysHTML,refresh:()=>{ST=null;return state().then(refreshWays)},state:()=>ST,load:state,celebrate,celebrateFoto,roll,claim,err:ERR,drawTicket,hint,caught,sheet,say,srcName};
boot();
})();
