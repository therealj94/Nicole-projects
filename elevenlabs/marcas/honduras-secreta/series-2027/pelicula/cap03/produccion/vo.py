import subprocess,concurrent.futures as cf
EL='/home/user/Nicole-projects/elevenlabs/el.py'
# (voice, pitch, tempo, model)  M = Colmillín y A = Don Amapo siempre con eleven_v4
V={'K':('H2VB6CdqpxIvCmfeEgjO',None,None,None),'C':('JLjbyFxQ9y50fnjDTvoD',1.06,None,None),'L':('anxpogu2yu4T91ajAsSp',1.19,None,None),
   'M':('5rpOswWClIYBLr0xKelj',None,None,'eleven_v4'),'A':('2lj4aExF052KSi14NJCI',None,None,'eleven_v4'),
   'B':('MS8Qo3Hvu9TAfl6zv8lS',None,None,'eleven_v4'),'P':('I1n8B4pOly0qmOu46LFX',None,None,'eleven_v4'),'T':('zJtOCbdQjTZt7YZtkRDP',None,None,'eleven_v4')}
L=[('c301a','L','¿Ya llegamos?'),
('c301b','K','¡Ya se ve el mar!'),
('c302','K','Este fuerte se construyó para proteger la costa de los barcos ingleses.'),
('c303','C','Está hecho de ladrillo… y de piedra de coral negro.'),
('c304a','L','¿Aquí vivían piratas?'),
('c304b','M','¡No! Aquí vivían soldados que cuidaban la costa.'),
('c305','T','Dron en el aire, jefe.'),
('c306','T','Los tengo. Van hacia el cañón grande.'),
('c307','B','¡Chepe! ¡Desenrédame!'),
('c308a','K','¡Apunta hacia las islas!'),
('c308b','C','¡Roatán!'),
('c309','M','¡Cuidado! ¡Nos están espiando!'),
('c310','T','¡Mi dron! ¡Gaviota maleducada!'),
('c311','P','Esos cipotes son valientes…'),
('c312','B','¡A las islas, rápido! ¡Antes que esos niños!'),
('c313a','C','Mañana sale la lancha para Roatán.'),
('c313b','M','Nos siguen… pero no nos van a alcanzar.'),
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
