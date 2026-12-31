/* ↩️ «Atrás» del teléfono (botón o gesto) para toda la app: cierra solo lo último que se abrió; en las secciones sigue siendo el de siempre.
   Mientras haya algo abierto hay entradas de reserva en el historial (se ponen dentro del toque: el teléfono salta las que se agregan solas)
   y al cerrar con la X se quitan, para no dejar un «atrás» de más. Cada entrada guarda su número (hsA) y la de abajo una marca (hsB). */
(()=>{if(window.HSAtras)return;
const RES=6,$=s=>document.querySelector(s),st=()=>history.state||{},K=()=>st().hsA||0,cl=(s,b)=>{const e=$(s),x=b?e.querySelector(b):e;x&&x.click()};
/* lo que se puede abrir y cómo se cierra; si hay varias, primero la que se ve encima */
const CAPAS=[['#fiFeliz.on',()=>HSFiesta.cierra()],['.hr:not(.sale)',()=>HSRank.close()],['.bo-cel.on',()=>cl('.bo-cel.on','[data-ok]')],['.lv-up.on',()=>cl('.lv-up.on','[data-ok]')],['#tour.on:not(.out)',()=>HSTour.end()],
 ['#ccSheet.on',()=>HSCacao._.sheet(false)],['#ccRoot.on',()=>{const c=HSCruza.cz;c?c.back():HSCacao.close()}],['#gmRoot.on',()=>HSGames.back()],
 ['#lvRoot.on',()=>$('#lvModal.on')?cl('#lvModal.on'):HSLvl.close()],['.bo-sheet.on',()=>cl('.bo-sheet.on')],['#boFotos.on',()=>HSBol.closeFotos()],
 ['#pet.on',()=>HSPet.atras()],['.sheet.on',()=>HS.closeAll()],['#intro[data-otra],#intro.playing',()=>window.HS_finIntro()]],TODAS=CAPAS.map(c=>c[0]).join(',');
const algo=()=>!!$(TODAS);
function arriba(){let m=null;for(const [s,f] of CAPAS)for(const e of document.querySelectorAll(s)){const z=+getComputedStyle(e).zIndex||0;if(!m||z>m.z||z===m.z&&m.e.compareDocumentPosition(e)&4)m={e,z,f}}return m}
/* quien cambie la dirección no borra las marcas */
const rep=history.replaceState.bind(history);history.replaceState=(s,t,u)=>{const a=st(),n=Object.assign({},s);if(a.hsA)n.hsA=a.hsA;if(a.hsB)n.hsB=1;return u==null?rep(n,t):rep(n,t,u)};
let ult=K(),ida=null,iT=0,traga=0;const DEAPP=/^#(juegos|fotos|cruza|colmillin|invitar|niveles|premios)$/;
const limpia=()=>{if(!algo()&&DEAPP.test(location.hash))try{history.replaceState(history.state,'',location.pathname+location.search)}catch(e){}};
const va=(n,f)=>{const fin=()=>{if(ida!==fin)return;clearTimeout(iT);ida=null;ult=K();f&&f();ult=K()};ida=fin;iT=setTimeout(fin,1200);try{history.go(-n)}catch(e){fin()}};
/* pone las reservas que falten / las quita si ya no hay nada abierto */
function pon(){if(ida||!algo())return;try{let k=K();if(!k)rep(Object.assign({},history.state,{hsB:1}),'');while(k<RES)history.pushState({hsA:++k},'');ult=K()}catch(e){}}
function quita(){if(ida||algo())return;const k=K();if(k)va(k,limpia);else limpia()}
addEventListener('popstate',e=>{const k=K(),a=ult;ult=k;
 if(ida){e.stopImmediatePropagation();traga=performance.now();ida();return}
 /* se cambió de sección con algo recién cerrado: la sección queda justo encima de la anterior, sin reservas en medio */
 if(a&&!k&&!st().hsB){const h=location.hash;setTimeout(()=>va(a+1,()=>{if((location.hash||'#turismo')!==(h||'#turismo')){rep(Object.assign({},history.state,{hsB:1}),'');history.pushState(null,'',h||location.pathname+location.search)}}),0);return}
 if(a&&k<a){e.stopImmediatePropagation();traga=performance.now();const m=arriba();if(m)try{m.f()}catch(x){console.warn(x)}setTimeout(quita,m?320:0)}});
addEventListener('hashchange',e=>{if(performance.now()-traga<400||ida)e.stopImmediatePropagation()});
addEventListener('pointerdown',pon,{passive:true,capture:true});
addEventListener('click',()=>{setTimeout(pon,0);setTimeout(pon,120)},true);
/* lo que se abre o se cierra más tarde (al llegar datos, con la X, con la tecla Escape) */
setInterval(()=>{if(document.hidden||ida)return;if(algo()){if(!K())pon()}else quita()},350);
/* lo que se abre solo (recorrido, cuenta, boleto, nivel) queda cubierto en el mismo instante */
const mira=()=>{pon();requestAnimationFrame(()=>requestAnimationFrame(pon))},ob=()=>new MutationObserver(mira).observe(document.body,{attributes:true,attributeFilter:['class'],childList:true});document.body?ob():addEventListener('DOMContentLoaded',ob);
window.HSAtras={pon,quita,get _(){return{k:K(),algo:algo(),ida:!!ida}}};
})();
