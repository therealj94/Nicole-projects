import subprocess,concurrent.futures as cf
EL='/home/user/Nicole-projects/elevenlabs/el.py'
V={'K':('H2VB6CdqpxIvCmfeEgjO',None,None),'C':('JLjbyFxQ9y50fnjDTvoD',1.06,None),'L':('anxpogu2yu4T91ajAsSp',1.19,None),'M':('5rpOswWClIYBLr0xKelj',None,None),'T':('g10k86KeEUyBqW9lcKYg',None,None),'B':('UOxKeHS7lixzgw35mtAR',None,None)}
L=[
('c01','M','¿Qué tan catracho sos? Contá cuántas de estas cosas hacés… ¡y sin mentir!'),
('c02a','K','Don Chepe, ¿dónde está el control?'),
('c02b','M','Número uno: señalar con la trompa. ¿Para qué el dedo, pues?'),
('c03a','L','¡Ay, qué ácido… pero qué rico!'),
('c03b','M','Número dos: el mango en bolsa con sal y especias. Si se te arrugó la cara, cuenta doble.'),
('c04a','B','¡Ahí no, cipote, que es para las visitas!'),
('c04b','M','Número tres: la sala que nadie puede usar… ni las visitas.'),
('c05','M','Número cuatro: pitar para saludar, para avisar, para quejarse… ¡y por si acaso!'),
('c06a','C','Doña Tencha, ¿dónde queda la casa de la Niña Rosa?'),
('c06b','T','Fácil, mija: dos cuadras abajo de donde era el palo de mango.'),
('c06c','M','Número cinco: dar direcciones con lugares que ya no existen.'),
('c07','M','De una a dos: hondureño con ganas de ser catracho. De tres a cuatro: catracho to be. Y si hiciste las cinco… ¡catracho de corazón!'),
('c08','M','Contanos en los comentarios: ¿cuántas hacés vos?'),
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
