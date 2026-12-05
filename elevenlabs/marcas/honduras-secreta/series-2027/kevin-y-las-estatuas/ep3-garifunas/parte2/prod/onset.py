# Inicio y fin del habla en el audio propio de Kling (para sincronizar labios). uso: python3 onset.py ids...
import sys, os, json, subprocess
from concurrent.futures import ThreadPoolExecutor
EL = '/home/user/Nicole-projects/elevenlabs/el.py'
def f(k):
    w = f'ka/{k}.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'clips/{k}.mp4', '-vn', '-ac', '1', '-ar', '16000', w])
    subprocess.run(['python3', EL, 'stt', w, '-o', f'ka/{k}.json'], capture_output=True)
    ws = [x for x in json.load(open(f'ka/{k}.json')).get('words', []) if x['type'] == 'word']
    return k, (ws[0]['start'], ws[-1]['end'], ' '.join(x['text'] for x in ws)) if ws else None
r = json.load(open('ka/on.json')) if os.path.exists('ka/on.json') else {}
with ThreadPoolExecutor(8) as ex:
    for k, v in ex.map(f, sys.argv[1:]): r[k] = v; print(k, v, flush=True)
json.dump(r, open('ka/on.json', 'w'), indent=0)
