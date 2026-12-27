const {setup,mkvid,W0}=require('./lib.js');const ONLY=process.argv[2];const want=x=>!ONLY||ONLY.split(',').includes(x);
const REF={code:'SOFI7K',tk:{per:10,max:6,won:1,prog:7,valid:17,nums:['HS-482193'],pending:1,nudges_left:9,open:true,new:[]},cfg:{fichas_inv:20,fichas_friend:20,active_days:3,active_lvl:3,cacao_act_inv:20,cacao_act_friend:15,cacao_l10_inv:40,cacao_l10_friend:25,week_max:2},
 active:5,goals:[{n:3,done:true,item:'t_embajador'},{n:5,done:true,item:'p_embajador'},{n:10,done:false,item:'f_embajador',cacao:50}],
 friends:[{nick:'Lempira',av:'kevin',active:true,days:3,lvl:6,l10:false,played:true,cacao:20,rid:1},{nick:'Guarita',av:'lucia',active:true,days:3,lvl:11,l10:true,played:true,cacao:60,rid:2},{nick:'Tucán Feliz',av:'camila',active:false,days:1,lvl:1,played:false,push:true,rid:3}],
 can_use:false,paid:[]};
const mock={ref_status:()=>REF,tokens_to_cacao:a=>{const add=a.tokens/10;W0.fichas-=a.tokens;W0.cacao+=add;return {added:add,tokens:W0.fichas,cacao:W0.cacao}}};
(async()=>{const S=await setup({logged:true,mock});const {p,F,RUN,start,pause,logTap}=S;
await pause();
const clickSel=async(sel)=>{const r=await p.evaluate(s=>{const e=document.querySelector(s);if(!e)return null;const b=e.getBoundingClientRect();e.click();return [b.left+b.width/2,b.top+b.height/2]},sel);if(r)logTap(r[0],r[1]);return r};
const clickTxt=async(sel,txt)=>{const r=await p.evaluate(([s,t])=>{const e=[...document.querySelectorAll(s)].find(x=>x.textContent.trim().startsWith(t)&&x.offsetParent);if(!e)return null;const b=e.getBoundingClientRect();e.click();return [b.left+b.width/2,b.top+b.height/2]},[sel,txt]);if(r)logTap(r[0],r[1]);return r};
if(want('wallet')){start('wallet');await F(20);await clickSel('#ptsBtn');await F(50);
 await clickSel('#sWal [data-tc]');await F(40);await clickTxt('#ccSheet [data-v]','500');await F(24);await clickSel('#ccExGo');await F(60);mkvid('wallet')}
if(want('shop')){await p.evaluate(()=>HS.closeAll());await RUN(600);start('shop');await p.evaluate(()=>HSCacao.shop('real'));await F(40);
 const tgt=await p.evaluate(()=>{const el=[...document.querySelectorAll('#ccSheet *')].find(x=>x.scrollHeight>x.clientHeight+20&&getComputedStyle(x).overflowY!=='visible');window.__sc=el;const it=[...el.querySelectorAll('*')].filter(x=>/Boleto/.test(x.textContent)&&x.children.length<8&&x.offsetHeight>60).pop();if(!it)return el.scrollHeight;const r=it.getBoundingClientRect(),q=el.getBoundingClientRect();return Math.min(el.scrollHeight-el.clientHeight,el.scrollTop+r.top-q.top-170)});console.log('shop tgt',tgt);
 await F(70,33.333,async i=>{await p.evaluate(([k,t])=>{window.__sc.scrollTop=Math.round(t*(k*k*(3-2*k)))},[(i+1)/70,tgt])});await F(150);mkvid('shop')}
if(want('inv')){await p.evaluate(()=>{const x=document.querySelector('#ccSheet [data-x]');x&&x.click()});await RUN(600);start('inv');await p.evaluate(()=>HSCacao.inviteSheet());await F(70);mkvid('inv')}
if(want('gw')){await p.evaluate(()=>{const x=document.querySelector('#ccSheet [data-x]');x&&x.click();HS.closeAll()});await RUN(600);start('gw');
 const y=await p.evaluate(()=>{const g=document.querySelector('.gvw');if(!g)return -1;return g.getBoundingClientRect().top+scrollY-120});console.log('gvw y',y);
 await F(10);await F(40,33.333,async i=>{await p.evaluate(([k,y])=>{scrollTo(0,Math.round(y*(k*k*(3-2*k))))},[(i+1)/40,y])});await F(60);mkvid('gw')}
S.saveTaps();console.log(S.errs.filter(e=>!/401/.test(e)).slice(0,5).join('\n'));await p.unrouteAll({behavior:'ignoreErrors'});await S.b.close()})();
