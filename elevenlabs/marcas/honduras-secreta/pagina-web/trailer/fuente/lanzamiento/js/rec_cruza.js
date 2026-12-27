const {setup,mkvid}=require('./lib.js');
const M=[1.23,1.57,2.02,2.59,3.32,4.26,5.46,7,8.98,11.51,14.76,18.92];let BET=10,ST=0;
const mock={cruza_start:a=>{BET=a.bet;ST=0;return {run:'cz-demo-1',lvl:a.lvl,bet:a.bet,n:12,mult:M,fichas:640-a.bet}},
 cruza_step:a=>{ST=a.k;return {safe:true,step:a.k,mult:M[a.k-1],n:12,fichas:630,rewards:[]}},
 cruza_cash:()=>{const m=M[ST-1];return {payout:Math.floor(BET*m),mult:m,granos:Math.min(2*10*ST,Math.floor(BET*0.16*ST)),cacao_won:0,granos_left:0,streak:0,step:ST,crash:7,n:12,record:false,fichas:630+Math.floor(BET*m),cacao:1530,rewards:[]}}};
(async()=>{const S=await setup({logged:true,mock,land:true,scale:2});const {p,F,RUN,start,pause,logTap}=S;
await pause();
const clickSel=async(sel)=>{const r=await p.evaluate(s=>{const e=document.querySelector(s);if(!e)return null;const b=e.getBoundingClientRect();e.click();return [b.left+b.width/2,b.top+b.height/2]},sel);if(r)logTap(r[0],r[1]);return r};
await p.evaluate(()=>HSCacao.open());await RUN(3000);
start('cruza');await F(20);
await clickSel('.cz-panel [data-l=medio]');await F(20);
await clickSel('.cz-panel [data-v="10"]');await F(16);
await clickSel('#czMain');await F(36);
for(let k=0;k<5;k++){await clickSel('#czMain');await F(k<4?30:34)}
await F(10);await clickSel('#czSave');await F(110);
mkvid('cruza');S.saveTaps();console.log(S.rpcLog.filter(x=>x.startsWith('cruza')).join(' '));console.log(S.errs.filter(e=>!/401/.test(e)).slice(0,5).join('\n'));
await p.unrouteAll({behavior:'ignoreErrors'});await S.b.close()})();
