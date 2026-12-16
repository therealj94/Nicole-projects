import subprocess,concurrent.futures as cf
EL='/home/user/Nicole-projects/elevenlabs/el.py'
# (voice, pitch, tempo, model)  M = Colmillín y A = Don Amapo siempre con eleven_v4
V={'W':('WOY6pnQ1WCg0mrOZ54lM',1.06,1.15,None),'K':('H2VB6CdqpxIvCmfeEgjO',None,None,None),'C':('JLjbyFxQ9y50fnjDTvoD',1.06,None,None),'L':('anxpogu2yu4T91ajAsSp',1.19,None,None),
   'M':('5rpOswWClIYBLr0xKelj',None,None,'eleven_v4'),'A':('2lj4aExF052KSi14NJCI',None,None,'eleven_v4'),
   'B':('MS8Qo3Hvu9TAfl6zv8lS',None,None,'eleven_v4'),'P':('I1n8B4pOly0qmOu46LFX',None,None,'eleven_v4'),'T':('zJtOCbdQjTZt7YZtkRDP',None,None,'eleven_v4'),'D':('xYrwTY3IRh6VBodoZUNN',1.08,None,None)}
L=[
('c801a','L','¡Ayer hacía calor y hoy hace frío!'),
('c801b','K','Es que estamos en las montañas de Lempira.'),
('c802','C','En La Campa, los lencas hacen ollas de barro rojo.'),
('c803','M','¡Buenos días! ¿Se puede pasar?'),
('c804','L','¡Parecen del color del atardecer!'),
('c805a','K','¡Esta guacamaya es igual a la del mapa!'),
('c805b','C','Y esas piedras talladas… ¡son de Copán, la ciudad de los mayas!'),
('c806','M','¡Ya casi llegamos! ¡Es la última guacamaya!'),
('c807','T','Dron arriba. Los encontré, jefe… están en un taller.'),
('c808','B','¡Copán! ¡El tesoro es mío!'),
('c809','L','¿Garrobín? ¿A dónde vas?'),
('c810a','T','¡Garrobín! ¿De qué lado estás?'),
('c810b','B','¡Mi dron… lleno de lodo!'),
('c811','P','Bien hecho, garrobito.'),
('c812','K','¡Vámonos a Copán!'),
('c813a','M','Viene una tormenta…'),
('c813b','C','Tenemos que llegar antes de que oscurezca.'),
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
