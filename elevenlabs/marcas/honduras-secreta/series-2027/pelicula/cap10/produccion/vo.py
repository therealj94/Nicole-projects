import subprocess,concurrent.futures as cf
EL='/home/user/Nicole-projects/elevenlabs/el.py'
# (voice, pitch, tempo, model)  M = Colmillín y A = Don Amapo siempre con eleven_v4
V={'W':('WOY6pnQ1WCg0mrOZ54lM',1.06,1.15,None),'K':('H2VB6CdqpxIvCmfeEgjO',None,None,None),'C':('JLjbyFxQ9y50fnjDTvoD',1.06,None,None),'L':('anxpogu2yu4T91ajAsSp',1.19,None,None),
   'M':('5rpOswWClIYBLr0xKelj',None,None,'eleven_v4'),'A':('2lj4aExF052KSi14NJCI',None,None,'eleven_v4'),
   'B':('MS8Qo3Hvu9TAfl6zv8lS',None,None,'eleven_v4'),'P':('I1n8B4pOly0qmOu46LFX',None,None,'eleven_v4'),'T':('zJtOCbdQjTZt7YZtkRDP',None,None,'eleven_v4'),'D':('xYrwTY3IRh6VBodoZUNN',1.08,None,None)}
L=[('c1001a','L','¿Ya llegamos?'),('c1001b','K','¡Ya casi!'),('c1001c','B','Esperen… estas piernas ya no son de explorador.'),
('c1002a','M','¡Miren! ¡Guacamayas como yo!'),('c1002b','C','Aquí cuidan guacamayas para que vuelvan a volar libres.'),
('c1003a','K','Copán… una de las grandes ciudades de los mayas.'),('c1003b','C','Es Patrimonio de la Humanidad desde mil novecientos ochenta.'),
('c1004a','K','Esta escalinata tiene el texto maya más largo que se conoce.'),('c1004b','L','¡Son muchísimos dibujitos!'),
('c1005','C','La última guacamaya está… ¡en la cancha de pelota!'),
('c1006','C','Los mayas tallaron guacamayas aquí hace más de mil años. Para ellos eran sagradas.'),
('c1007a','M','Entonces… ¿mis abuelos ya estaban aquí?'),('c1007b','L','¡Claro que sí, Colmillín!'),
('c1008','K','¡Miren! El sol atraviesa el mapa…'),
('c1009a','L','¡Todos los lugares juntos!'),('c1009b','K','Talgua, Omoa, Roatán, La Mosquitia, Amapala, La Campa… ¡y Copán!'),
('c1010','M','El tesoro no se lleva en una mochila… ¡El tesoro es Honduras!'),
('c1011a','B','Toda mi vida buscando oro… y el tesoro estaba volando.'),('c1011b','P','Jefe… ¿y ahora qué hacemos?'),('c1011c','B','Ahora… lo cuidamos.'),
('c1012a','T','Jefe, ahora el dron sirve para contar guacamayas.'),('c1012b','B','¡Y yo cuento las más bonitas!'),
('c1013a','T','¡Miren quién llama!'),('c1013b','D','¡Lo lograron, panas!'),('c1013c','W','¡Mis pichones ya están volando!'),
('c1014a','K','¿Y ahora a dónde vamos?'),('c1014b','M','¡A seguir descubriendo! ¡Honduras es más de lo que imaginas!'),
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
