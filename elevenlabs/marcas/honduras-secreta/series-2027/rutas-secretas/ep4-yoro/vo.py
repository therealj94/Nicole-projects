# Genera las voces. uso: python3 vo.py [abuela_voice_id]
import sys, os, subprocess, json
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(__file__)); from spec import *
EL = '/home/user/Nicole-projects/elevenlabs/el.py'
D = os.path.dirname(os.path.abspath(__file__)); os.makedirs(f'{D}/vo', exist_ok=True)
if len(sys.argv) > 1: VOICE['A'] = sys.argv[1]
who = sys.argv[2] if len(sys.argv) > 2 else 'GKVA'
def run(s):
    sid, w, line = s[0], s[1], s[2]
    if w not in who: return
    raw = f'{D}/vo/{sid}_raw.mp3'; out = f'{D}/vo/{sid}.wav'
    subprocess.run(['python3', EL, 'tts', line, '-o', raw, '--voice', VOICE[w]], capture_output=True)
    af = f'rubberband=pitch={PITCH[w]}' if w in PITCH else 'anull'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-af', af + ',aresample=48000', '-ac', '1', out])
    d = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', out]))
    print(sid, w, round(d, 2), flush=True)
with ThreadPoolExecutor(6) as ex: list(ex.map(run, P1 + P2))
