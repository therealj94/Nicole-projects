/* 🏁 Gran Premio Catracho: tokens y ranking (supabase/32_carrera_ranking.sql). El servidor calcula todo; aquí solo se avisa el arranque y el puesto.
   Nunca lanza errores ni detiene la carrera: sin cuenta o sin internet, se juega igual. */
(()=>{if(window.HSCarRed)return;
const Q=new URLSearchParams(location.search),lee=(k,d)=>{try{const v=localStorage.getItem('hs_'+k);return v?JSON.parse(v):d}catch(e){return d}};
const EN=()=>Q.get('lang')==='en'||!Q.get('lang')&&lee('lang','es')==='en';
const guion=(u,css)=>new Promise((s,n)=>{const e=document.createElement(css?'link':'script');if(css){e.rel='stylesheet';e.href=u}else e.src=u;e.onload=s;e.onerror=()=>{e.remove();n(new Error(u))};document.head.appendChild(e)});
const plazo=(p,ms)=>Promise.race([p,new Promise((_,n)=>setTimeout(()=>n(new Error('lento')),ms))]);
let SB=null,HS=null,arr=null,rk=null;
const conCuenta=()=>{try{return Object.keys(localStorage).some(k=>/^sb-.*-auth-token$/.test(k))}catch(e){return false}};
const lib=()=>arr||(arr=guion('js/supabase.min.js').then(async()=>{SB=window.supabase.createClient('https://aicwdhnqlcopllqkcmzk.supabase.co','sb_publishable_YLEBx7SyxL6ULxptWZMIFw_5khH62Vn');
 const {data}=await SB.auth.getSession();HS={SB,get LANG(){return EN()?'en':'es'},user:data&&data.session?data.session.user:null,openAcc:()=>R.cuenta(),play(){}};if(!window.HS)window.HS=HS;return HS}).catch(e=>{arr=null;throw e}));
const rpc=async(f,a)=>{const {data,error}=await plazo(SB.rpc(f,a),12000);if(error)throw error;return data};
let act=null;
const R=window.HSCarRed={
 inicia(n){act=null;if(!conCuenta())return;const y=act={n};y.p=lib().then(h=>h.user?rpc('gp_start',{n}):null).catch(e=>{console.info('carrera: inicio',e&&e.message);return undefined})},
 async termina({n,puesto,ms}){const y=act;act=null;if(!conCuenta())return{estado:'invitado'};if(!y||y.n!==n)return{estado:'sinred'};
  try{const r=await y.p;if(r===null)return{estado:'invitado'};if(!r||!r.run)return{estado:'sinred'};
   const a={run:r.run,puesto:Math.round(puesto),ms:Math.round(ms)};let x;try{x=await rpc('gp_end',a)}catch(e){if(e&&e.code)throw e;await new Promise(s=>setTimeout(s,1500));x=await rpc('gp_end',a)}
   return x&&x.ok?Object.assign({estado:'ok'},x):{estado:'no'}}catch(e){console.info('carrera: final',e&&e.message);return{estado:e&&e.code?'no':'sinred'}}},
 async ranking(){try{await lib();window.avImg=window.avImg||(k=>'img/av_'+({hero:'colmillin',p_kevin:'kevin',p_camila:'camila',p_lucia:'lucia',p_dulce:'dulce',p_apawsa:'apawsa'}[k]||'colmillin')+'.webp');
   await(rk=rk||Promise.all([guion('css/ranking.css?v=4',1),guion('js/ranking.js?v=3')]).catch(e=>{rk=null;throw e}));window.HSRank.open({g:'carrera'});const c=document.querySelector('.hr');if(c)c.style.zIndex=2147483000;return true}catch(e){console.info('carrera: ranking',e&&e.message);return false}},
 cuenta(){try{sessionStorage.setItem('hs_introSess','1');sessionStorage.setItem('hs_aCuenta','1')}catch(e){}location.href='./'}};
if(conCuenta())setTimeout(()=>lib().catch(()=>{}),2500)})();
