# Genera la voz (ElevenLabs v3), recorta silencios, mono, loudnorm -16 y verifica con STT
import subprocess,concurrent.futures as cf,sys,json,os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
EL='/home/user/Nicole-projects/elevenlabs/el.py'
VOICE={'N':'ioxpVocXcTFWf1PHaBru','C':'5rpOswWClIYBLr0xKelj'}  # N: Fran (narradora), C: Colmillín
L=json.load(open('lines.json'));only=sys.argv[1:]
os.makedirs('raw',exist_ok=True);os.makedirs('vo',exist_ok=True);os.makedirs('chk',exist_ok=True)
def go(x):
    k,t=x['k'],x['t']
    subprocess.run(['python3',EL,'tts',t,'-o',f'raw/{k}.mp3','--voice',VOICE[x['v']],'--model','eleven_v3']+(['--speed','1.1'] if x['v']=='N' else []),check=True,capture_output=True)
    af="silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,loudnorm=I=-16:TP=-1.5:LRA=11"
    subprocess.run(f'ffmpeg -y -v error -i raw/{k}.mp3 -af "{af}" -ac 1 -ar 44100 -c:a libmp3lame -b:a 160k vo/{k}.mp3',shell=True,check=True)
    subprocess.run(['python3',EL,'stt',f'vo/{k}.mp3','-o',f'chk/{k}.txt','--lang','es'],capture_output=True)
    d=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'vo/{k}.mp3'],capture_output=True,text=True).stdout)
    try: s=' '.join(l for l in open(f'chk/{k}.txt').read().split('\n') if l and '-->' not in l and not l.strip().isdigit())[:240]
    except Exception: s='ERR'
    return k,round(d,2),s
with cf.ThreadPoolExecutor(6) as ex:
    for r in ex.map(go,[x for x in L if not only or x['k'] in only]): print(r,flush=True)
