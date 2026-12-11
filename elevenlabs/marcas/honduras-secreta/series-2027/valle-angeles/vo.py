import subprocess,concurrent.futures as cf
EL='/home/user/Nicole-projects/elevenlabs/el.py'
V={'K':('H2VB6CdqpxIvCmfeEgjO',None,None),'C':('JLjbyFxQ9y50fnjDTvoD',1.06,None),'L':('anxpogu2yu4T91ajAsSp',1.19,None),
   'D':('xYrwTY3IRh6VBodoZUNN',1.08,None),'M':('5rpOswWClIYBLr0xKelj',None,None),'A':('WOY6pnQ1WCg0mrOZ54lM',1.06,1.15)}
L=[
('v01','M','¡Bienvenidos a Valle de Ángeles! ¡Mi pueblo favorito para pasear!'),
('v02a','K','Parece un pueblo de cuento… ¿siempre se llamó así?'),
('v02b','M','¡Nop! Antes se llamaba… ¡El Cimarrón!'),
('v03','C','Era un pueblo de mineros. En estos cerros sacaban oro y plata.'),
('v04','K','Por eso las casas son de adobe, y las calles de piedra.'),
('v05','C','Y en 1865 se convirtió en municipio, con el nombre de Valle de Ángeles.'),
('v06a','L','¡Miren, están tallando un pájaro!'),
('v06b','M','¿Ese soy yo? ¡Qué guapo me hicieron!'),
('v07','C','Hoy le dicen la cuna de los artesanos: madera, cuero y barro, hechos a mano.'),
('v08','M','¡De pueblo minero a pueblo de artistas! ¿Verdad que es un secreto bonito?'),
]
def go(x):
    k,who,t=x; vid,p,tm=V[who]
    subprocess.run(['python3',EL,'tts',t,'-o',f'raw/{k}.mp3','--voice',vid],check=True,capture_output=True)
    f=[]
    if p: f.append(f'pitch={p}')
    if tm: f.append(f'tempo={tm}')
    af=('-af rubberband='+':'.join(f)) if f else ''
    subprocess.run(f'ffmpeg -y -v error -i raw/{k}.mp3 {af} -ar 44100 vo/{k}.wav',shell=True,check=True)
    subprocess.run(['python3',EL,'stt',f'vo/{k}.wav','-o',f'chk/{k}.txt','--lang','es'],capture_output=True)
    d=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'vo/{k}.wav'],capture_output=True,text=True).stdout)
    return k,round(d,2),open(f'chk/{k}.txt').read().split('\n',1)[-1].strip()[:150]
with cf.ThreadPoolExecutor(6) as ex:
    for r in ex.map(go,L): print(r,flush=True)
