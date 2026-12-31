// Abre una página de la prueba sin pantalla y guarda lo que devuelva. node corre.mjs pagina.html salida.png [ancho alto]
import http from 'http';import fs from 'fs';import path from 'path';import {createRequire} from 'module';
const {chromium}=createRequire('/opt/node-tools/node_modules/')('playwright');
export const RA=path.resolve(import.meta.dirname,'../..');const MI={'.html':'text/html','.js':'text/javascript','.mjs':'text/javascript','.json':'application/json','.webp':'image/webp','.png':'image/png','.jpg':'image/jpeg'};
export async function abre(pag,w,h){const s=http.createServer((q,r)=>{const f=path.join(RA,decodeURIComponent(q.url.split('?')[0]));fs.readFile(f,(e,d)=>{if(e){r.writeHead(404);r.end();return}r.writeHead(200,{'content-type':MI[path.extname(f)]||'application/octet-stream'});r.end(d)})}).listen(0);await new Promise(r=>s.on('listening',r));
 const n=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});const p=await n.newPage({viewport:{width:w,height:h}});p.on('console',m=>console.log('·',m.text()));p.on('pageerror',e=>console.log('ERROR',e.message));p.on('response',r=>{if(r.status()>=400)console.log(r.status(),r.url())});
 await p.goto(`http://localhost:${s.address().port}/${pag}`);await p.waitForFunction('window.listo',null,{timeout:180000});return{p,cierra:async()=>{await n.close();s.close()}}}
if(process.argv[1]===import.meta.filename){const [,,pag,sal,w=1200,h=900]=process.argv,{p,cierra}=await abre(pag,+w,+h);await p.screenshot({path:sal});await cierra()}
