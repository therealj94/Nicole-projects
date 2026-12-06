import subprocess, json, sys
from concurrent.futures import ThreadPoolExecutor
from lines import *
EL = '/home/user/Nicole-projects/elevenlabs/el.py'
def run(l):
    i, w, t = l; raw = f'{i}_raw.mp3'; out = f'{i}.wav'
    subprocess.run(['python3', EL, 'tts', t, '-o', raw, '--voice', VOICE[w], '--model', 'eleven_v4'], capture_output=True)
    af = f'rubberband=pitch={PITCH[w]}:formant=shifted,' if w in PITCH else ''
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-af', af + 'aresample=48000', '-ac', '1', out])
    subprocess.run(['python3', EL, 'stt', out, '-o', f'{i}.json'], capture_output=True)
    print(i, '|', json.load(open(f'{i}.json')).get('text'), flush=True)
ids = sys.argv[1:]
with ThreadPoolExecutor(6) as ex: list(ex.map(run, [l for l in L if not ids or l[0] in ids]))
