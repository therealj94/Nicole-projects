import subprocess,concurrent.futures as cf
EL='/home/user/Nicole-projects/elevenlabs/el.py'
# (voice, pitch, tempo, model)  M = Colmillín y A = Don Amapo siempre con eleven_v4
V={'W':('WOY6pnQ1WCg0mrOZ54lM',1.06,1.15,None),'K':('H2VB6CdqpxIvCmfeEgjO',None,None,None),'C':('JLjbyFxQ9y50fnjDTvoD',1.06,None,None),'L':('anxpogu2yu4T91ajAsSp',1.19,None,None),
   'M':('5rpOswWClIYBLr0xKelj',None,None,'eleven_v4'),'A':('2lj4aExF052KSi14NJCI',None,None,'eleven_v4'),
   'B':('MS8Qo3Hvu9TAfl6zv8lS',None,None,'eleven_v4'),'P':('I1n8B4pOly0qmOu46LFX',None,None,'eleven_v4'),'T':('zJtOCbdQjTZt7YZtkRDP',None,None,'eleven_v4'),'D':('xYrwTY3IRh6VBodoZUNN',1.08,None,None)}
L=[('c900a','M','¡Rápido, todos al pickup!'),('c900b','L','¡Ay, ya empezó a llover!'),
('c901a','K','¡Un árbol bloquea el camino!'),('c901b','M','Copán está cerca… ¡sigamos a pie!'),
('c902a','C','¡Agarrémonos de las manos!'),('c902b','L','No me suelten, ¿sí?'),
('c903a','T','Jefe, con esta lluvia el dron no vuela.'),('c903b','B','¡No necesito dron! Los sigo yo.'),
('c904a','B','¡Por fin! ¡Mío!'),('c904b','K','¡Devuélvalo!'),
('c905','K','¡No, el puente no aguanta!'),('c906','B','¡Ayúdenme!'),
('c907','T','¡Jefe! ¡No lo alcanzamos!'),
('c908a','L','Hay que ayudarlo.'),('c908b','M','¡Todos juntos!'),
('c909','K','¡Colmillín, la cuerda!'),('c910','L','¡Garrobín, el mapa!'),
('c911a','B','¿Por qué me salvaron?'),('c911b','C','Porque eso hacen las personas.'),
('c912','P','Jefe… estos cipotes nos salvaron.'),
('c913a','B','Vayan… yo los sigo. Pero esta vez, para ayudar.'),('c913b','M','¡Copán nos espera!'),
('c914','K','¡Miren! ¡Allá está Copán!'),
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
