import subprocess,concurrent.futures as cf
EL='/home/user/Nicole-projects/elevenlabs/el.py'
# (voice, pitch, tempo, model)  M = Colmillín y A = Don Amapo siempre con eleven_v4
V={'W':('WOY6pnQ1WCg0mrOZ54lM',1.06,1.15,None),'K':('H2VB6CdqpxIvCmfeEgjO',None,None,None),'C':('JLjbyFxQ9y50fnjDTvoD',1.06,None,None),'L':('anxpogu2yu4T91ajAsSp',1.19,None,None),
   'M':('5rpOswWClIYBLr0xKelj',None,None,'eleven_v4'),'A':('2lj4aExF052KSi14NJCI',None,None,'eleven_v4'),
   'B':('MS8Qo3Hvu9TAfl6zv8lS',None,None,'eleven_v4'),'P':('I1n8B4pOly0qmOu46LFX',None,None,'eleven_v4'),'T':('zJtOCbdQjTZt7YZtkRDP',None,None,'eleven_v4'),'D':('xYrwTY3IRh6VBodoZUNN',1.08,None,None)}
L=[
('c701','L','¡Qué calor! ¡Aquí sí es el sur!'),
('c702','C','A la isla solo se llega en lancha.'),
('c703a','K','¡La Isla del Tigre! Es un volcán dormido.'),
('c703b','C','Y este golfo lo comparten tres países: Honduras, El Salvador y Nicaragua.'),
('c704a','L','¡La arena es negra!'),
('c704b','K','Es arena volcánica.'),
('c705','A','¿Quién viene a despertar a este viejo?'),
('c706','M','¡Don Amapo! ¿Usted sabe qué es este mapa?'),
('c707','A','Es muy antiguo, mijo. Las guacamayas lo dibujaron para que nadie olvidara lo que vale Honduras.'),
('c708a','A','En mi pueblo, Amapala, hubo un puerto muy importante… y en mil ochocientos setenta y seis aquí estuvo el gobierno de Honduras.'),
('c708b','C','¡Amapala fue como la capital!'),
('c709a','T','Jefe… ¡la isla tiene cara!'),
('c709b','B','¡Mejor! Así me dice dónde está el tesoro.'),
('c710','B','¡Volcán! ¡Dígame dónde está el tesoro!'),
('c711a','A','El tesoro no se le dice a quien solo quiere venderlo.'),
('c711b','B','¡Mi traje!'),
('c712','K','Don Amapo… ¿a dónde tenemos que ir ahora?'),
('c713a','A','Antes de la última guacamaya, busquen el barro de los lencas.'),
('c713b','L','¡Vamos a las montañas!'),
('c714a','M','¡Gracias, Don Amapo!'),
('c714b','A','Cuiden ese mapa, cipotes.'),
('c715','P','Jefe… ¿y si el tesoro no es lo que creemos?'),
]
def go(x):
    k,who,t=x; vid,p,tm,mo=V[who]
    cmd=['python3',EL,'tts',t,'-o',f'raw/{k}.mp3','--voice',vid]+(['--model',mo] if mo else [])
    subprocess.run(cmd,check=True,capture_output=True)
    f=[]
    if p: f.append(f'pitch={p}')
    if tm: f.append(f'tempo={tm}')
    af=('-af rubberband='+':'.join(f)) if f else ''
    subprocess.run(f'ffmpeg -y -v error -i raw/{k}.mp3 {af} -ar 44100 -ac 1 vo/{k}.wav',shell=True,check=True)
    subprocess.run(['python3',EL,'stt',f'vo/{k}.wav','-o',f'chk/{k}.txt','--lang','es'],capture_output=True)
    d=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'vo/{k}.wav'],capture_output=True,text=True).stdout)
    return k,round(d,2),open(f'chk/{k}.txt').read().split('\n',1)[-1].strip()[:150]
with cf.ThreadPoolExecutor(6) as ex:
    for r in ex.map(go,L): print(r,flush=True)
