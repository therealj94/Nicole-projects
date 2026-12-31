/* Honduras Secreta · Gran Premio Catracho (oculto) · lugar de Doña Mina, que da la salida con la bandera a cuadros.
   La figura 3D la entrega el equipo Modelos: {grupo, cuadro(q,dt)}; pies en y=0, mira hacia +z, metros.
   q = segundos respecto a la salida: -3,7 "en sus marcas", -1,75 "listos", 0 "¡fuera!", hasta +2 celebra. */
import {T3 as T} from './carrera-kit.js?v=10';
import {MARCAS,LISTOS} from './carrera-gp-logica.js?v=10';
const V3=T.Vector3,ss=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x)};
export const LUGAR={s:-5,x:-9.1};
export class Mina{
 constructor(v,fig){this.v=v;this.fig=fig;const f=v.f(LUGAR.s),p=v.P.punto(LUGAR.s,LUGAR.x,{}),g=this.g=fig.grupo;g.position.set(p.x,p.y,p.z);g.rotation.y=-f.h+.25;v.E.add(g)}
 cuadro(J,dt){const q=J.fase==='cuenta'?-J.cu:J.t,ve=q<6&&!J.fin;this.g.visible=ve;if(ve)this.fig.cuadro(Math.min(2,Math.max(-MARCAS,q)),dt)}
 /* la cuenta arranca cerca de ella y vuelve atrás de quien juega antes de "listos" */
 toma(cam,J){if(J.fase!=='cuenta')return;const w=1-ss(MARCAS-.85,LISTOS+.15,J.cu);if(w<=0)return;const p=this.v.P.punto(LUGAR.s-6.2,LUGAR.x+3.6,{}),o=this.g.position,m=new T.Matrix4().lookAt(new V3(p.x,p.y+1.6,p.z),new V3(o.x,o.y+1.35,o.z),new V3(0,1,0));cam.position.lerp(new V3(p.x,p.y+1.6,p.z),w);cam.quaternion.slerp(new T.Quaternion().setFromRotationMatrix(m),w)}
}
