import subprocess,concurrent.futures as cf
EL='/home/user/Nicole-projects/elevenlabs/el.py'
V={'K':('H2VB6CdqpxIvCmfeEgjO',None,None),'C':('JLjbyFxQ9y50fnjDTvoD',1.06,None),'L':('anxpogu2yu4T91ajAsSp',1.19,None),
   'D':('xYrwTY3IRh6VBodoZUNN',1.08,None),'M':('5rpOswWClIYBLr0xKelj',None,None),'A':('WOY6pnQ1WCg0mrOZ54lM',1.06,1.15)}
L=[
('m01','K','¡Estamos en el centro de Tegucigalpa! Este edificio guarda un secreto brillante.'),
('m02a','L','¿Un tesoro?'),
('m02b','C','Casi… ¡plata!'),
('m03','C','Tegucigalpa nació en 1578 como un pueblo minero de plata.'),
('m04','K','Al principio, la plata se llevaba hasta Guatemala para hacer monedas.'),
('m05','C','Por eso, en 1780 se empezó esta casa para recibir la plata.'),
('m06','K','Y después, aquí mismo se hicieron monedas… ¡con moldes tallados a mano!'),
('m07a','L','¡Esta salió chueca!'),
('m07b','C','Muchas salían disparejas… y con el tiempo llevaron menos plata y más cobre.'),
('m08','K','Hoy este edificio es la Biblioteca Nacional… ¡uno de los más antiguos de la ciudad!'),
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
