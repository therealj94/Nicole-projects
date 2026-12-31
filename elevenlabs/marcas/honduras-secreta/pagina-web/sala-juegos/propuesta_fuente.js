const {chromium}=require('playwright');(async()=>{
const b=await chromium.launch();const c=await b.newContext({viewport:{width:390,height:844},deviceScaleFactor:2,hasTouch:true,isMobile:true,locale:'es-HN',serviceWorkers:'block'});const p=await c.newPage();
await p.goto('https://hondurassecreta.online/',{waitUntil:'domcontentloaded',timeout:25000});await p.waitForTimeout(3500);
await p.evaluate(()=>{const i=document.getElementById('intro');if(i)i.remove();document.body.classList.remove('lock');HSGames.open()});await p.waitForTimeout(3000);
await p.evaluate(()=>{
const st=document.createElement('style');st.textContent=`
.sj{display:grid;gap:14px}.sj h3{margin:4px 2px -4px;color:#fff;font:800 19px 'Baloo 2',sans-serif}
.sj-t{display:flex;gap:8px}.sj-t span{flex:1;background:#ffffff1c;color:#fff;border-radius:14px;padding:9px 6px;text-align:center;font:700 13px 'Nunito',sans-serif}.sj-t img{width:18px;height:18px;vertical-align:-4px}
.sj-big{position:relative;border-radius:22px;overflow:hidden;background:#0f635f center/cover;min-height:210px;display:flex;flex-direction:column;justify-content:flex-end;padding:14px;color:#fff;box-shadow:0 5px 0 #0a4340}
.sj-big:before{content:'';position:absolute;inset:0;background:linear-gradient(#0000 30%,#06201fe6)}.sj-big>*{position:relative}
.sj-big b.n{font:800 24px 'Baloo 2',sans-serif;line-height:1.1}.sj-big small{font:600 14px 'Nunito',sans-serif;margin:2px 0 10px}
.sj-g{display:grid;grid-template-columns:1fr 1fr;gap:12px}.sj-c{background:#fff;border-radius:20px;overflow:hidden;box-shadow:0 4px 0 var(--k);display:flex;flex-direction:column}
.sj-i{height:96px;background:center/cover;display:grid;place-items:center;font-size:46px}.sj-b{padding:9px 10px 11px;display:grid;gap:7px;flex:1;align-content:space-between}
.sj-b b.n{font:800 16px 'Baloo 2',sans-serif;color:var(--k);line-height:1.1}.sj-b small{font:600 12px 'Nunito',sans-serif;color:#5b6660}
.pl{display:block;border-radius:13px;background:#ffc93c;color:#3a2600;font:800 17px 'Baloo 2',sans-serif;padding:9px;text-align:center;box-shadow:0 3px 0 #c98f00}
.rt{display:block;border-radius:13px;border:2px solid #cb194e;color:#cb194e;font:800 13.5px 'Baloo 2',sans-serif;padding:6px 4px;text-align:center;background:#fff}
.sj-big .row{display:flex;gap:9px}.sj-big .pl{flex:1}
.sj-r{display:flex;align-items:center;gap:11px;background:#fff;border-radius:18px;padding:11px 13px;font:700 14px 'Nunito',sans-serif;color:#1d2b25}.sj-r i{font-style:normal;font-size:27px}.sj-r b{display:block;font:800 16px 'Baloo 2',sans-serif}.sj-r em{margin-left:auto;font:800 14px 'Baloo 2',sans-serif;background:#ffc93c;border-radius:12px;padding:6px 11px;color:#3a2600;white-space:nowrap}`;document.head.append(st);
const card=(n,s,k,im,ic)=>`<div class="sj-c" style="--k:${k}"><div class="sj-i" style="background-image:url('${im}')">${ic}</div><div class="sj-b"><div><b class="n">${n}</b><br><small>${s}</small></div><span class="pl">▶ Jugar</span><span class="rt">🎯 Reto: gana más</span></div></div>`;
const B=document.getElementById('gmBody');B.innerHTML=`<div class="sj">
<div class="sj-t"><span><img src="img/coin.png"> 128 tokens</span><span>🍫 45 cacao</span><span>🎁 Regalo del día</span></div>
<h3>Juegos</h3>
<div class="sj-big" style="background-image:url('img/ruta/portada.webp')"><b class="n">Colmillín: Ruta Catracha</b><small>Una aventura por Honduras · ★ 6</small><div class="row"><span class="pl">▶ Jugar</span></div></div>
<div class="sj-g">${card('Vuelo de Colmillín','Récord 32 · Nivel 4','#2f9a4a','img/d_copan.jpg','🦜')}${card('Atrapa la baleada','Récord 50 · Nivel 3','#c96a00','img/pet/f_baleada.webp','')}${card('Memoria catracha','Récord 90 · Nivel 2','#2f7fd1','img/d_roatan.jpg','🃏')}${card('Trivia Honduras','Récord 60 · Nivel 5','#cb194e','img/d_yojoa.jpg','❓')}</div>
<h3>Hoy</h3>
<div class="sj-r"><i>🎯</i><span><b>Desafío del día</b>Atrapa la baleada: haz 50 puntos</span><em>+5</em></div>
<div class="sj-r"><i>🎡</i><span><b>Ruleta diaria</b>Un giro gratis</span><em>Girar</em></div>
<h3>Con tokens</h3>
<div class="sj-r"><i>🦜</i><span><b>¡Cruzá, Colmillín!</b>Cruza Honduras y guarda a tiempo</span><em>Jugar</em></div>
<div class="sj-r"><i>🏆</i><span><b>Ranking</b>Los mejores de cada juego</span><em>Ver</em></div></div>`;B.scrollTop=0});
await p.waitForTimeout(1500);await p.screenshot({path:'n0.png'});await p.evaluate(()=>{document.getElementById('gmBody').scrollTop=9999});await p.waitForTimeout(600);await p.screenshot({path:'n1.png'});
await b.close()})()
