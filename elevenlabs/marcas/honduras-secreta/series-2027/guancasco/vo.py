import subprocess,concurrent.futures as cf
EL='/home/user/Nicole-projects/elevenlabs/el.py'
V={'K':('H2VB6CdqpxIvCmfeEgjO',None,None),'C':('JLjbyFxQ9y50fnjDTvoD',1.06,None),'L':('anxpogu2yu4T91ajAsSp',1.19,None),
   'D':('xYrwTY3IRh6VBodoZUNN',1.08,None),'M':('5rpOswWClIYBLr0xKelj',None,None),'A':('WOY6pnQ1WCg0mrOZ54lM',1.06,1.15)}
L=[('g09','K','¡Un pacto de paz… que sigue vivo!'),]
L0=[
('g01','K','¡Estamos en Gracias, Lempira! Hoy hay Guancasco.'),
('g02','L','¿Guan… qué?'),
('g03','C','Guancasco. Es una tradición del pueblo lenca: un pacto de paz y amistad entre dos pueblos vecinos.'),
('g04','K','Los pueblos se visitan, y llevan a su santo patrono a visitar al santo del otro pueblo.'),
('g05','C','Cuando se encuentran, se saludan como hermanos… y renuevan su amistad.'),
('g06','L','¡Y hay música y baile!'),
('g07','K','Y se comparte la comida.'),
('g08','C','Se cree que viene de antes de que llegaran los españoles… y después se mezcló con lo católico.'),
('g09','K','¡Un pacto de paz que sigue vivo!'),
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
