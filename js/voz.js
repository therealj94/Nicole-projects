/* Honduras Secreta · conversación de voz con Colmillín (agente de ElevenLabs), compartida por el chat y Mi Colmillín.
   Un toque = micrófono + conversación. Reglas para que funcione en Android Chrome y iPhone Safari (también instalada):
   - getUserMedia y el desbloqueo del audio se piden en el MISMO toque, antes de cualquier espera.
   - La pista del micrófono propia se mantiene abierta mientras dura la conversación: en iPhone, cerrarla o perder la
     captura deja suspendidos los AudioContext del SDK y al agente no le llega audio.
   - Solo websocket: WebRTC nunca llegó a conectar en los registros y dejaba sesiones fantasma de 0 s.
   - Si no llega audio en 8 s de escucha, avisa y ofrece escribir. Si se cae, reconecta (hasta 3 veces). */
(function(){
const HS=()=>window.HS||{};
const EN=()=>HS().LANG==='en';
const T=(es,en)=>EN()?en:es;
const UA=navigator.userAgent||'';
const IOS=/iPad|iPhone|iPod/.test(UA)||(/Mac/.test(UA)&&'ontouchend' in document);
const ANDROID=/android/i.test(UA);
const STANDALONE=()=>{try{return matchMedia('(display-mode: standalone)').matches||navigator.standalone===true}catch(e){return false}};
let UC=null,cur=null;const LOG=[];const lg=(k,i)=>{LOG.push([Date.now(),k,i&&(i.why||i.err||i.reason)||''].join(' '));if(LOG.length>40)LOG.shift()};
function unlock(){try{const C=window.AudioContext||window.webkitAudioContext;if(!C)return;if(!UC)UC=new C();if(UC.state!=='running')UC.resume().catch(()=>{});
 const b=UC.createBuffer(1,1,22050),s=UC.createBufferSource();s.buffer=b;s.connect(UC.destination);s.start(0)}catch(e){}}
/* pasos para activar el micrófono según el teléfono */
function help(){const en=EN(),sa=STANDALONE();
 if(IOS)return en?(sa?['Open the iPhone <b>Settings</b> app','Go to <b>Apps → Safari → Microphone</b> (or <b>Safari → Microphone</b>)','Choose <b>Allow</b> (or Ask) and come back to the app']:['Tap <b>aA</b> next to the address','<b>Website Settings → Microphone</b>','Choose <b>Allow</b> and tap 🎙️ again'])
  :(sa?['Abre <b>Ajustes</b> del iPhone','Ve a <b>Apps → Safari → Micrófono</b> (o <b>Safari → Micrófono</b>)','Elige <b>Permitir</b> (o Preguntar) y vuelve a la app']:['Toca <b>aA</b> junto a la dirección','<b>Configuración del sitio web → Micrófono</b>','Elige <b>Permitir</b> y vuelve a tocar 🎙️']);
 if(ANDROID)return en?(sa?['Long-press the app icon → <b>App info</b> (or Settings → Apps → Chrome)','<b>Permissions → Microphone</b>','Choose <b>Allow</b> and come back']:['Tap the <b>lock / settings icon</b> next to the address','<b>Permissions → Microphone</b>','Turn it <b>on</b> and tap 🎙️ again'])
  :(sa?['Mantén presionado el ícono de la app → <b>Información de la app</b> (o Ajustes → Apps → Chrome)','<b>Permisos → Micrófono</b>','Elige <b>Permitir</b> y vuelve']:['Toca el <b>candado o ícono de ajustes</b> junto a la dirección','<b>Permisos → Micrófono</b>','Actívalo y vuelve a tocar 🎙️']);
 return en?['Click the <b>lock icon</b> next to the address','Allow the <b>Microphone</b>','Tap 🎙️ again']:['Toca el <b>candado</b> junto a la dirección','Permite el <b>Micrófono</b>','Vuelve a tocar 🎙️']}
function helpHtml(){return `<ol class="vz-help">${help().map(x=>`<li>${x}</li>`).join('')}</ol>`}
const wait=(p,ms)=>Promise.race([p,new Promise((_,ko)=>setTimeout(()=>ko(Object.assign(new Error('timeout'),{name:'TimeoutError'})),ms))]);
/* o: {firstMessage, onMessage(m), onState(state,info), onLevel(input,output), context(conv)}
   estados: connecting, listening, thinking, speaking, noaudio, reconnecting, denied, nomic, error, ended */
function start(o){
 if(cur){const c=cur;c.end();return null}
 unlock();
 const md=navigator.mediaDevices;
 const gum=md&&md.getUserMedia?md.getUserMedia({audio:{echoCancellation:true,noiseSuppression:true,autoGainControl:true}}):Promise.reject(Object.assign(new Error('no media'),{name:'NotSupportedError'}));
 try{HS().loadAI&&HS().loadAI().catch(()=>{})}catch(e){}
 const s={active:true,conv:null,pre:null,mode:'',tries:0,heard:false,listenMs:0,warned:false,t:0,ended:false};
 const st=(k,i)=>{lg(k,i);try{o.onState&&o.onState(k,i||{})}catch(e){}};
 s.state=st;
 s.stopPre=()=>{try{s.pre&&s.pre.getTracks().forEach(t=>t.stop())}catch(e){}s.pre=null};
 s.setMode=m=>{if(s.mode===m)return;s.mode=m;if(m==='listening'&&s.warned&&!s.heard)st('noaudio');else st(m)};
 s.end=async(why)=>{if(s.ended)return;if(window.HSVOZ_DEBUG)lg('end-call',{err:new Error().stack.slice(0,400)});s.ended=true;s.active=false;clearInterval(s.t);const c=s.conv;s.conv=null;try{c&&await c.endSession()}catch(e){}s.stopPre();if(cur===s)cur=null;st('ended',{why:why||'user'})};
 s.fail=(k,i)=>{if(s.ended)return;s.ended=true;s.active=false;clearInterval(s.t);const c=s.conv;s.conv=null;try{c&&c.endSession()}catch(e){}s.stopPre();if(cur===s)cur=null;st(k,i)};
 cur=s;st('connecting');
 (async()=>{
  try{s.pre=await gum}catch(e){const n=String((e&&e.name)||'')+' '+String((e&&e.message)||'');
   const denied=/NotAllowed|Permission|Security|denied/i.test(n);s.fail(denied?'denied':'nomic',{help:helpHtml(),err:n});return}
  if(!s.active){s.stopPre();return}
  /* si el sistema corta el micrófono (llamada, otra app), lo avisamos */
  try{s.pre.getAudioTracks().forEach(t=>{t.onended=()=>{if(s.active)st('noaudio',{ended:true})}})}catch(e){}
  try{UC&&UC.state!=='running'&&UC.resume().catch(()=>{})}catch(e){}
  connect(s,o,false)})();
 return s}
async function connect(s,o,again){
 try{await wait(HS().loadAI(),15000);const {Conversation}=window.ElevenLabsClient;
  const en=EN(),first=again?(en?"I'm back! What were you saying?":'¡Ya volví! ¿Qué me decías?'):o.firstMessage;
  const opts={agentId:HS().AGENT,connectionType:'websocket',
   overrides:{agent:Object.assign(en?{language:'en'}:{},first?{firstMessage:first}:{})},
   onMessage:m=>{const w=m&&(m.source||m.role);if(w==='user'||w==='human'){const real=/[a-zA-Z0-9\u00c0-\u024f]/.test(String(m.message||''));if(!real)return;s.heard=true;if(s.mode!=='speaking')s.setMode('thinking')}try{o.onMessage&&o.onMessage(m)}catch(e){}},
   onModeChange:({mode})=>{s.setMode(mode==='speaking'?'speaking':'listening')},
   /* el texto de la burbuja avanza con el audio que de verdad está sonando */
   onAudioAlignmentPlayback:a=>{try{o.onAlign&&o.onAlign(a&&(a.alignment||a))}catch(e){}},
   onInterruption:()=>{s.cuts=(s.cuts||0)+1;lg('interruption',{});try{o.onCut&&o.onCut()}catch(e){}},
   onDisconnect:d=>{if(s.conv&&s.conv!==conv&&conv)return;onDisc(s,o,d)},
   onError:(m,x)=>{s.lastErr=m;lg('sdkerror',{err:String(m&&m.message||m).slice(0,160)+' '+JSON.stringify(x||'').slice(0,200)})}};
  var conv=await wait(Conversation.startSession(opts),20000);
  if(!s.active){try{conv.endSession()}catch(e){}return}
  s.conv=conv;s.since=Date.now();
  try{o.context&&o.context(conv)}catch(e){}
  if(!s.mode||s.mode==='connecting'||s.mode==='reconnecting')s.setMode('listening');else s.state(s.mode);
  watch(s,o)}
 catch(e){if(!s.active)return;if(s.tries<2){s.tries++;s.state('reconnecting',{n:s.tries});setTimeout(()=>{if(s.active)connect(s,o,again)},1200*s.tries);return}
  s.fail('error',{err:String(e&&e.message||e)})}}
function onDisc(s,o,d){lg('disconnect',{reason:JSON.stringify(d||{}).slice(0,160)});clearInterval(s.t);const r=d&&d.reason;s.conv=null;
 if(!s.active||s.ended)return;
 if(r==='agent'){s.end('agent');return}
 /* caída inesperada: reconectar sin volver a pedir el micrófono */
 if(s.tries<3){s.tries++;s.mode='reconnecting';s.state('reconnecting',{n:s.tries});setTimeout(()=>{if(s.active&&!s.conv)connect(s,o,true)},900*s.tries);return}
 s.fail('error',{err:'disconnect'})}
function watch(s,o){clearInterval(s.t);let last=Date.now();
 s.t=setInterval(()=>{const c=s.conv;if(!c||!s.active)return;let vi=0,vo=0;try{vi=c.getInputVolume()}catch(e){}try{vo=c.getOutputVolume()}catch(e){}
  const n=Date.now(),dt=n-last;last=n;
  if(vi>.012)s.heard=true;
  if(s.mode==='listening'&&!s.heard){s.listenMs+=dt;if(s.listenMs>=8000&&!s.warned){s.warned=true;s.state('noaudio',{})}}
  if(s.heard&&s.warned){s.warned=false;s.listenMs=0;s.state(s.mode||'listening')}
  /* tras 20 s estable, la reconexión vuelve a tener sus 3 intentos */
  if(s.tries&&s.since&&n-s.since>20000)s.tries=0;
  try{o.onLevel&&o.onLevel(vi,vo,s.mode)}catch(e){}},100)}
async function micDenied(){try{if(!navigator.permissions)return false;const p=await navigator.permissions.query({name:'microphone'});return p.state==='denied'}catch(e){return false}}
window.HSVoz={log:LOG,start,get active(){return cur},end:()=>cur&&cur.end(),help:helpHtml,micDenied,unlock,T};
})();
