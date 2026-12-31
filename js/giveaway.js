/* Gran Giveaway Roatán: tarjeta con cuenta regresiva en la pantalla principal */
(function(){
if(window.HSGive)return;
const END=Date.parse('2027-01-30T05:59:59Z');   /* 29 de enero, 11:59 p. m. hora de Honduras (UTC-6) */
const DRAW=Date.parse('2027-01-31T06:00:00Z');  /* se oculta al terminar el día del sorteo */
if(Date.now()>DRAW)return;
const EN=()=>window.HS&&HS.LANG==='en';
const css=`.gvw{position:relative;margin:14px 16px 4px;border-radius:24px;overflow:hidden;cursor:pointer;color:#fff;
background:linear-gradient(120deg,#0a8fb0 0%,#18b6a2 45%,#f7a823 100%);box-shadow:0 14px 30px #0a8fb044;isolation:isolate;-webkit-tap-highlight-color:transparent}
.gvw::before{content:"";position:absolute;inset:0;background:url(img/d_roatan.jpg) center/cover;opacity:.28;mix-blend-mode:overlay;z-index:-1}
.gvw::after{content:"";position:absolute;top:0;left:-60%;width:40%;height:100%;background:linear-gradient(100deg,transparent,#fff6,transparent);animation:gvShine 3.2s ease-in-out infinite;z-index:-1}
.gvw .in{display:flex;align-items:center;gap:12px;padding:16px 16px 14px}
.gvw .ic{flex:0 0 64px;height:64px;border-radius:18px;background:#fff3;display:grid;place-items:center;font-size:36px;animation:gvBob 2.2s ease-in-out infinite}
.gvw .tx{flex:1;min-width:0}
.gvw .tag{display:inline-block;font-size:11px;font-weight:900;letter-spacing:.08em;background:#e6408f;padding:3px 9px;border-radius:999px;margin-bottom:5px}
.gvw b{display:block;font-size:19px;line-height:1.15;font-weight:900;text-shadow:0 2px 6px #0004}
.gvw .sub{display:block;font-size:13px;font-weight:700;opacity:.95;margin-top:3px;line-height:1.3}
.gvw .sub.how{font-weight:900;font-size:12.5px}
.gvw .cd{display:flex;gap:6px;margin-top:9px}
.gvw .cd span{min-width:46px;text-align:center;background:#0006;border-radius:12px;padding:5px 4px;font-size:17px;font-weight:900;line-height:1}
.gvw .cd small{display:block;font-size:9px;font-weight:800;opacity:.85;margin-top:2px;letter-spacing:.04em}
.gvw .fine{display:block;font-size:10px;opacity:.85;padding:0 16px 10px}
@keyframes gvShine{0%,55%{left:-60%}100%{left:130%}}
@keyframes gvBob{0%,100%{transform:translateY(0) rotate(-4deg)}50%{transform:translateY(-4px) rotate(4deg)}}
@media(min-width:900px){.gvw{margin:18px auto 6px;max-width:760px}}
@media(prefers-reduced-motion:reduce){.gvw::after,.gvw .ic{animation:none}}`;
const st=document.createElement('style');st.textContent=css;document.head.appendChild(st);
const pad=n=>String(n).padStart(2,'0');
function render(el){
 const ms=Math.max(0,END-Date.now()),d=Math.floor(ms/864e5),h=Math.floor(ms/36e5)%24,m=Math.floor(ms/6e4)%60;
 const en=EN();
 const open=ms>0;
 el.querySelector('.cd').innerHTML=open?`<span>${d}<small>${en?'DAYS':'DÍAS'}</small></span><span>${pad(h)}<small>${en?'HRS':'HRS'}</small></span><span>${pad(m)}<small>${en?'MIN':'MIN'}</small></span>`:`<span style="padding:6px 10px">${en?'Live draw today!':'¡Sorteo en vivo hoy!'}</span>`;
}
function build(){
 const sec=document.querySelector('section[data-v="turismo"]');if(!sec||document.getElementById('gvw'))return;
 const en=EN();
 const a=document.createElement('div');a.className='gvw';a.id='gvw';a.setAttribute('role','button');a.tabIndex=0;
 a.innerHTML=`<div class="in"><div class="ic">🏝️</div><div class="tx"><span class="tag">🎁 GIVEAWAY</span>
 <b>${en?'Trip to Roatán':'Viaje a Roatán'}</b>
 <span class="sub">${en?'Round-trip ferry, 3 days and 2 nights at a hotel with breakfast, and round-trip airport transfer':'Ferry ida y vuelta, 3 días y 2 noches de hotel con desayuno incluido, y transporte ida y vuelta al aeropuerto'}</span>
 <span class="sub how">${en?'Level 15, friends, photos and golden tickets · Draw on January 30':'Nivel 15, amigos, fotos y boletos dorados · Sorteo 30 de enero'}</span>
 <div class="cd"></div></div></div><span class="fine">${en?'Free, no purchase. Rules apply.':'Gratis, sin compra. Aplican bases.'}</span>`;
 a.onclick=a.onkeydown=e=>{if(e.type==='keydown'&&e.key!=='Enter')return;try{window.HS&&HS.play&&HS.play('tap')}catch(x){}
  if(window.HSLvl)HSLvl.open('prizes');else location.hash='#premios'};
 const box=document.getElementById('homePrize');if(box)box.appendChild(a);else sec.insertBefore(a,sec.firstElementChild);render(a);setInterval(()=>render(a),30000);
}
function rebuild(){const o=document.getElementById('gvw');if(o)o.remove();build()}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',build);else build();
window.HSGive={rebuild};
/* al cambiar idioma, rehacer la tarjeta */
document.addEventListener('click',e=>{if(e.target.closest&&e.target.closest('#langBtn'))setTimeout(rebuild,80)});
})();
