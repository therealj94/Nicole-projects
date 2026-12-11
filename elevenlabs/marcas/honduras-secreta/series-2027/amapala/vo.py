import subprocess,concurrent.futures as cf
EL='/home/user/Nicole-projects/elevenlabs/el.py'
# (voice, pitch, tempo, model)  M = Colmillín y A = Don Amapo siempre con eleven_v4
V={'K':('H2VB6CdqpxIvCmfeEgjO',None,None,None),'C':('JLjbyFxQ9y50fnjDTvoD',1.06,None,None),'L':('anxpogu2yu4T91ajAsSp',1.19,None,None),
   'M':('5rpOswWClIYBLr0xKelj',None,None,'eleven_v4'),'A':('2lj4aExF052KSi14NJCI',None,None,'eleven_v4')}
L=[
('a01','M','¡Agárrense, cipotes! ¡Vamos a una isla que es un volcán!'),
('a02a','L','¿Un volcán? ¿Y si explota?'),
('a02b','A','Tranquila, mija… yo duermo desde hace muchísimo tiempo.'),
('a03a','K','¡Miren, la arena es negra!'),
('a03b','A','Es de mi roca volcánica.'),
('a04','A','Desde aquí veo tres países: Honduras, El Salvador y Nicaragua. Todos compartimos este golfo.'),
('a05','A','Hace casi doscientos años nació a mis pies el puerto de Amapala… el más importante de Honduras en el Pacífico.'),
('a06a','M','¡Y en mil ochocientos setenta y seis, Amapala fue la capital de Honduras!'),
('a06b','L','¿Esta islita?'),
('a06c','A','Así es… yo lo vi.'),
('a07a','A','Y en mil ochocientos noventa y cinco, aquí firmaron un pacto para unir Centroamérica.'),
('a07b','C','¡Una isla chiquita… con una historia enorme!'),
('a08','M','¡Gracias, Don Amapo! ¡Usted es el mejor guía del Pacífico!'),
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
