import sys, subprocess, json
from concurrent.futures import ThreadPoolExecutor
from spec import *
EL='/home/user/Nicole-projects/elevenlabs/el.py'
def vo(s):
    sid,_,w,line=s[:4]
    if w=='-': return
    raw=f'vo/{sid}_raw.mp3'; out=f'vo/{sid}.wav'
    subprocess.run(['python3',EL,'tts',line,'-o',raw,'--voice',VOICE[w]],capture_output=True)
    subprocess.run(['ffmpeg','-v','error','-y','-i',raw,'-ar','48000','-ac','1',out])
    subprocess.run(['python3',EL,'stt',out,'-o',f'vo/{sid}.json'],capture_output=True)
    print(sid,w,'|',json.load(open(f'vo/{sid}.json')).get('text'),flush=True)
ids=sys.argv[1:]
with ThreadPoolExecutor(6) as ex: list(ex.map(vo,[s for s in P if not ids or s[0] in ids]))
