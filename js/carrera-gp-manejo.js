/* Honduras Secreta · prueba de manejo (oculta, manejo.html): el mototaxi 3D solo, por la plaza, el mercado y el cafetal, con el dedo.
   Da la vuelta al llegar al puente. Sin rivales, objetos, récord ni premios. Al terminar, Copiar da los números del teléfono. */
export function armaManejo(Gran,{T,ls}){
 const FIN=533,INI=6;
 return class Manejo extends Gran{
  constructor(){super();/* de voces, solo Doña Mina; de música, la de estos lugares */this.S.L=this.S.L.then(()=>{const{S,Vz}=this.S;for(const k in Vz)if(!/^mina_|^derrape_(salta|gira|solta)/.test(k))delete Vz[k];for(const k in S)if(/_(selva|playa|puente|cascada|tablas|mar|tunel|final)(_|$)|^motor_(?!mototaxi)|podio|record|abej|mango/.test(k))delete S[k]})}
  /* solo baja completo lo que se maneja */get solo(){return'mer pan caf adoN losN tie tieN gra graN'.split(' ')}
  demo(){super.demo();const y=this.J.yo;this.J.C=[y];this.J.V=[y]}
  menu(){super.menu();this.hoja(`<h1>${T('Prueba de manejo','Driving test')}</h1><p>${T('Manejá el mototaxi con el dedo por la plaza, el mercado y el cafetal. Mantené SALTAR y girá para derrapar; soltá y sale el turbo.','Drive the mototaxi with your finger through the plaza, the market and the coffee hills. Hold HOP and steer to drift; let go for a boost.')}</p><p>${T('Después tocá <b>Copiar</b> y mandanos los números.','Then tap <b>Copy</b> and send us the numbers.')}</p><button type="button" class="kr-b" data-a="corre">${T('Manejar','Drive')}</button><button type="button" class="kr-l" data-a="son">${this.S.on?T('Quitar sonido','Mute'):T('Poner sonido','Sound on')}</button><button type="button" class="kr-l" data-g="lado">${this.ladoT}</button>`)}
  carrera(n){super.carrera(n);const J=this.J,y=J.yo;J.C=[y];J.V=[y];J.meta=1e9;J.P.cosas=J.P.cosas.filter(o=>o.k!=='caja');this.intro={t:99};this.e.hud.classList.add('gm');this.vu=0;this.x0=this.h.querySelector('.gm-v');if(!this.x0){const v=this.x0=document.createElement('div');v.className='gm-v';this.h.appendChild(v)}this.x0.style.opacity=0;this.mu={t:0,g:0,f:0,l:0,s:0}}
  paso(dt){if(this.fase==='juego'&&this.J.fase==='corre'){const y=this.J.yo,u=this.mu,a=Math.abs(this.en.x);u.t+=dt;if(a>.15)u.g+=dt;if(a>.74)u.f+=dt;const l=Math.sign(this.en.x)*(a>.3);if(l&&u.s&&l!==u.s)u.l++;if(l)u.s=l;
    if(y.s>FIN-26)this.x0.style.opacity=Math.min(1,(y.s-FIN+26)/22);if(y.s>=FIN){const d=INI-y.s;y.s+=d;y.s_=y.s;y.us=y.s;y.x=y.x_=0;y.vd=y.vx=0;y.dr=0;y.air=0;y.vy=0;y.y=y.y_=this.J.P.suelo(y.s,0);this.J.P.reponer?.();for(const o of this.J.P.cosas)if(o.t!=null)o.t=null;const M=this.M;M.cy=M.cl=M.cp=M.cY=null;this.vu++;this.ab=.5}if(this.ab>0&&y.s<100){this.ab-=dt;this.x0.style.opacity=Math.max(0,this.ab/.5)}}
   super.paso(dt)}
  sale(){location.href='./'}
  informe(){const u=this.mu||{t:0,g:0,f:0,l:0};return super.informe().replace(/^Gran Premio.*/,`Prueba de manejo 1 · ${this.vu||0} vueltas · ${u.t.toFixed(0)} s manejando · girando ${u.g.toFixed(0)} s, a fondo ${u.f.toFixed(0)} s, ${u.l} cambios de lado`)}
  diag(){super.diag();const t=this.informe().split('\n');if(this.dm)this.dg.firstChild.textContent=(t[4]||'').replace(/ · js.*/,'')}
 }}
