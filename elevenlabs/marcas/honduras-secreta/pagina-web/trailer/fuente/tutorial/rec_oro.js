// Boleto dorado en Vuelo: todo simulado en el navegador, nada toca la base de datos
const {setup,mkvid}=require('./lib.js');
(async()=>{const mock={golden_roll:()=>({hit:true,at:3,cell:null,q:null}),golden_claim:()=>({ok:true,n:1,max:5,num:'HS-615204'}),bol_state:()=>({open:true,gold:{n:0,max:5,day:1,today:0,on:true}})};
const S=await setup({logged:true,mock});const {p,F,RUN,start}=S;
await p.evaluate(()=>HSGames.open());await RUN(2500);await p.evaluate(()=>HSGames.play('vuelo'));await RUN(1500);
await p.evaluate(()=>{HSGames.cur._flap();window.__pilot=()=>{const g=HSGames.cur;if(!g||!g._state)return;const s=g._state();if(s.state!=='play')return;const nx=s.obs.find(o=>!o.passed&&o.x+o.w>s.bx-20);let ty=nx?nx.gy+nx.g*.12:s.H*.45;if(s.y>ty+8*s.u&&s.vy>-100*s.u)g._flap()};setInterval(__pilot,16)});
const gs=()=>p.evaluate(()=>{const G=HSGames.gold;return [G&&G.spawned,G&&G.got,HSGames.cur._state().state]});
for(let k=0;k<200;k++){await RUN(100);const s=await gs();if(s[0]||s[2]!=='play'){console.log('sp',k,s);break}}
start('vuelo_oro');let g=-1;for(let k=0;k<170;k++){await F(1);if(g<0&&(await gs())[1]){g=k;console.log('got',k)}if(g>=0&&k>g+38)break}
console.log(await gs(),S.errs.slice(0,4));mkvid('vuelo_oro');await S.b.close()})();
