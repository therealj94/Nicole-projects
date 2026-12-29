/* Honduras Secreta · «Colmillín: Ruta Catracha» · personaje como secuencia fotorrealista vista desde atrás (en vez de modelo 3D).
   Se mete en la misma escena que el modelo: la profundidad del video lo tapa, y la sombra, el reflejo y la luz salen del lugar.
   Datos: img/ruta/personaje/<id>.json
   {hojas:["x.webp"], cols, filas, alto (metros que mide la celda), pie:[u,v] punto que toca el suelo (0-1 desde arriba a la izquierda),
    estados:{gira:{angulos:[-30,-15,0,15,30], cuadros:[[celdas del ángulo 1],[...]], fps}, salta:{cuadros:[...],fps,una:1}, vuela, golpe, festeja, susto}}
   celda = número corrido entre todas las hojas, de izquierda a derecha y de arriba abajo. Ángulo negativo = gira a la izquierda. */
const DE={surf_idle:'gira',surf_left:'gira',surf_right:'gira',idle:'gira',crouch:'gira',land:'gira',climb_board:'gira',manejar:'gira',jump:'salta',take_off:'salta',salto:'salta',glide:'vuela',fly:'vuela',bank_left:'vuela',bank_right:'vuela',dive:'vuela',fall_water:'golpe',choque:'golpe',win:'festeja',festeja:'festeja',susto:'susto',look_back:'susto'},GIRA={gira:1,vuela:1};
export async function creaHeroe(T3,url,v){
 const d=await fetch(url+'?v='+v).then(r=>r.ok?r.json():Promise.reject(new Error('personaje')));const base=url.replace(/[^/]*$/,''),L=new T3.TextureLoader();
 const tx=await Promise.all(d.hojas.map(h=>L.loadAsync(base+h+'?v='+v).then(t=>{t.colorSpace=T3.SRGBColorSpace;t.generateMipmaps=false;t.minFilter=t.magFilter=T3.LinearFilter;return t})));
 const im=tx[0].image,an=(im.width/d.cols)/(im.height/d.filas),H=d.alto,W=H*an,p=d.pie||[.5,.95],por=d.cols*d.filas,g=new T3.PlaneGeometry(W,H).translate((.5-p[0])*W,(p[1]-.5)*H,0);
 const mk=k=>{const u={a:{value:tx[0]},b:{value:tx[0]},A:{value:new T3.Vector4()},B:{value:new T3.Vector4()},m:{value:0},luz:{value:new T3.Color(1,1,1)}};
  return new T3.ShaderMaterial({uniforms:u,side:T3.DoubleSide,transparent:false,vertexShader:'varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  /* color premultiplicado; lo casi transparente no escribe profundidad */fragmentShader:'precision highp float;varying vec2 u;uniform sampler2D a,b;uniform vec4 A,B;uniform float m;uniform vec3 luz;void main(){vec4 p=texture2D(a,A.xy+u*A.zw),q=texture2D(b,B.xy+u*B.zw);p.rgb*=p.a;q.rgb*=q.a;vec4 c=mix(p,q,m);if(c.a<.04)discard;gl_FragColor=vec4(c.rgb*luz,c.a);}'})};
 const mt=mk(),o=new T3.Mesh(g,mt);o.frustumCulled=false;const U=mt.uniforms;
 const e_=.6/(im.width/d.cols),pon=(t,q,c)=>{const h=Math.floor(c/por),i=c%por,x=i%d.cols,y=Math.floor(i/d.cols);U[t].value=tx[Math.min(h,tx.length-1)];U[q].value.set((x+e_)/d.cols,1-(y+1-e_)/d.filas,(1-2*e_)/d.cols,(1-2*e_)/d.filas)};
 let es='gira',te=0,ang=0,ant=null,mz=1;const E=k=>d.estados[k]||d.estados.gira;
 /* cuadros vecinos y cuánto de cada uno */
 const cual=(k)=>{const q=E(k);if(q.angulos){const A=q.angulos,x=Math.max(A[0],Math.min(A[A.length-1],ang));let i=0;while(i<A.length-2&&x>A[i+1])i++;const f=(x-A[i])/(A[i+1]-A[i]||1),C=j=>{const c=[].concat(q.cuadros[j]);return c[Math.floor(te*(q.fps||10))%c.length]};return [C(i),C(Math.min(A.length-1,i+1)),f]}const C=q.cuadros,x=te*(q.fps||12),n=C.length,i=q.una?Math.min(n-1,Math.floor(x)):Math.floor(x)%n;return [C[i],C[q.una?Math.min(n-1,i+1):(i+1)%n],x-Math.floor(x)]};
 return {o,d,
  anim(n){const k=DE[n]||'gira';if(k===es||!d.estados[k]&&E(k)===E(es))return;ant=cual(es);ant=ant[2]<.5?ant[0]:ant[1];es=k;te=0;mz=0},
  /* giro en radianes (inclinación del modelo); la mezcla se aprieta para que no se vea doble */
  dibuja(dt,giro,luz){te+=dt;ang+=(-giro*57.3*(d.fuerza||1)-ang)*(1-Math.exp(-dt*12));let [a,b,f]=cual(es);if(GIRA[es]||E(es).angulos)f=Math.max(0,Math.min(1,(f-.3)/.4));f=f*f*(3-2*f);if(mz<1&&ant!=null){mz=Math.min(1,mz+dt/.12);b=f<.5?a:b;a=ant;f=mz}pon('a','A',a);pon('b','B',b);U.m.value=f;U.luz.value.copy(luz)},
  suelta(){tx.forEach(t=>t.dispose());g.dispose();mt.dispose()}}}
