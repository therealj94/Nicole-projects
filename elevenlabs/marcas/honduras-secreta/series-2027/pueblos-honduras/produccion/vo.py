import subprocess,concurrent.futures as cf
EL='/home/user/Nicole-projects/elevenlabs/el.py'
# (voice, pitch, tempo, model)  M = Colmillín y A = Don Amapo siempre con eleven_v4
V={'K':('H2VB6CdqpxIvCmfeEgjO',None,None,None),'C':('JLjbyFxQ9y50fnjDTvoD',1.06,None,None),'L':('anxpogu2yu4T91ajAsSp',1.19,None,None),
   'M':('5rpOswWClIYBLr0xKelj',None,None,'eleven_v4'),'A':('2lj4aExF052KSi14NJCI',None,None,'eleven_v4')}
L=[
('e01a','M','¡Hoy vamos a hablar de algunas etnias que podemos encontrar en Honduras!'),
('e01b','L','¿Etnias?'),
('e02','C','En el occidente viven los lencas y los maya-chortí.'),
('e03','K','En las montañas de Yoro y Francisco Morazán, los tolupanes.'),
('e04','C','En Olancho y Colón viven los pech… y en Olancho, los nahuas.'),
('e05','K','En La Mosquitia, entre ríos y selva, los miskitos y los tawahkas.'),
('e06','L','¡Y en la costa, los garífunas!'),
('e07','C','Y en las Islas de la Bahía, los afrodescendientes de habla inglesa.'),
('e08','M','¡Y algunos de estos pueblos todavía hablan su propia lengua!'),
('e09','M','Muchos pueblos… ¡una sola Honduras!'),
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
