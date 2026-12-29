// Utilidades de grabación: sesión invitada o sesión simulada (solo en el navegador, sin escribir en el servidor)
const {chromium,devices}=require('playwright');const fs=require('fs');const path=require('path');
const REF='aicwdhnqlcopllqkcmzk',ANON='sb_publishable_YLEBx7SyxL6ULxptWZMIFw_5khH62Vn';
const UID='0d5e7a11-7a11-4e00-8000-00000000c0f1';
const b64=o=>Buffer.from(JSON.stringify(o)).toString('base64url');
const EXP=Math.floor(Date.now()/1000)+86400*30;
const JWT=b64({alg:'HS256',typ:'JWT'})+'.'+b64({sub:UID,role:'authenticated',aud:'authenticated',exp:EXP,email:'sofia@ejemplo.hn'})+'.c2ln';
const USER={id:UID,aud:'authenticated',role:'authenticated',email:'sofia@ejemplo.hn',email_confirmed_at:'2026-12-01T00:00:00Z',app_metadata:{provider:'email'},user_metadata:{name:'Sofía'},created_at:'2026-12-01T00:00:00Z'};
const SESSION={access_token:JWT,token_type:'bearer',expires_in:86400*30,expires_at:EXP,refresh_token:'rtdemo',user:USER};
const W0={fichas:+(process.env.W0F||640),cacao:+(process.env.W0C||1530),granos:4,daily:!!process.env.DAILY,tickets:+(process.env.W0T||3)};
function userFields(){return {guest:false,fichas:W0.fichas,cacao:W0.cacao,granos:W0.granos,coins:0,daily_ready:W0.daily,daily_amt:20,daily_streak:6,first:false,seen_help:true,ex_rate:10,ex_max:150,ex_used:0,
 streak:2,best_streak:5,goals:[],goal_amt:5,weekly:[],weekly_paid:[],reto_cacao_today:4,reto_today:1,cacao_today:12,ach:[],best:{facil:2.23,medio:3.32},open:null,inv:[],title:null,frame:null,nick:'Sofía',has_nick:true,tickets:W0.tickets,orders:[],
 tc:{rate:10,week:0,on:true,left:null,used:0},ref_paid:[],ref_tk_new:[]}}
const GSTATE={has_nick:true,nick:'Sofía',stats:{vuelo:{best:13,lvl:5,plays:40},atrapa:{best:64,lvl:6,plays:22},memoria:{best:820,lvl:5,plays:18},trivia:{best:310,lvl:7,plays:30}},coins_today:6,coins_cap:20};
let RETOX=null;
async function setup(o={}){
 const b=await chromium.launch({args:['--autoplay-policy=no-user-gesture-required']});
 const VW=o.land?844:390,VH=o.land?390:664;const c=await b.newContext({...devices['iPhone 13'],...(o.land?{viewport:{width:844,height:390},screen:{width:844,height:390}}:{}),locale:'es-HN',deviceScaleFactor:o.dsf||2});
 const logged=!!o.logged;
 await c.addInitScript(([logged,ss])=>{sessionStorage.setItem('hs_introSess','1');for(const k of ['hs_askedAcc'])localStorage.setItem(k,'true');
  for(const k of ['hs_tourNews_bol1','cc_help_seen','hs_tourDone_v3','hs_tourRoom_v2','hs_instX','hs_introSeen','hs_tourDone','hs_tourRoom','hsg_music'])localStorage.setItem(k,'1');localStorage.setItem('hs_lang','"es"');
  if(logged)localStorage.setItem('sb-aicwdhnqlcopllqkcmzk-auth-token',ss)},[logged,JSON.stringify(SESSION)]);
 if(o.init)await c.addInitScript(o.init);
 const p=await c.newPage();
 if(o.patch)await p.route(/localhost:8765\/js\/(juegos|cacao|cruza)\.js/,async r=>{const u=new URL(r.request().url());const f='/home/user/Nicole-projects/elevenlabs/marcas/honduras-secreta/pagina-web/borrador'+u.pathname;let body=fs.readFileSync(f,'utf8');body=o.patch(u.pathname,body);return r.fulfill({status:200,contentType:'application/javascript',body})});const errs=[];p.on('pageerror',e=>errs.push('PE '+e.message));p.on('console',m=>{if(m.type()==='error')errs.push(m.text().slice(0,160))});
 const rpcLog=[];
 await p.route(`https://${REF}.supabase.co/**`,async r=>{const req=r.request(),u=new URL(req.url());const pth=u.pathname;
  const json=(d,s=200)=>r.fulfill({status:s,contentType:'application/json',body:JSON.stringify(d)});
  if(pth.startsWith('/auth/v1/')){if(!logged)return r.continue();if(pth.endsWith('/user'))return json(USER);if(pth.includes('/token'))return json(SESSION);if(pth.includes('/logout'))return r.fulfill({status:204});return json({})}
  const fn=pth.startsWith('/rest/v1/rpc/')?pth.slice(13):null;if(fn)rpcLog.push(fn);
  if(o.block&&fn&&o.block.includes(fn))return json({message:'blocked'},500);
  if(!logged)return r.continue();
  let args={};try{args=req.postDataJSON()||{}}catch(e){}
  if(o.mock&&fn&&o.mock[fn]){const v=await o.mock[fn](args);if(v!==undefined)return json(v)}
  const fwd=async()=>{const h={...req.headers(),authorization:'Bearer '+ANON};const res=await r.fetch({headers:h});return res};
  if(fn==='fichas_state'||fn==='fichas_state_ref'){const res=await r.fetch({headers:{...req.headers(),authorization:'Bearer '+ANON},url:`https://${REF}.supabase.co/rest/v1/rpc/fichas_state`,postData:'{}'});let base={};try{base=await res.json()}catch(e){}return json({...base,...userFields()})}
  if(fn==='my_points')return json(W0.fichas);
  if(fn==='game_state')return json(GSTATE);
  if(fn==='game_start')return json({run:'11111111-2222-4333-8444-'+String(Date.now()).slice(-12).padStart(12,'0')});
  if(fn==='game_end'){const g=args;return json({ok:true,score:g.score,best:Math.max(g.score,23),coins:3,coins_today:9,coins_cap:20,new_record:false,rank:4,points:W0.fichas})}
  if(fn==='reto_end'){const x={ok:true,win:true,score:args.score,payout:RETOX?RETOX.prize:16,cacao_won:RETOX?RETOX.cacao:6,bet:RETOX?RETOX.bet:8,fichas:W0.fichas+8,cacao:W0.cacao+6,game:'vuelo'};return json(x)}
  if(fn==='claim_welcome'||fn==='claim_guest'||fn==='fichas_seen'||fn==='lvl_seen'||fn==='push_subscribe')return json(null);
  if(fn==='missions_today')return json([]);
  if(pth.startsWith('/rest/v1/profiles'))return json(req.headers()['accept']&&req.headers()['accept'].includes('vnd.pgrst.object')?{name:'Sofía',avatar:'hero',notif:null,is_admin:false}:[{name:'Sofía',avatar:'hero',notif:null,is_admin:false}]);
  if(/^\/rest\/v1\/(watch|coupons|stamps|ticket_log)/.test(pth))return json([]);
  try{const res=await fwd();return r.fulfill({response:res})}catch(e){return r.abort()}});
 await p.goto('http://localhost:8765/index.html'+(o.qs||''));await p.waitForTimeout(o.wait||3500);
 const cdp=await c.newCDPSession(p);let dir=null,n=0;const SC=o.scale||2;
 const adv=ms=>new Promise(res=>{cdp.once('Emulation.virtualTimeBudgetExpired',res);cdp.send('Emulation.setVirtualTimePolicy',{policy:'advance',budget:ms})});
 const shot=async()=>{const sy=(await cdp.send('Runtime.evaluate',{expression:'scrollY',returnByValue:true})).result.value||0;const r=await cdp.send('Page.captureScreenshot',{format:'jpeg',quality:88,clip:{x:0,y:sy,width:VW,height:VH,scale:SC}});fs.writeFileSync(`${dir}/${String(n++).padStart(4,'0')}.jpg`,Buffer.from(r.data,'base64'))};
 const F=async(k,ms=33.333,each)=>{for(let i=0;i<k;i++){if(each)await each(i);await adv(ms);await shot()}};
 const RUN=async ms=>{await adv(ms)};
 const TAPS={};let curName=null;const logTap=(x,y,kind='tap')=>{(TAPS[curName]=TAPS[curName]||[]).push([n,x,y,kind])};
 const start=name=>{curName=name;dir=`cap/${name}`;fs.rmSync(dir,{recursive:true,force:true});fs.mkdirSync(dir,{recursive:true});n=0;console.log('rec',name)};
 const pause=()=>cdp.send('Emulation.setVirtualTimePolicy',{policy:'pause'});
 const tap=async(x,y)=>{await p.evaluate(([x,y])=>{const el=document.elementFromPoint(x,y)||document.body;const o={bubbles:true,cancelable:true,clientX:x,clientY:y,pointerId:7,pointerType:'touch',isPrimary:true};el.dispatchEvent(new PointerEvent('pointerdown',{...o,buttons:1}));el.dispatchEvent(new PointerEvent('pointerup',o));el.click&&el.click()},[x,y])};
 const PT=async(type,x,y)=>{await p.evaluate(([t,x,y])=>{const el=document.elementFromPoint(x,y)||document.body;el.dispatchEvent(new PointerEvent(t,{bubbles:true,cancelable:true,clientX:x,clientY:y,pointerId:7,pointerType:'touch',isPrimary:true,buttons:t==='pointerup'?0:1}))},[type,x,y])};
 const still=async name=>{await p.screenshot({path:`chk/${name}.jpg`,type:'jpeg',quality:75})};
 return {logTap,saveTaps:()=>{for(const k in TAPS)fs.writeFileSync(`cap/${k}.taps.json`,JSON.stringify(TAPS[k]))},b,c,p,cdp,adv,shot,F,RUN,start,pause,tap,PT,still,errs,rpcLog,setReto:x=>{RETOX=x}};
}
const mkvid=(name,fps=30)=>require('child_process').execSync(`ffmpeg -y -v error -framerate ${fps} -i cap/${name}/%04d.jpg -c:v libx264 -crf 14 -pix_fmt yuv420p cap/${name}.mp4`);
module.exports={setup,mkvid,W0};
