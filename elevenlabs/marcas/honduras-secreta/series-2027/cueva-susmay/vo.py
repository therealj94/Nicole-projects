import subprocess,concurrent.futures as cf
EL='/home/user/Nicole-projects/elevenlabs/el.py'
V={'K':('H2VB6CdqpxIvCmfeEgjO',None,None),'C':('JLjbyFxQ9y50fnjDTvoD',1.06,None),'L':('anxpogu2yu4T91ajAsSp',1.19,None),
   'D':('xYrwTY3IRh6VBodoZUNN',1.08,None),'M':('5rpOswWClIYBLr0xKelj',None,None),'A':('WOY6pnQ1WCg0mrOZ54lM',1.06,1.15)}
L=[
('s01','K','¡Estamos en Gualaco, Olancho! Dicen que aquí hay una cueva con un río adentro.'),
('s02','C','Aquí siempre se entra con un guía. Adentro no llega la luz del sol.'),
('s03','L','¡Brrr, qué fría está el agua!'),
('s04','K','¡Miren, el agua es tan clara que se ve el fondo!'),
('s05','L','¿Qué son esas cosas que cuelgan?'),
('s06','C','Son estalactitas. Se forman gota a gota, cuando el agua deja un poquito de piedra… y tardan muchísimo tiempo en crecer.'),
('s07','C','Y las que crecen desde abajo se llaman estalagmitas.'),
('s08','K','Por eso no se tocan: lo que tardó tanto en formarse se puede romper en un segundo.'),
('s09','K','¡El río escondido de Olancho!'),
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
