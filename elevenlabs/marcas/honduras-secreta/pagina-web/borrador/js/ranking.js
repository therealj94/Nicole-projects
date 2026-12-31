/* 🏆 Ranking único de los 7 juegos: lo abren la Sala, cada juego y sus pantallas finales.
   Solo muestra lo que responde el servidor (game_board, ruta_race_board, ruta_total_board, cruza_board): apodos y avatares, nunca datos personales. */
(()=>{if(window.HSRank)return;
const EN=()=>!!window.HS&&HS.LANG==='en',T=(a,b)=>EN()?b:a,esc=x=>String(x??'').replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';'),H=()=>window.HS||{},$=(s,e)=>e.querySelector(s);
const cl=()=>H().SB,fmt=n=>Number(n||0).toLocaleString(EN()?'en-US':'es-HN');
const reloj=ms=>{const t=Math.max(0,Math.round(ms/100)),m=Math.floor(t/600);return m+':'+String(Math.floor(t/10)%60).padStart(2,'0')+'.'+t%10};
const J=[['carrera','🏁',['Carrera','Race'],'Gran Premio Catracho'],['ruta','🗺️','Ruta','Ruta Catracha'],['vuelo','🦜',['Vuelo','Flight'],['Vuelo de Colmillín','Colmillín’s Flight']],['cruza','🎲','Cruzá','¡Cruzá, Colmillín!'],['atrapa','🫓',['Atrapa','Catch'],['Atrapa la baleada','Catch the baleada']],['memoria','🃏',['Memoria','Memory'],['Memoria catracha','Catracha memory']],['trivia','❓','Trivia',['Trivia Honduras','Honduras trivia']]];
const tx=x=>Array.isArray(x)?x[EN()?1:0]:x;
const LUG=[['c1',['Total','Total']],['1-1','Oak Ridge'],['2-1','Copán'],['3-1','La Mosquitia']];
const NIV={ruta:[['todos',['Todos','All']],['explorador',['Explorador','Explorer']],['aventurero',['Aventurero','Adventurer']],['leyenda',['Leyenda','Legend']]],cruza:[['todos',['Todos','All']],['facil',['Fácil','Easy']],['medio',['Medio','Medium']],['hard','Hardcore']]};
const PER=[['all',['Histórico','All time']],['week',['Esta semana','This week']],['day',['Hoy','Today']]];
const nom=(g,k)=>{const q=(NIV[g]||[]).find(x=>x[0]===k);return q?tx(q[1]):''};
const E={g:'vuelo',lug:'c1',niv:'todos',per:'all'};let caja=null,vez=0,foco=null;
const rpc=(f,a)=>Promise.race([Promise.resolve().then(()=>{const c=cl();if(!c)throw new Error('sin conexión');return c.rpc(f,a)}).then(r=>{if(r.error)throw r.error;return r.data}),new Promise((_,n)=>setTimeout(()=>n(new Error('lento')),10000))]);
/* todas las respuestas quedan iguales: {top:[{pos,nick,av,me,v,niv,sub}],me:{pos,v,gap},total}. Contrato: ruta/servidor/CONTRATO_V2.md, Rankings */
async function trae(q){const C=q.g==='cruza',tot=q.g==='ruta'&&q.lug==='c1',num=v=>C?'×'+Number(v).toFixed(2):fmt(v);
 const d=await (tot?rpc('ruta_total_board',{per:q.per,n:50}):q.g==='ruta'?rpc('ruta_race_board',{m:q.lug,nivel:q.niv,per:q.per,n:50}):q.g==='carrera'?rpc('gp_board',{per:q.per,n:50}):C?rpc('cruza_board',{nivel:q.niv,per:q.per,n:50}):rpc('game_board',{g:q.g,per:q.per,n:50}));
 if(!d||!Array.isArray(d.top))throw new Error('respuesta vacía');
 const f=r=>({pos:r.pos,nick:EN()?String(r.nick||'').replace(/^Jugador (?=\d+$)/,'Player '):r.nick,av:r.av,me:r.me,v:num(r.best),marco:r.frame,niv:r.lv?nom(q.g,r.lv):'',sub:[q.g==='carrera'&&r.k?(r.k===1?T('1 carrera','1 race'):T(`${r.k} carreras seguidas`,`${r.k} races in a row`)):'',tot&&r.lugares?T(`${r.lugares} de ${d.de} lugares`,`${r.lugares} of ${d.de} places`):'',r.ms?reloj(r.ms):''].filter(Boolean).join(' · ')});
 return{top:d.top.map(f),me:d.me?Object.assign(f(d.me),{gap:d.me.gap>0?num(d.me.gap).replace('×',''):''}):null,total:d.total}}
const FRC={f_jade:'#2e9b6a',f_carnaval:'#ff4fa3',f_cacao:'#d9a54a',f_embajador:'#1f6fd1'};
const cara=r=>`<img src="${window.avImg?avImg(r.av):'img/hero.jpg'}" alt="" loading="lazy" ${FRC[r.marco]?`style="outline:3px solid ${FRC[r.marco]}"`:''} onerror="this.onerror=null;this.src='img/pet/avatar.webp'">`;
const fila=r=>`<li class="${r.me?'yo':''} p${r.pos}"${r.me?' aria-current="true"':''}><span class="hr-p">${r.pos<=3?`<span role="img" aria-label="${r.pos}">${['🥇','🥈','🥉'][r.pos-1]}</span>`:r.pos}</span>${cara(r)}<span class="hr-n"><b>${esc(r.nick)}${r.me?` <i>${T('(tú)','(you)')}</i>`:''}</b>${r.niv||r.sub?`<small>${[r.niv,r.sub].filter(Boolean).map(esc).join(' · ')}</small>`:''}</span><b class="hr-v">${r.v}</b></li>`;
const seg=(k,L,cls,et)=>`<div class="hr-seg ${cls||''}" role="group" aria-label="${et}">${L.map(([v,n])=>`<button type="button" data-${k}="${v}" aria-pressed="${E[k]===v}">${esc(tx(n))}</button>`).join('')}</div>`;
function cabeza(){$('.hr-cab',caja).innerHTML=`<div class="hr-j" role="group" aria-label="${T('Juego','Game')}">${J.map(j=>`<button type="button" data-g="${j[0]}" aria-pressed="${E.g===j[0]}"><span>${j[1]}</span>${esc(tx(j[2]))}</button>`).join('')}</div>
 <h3>${esc(tx(J.find(j=>j[0]===E.g)[3]))}</h3>
 ${E.g==='ruta'?seg('lug',LUG,'',T('Lugar','Place')):''}${NIV[E.g]&&!(E.g==='ruta'&&E.lug==='c1')?seg('niv',NIV[E.g],'',T('Nivel','Level')):''}
 <div class="hr-per"><span>${T('Período','Period')}</span>${seg('per',PER,'fino',T('Período','Period'))}</div>`}
async function pinta(){const mi=++vez,q=Object.assign({},E);if(q.g==='ruta'&&q.lug==='c1')q.niv='todos';cabeza();const L=$('.hr-l',caja),Y=$('.hr-yo',caja);L.scrollTop=0;Y.innerHTML='';L.setAttribute('aria-busy','true');L.innerHTML=`<p class="hr-m">${T('Cargando…','Loading…')}</p>`;
 let d=null;try{d=await trae(q)}catch(e){console.info('ranking',e&&e.message)}
 if(mi!==vez||!caja)return;L.removeAttribute('aria-busy');
 if(!d){L.innerHTML=`<div class="hr-m"><b>${T('No pudimos cargar el ranking','We could not load the ranking')}</b><span>${T('Revisa tu conexión e inténtalo otra vez.','Check your connection and try again.')}</span><button type="button" class="hr-b" data-a="otra">${T('Reintentar','Try again')}</button></div>`;return}
 const cu={all:T('Nadie ha jugado aquí todavía.','Nobody has played here yet.'),week:T('Nadie ha jugado esto esta semana.','Nobody has played this week.'),day:T('Nadie ha jugado esto hoy.','Nobody has played today.')}[q.per];
 L.innerHTML=d.top.length?`<ol>${d.top.map(fila).join('')}</ol>`:`<div class="hr-m"><b>${cu}</b><span>${T('¡Sé la primera persona en la lista!','Be the first one on the list!')}</span>${q.per!=='all'?`<button type="button" class="hr-b" data-a="hist">${T('Ver el histórico','See all time')}</button>`:''}</div>`;
 const m=d.me,lg=!!H().user;
 Y.innerHTML=m?`<button type="button" data-a="yo"><span>${T('Tu puesto','Your place')}</span><b>${m.pos}${d.total?`<small> ${T('de','of')} ${fmt(d.total)}</small>`:''}</b><span>${m.pos===1?T('¡Vas primero!','You are first!'):m.gap?T(`Te faltan ${m.gap} para subir`,`${m.gap} more to move up`):m.v}</span></button>`
  :lg?`<p>${q.per==='all'?T('Juega una partida para salir en esta lista.','Play a game to get on this list.'):T('Todavía no tienes marca en este período.','You have no score in this period yet.')}</p>`
  :`<p>${T('Crea tu cuenta para salir en el ranking.','Create your account to appear in the ranking.')}</p><button type="button" class="hr-b" data-a="cta">${T('Crear mi cuenta','Create my account')}</button>`}
function cierra(){if(!caja)return false;const c=caja;caja=null;vez++;c.classList.remove('on');c.classList.add('sale');setTimeout(()=>c.remove(),220);removeEventListener('keydown',tecla,true);try{foco&&foco.focus({preventScroll:true})}catch(e){}return true}
function tecla(e){if(e.key==='Escape'){e.preventDefault();e.stopImmediatePropagation();cierra()}else if(e.code==='Space'||/^Arrow/.test(e.key))e.stopImmediatePropagation()}
function abre(o){o=o||{};if(o.g)E.g=o.g;E.lug=o.lug||'c1';E.niv='todos';E.per=o.per||'all';if(caja){pinta();return}foco=document.activeElement;
 caja=document.createElement('div');caja.className='hr notr';caja.innerHTML=`<div class="hr-s" role="dialog" aria-modal="true" aria-label="Ranking"><div class="hr-t"><b>🏆 Ranking</b><button type="button" class="hr-x" data-a="x" aria-label="${T('Cerrar','Close')}">×</button></div><div class="hr-cab"></div><div class="hr-l" tabindex="0"></div><div class="hr-yo"></div><p class="hr-pie">${T('Solo se muestran apodos.','Only nicknames are shown.')}</p></div>`;
 document.body.appendChild(caja);requestAnimationFrame(()=>caja&&caja.classList.add('on'));addEventListener('keydown',tecla,true);
 caja.onclick=e=>{e.stopPropagation();const b=e.target.closest('button');if(!b){if(e.target===caja)cierra();return}try{H().play&&H().play('tap')}catch(x){}const s=b.dataset;
  if(s.a==='x')return cierra();if(s.a==='otra')return pinta();if(s.a==='hist'){E.per='all';return pinta()}if(s.a==='yo'){const y=$('.yo',caja);y&&y.scrollIntoView({block:'center'});return}
  if(s.a==='cta'){cierra();try{HSCacao&&HSCacao.close()}catch(x){}try{HSGames.close()}catch(x){}try{HSPet&&HSPet.close()}catch(x){}setTimeout(()=>H().openAcc&&H().openAcc(),300);return}
  for(const k of['g','lug','niv','per'])if(s[k]&&s[k]!==E[k]){E[k]=s[k];if(k==='g'){E.niv='todos';E.lug='c1'}return pinta()}};
 pinta();$('.hr-x',caja).focus({preventScroll:true})}
/* «Tu puesto» en las pantallas finales: solo si el servidor lo confirma */
async function puesto(q){try{const d=await trae(Object.assign({niv:'todos',per:'all',lug:'c1'},q));return d.me?{pos:d.me.pos,total:d.total}:null}catch(e){return null}}
window.HSRank={open:abre,close:cierra,puesto,get on(){return !!caja}};
})();
