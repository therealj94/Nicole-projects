import subprocess,concurrent.futures as cf
EL='/home/user/Nicole-projects/elevenlabs/el.py'
V={'C':('5rpOswWClIYBLr0xKelj',None),'A':('JLjbyFxQ9y50fnjDTvoD',1.06)}
L=[('v02','A','¡Colmillín! ¿Qué estás escuchando?'),
('v03','C','Las canciones que marcaron mi infancia...'),
('v04','C','En la escuela nos ponían a bailar Parindé... El Indio Gualcinse...'),
('v05','C','¡...y El Pitero! Yo siempre me equivocaba de paso.'),
('v06','A','¡Jajaja! ¡Yo también bailé Parindé!'),
('v07','C','Esas canciones cuentan quiénes somos. El Indio Gualcinse, por ejemplo, habla de un indígena de Gualcince, en tierra lenca.'),
('v08','C','Por eso, como hondureños, debemos conocer nuestro folclore. Si no lo cantamos y no lo bailamos... se pierde.'),
('v09','A','¡Enséñame el paso!')]
def go(x):
    k,who,t=x; vid,p=V[who]
    subprocess.run(['python3',EL,'tts',t,'-o',f'raw/{k}.mp3','--voice',vid],check=True,capture_output=True)
    if p: subprocess.run(f'ffmpeg -y -v error -i raw/{k}.mp3 -af rubberband=pitch={p} -ar 44100 vo/{k}.wav',shell=True,check=True)
    else: subprocess.run(f'ffmpeg -y -v error -i raw/{k}.mp3 -ar 44100 vo/{k}.wav',shell=True,check=True)
    r=subprocess.run(['python3',EL,'stt',f'vo/{k}.wav'],capture_output=True,text=True)
    return k,r.stdout.strip()[:160]
with cf.ThreadPoolExecutor(6) as ex:
    for r in ex.map(go,L): print(r)
