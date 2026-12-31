/* Honduras Secreta · Gran Premio Catracho (oculto) · lugar de Doña Mina, que da la salida con la bandera a cuadros.
   La figura 3D la entrega el equipo Modelos: {grupo, cuadro(q,dt)}; pies en y=0, mira hacia -z, metros.
   q = segundos respecto a la salida: -3,7 "en sus marcas", -1,75 "listos", 0 "¡fuera!", hasta +2 celebra. */
import {T3 as T} from './carrera-kit.js?v=11';
import {MARCAS,LISTOS} from './carrera-gp-logica.js?v=11';
const V3=T.Vector3,ss=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x)};
export const LUGAR={s:-5,x:-9.1};
export class Mina{
 constructor(v,fig){this.v=v;this.fig=fig;const f=v.f(LUGAR.s),p=v.P.punto(LUGAR.s,LUGAR.x,{}),g=this.g=fig.grupo;g.position.set(p.x,p.y,p.z);g.rotation.y=-f.h+Math.PI+.25;v.E.add(g)}
 cuadro(J,dt){const q=J.fase==='cuenta'?-J.cu:J.t,ve=q<6&&!J.fin;this.g.visible=ve;if(ve)this.fig.cuadro(Math.min(2,Math.max(-MARCAS,q)),dt)}
 /* "en sus marcas": primer plano de frente, con la cara y la bandera; vuelve atrás de quien juega antes de "¡fuera!" */
 toma(cam,J){if(J.fase!=='cuenta')return;const u=J.cu>MARCAS-1.25?1:ss(LISTOS+.1,MARCAS-1.25,J.cu);if(u<=0)return;const v=cam.aspect<1,a=.42-.12*(MARCAS-J.cu),d=v?3.5:3.1,o=this.g.position,r=this.g.rotation.y;/* su frente: -z girado con ella */const fx=-Math.sin(r+a),fz=-Math.cos(r+a),p=new V3(o.x+fx*d,o.y+1.22,o.z+fz*d),m=new T.Matrix4().lookAt(p,new V3(o.x-(v?0:fz*1.35),o.y+(v?.98:1.0),o.z+(v?0:fx*1.35)),new V3(0,1,0));cam.position.lerp(p,u);cam.quaternion.slerp(new T.Quaternion().setFromRotationMatrix(m),u)}
}
