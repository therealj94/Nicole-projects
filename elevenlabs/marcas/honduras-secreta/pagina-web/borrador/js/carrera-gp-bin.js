/* mallas comprimidas (.binz = gzip): bajan casi a la mitad. Sin DecompressionStream, o si falla, el archivo entero. Reintenta con internet flojo */
const t=ms=>({signal:AbortSignal.timeout?.(ms)});
export const bin=async u=>{for(let i=0;;i++)try{if(self.DecompressionStream&&i<3){const r=await fetch(u+'z',t(90000));if(r.ok)return await new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()}const r=await fetch(u,t(120000));if(!r.ok)throw Error(u+' '+r.status);return await r.arrayBuffer()}catch(e){if(i>=4)throw e;await new Promise(z=>setTimeout(z,600*(i+1)))}};
