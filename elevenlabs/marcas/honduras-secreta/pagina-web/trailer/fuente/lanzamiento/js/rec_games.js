const {setup,mkvid}=require('./lib.js');const ONLY=process.argv[2];const want=x=>!ONLY||ONLY.split(',').includes(x);
const RETO={run:'22222222-3333-4444-8555-666666666666',reto:'33333333-4444-4555-8666-777777777777',cfg:{g:'vuelo',tier:'medio',m:2,bet:8,cacao:6,lv:4,goal:15,zb:3},prize:16,cacao:6,fichas:632};
const mock={reto_start:a=>({...RETO,cfg:{...RETO.cfg,tier:a.tier,bet:a.bet}}),
 game_end:a=>({ok:true,score:a.score,best:a.score,coins:4,coins_today:10,coins_cap:20,new_record:a.score>0,rank:3,points:648,medal_now:null})};
const patch=(f,b)=>f.endsWith('juegos.js')?b.replace('function reset(){const u=cv.H/700;','window.__gv=()=>({S,cv,state});function reset(){const u=cv.H/700;'):b;
(async()=>{const S=await setup({logged:true,mock,patch,block:['trivia_next']});const {p,F,RUN,start,pause,tap,logTap}=S;S.setReto({prize:16,cacao:6,bet:8});
await pause();
const clickSel=async(sel,kind)=>{const r=await p.evaluate(s=>{const e=document.querySelector(s);if(!e)return null;const b=e.getBoundingClientRect();e.click();return [b.left+b.width/2,b.top+b.height/2]},sel);if(r)logTap(r[0],r[1],kind);return r};
// SALA
await p.evaluate(()=>HSGames.open());await RUN(2500);
if(want('sala')){start('sala');await F(25);
 await F(40,33.333,async i=>{await p.evaluate(k=>{const b=document.getElementById('gmBody');b.scrollTop=Math.round(240*(k*k*(3-2*k)))},(i+1)/40)});await F(20);mkvid('sala')}
await p.evaluate(()=>{document.getElementById('gmBody').scrollTop=240});
// RETO + VUELO
if(want('reto')){start('reto');await F(6);await clickSel('#gmBody [data-rt=vuelo]');await F(30);
 for(const k of ['medio','hard','medio']){await clickSel(`#ccSheet [data-k=${k}]`);await F(18)}
 for(const d of ['1']){await clickSel(`#ccSheet [data-d="${d}"]`);await F(14)}
 await F(14);await clickSel('#ccRGo');await F(40);mkvid('reto')}
else{await p.evaluate(()=>HSGames.reto('vuelo',{run:'x',cfg:{goal:15,zb:3,lv:4}}));await RUN(800)}
if(want('vuelo')){start('vuelo');let last=-99;
 const PIL=require('./pilot_vuelo.js');const pilot=async i=>{const r=await p.evaluate(PIL);if(r&&r.tap)logTap(200,420,'flap');return r};
 await F(12);let score=0;
 for(let i=0;i<1400;i++){const r=await pilot(i);if(r){score=r.score;if(r.dead)break;if(r.score>=17)break}await S.adv(33.333);await S.shot()}
 console.log('vuelo score',score);
 // dejar caer al terminar (sin aletear) para ver el resultado
 await F(110);mkvid('vuelo')}
// TRIVIA
if(want('trivia')){await p.evaluate(()=>HSGames.lobby());await RUN(800);start('trivia');await p.evaluate(()=>HSGames.play('trivia'));await F(24);
 await clickSel('#gmPlay .gm-lvp [data-l="3"]');await F(30);
 for(let q=0;q<4;q++){
  for(let k=0;k<60;k++){const ok=await p.evaluate(()=>!!document.querySelector('#gmPlay .gm-op:not([disabled])'));if(ok)break;await F(1)}
  await F(q===0?40:30);
  const pos=await p.evaluate(()=>{const qs=HSGames._cur()._qs(),st=HSGames._cur()._state();const q=qs[st.i];const right=q.local?q.local[2][0]:null;const b=[...document.querySelectorAll('#gmPlay .gm-op')].find(b=>b.textContent===right)||document.querySelector('#gmPlay .gm-op');const r=b.getBoundingClientRect();b.click();return [r.left+r.width/2,r.top+r.height/2]});
  logTap(pos[0],pos[1]);await F(42);
  if(q<3){await clickSel('#gtN');await F(4)}}
 mkvid('trivia')}
// MEMORIA
if(want('memoria')){await p.evaluate(()=>HSGames.lobby());await RUN(800);start('memoria');await p.evaluate(()=>HSGames.play('memoria'));await F(24);
 await clickSel('#gmPlay .gm-lvp [data-l="2"]');await F(26);
 const ids=await p.evaluate(()=>[...document.querySelectorAll('#gmPlay .gm-mc')].map(b=>b.dataset.c));const seen={};const order=[];
 ids.forEach((c,i)=>{(seen[c]=seen[c]||[]).push(i)});
 // un orden natural: recorre las cartas y al encontrar una nueva, abre su pareja
 const done=new Set();for(let i=0;i<ids.length;i++){if(done.has(i))continue;const j=seen[ids[i]].find(x=>x!==i);order.push([i,j]);done.add(i);done.add(j)}
 for(const [a,b] of order){for(const k of [a,b]){await clickSel(`#gmPlay .gm-mc[data-i="${k}"]`);await F(7)}await F(8)}
 await F(110);mkvid('memoria')}
// ATRAPA
if(want('atrapa')){await p.evaluate(()=>HSGames.lobby());await RUN(800);start('atrapa');await p.evaluate(()=>HSGames.play('atrapa'));await F(20);
 await clickSel('#gmPlay .gm-lvp [data-l="3"]');await F(20);await clickSel('#gaGo');await F(4);
 for(let i=0;i<330;i++){const tx=await p.evaluate(()=>{const c=HSGames._cur();const s=c._state();if(s.state!=='play')return null;const py=664*0.84;
   const W=s.W;let best=null,bs=-1e9;for(const it of s.items){if(it.bad||it.y>py+10)continue;const dt=(py-it.y);const sc=-dt*0.6-Math.abs(it.x-s.px)*0.5;if(sc>bs){bs=sc;best=it}}
   let t=best?best.x:s.px;
   for(const it of s.items){if(!it.bad)continue;if(it.y>py-170&&it.y<py+20&&Math.abs(it.x-t)<70){t=it.x<t?Math.min(W-30,it.x+80):Math.max(30,it.x-80)}}
   c._move(t);return t});
  if(tx==null)break;if(i%3==0)S.logTap(tx,664*0.86,'drag');await S.adv(33.333);await S.shot()}
 mkvid('atrapa')}
// RANKING
if(want('rank')){await p.evaluate(()=>{HSGames.lobby();const b=document.querySelector('#gmRoot .gm-say');b&&b.classList.remove('on')});await RUN(3500);start('rank');await p.evaluate(()=>{HSGames.ranking('vuelo','all')});await F(40);
 const r=await p.evaluate(()=>{const b=[...document.querySelectorAll('button')].find(x=>x.textContent.trim()==='Histórico'&&x.offsetParent);if(!b)return null;const q=b.getBoundingClientRect();b.click();return [q.left+q.width/2,q.top+q.height/2]});if(r)logTap(r[0],r[1]);await F(50);mkvid('rank')}
S.saveTaps();console.log(S.rpcLog.slice(-30).join(' '));console.log(S.errs.filter(e=>!/401/.test(e)).slice(0,8).join('\n'));await p.unrouteAll({behavior:'ignoreErrors'});await S.b.close()})();
