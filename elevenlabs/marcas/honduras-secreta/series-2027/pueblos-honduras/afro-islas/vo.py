import subprocess,concurrent.futures as cf
EL='/home/user/Nicole-projects/elevenlabs/el.py'
# (voice, pitch, tempo, model)  M = Colmillín y A = Don Amapo siempre con eleven_v4
V={'K':('H2VB6CdqpxIvCmfeEgjO',None,None,None),'C':('JLjbyFxQ9y50fnjDTvoD',1.06,None,None),'L':('anxpogu2yu4T91ajAsSp',1.19,None,None),
   'M':('5rpOswWClIYBLr0xKelj',None,None,'eleven_v4'),'I':('aYQAm4rWuigkeuRA5i92',None,None,'eleven_v4'),'J':('H2VB6CdqpxIvCmfeEgjO',1.09,1.05,'eleven_v4')}
L=[('i01a','K','¡Llegamos a Roatán!'),('i01b','M','¡Agua turquesa y sombrero listo!'),
('i02a','I','Good morning, children!'),('i02b','L','¿Inglés? ¿Pero no estamos en Honduras?'),
('i03','I','Claro que sí, mi amor. Esto es Honduras… y aquí muchas familias hablamos inglés desde siempre.'),
('i04a','I','Es nuestro inglés isleño. Lo aprendí de mi abuela, antes que el español.'),('i04b','C','¡Es su lengua materna!'),
('i05a','I','Cuentan los abuelos que hace mucho tiempo llegaron barcos desde las Islas Caimán…'),('i05b','I','…con familias que buscaban una vida libre junto al mar.'),
('i06','J','Granny, I am back! ¡Hola! ¿Quieren aprender a pescar?'),
('i07a','J','Así pescaban mis abuelos. Del mar vive mi familia.'),('i07b','K','¡Pesca artesanal!'),
('i08','M','¡Oye! ¡Este sombrero es de colección!'),
('i09a','I','Who wants coconut bread? ¡Pan de coco calientito!'),('i09b','L','¡Yo, yo, yo!'),
('i10a','C','¿Y ustedes celebran su cultura?'),('i10b','I','Cada primero de agosto celebramos el día de los afrodescendientes de habla inglesa.'),
('i11','K','En Honduras se habla español, lenguas originarias… ¡y también inglés isleño!'),
('i12a','M','Thank you, Miss Ivy! … ¿Así se dice, verdad?'),('i12b','I','Perfect, my dear!'),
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
