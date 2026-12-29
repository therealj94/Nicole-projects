// Graba las pantallas nuevas del tutorial (sesión simulada en el navegador; nada se escribe en el servidor)
const {setup,mkvid,W0}=require('./lib.js');const ONLY=process.argv[2];const want=x=>!ONLY||ONLY.split(',').includes(x);
const REFU='https://aicwdhnqlcopllqkcmzk.supabase.co/rest/v1/rpc/',ANON='sb_publishable_YLEBx7SyxL6ULxptWZMIFw_5khH62Vn';
const realRpc=async fn=>{const r=await fetch(REFU+fn,{method:'POST',headers:{apikey:ANON,authorization:'Bearer '+ANON,'content-type':'application/json'},body:'{}'});return r.json()};
const wait=ms=>new Promise(r=>setTimeout(r,ms));
const helpers=S=>{const {p,logTap}=S;return {
 clickSel:async(sel)=>{const r=await p.evaluate(s=>{const e=document.querySelector(s);if(!e)return null;const b=e.getBoundingClientRect();e.click();return [b.left+b.width/2,b.top+b.height/2]},sel);if(r)logTap(r[0],r[1]);else console.log('NO',sel);return r},
 clickTxt:async(sel,txt)=>{const r=await p.evaluate(([s,t])=>{const e=[...document.querySelectorAll(s)].find(x=>x.textContent.trim().includes(t)&&x.offsetParent);if(!e)return null;const b=e.getBoundingClientRect();e.click();return [b.left+b.width/2,b.top+b.height/2]},[sel,txt]);if(r)logTap(r[0],r[1]);else console.log('NO',sel,txt);return r},
 type:async(sel,txt,F)=>{const r=await p.evaluate(s=>{const i=document.querySelector(s);i.focus();const q=i.getBoundingClientRect();return [q.left+40,q.top+q.height/2]},sel);logTap(r[0],r[1]);
   await F(txt.length,60,async i=>{await p.evaluate(([s,v])=>{const e=document.querySelector(s);e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}))},[sel,txt.slice(0,i+1)])})},
 scrollEl:async(F,expr,to,n=40)=>{await p.evaluate(e=>{window.__se=eval(e);window.__s0=window.__se.scrollTop},expr);await F(n,33.333,async i=>{await p.evaluate(([k,t])=>{const e=window.__se;e.scrollTop=Math.round(window.__s0+(t-window.__s0)*(k*k*(3-2*k)))},[(i+1)/n,to])})},
 scrollWin:async(F,to,n=40)=>{console.log('sw',to);const y0=await p.evaluate(()=>scrollY);await F(n,33.333,async i=>{await p.evaluate(([k,a,b])=>{document.scrollingElement.scrollTop=Math.round(a+(b-a)*(k*k*(3-2*k)))},[(i+1)/n,y0,to])})}}};
(async()=>{
// ---------- 1) inicio, instalar y crear cuenta (sin sesión) ----------
if(want('home')){const S=await setup({logged:false});const {p,F,RUN,start,pause}=S;const h=helpers(S);await pause();
 start('home');await F(24);
 await p.evaluate(()=>{const i=document.getElementById('inst');i.hidden=false;i.scrollIntoView({block:'center'})});await F(26);
 await h.clickSel('#instGo');await F(56);
 await p.evaluate(()=>HS.closeAll());await F(10);await p.evaluate(()=>HS.openAcc());await F(22);
 await h.type('#aName','Sofía',F);await F(6);await h.type('#aNick','Guara Veloz',F);await F(8);
 await h.clickSel('#avs button:nth-child(2)');await F(10);
 await h.scrollEl(F,"document.querySelector('#sAcc .box')",420,30);await F(10);await h.type('#aMail','sofia@ejemplo.hn',F);await F(30);
 mkvid('home');S.saveTaps();console.log(S.errs.slice(0,4).join('\n'));await S.b.close()}
// ---------- 2) episodios ----------
if(want('epi')){const S=await setup({logged:true});const {p,F,start,pause}=S;const h=helpers(S);
 await p.evaluate(()=>{location.hash='episodios'});await wait(1500);await p.evaluate(()=>{document.documentElement.style.scrollBehavior='auto';document.body.style.scrollBehavior='auto'});await pause();start('epi');await F(30);
 console.log('y?');const y=await p.evaluate(()=>{const t=[...document.querySelectorAll('section[data-v="episodios"] h2,section[data-v="episodios"] h3')].find(x=>/Todos los episodios/.test(x.textContent));return t?t.getBoundingClientRect().top+scrollY-110:400});
 await h.scrollWin(F,y,40);await F(50);mkvid('epi');S.saveTaps();await S.b.close()}
// ---------- 3) misiones ----------
if(want('miss')){const PROG={ep_day:1,min_10:6,care_3:2,feed_2:2,cofre:0};
 const mock={missions_today:async()=>{const L=require('./missions.json');return L.map(m=>({...m,progress:PROG[m.id]!=null?PROG[m.id]:0,status:m.id==='ep_day'?'done':m.id==='trivia_day'?null:m.status}))},pet_open:()=>({stats:{hunger:70,clean:80,fun:76,energy:88},asleep:false,outfit:{hat:'explorer',room:'arbol'},streak:6,cared_today:['feed','feed'],care_pts_today:4,boxes_left:3,free_box:false,inv:{explorer:1,arbol:1,baleada:3},points:W0.fichas}),lvl_state:()=>undefined};
 const S=await setup({logged:true,mock});const {p,F,RUN,start,pause}=S;const h=helpers(S);await pause();
 await p.evaluate(()=>document.querySelector('[data-pet]').click());await RUN(2500);
 start('miss');await F(10);await h.clickSel('[data-p=miss]');await F(50);
 await h.scrollEl(F,"document.getElementById('pwBody')",260,40);await F(40);mkvid('miss');S.saveTaps();await S.b.close()}
// ---------- 4) regalo del día ----------
if(want('daily')){W0.daily=true;const mock={fichas_daily:()=>{W0.daily=false;W0.fichas+=20;W0.cacao+=12;return {fichas_added:20,cacao_added:12,streak:7,streak_bonus:20}}};
 const S=await setup({logged:true,mock});const {p,F,RUN,start,pause}=S;const h=helpers(S);await pause();
 await p.evaluate(()=>HSGames.open());await RUN(3000);start('daily');await F(26);await h.clickSel('#gmBody .cc-lobby [data-a=daily]');await F(90);
 mkvid('daily');S.saveTaps();console.log(S.rpcLog.filter(x=>/daily/.test(x)).join(' '));await S.b.close()}
// ---------- 5) billetera -> cacao -> boleto ----------
if(want('wallet')){W0.fichas=4420;W0.cacao=2580;W0.tickets=2;
 const mock={tokens_to_cacao:a=>{const add=a.tokens/10;W0.fichas-=a.tokens;W0.cacao+=add;return {added:add,tokens:W0.fichas,cacao:W0.cacao}},
  cacao_redeem:a=>{W0.cacao-=3000;W0.tickets+=1;return {ok:true,order:77,status:'entregado',cacao:W0.cacao}}};
 const S=await setup({logged:true,mock});const {p,F,RUN,start,pause}=S;const h=helpers(S);await pause();
 start('wallet');await F(20);await h.clickSel('#ptsBtn');await F(45);await h.clickSel('#sWal [data-tc]');await F(40);
 await h.clickTxt('#ccSheet [data-v]','Todo');await F(26);await h.clickSel('#ccExGo');await F(60);mkvid('wallet');
 await p.evaluate(()=>HS.closeAll());await RUN(500);start('buy');await p.evaluate(()=>HSCacao.shop('real'));await F(40);
 await h.clickSel('#ccSheet .cc-top [data-rd]');await F(30);
 await h.type('#ccRdF [name=a]','María López',F);await h.type('#ccRdF [name=p]','9999-0000',F);await h.type('#ccRdF [name=pw]','••••••',F);
 await h.clickSel('#ccRdF [name=ok]');await F(14);
 const r=await p.evaluate(()=>{const b=document.querySelector('#ccRdF button.cc-cta');b.scrollIntoView({block:'center'});const q=b.getBoundingClientRect();return [q.left+q.width/2,q.top+q.height/2]});await F(10);S.logTap(r[0],r[1]);
 await p.evaluate(()=>document.getElementById('ccRdF').requestSubmit());await F(100);mkvid('buy');S.saveTaps();console.log(S.rpcLog.filter(x=>/cacao|token/.test(x)).join(' '),S.errs.slice(0,4).join('\n'));await S.b.close()}
// ---------- 6) mis boletos + meter boleto ----------
if(want('tickets')){let BAG=3,IN=0;const NUMS=[['HS-482193','nivel','Nivel 15',null],['HS-750318','cacao','Canje de cacao',null],['HS-219604','misiones','Misión Mira 3 episodios esta semana',null],['HS-903477','referidos','Referidos: 10 amigos',1]];
 const lv=()=>({level:15,xp:2790,xp_from:2660,xp_to:3000,max:false,tickets:BAG,tickets_in:IN+1,today:96,cap:150,wins:[],gift_boxes:0,seen_level:15});
 const mock={lvl_state:lv,lvl_seen:()=>null,
  prize_list:async()=>{const L=await realRpc('prize_list');return L.map(x=>x.id===1?{...x,status:'abierto',mine:IN+1,ref:1,people:418,total:1532}:x)},
  ticket_nums_mine:()=>({giveaway:1,ref:1,in_giveaway:IN+1,list:NUMS.map(([num,src,reason,pr],i)=>({num,src,reason,prize:pr||(i<IN?1:null),title:pr||i<IN?'Gran Giveaway: 3 días en Roatán':null}))}),
  prize_enter:()=>{BAG--;IN++;return lv()}};
 const S=await setup({logged:true,mock});const {p,F,RUN,start,pause}=S;const h=helpers(S);await pause();
 await p.evaluate(()=>HSLvl.open('tickets'));await RUN(3500);start('tickets');await F(40);
 await h.scrollEl(F,"document.getElementById('lvBody')",330,40);await F(40);
 await h.clickSel('#lvTabs [data-t=prizes]');await F(40);
 const y=await p.evaluate(()=>{const b=document.querySelector('#lvBody [data-enter="1"]');if(!b)return null;const B=document.getElementById('lvBody');return B.scrollTop+b.getBoundingClientRect().top-B.getBoundingClientRect().top-420});console.log('enter y',y);
 if(y!=null){await h.scrollEl(F,"document.getElementById('lvBody')",Math.max(0,y),36);await F(16);await h.clickSel('#lvBody [data-enter="1"]');await F(22);await h.clickSel('#lvBody [data-enter="1"]');await F(70)}
 mkvid('tickets');S.saveTaps();console.log(S.errs.slice(0,4).join('\n'));await S.b.close()}
// ---------- 7) invitar amigos ----------
if(want('inv')){const fr=[['Lempira','kevin',true,6],['Guarita','lucia',true,11],['Tucán Feliz','camila',false,1],['Pupusa Loca','kevin',true,4],['Mono Aullador','lucia',true,3],['Jaguar Veloz','camila',false,1],['Ceibeña','lucia',true,7],['Cipote Pro','kevin',true,5]];
 const REF={code:'SOFI7K',tk:{per:10,max:6,won:1,prog:7,valid:17,nums:['HS-903477'],pending:2,nudges_left:10,open:true,new:[]},cfg:{fichas_inv:20,fichas_friend:20,active_days:3,active_lvl:3,cacao_act_inv:20,cacao_act_friend:15,cacao_l10_inv:40,cacao_l10_friend:25,week_max:2},
  active:5,goals:[{n:3,done:true,item:'t_embajador'},{n:5,done:true,item:'p_embajador'},{n:10,done:false,item:'f_embajador',cacao:50}],
  friends:fr.map(([nick,av,pl,lvl],i)=>({nick,av,active:lvl>=3,days:pl?3:1,lvl,l10:lvl>=10,played:pl,cacao:pl&&lvl>=3?20:0,rid:i+1,push:true})),can_use:false,paid:[]};
 const S=await setup({logged:true,mock:{ref_status:()=>REF,ref_my:()=>REF}});const {p,F,RUN,start,pause}=S;const h=helpers(S);await pause();
 start('inv');await p.evaluate(()=>HSCacao.inviteSheet());await F(50);
 const sc="(()=>{const s=document.querySelector('#ccSheet');return [...s.querySelectorAll('*')].find(x=>x.scrollHeight>x.clientHeight+20&&getComputedStyle(x).overflowY!=='visible')||s})()";
 const y=await p.evaluate(e=>{const el=eval(e);const t=el.querySelector('.cc-tk');return t?el.scrollTop+t.getBoundingClientRect().top-el.getBoundingClientRect().top-60:300},sc);
 await h.scrollEl(F,sc,y,36);await F(45);
 const y2=await p.evaluate(e=>{const el=eval(e);const t=el.querySelector('.cc-fr');return t?el.scrollTop+t.getBoundingClientRect().top-el.getBoundingClientRect().top-90:700},sc);
 await h.scrollEl(F,sc,y2,40);await F(60);mkvid('inv');S.saveTaps();console.log(S.errs.slice(0,4).join('\n'));await S.b.close()}
// FOTOS: estado de fotos simulado (3 sellos, 1 en revisión); la aprobación se simula en el navegador
if(want('fotos')){const FS={open:true,news:[],info:{per:5,max:4,day:3,cacao:20,n:0,prog:3,today:1,sellos:3,pending:1},list:[{status:'pending',cat:'lugar',title:'Cataratas de Pulhapanzak'},{status:'approved',cat:'comida',title:'Baleada con todo'},{status:'approved',cat:'lugar',title:'Atardecer en Tela'},{status:'approved',cat:'comida',title:'Plato típico'}]};
 const mock={photo_state:()=>FS,bol_state:()=>({open:true,gold:{n:0,max:5,day:1,today:0,on:true},foto:FS.info})};
 const S=await setup({logged:true,mock});const {p,F,RUN,start,pause}=S;const h=helpers(S);
 await p.evaluate(()=>HSBol.openFotos());await RUN(2500);start('fotos');await F(36);
 const sc="document.querySelector('#boFotos .bo-body')";
 const y1=await p.evaluate(e=>{const el=eval(e);const t=el.querySelector('.bo-warn');return el.scrollTop+t.getBoundingClientRect().top-el.getBoundingClientRect().top-70},sc);
 await h.scrollEl(F,sc,y1,30);await F(40);
 const y2=await p.evaluate(e=>{const el=eval(e);const t=el.querySelector('.bo-ideas');return el.scrollTop+t.getBoundingClientRect().top-el.getBoundingClientRect().top-120},sc);
 await h.scrollEl(F,sc,y2,30);await F(14);await h.clickSel('#boFotos [data-idea=baleada]');await F(40);
 await p.evaluate(()=>HSBol.celebrateFoto({title:'Cataratas de Pulhapanzak',cacao:20}));await F(100);
 mkvid('fotos');S.saveTaps();console.log(S.errs.slice(0,4).join('\n'));await S.b.close()}
// DORADO: la carta dorada en Memoria se simula (golden_roll/golden_claim respondidos en el navegador; nada toca la base de datos)
if(want('dorado')){let n=0;const mock={golden_roll:()=>({hit:true,at:null,cell:null,q:null}),golden_claim:()=>({ok:true,n:1,max:5,day:1,today:1,on:true,num:'HS-615204',kind:'memoria'}),
  ticket_nums_mine:()=>({list:[{num:'HS-615204',src:'dorado',at:'2027-01-10',in:true},{num:'HS-482193',src:'nivel',at:'2027-01-05'},{num:'HS-750318',src:'cacao',at:'2027-01-04'}]}),bol_state:()=>({open:true,gold:{n:0,max:5,day:1,today:0,on:true}})};
 const S=await setup({logged:true,mock});const {p,F,RUN,start,pause,logTap}=S;const h=helpers(S);
 await p.evaluate(()=>HSGames.open());await RUN(2500);await p.evaluate(()=>HSGames.lobby&&HSGames.lobby());await RUN(600);start('dorado');await p.evaluate(()=>HSGames.play('memoria'));await F(20);
 await h.clickSel('#gmPlay .gm-lvp [data-l="1"]');await F(30);
 for(let k=0;k<40;k++){if(await p.evaluate(()=>!!document.querySelector('#gmPlay .gm-gold')))break;await F(1)}
 await F(10);await h.clickSel('#gmPlay .gm-gold');await F(36);
 const ids=await p.evaluate(()=>[...document.querySelectorAll('#gmPlay .gm-mc:not(.gm-gold)')].map(b=>[b.dataset.i,b.dataset.c]));const seen={};ids.forEach(([i,c])=>{(seen[c]=seen[c]||[]).push(i)});
 for(const c in seen){const [a,b]=seen[c];await h.clickSel(`#gmPlay .gm-mc[data-i="${a}"]`);await F(4);await h.clickSel(`#gmPlay .gm-mc[data-i="${b}"]`);await F(9)}
 for(let k=0;k<150;k++){if(await p.evaluate(()=>!!document.querySelector('.bo-cel.on')))break;await F(1)}
 await F(120);mkvid('dorado');S.saveTaps();console.log(S.errs.slice(0,6).join('\n'),S.rpcLog.filter(x=>/gold|bol|ticket/.test(x)).join(' '));await S.b.close()}
})();
