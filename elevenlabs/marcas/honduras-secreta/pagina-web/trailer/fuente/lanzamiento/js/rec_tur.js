const {setup,mkvid}=require('./lib.js');
(async()=>{const S=await setup({logged:true});const {p,F,RUN,start,pause,logTap}=S;
await pause();
const clickSel=async(sel)=>{const r=await p.evaluate(s=>{const e=document.querySelector(s);if(!e)return null;const b=e.getBoundingClientRect();e.click();return [b.left+b.width/2,b.top+b.height/2]},sel);if(r)logTap(r[0],r[1]);return r};
const y=await p.evaluate(()=>{const h=[...document.querySelectorAll('h2,h3')].find(x=>/Turismo/.test(x.textContent));return h?h.getBoundingClientRect().top+scrollY-70:0});console.log('tur y',y);
start('tur');await F(6);await F(45,33.333,async i=>{await p.evaluate(([k,y])=>{scrollTo(0,Math.round(y*(k*k*(3-2*k))))},[(i+1)/45,y])});await F(40);
mkvid('tur');
start('chat');await F(4);const fab=await p.evaluate(()=>{const e=document.querySelector('.fq')&&document.querySelector('.fq').closest('button');const b=e.getBoundingClientRect();e.click();return [b.left+b.width/2,b.top+b.height/2]});logTap(fab[0],fab[1]);
await F(50);
for(let k=0;k<3;k++){const r=await p.evaluate(()=>{const b=document.querySelector('#qr button');if(!b)return null;const q=b.getBoundingClientRect();const t=b.textContent;b.click();return [q.left+q.width/2,q.top+q.height/2,t]});console.log('qr',r&&r[2]);if(r)logTap(r[0],r[1]);await F(50)}
await F(30);mkvid('chat');
S.saveTaps();console.log(S.errs.filter(e=>!/401/.test(e)).slice(0,5).join('\n'));await p.unrouteAll({behavior:'ignoreErrors'});await S.b.close()})();
