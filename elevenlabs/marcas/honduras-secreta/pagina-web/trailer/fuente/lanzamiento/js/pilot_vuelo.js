// devuelve true si conviene aletear (se evalúa en la página)
module.exports=`(()=>{const g=window.__gv&&window.__gv();if(!g)return null;const {S,cv,state}=g;const u=S.u;if(state==='dead')return {dead:1,score:S.score,hist:(window.__h||[]).slice(-8)};
 const r=13*u,bx=S.bx;const gapOf=o=>{const off=o.bob!=null?Math.sin(S.t*2+o.bob)*o.g*.18:0;return [o.gy-o.g/2+off,o.gy+o.g/2+off]};
 const cur=S.obs.find(o=>o.x-r-6*u<bx&&o.x+o.w+r+6*u>bx);const nxt=S.obs.find(o=>o.x>bx+r);
 let tgt=cv.H*.5;if(nxt){const [a,b]=gapOf(nxt);tgt=(a+b)/2+(b-a)*.12}
 if(cur){const [a,b]=gapOf(cur);tgt=Math.max(a+92*u,Math.min(b-62*u,tgt))}
 else if(nxt){const [a,b]=gapOf(nxt);const d=nxt.x-bx;if(d<140*u)tgt=Math.max(a+92*u,Math.min(b-62*u,tgt))}
 if(window.__stopAt&&S.score>=window.__stopAt)return {score:S.score,stop:1};
 (window.__h=window.__h||[]).push([Math.round(S.y/u),Math.round(S.vy/u),Math.round(tgt/u),cur?gapOf(cur).map(v=>Math.round(v/u)).concat([Math.round(cur.x/u)]):null,nxt?gapOf(nxt).map(v=>Math.round(v/u)).concat([Math.round(nxt.x/u)]):null,Math.round(bx/u)]);
 const far=S.y>tgt+55*u;const fl=state==='ready'||(S.y>tgt&&S.vy>(far?-260:-40)*u&&S.y>cv.H*.1);
 if(fl)document.getElementById('gmPlay').dispatchEvent(new PointerEvent('pointerdown',{bubbles:true,cancelable:true,clientX:200,clientY:420,pointerType:'touch'}));
 return {tap:fl?1:0,score:S.score}})()`;
