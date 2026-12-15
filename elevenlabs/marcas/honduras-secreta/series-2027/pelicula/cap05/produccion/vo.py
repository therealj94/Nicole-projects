import subprocess,concurrent.futures as cf
EL='/home/user/Nicole-projects/elevenlabs/el.py'
# (voice, pitch, tempo, model)  M = Colmillín y A = Don Amapo siempre con eleven_v4
V={'K':('H2VB6CdqpxIvCmfeEgjO',None,None,None),'C':('JLjbyFxQ9y50fnjDTvoD',1.06,None,None),'L':('anxpogu2yu4T91ajAsSp',1.19,None,None),
   'M':('5rpOswWClIYBLr0xKelj',None,None,'eleven_v4'),'A':('2lj4aExF052KSi14NJCI',None,None,'eleven_v4'),
   'B':('MS8Qo3Hvu9TAfl6zv8lS',None,None,'eleven_v4'),'P':('I1n8B4pOly0qmOu46LFX',None,None,'eleven_v4'),'T':('zJtOCbdQjTZt7YZtkRDP',None,None,'eleven_v4'),'D':('xYrwTY3IRh6VBodoZUNN',1.08,None,None)}
L=[('c501','M','¡Desde aquí todo es verde!'),
('c502','K','Aquí no hay carreteras… solo ríos.'),
('c503','L','¡Un jaguar!'),
('c504','D','Tranquilos, Moski es mi mejor amigo. Bienvenidos a La Mosquitia.'),
('c505','D','Mi abuela dice que esta guacamaya marca el camino del río grande.'),
('c506','T','Jefe, ese motor nos va a delatar.'),
('c507','B','¡Mis botas! ¡Eran importadas!'),
('c508','C','¿A dónde va Moski?'),
('c509','M','¡Así se habla, Moski!'),
('c510','D','Aquí la selva es la casa. Nosotros somos visitantes.'),
('c511','L','¡Una pluma verde!'),
('c512','D','La siguiente guacamaya… la conoce alguien muy especial.'),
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
