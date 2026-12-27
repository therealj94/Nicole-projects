import subprocess,concurrent.futures as cf,sys,json
EL='/home/user/Nicole-projects/elevenlabs/el.py'
L=json.load(open('lines.json'))
only=sys.argv[1:]
def go(x):
    k,t=x['k'],x['t']
    subprocess.run(['python3',EL,'tts',t,'-o',f'raw/{k}.mp3','--voice','5rpOswWClIYBLr0xKelj','--model','eleven_v3'],check=True,capture_output=True)
    subprocess.run(f'ffmpeg -y -v error -i raw/{k}.mp3 -af "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse" -ar 48000 vo/{k}.wav',shell=True,check=True)
    subprocess.run(['python3',EL,'stt',f'vo/{k}.wav','-o',f'chk/{k}.txt','--lang','es'],capture_output=True)
    d=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'vo/{k}.wav'],capture_output=True,text=True).stdout)
    try: s=open(f'chk/{k}.txt').read().strip()[:200]
    except Exception as e: s='ERR'
    return k,round(d,2),s
with cf.ThreadPoolExecutor(6) as ex:
    for r in ex.map(go,[x for x in L if not only or x['k'] in only]): print(r,flush=True)
