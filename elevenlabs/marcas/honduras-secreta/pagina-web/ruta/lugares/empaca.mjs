// Comprime los GLB crudos (meshopt, sin cuantizar posición) y enlaza el atlas externo compartido.
// Uso: NODE_MODULES=<carpeta con node_modules> node empaca.mjs <crudos> <salida>
import fs from 'fs';import path from 'path';import {createRequire} from 'module';
const rq=createRequire((process.env.NODE_MODULES||process.cwd())+'/x.js');const {NodeIO}=rq('@gltf-transform/core'),{ALL_EXTENSIONS,EXTMeshoptCompression}=rq('@gltf-transform/extensions'),fn=rq('@gltf-transform/functions'),{MeshoptEncoder,MeshoptDecoder}=rq('meshoptimizer');
await MeshoptEncoder.ready;await MeshoptDecoder.ready;
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.encoder':MeshoptEncoder,'meshopt.decoder':MeshoptDecoder});
const [src,out]=process.argv.slice(2);const kit=JSON.parse(fs.readFileSync(src+'/kit.json'));const ix={};
const solo=process.argv.slice(4);
for(const id of Object.keys(kit)){if(solo.length&&!solo.includes(id))continue;
 const d=await io.read(`${src}/${id}.glb`);d.setLogger({debug(){},info(){},warn:console.warn,error:console.error});await d.transform(fn.weld(),fn.reorder({encoder:MeshoptEncoder}),fn.quantize({pattern:kit[id].mat==='l_terreno'?/^NORMAL/:/^(TEXCOORD|NORMAL)/,quantizeNormal:10,quantizeTexcoord:14}));
 d.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({method:EXTMeshoptCompression.EncoderMethod.QUANTIZE});
 let b=Buffer.from(await io.writeBinary(d));const jl=b.readUInt32LE(12),j=JSON.parse(b.subarray(20,20+jl).toString()),rest=b.subarray(20+jl);
 if(kit[id].mat!=='l_terreno'){const T=[['l_atlas_or.webp',0],['l_atlas_or_n.webp',1]];const h=kit[id].mat==='l_or_hojas';j.images=(h?T.slice(0,1):T).map(([uri])=>({uri,mimeType:'image/webp'}));j.samplers=[{magFilter:9729,minFilter:9987,wrapS:33071,wrapT:33071}];
  j.textures=j.images.map((_,i)=>({sampler:0,extensions:{EXT_texture_webp:{source:i}}}));j.materials[0].pbrMetallicRoughness.baseColorTexture={index:0};if(!h)j.materials[0].normalTexture={index:1,scale:1};
  for(const k of ['extensionsUsed','extensionsRequired'])j[k]=[...new Set([...(j[k]||[]),'EXT_texture_webp'])]}
 else{j.images=[{uri:'l_dosel.webp',mimeType:'image/webp'}];j.samplers=[{magFilter:9729,minFilter:9987,wrapS:10497,wrapT:10497}];j.textures=[{sampler:0,extensions:{EXT_texture_webp:{source:0}}}];j.materials[0].pbrMetallicRoughness.baseColorTexture={index:0};for(const k of ['extensionsUsed','extensionsRequired'])j[k]=[...new Set([...(j[k]||[]),'EXT_texture_webp'])]}
 let s=Buffer.from(JSON.stringify(j));s=Buffer.concat([s,Buffer.alloc((4-s.length%4)%4,32)]);const H=Buffer.alloc(20);H.writeUInt32LE(0x46546C67,0);H.writeUInt32LE(2,4);H.writeUInt32LE(20+s.length+rest.length,8);H.writeUInt32LE(s.length,12);H.writeUInt32LE(0x4E4F534A,16);
 b=Buffer.concat([H,s,rest]);fs.writeFileSync(`${out}/${id}.glb`,b);const {choques,pistas,min,...m}=kit[id];ix[id]={file:id+'.glb',...m,min,kb:Math.round(b.length/102.4)/10,anims:[],eq:'lugares'}}
const f=out+'/m3d.json';const o=fs.existsSync(f)?JSON.parse(fs.readFileSync(f)):{};Object.assign(o,ix);fs.writeFileSync(f,'{\n'+Object.keys(o).map(k=>JSON.stringify(k)+':'+JSON.stringify(o[k])).join(',\n')+'\n}\n');
console.log(Object.keys(ix).length,'piezas',Object.values(ix).reduce((a,x)=>a+x.kb,0).toFixed(0),'KB');
