import subprocess,concurrent.futures as cf
EL='/home/user/Nicole-projects/elevenlabs/el.py'
V={'K':('H2VB6CdqpxIvCmfeEgjO',None,None),'C':('JLjbyFxQ9y50fnjDTvoD',1.06,None),'L':('anxpogu2yu4T91ajAsSp',1.19,None),
   'D':('xYrwTY3IRh6VBodoZUNN',1.08,None),'M':('5rpOswWClIYBLr0xKelj',None,None),'A':('WOY6pnQ1WCg0mrOZ54lM',1.06,1.15)}
L=[
('t01','K','¡Estamos en El Progreso, Yoro! Aquí está el museo del tren.'),
('t02','L','¿Y este tren a dónde iba?'),
('t03','C','Desde 1853, Honduras soñó con un tren de mar a mar… pero nunca llegó al Pacífico.'),
('t04','K','Las compañías bananeras construyeron vías por toda la costa norte.'),
('t05','C','El tren llevaba el banano a los puertos… y en barco, a otros países.'),
('t06','K','En 1954, miles de trabajadores se unieron y pidieron mejores condiciones.'),
('t07','C','Gracias a ellos, muchos derechos quedaron en el Código del Trabajo.'),
('t08a','L','¿Y ya no pasa el tren?'),
('t08b','K','Casi no… pero su historia sigue aquí.'),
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
