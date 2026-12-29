/* Honduras Secreta · «Colmillín: Ruta Catracha» · personaje como secuencia fotorrealista vista desde atrás (en vez de modelo 3D).
   Se mete en la misma escena que el modelo: la profundidad del video lo tapa, y la sombra, el reflejo y la luz salen del lugar.
   Datos: img/ruta/personaje/<id>.json
   {hojas:["x.webp"], cols, filas, alto (metros que mide la celda), pie:[u,v] punto que toca el suelo (0-1 desde arriba a la izquierda),
    estados:{gira:{angulos:[-30,-15,0,15,30], cuadros:[[celdas del ángulo 1],[...]], fps}, salta:{cuadros:[...],fps,una:1}, vuela, golpe, festeja, susto}}
   celda = número corrido entre todas las hojas, de izquierda a derecha y de arriba abajo. Ángulo negativo = gira a la izquierda. */
const DE={surf_idle:'gira',surf_left:'gira',surf_right:'gira',idle:'gira',crouch:'gira',land:'gira',climb_board:'gira',manejar:'gira',derrape_izq:'gira',derrape_der:'gira',planea:'salta',jump:'salta',take_off:'salta',salto:'salta',glide:'vuela',fly:'vuela',bank_left:'vuela',bank_right:'vuela',dive:'vuela',fall_water:'golpe',choque:'golpe',win:'festeja',festeja:'festeja',susto:'susto',despega:'despega',look_back:'susto'},GIRA={gira:1,vuela:1};
export async function creaHeroe(T3,url,v,R){
 const d=await fetch(url+'?v='+v).then(r=>r.ok?r.json():Promise.reject(new Error('personaje')));const base=url.replace(/[^/]*$/,''),L=new T3.TextureLoader();
 /* cada hoja ocupa ~16 MB en la tarjeta: solo están las de los estados que usa el tramo */
 const tx=d.hojas.map(()=>null),pd={};let vivo=true;const trae=h=>tx[h]?Promise.resolve():pd[h]||(pd[h]=L.loadAsync(base+d.hojas[h]+'?v='+v).then(t=>{delete pd[h];if(!vivo){t.dispose();return}t.colorSpace=T3.SRGBColorSpace;t.generateMipmaps=false;t.minFilter=t.magFilter=T3.LinearFilter;tx[h]=t;R&&R.initTexture(t)}).catch(e=>{delete pd[h];throw e}));
 const POR=d.cols*d.filas,hs=k=>[...new Set((d.estados[k]||d.estados.gira).cuadros.flat().map(c=>Math.floor(c/POR)))],hay=k=>hs(k).every(h=>tx[h]);let quiero=['gira'];
 await Promise.all(hs('gira').map(trae));
 const im=tx[hs('gira')[0]].image,an=(im.width/d.cols)/(im.height/d.filas),H=d.alto,W=H*an,p=d.pie||[.5,.95],por=d.cols*d.filas,g=new T3.PlaneGeometry(W,H).translate((.5-p[0])*W,(p[1]-.5)*H,0);
 const t0=tx[hs('gira')[0]],mk=k=>{const u={a:{value:t0},b:{value:t0},bor:{value:new T3.Color(0,0,0)},px:{value:new T3.Vector2(5/im.width,5/im.height)},A:{value:new T3.Vector4()},B:{value:new T3.Vector4()},m:{value:0},op:{value:1},luz:{value:new T3.Color(1,1,1)}};
  return new T3.ShaderMaterial({uniforms:u,side:T3.DoubleSide,transparent:false,vertexShader:'varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  /* color premultiplicado; lo casi transparente no escribe profundidad */fragmentShader:'precision highp float;varying vec2 u;uniform sampler2D a,b;uniform vec4 A,B;uniform float m,op;uniform vec3 luz,bor;uniform vec2 px;void main(){vec4 p=texture2D(a,A.xy+u*A.zw),q=texture2D(b,B.xy+u*B.zw);p.rgb*=p.a;q.rgb*=q.a;vec4 c=mix(p,q,m);if(c.a*op<.04)discard;/* borde de luz por arriba y a los lados */float al=min(texture2D(a,A.xy+u*A.zw+vec2(0.,px.y)).a,min(texture2D(a,A.xy+u*A.zw+vec2(px.x,px.y*.4)).a,texture2D(a,A.xy+u*A.zw+vec2(-px.x,px.y*.4)).a));float r=clamp(p.a-al,0.,1.)*(1.-m*.5);gl_FragColor=vec4(c.rgb*luz+bor*r*c.a+c.rgb*bor*.22,c.a)*op;}'})};
 const mt=mk(),o=new T3.Mesh(g,mt);o.frustumCulled=false;const U=mt.uniforms;
 const e_=.6/(im.width/d.cols),pon=(t,q,c)=>{const h=Math.floor(c/por),i=c%por,x=i%d.cols,y=Math.floor(i/d.cols);if(!tx[h])return;U[t].value=tx[h];U[q].value.set((x+e_)/d.cols,1-(y+1-e_)/d.filas,(1-2*e_)/d.cols,(1-2*e_)/d.filas)};
 let es='gira',te=0,ang=0,ant=null,mz=1;const E=k=>d.estados[k]&&hay(k)?d.estados[k]:d.estados.gira;
 /* cuadros vecinos y cuánto de cada uno */
 const cual=(k)=>{const q=E(k);if(q.angulos){const A=q.angulos,x=Math.max(A[0],Math.min(A[A.length-1],ang));let i=0;while(i<A.length-2&&x>A[i+1])i++;const f=(x-A[i])/(A[i+1]-A[i]||1),C=j=>{const c=[].concat(q.cuadros[j]);return c[Math.floor(te*(q.fps||10))%c.length]};return [C(i),C(Math.min(A.length-1,i+1)),f]}const C=q.cuadros,x=te*(q.fps||12),n=C.length,i=q.una?Math.min(n-1,Math.floor(x)):Math.floor(x)%n;return [C[i],C[q.una?Math.min(n-1,i+1):(i+1)%n],x-Math.floor(x)]};
 return {o,d,
  /* estados que se van a usar: baja sus hojas y suelta las demás */
  usa(K){quiero=['gira',...K];const H=new Set(quiero.filter(k=>d.estados[k]).flatMap(hs));H.forEach(h=>trae(h).catch(()=>{}));tx.forEach((t,h)=>{if(t&&!H.has(h)&&t!==U.a.value&&t!==U.b.value){t.dispose();tx[h]=null}})},
  anim(n){const k=DE[n]||'gira';if(d.estados[k]&&!hay(k))hs(k).forEach(h=>trae(h).catch(()=>{}));if(k===es||!d.estados[k]&&E(k)===E(es))return;ant=cual(es);ant=ant[2]<.5?ant[0]:ant[1];es=k;te=0;mz=0},
  /* giro en radianes (inclinación del modelo); la mezcla se aprieta para que no se vea doble */
  dibuja(dt,giro,luz,bor){bor&&U.bor.value.copy(bor);te+=dt;ang+=(-giro*57.3*(d.fuerza||1)-ang)*(1-Math.exp(-dt*12));let [a,b,f]=cual(es);if(GIRA[es]||E(es).angulos)f=Math.max(0,Math.min(1,(f-.3)/.4));f=f*f*(3-2*f);if(mz<1&&ant!=null){mz=Math.min(1,mz+dt/.12);b=f<.5?a:b;a=ant;f=mz}pon('a','A',a);pon('b','B',b);U.m.value=f;U.luz.value.copy(luz)},
  set op(v){U.op.value=v},get mem(){return tx.filter(Boolean).length},
  suelta(){vivo=false;tx.forEach(t=>t&&t.dispose());g.dispose();mt.dispose()}}}
