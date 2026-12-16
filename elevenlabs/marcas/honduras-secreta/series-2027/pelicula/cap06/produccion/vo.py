import subprocess,concurrent.futures as cf
EL='/home/user/Nicole-projects/elevenlabs/el.py'
# (voice, pitch, tempo, model)  M = Colmillín y A = Don Amapo siempre con eleven_v4
V={'W':('WOY6pnQ1WCg0mrOZ54lM',1.06,1.15,None),'K':('H2VB6CdqpxIvCmfeEgjO',None,None,None),'C':('JLjbyFxQ9y50fnjDTvoD',1.06,None,None),'L':('anxpogu2yu4T91ajAsSp',1.19,None,None),
   'M':('5rpOswWClIYBLr0xKelj',None,None,'eleven_v4'),'A':('2lj4aExF052KSi14NJCI',None,None,'eleven_v4'),
   'B':('MS8Qo3Hvu9TAfl6zv8lS',None,None,'eleven_v4'),'P':('I1n8B4pOly0qmOu46LFX',None,None,'eleven_v4'),'T':('zJtOCbdQjTZt7YZtkRDP',None,None,'eleven_v4'),'D':('xYrwTY3IRh6VBodoZUNN',1.08,None,None)}
L=[
('c601','C','La Reserva del Río Plátano es Patrimonio de la Humanidad desde mil novecientos ochenta y dos.'),
('c602','W','¡Pana! En misquito, pana quiere decir amigo.'),
('c603','W','Me llamo Apawsa. Llevo años esperando a alguien con ese mapa.'),
('c604','W','Mi mamá, Pankira, me contó que antes éramos muchísimas… ahora quedamos muy pocas.'),
('c605','M','Entonces este mapa también es para cuidarte a vos.'),
('c606','T','Dron arriba, jefe. Los sigo.'),
('c607a','T','Jefe, aquí hay un nido…'),
('c607b','B','¡Esas guacamayas valen una fortuna!'),
('c608','W','¡Mi nido!'),
('c609','T','No, jefe. Eso no.'),
('c610a','P','Bien hecho, Tencha.'),
('c610b','B','¡Traidores! ¡Los dos!'),
('c611','L','¡Están bien!'),
('c612a','W','El que sabe todo es el abuelo volcán, en el Golfo de Fonseca.'),
('c612b','C','¡Amapala!'),
('c613','L','¡Te vamos a cuidar, Apawsa!'),
('c614','K','¡Rumbo al sur!'),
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
