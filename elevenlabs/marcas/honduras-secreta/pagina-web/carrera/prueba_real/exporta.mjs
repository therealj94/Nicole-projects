/* node exporta.mjs 4 mercado|cafetal|selva|playa|calle → ../circuitos/<lugar>.json: circuito entero de 800 m, mismo formato.
   node exporta.mjs [cada=4] → tramo.json: recorrido de cámara, bordes y alturas del tramo común (juego y fotos). Si existe piezas.json, lo incluye */
import fs from 'fs';import {Pista,CIRC} from '../../borrador/js/carrera-pistas.js';
const cada=+process.argv[2]||4,LU=process.argv[3],L=LU?800:200,P=LU?new Pista(1,{lugar:'gira',orden:[LU]}):new Pista(1,{lugar:'prueba'});P.asegura(3*L);const n=v=>+v.toFixed(4),o={},G=180/Math.PI;
const pt=(s,x,h=0)=>{P.punto(s,x,o);return[n(o.x),n(o.y+h),n(o.z)]};
const H=3.4,PIT=-14,FV=80,W=1024,A=1216,hf=2*Math.atan(Math.tan(FV/2/G)*W/A)*G;
const cam=[];for(let s=0;s<L;s+=cada){const p=pt(s,0,H),a=P.rumbo(s+10),y=-a,b=PIT/G,[sy,cy,sx,cx]=[Math.sin(y/2),Math.cos(y/2),Math.sin(b/2),Math.cos(b/2)];cam.push({i:cam.length,s,pos:p,rumbo:n(a*G),cabeceo:PIT,quat:[n(cy*sx),n(sy*cx),n(-sy*sx),n(cy*cx)]})}
const eje=[],ancho=[],per=[],izq=[],der=[],rum=[];for(let s=0;s<=L+120;s++){const w=P.ancho(s)/2;eje.push(pt(s,0));ancho.push(n(w*2));per.push(n(Math.atan(P.peralte(s))*G));izq.push(pt(s,-w));der.push(pt(s,w));rum.push(n(P.rumbo(s)*G))}
const r=P.rampas[0],TT=LU?{tunel:{tramos:[[0,24],[760,800]],alto:6.5,nota:'el MISMO túnel en los cinco lugares (misma forma, textura y luz): ahí se empalma un lugar con otro y cambia la hora. En 760-800 lo que se ve al fondo es más túnel, sin mostrar qué lugar sigue; en 0-24 se ve la salida hacia este lugar'},cosas_del_juego:CIRC[LU].c,cosas_nota:'cajas, rampas, lodo y estorbos los pone el juego: NO van en las fotos. Sirven solo para saber dónde no conviene tapar'}:{},f=P.punto(L,0,{});let piezas=[];try{piezas=JSON.parse(fs.readFileSync(new URL('piezas.json',import.meta.url)))}catch(e){}
fs.writeFileSync(new URL(LU?`../circuitos/${LU}.json`:'tramo.json',import.meta.url),JSON.stringify({v:1,lugar:LU||'prueba',...TT,largo:L,paso_eje:1,
 ejes:'metros, three.js: Y arriba, recorrido hacia -Z, X a la derecha. rumbo en grados, + gira a la derecha. eje, ancho, izq, der, peralte y rumbo traen 120 m de más: los últimos 120 ya son la repetición',
 repite:{nota:'La escena completa se repite cada vuelta con este giro y traslado (en el tramo de prueba, 8 copias cierran un anillo). Lo que se ve más allá del final es el comienzo del tramo, o habrá salto al dar la vuelta.',rumbo:n(f.a*G),traslada:[n(f.x),n(f.y),n(f.z)]},
 eje,ancho,izq,der,peralte:per,peralte_nota:'grados de inclinación lateral; negativo = baja hacia la derecha (curva derecha, borde de afuera alto). izq y der ya lo traen',rumbo:rum,
 rampas:LU?[]:[{s:r.s,largo:r.L,alto:r.h,ancho:r.an,x:n(r.x),perfil:'alto*((s-s0)/largo)^1.3; termina cortada; elevada con patas, se ve piso a los lados; el juego la dibuja aparte'}],piezas,
 borde:{tablon_ancho:.75,tablon_alto:.95,nota:'tablón de madera por fuera de izq y der. Entre izq y der no hay nada sólido salvo la rampa. Mercadería desde 1.2 m por fuera'},
 camara:{alto:H,atras:6.2,cabeceo:PIT,fov_vertical:60,aspecto:.5,nota:'lo que ve el juego en teléfono parado; sigue la mitad del lateral (hasta 3.5 m) y se inclina en peraltes: eso lo hago yo girando la foto'},
 foto:{cada,n:cam.length,w:W,h:A,fov_vertical:FV,fov_horizontal:n(hf)},camaras:cam}));
console.log(cam.length,'cámaras, fov h',hf.toFixed(1),f);
