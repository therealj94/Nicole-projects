const {setup,mkvid}=require('./lib.js');const ONLY=process.argv[2];const want=x=>!ONLY||ONLY.split(',').includes(x);
const today=new Date(Date.now()-6*3600e3).toISOString().slice(0,10);
let PET={stats:{hunger:58,clean:72,fun:76,energy:88},asleep:false,outfit:{hat:'explorer',room:'arbol'},streak:4,streak_day:today,login_idx:4,login_day:today,cared_today:[],care_pts_today:0,boxes_left:3,free_box:false,
 inv:{explorer:1,arbol:1,navidad:1,pescador:1,baleada:3,f_baleada:3},points:640};
const upd=(o)=>{PET={...PET,...o};return PET};
const mock={pet_open:()=>PET,
 pet_act:a=>{const s={...PET.stats};if(a.act==='feed')s.hunger=Math.min(100,s.hunger+25);if(a.act==='bath')s.clean=100;if(a.act==='play')s.fun=100;return upd({stats:s,cared_today:[...PET.cared_today,a.act],points:PET.points+2})},
 pet_wear:a=>upd({outfit:{...PET.outfit,[a.slot]:a.item}}),
 pet_box:()=>({...upd({inv:{...PET.inv,paja:1},boxes_left:2,points:600}),prize:{id:'paja',kind:'hat',name:'Sombrero de palma',name_en:'Palm hat',img:'hat_paja',rarity:'epico'},dup:false,coins:0,paid:40}),
 lvl_state:()=>undefined,missions_today:()=>[]};
(async()=>{const S=await setup({logged:true,mock});const {p,F,RUN,start,pause}=S;
const PT=async(t,x,y)=>{await p.evaluate(([t,x,y])=>{const el=window.__dragEl||document.elementFromPoint(x,y);el.dispatchEvent(new PointerEvent(t,{bubbles:true,cancelable:true,clientX:x,clientY:y,pointerId:7,pointerType:'touch',isPrimary:true,buttons:t==='pointerup'?0:1}))},[t,x,y])};
await pause();
const petBox=async()=>await p.evaluate(()=>{const r=document.getElementById('pwPet').getBoundingClientRect();return {x:r.left,y:r.top,w:r.width,h:r.height}});
if(want('room')){start('room');await F(15);await p.evaluate(()=>document.querySelector('[data-pet]').click());await F(75);mkvid('room')}
else{await p.evaluate(()=>document.querySelector('[data-pet]').click());await RUN(2500)}
await RUN(1500);
if(want('feed')){start('feed');await F(6);await p.evaluate(()=>document.querySelector('[data-a=feed]').click());await F(16);
 const f=await p.evaluate(()=>{const b=[...document.querySelectorAll('.pw-food')].find(x=>!x.classList.contains('none'))||document.querySelector('.pw-food');window.__dragEl=b;const r=b.getBoundingClientRect();return {x:r.left+r.width/2,y:r.top+r.height/2}});
 const r=await petBox();const tx=r.x+r.w*.5,ty=r.y+r.h*.3;let LP=[f.x,f.y];await PT('pointermove',f.x,f.y);await PT('pointerdown',f.x,f.y);
 await F(16,33.333,async i=>{const k=(i+1)/16,e=k*k*(3-2*k);LP=[f.x+(tx-f.x)*e,f.y+(ty-f.y)*e-Math.sin(k*Math.PI)*60];await PT('pointermove',LP[0],LP[1])});await PT('pointerup',LP[0],LP[1]);
 await p.evaluate(()=>{window.__dragEl=null});await F(75,40);await p.evaluate(()=>{const b=document.querySelector('[data-a=feed]');b&&b.classList.contains('on')&&b.click()});mkvid('feed');await RUN(1500)}
if(want('ward')){start('ward');await F(5);await p.evaluate(()=>document.querySelector('[data-p=ward]').click());await F(30);
 await p.evaluate(()=>{const b=document.querySelector('#pet [data-w=pescador]');b&&b.click()});await F(30);
 await p.evaluate(()=>{const c=document.querySelector('#pet .pw-close');c&&c.click()});await F(45);mkvid('ward');await RUN(800)}
if(want('box')){start('box');await F(5);await p.evaluate(()=>document.querySelector('[data-p=box]').click());await F(25);
 await p.evaluate(()=>document.getElementById('pwOpen').click());await F(150);mkvid('box')}
console.log(S.rpcLog.filter(x=>x.startsWith('pet')).join(' '));console.log(S.errs.slice(0,8).join('\n'));await S.b.close()})();
