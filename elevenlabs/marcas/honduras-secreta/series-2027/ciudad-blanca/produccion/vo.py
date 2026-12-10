import subprocess,concurrent.futures as cf
EL='/home/user/Nicole-projects/elevenlabs/el.py'
V={'K':('H2VB6CdqpxIvCmfeEgjO',None),'C':('JLjbyFxQ9y50fnjDTvoD',1.06),'L':('anxpogu2yu4T91ajAsSp',1.19),'D':('xYrwTY3IRh6VBodoZUNN',1.08)}
L=[('v01','K','¡Estamos volando sobre la selva de La Mosquitia, en Gracias a Dios!'),
('v02','K','Por años se contó que en esta selva había una ciudad perdida... ¡la Ciudad Blanca!'),
('v03','D','¡Bienvenidos a La Mosquitia! Yo soy Dulce, y él es Moski, mi mejor amigo.'),
('v04','L','¡Jajaja! ¡Colmillín le tiene miedo a un gatito!'),
('v05','C','En 2012, un avión con un láser llamado LiDAR vio a través de los árboles... ¡y debajo de la selva había pirámides y plazas!'),
('v06','D','Aquí los animales casi nunca han visto personas.'),
('v07','K','¡Miren! ¡Las manchas de Moski están brillando!'),
('v08','C','En 2015 encontraron aquí esculturas de piedra. ¡Esta es una cabeza de jaguar! Por eso la llaman la Ciudad del Jaguar.'),
('v09','L','¿La hicieron los mayas?'),
('v10','D','No. Fue un pueblo de aquí que todavía no tiene nombre. Mi abuela dice que nuestros antepasados vivían cerca.'),
('v11','K','Hace más de quinientos años, esta ciudad estaba llena de vida.'),
('v12','K','Hoy este lugar está protegido. Se mira... pero no se toca.'),
('v13','D','¡Vuelvan pronto! La selva los estará esperando.')]
def go(x):
    k,who,t=x; vid,p=V[who]
    subprocess.run(['python3',EL,'tts',t,'-o',f'raw/{k}.mp3','--voice',vid],check=True,capture_output=True)
    af=f'-af rubberband=pitch={p}' if p else ''
    subprocess.run(f'ffmpeg -y -v error -i raw/{k}.mp3 {af} -ar 44100 vo/{k}.wav',shell=True,check=True)
    subprocess.run(['python3',EL,'stt',f'vo/{k}.wav','-o',f'chk/{k}.txt','--lang','es'],capture_output=True)
    d=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'vo/{k}.wav'],capture_output=True,text=True).stdout)
    return k,round(d,2),open(f'chk/{k}.txt').read().split('\n',1)[-1].strip()[:150]
with cf.ThreadPoolExecutor(6) as ex:
    for r in ex.map(go,L): print(r)
