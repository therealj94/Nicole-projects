# Sube cuadros a ElevenLabs y arma prompts de animación -> assets.json
import os, sys, json, subprocess, requests
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D); os.chdir(D); from spec import *
H = {'xi-api-key': os.environ['ELEVEN_API_KEY']}
WHO = {'G': 'The macaw (guara) speaks in Spanish, beak moving, beak with no teeth, wings only (no hands)',
       'K': 'Kevin, the boy in the blue sweater, speaks in Spanish, lips moving naturally',
       'C': 'Camila, the 9-year-old girl with yellow glasses, speaks in Spanish, lips moving naturally',
       'L': 'Lucía, the little curly-haired girl with black glasses, speaks in Spanish, lips moving naturally'}
MOVE = {'c5': 'Slow cinematic push in on the volcanic rock, the opal veins flash red, green and blue as sunlight moves, mist drifts in the valley. No people.',
        'd7': 'Camila walks confidently toward the camera down the runway, the iridescent skirt flows and flashes rainbow colors, the prismatic cape floats, confetti falls, spotlights sweep, audience cheers. She keeps her child proportions.',
        'd8': 'Little Lucía walks toward the camera and twirls happily, her black sparkle dress and iridescent cape spin and sparkle, confetti falls, spotlights sweep. She keeps her small child proportions.'}
a = json.load(open('assets.json')) if os.path.exists('assets.json') else {}
def dur(f): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]))
for s in P1 + P2:
    sid, w, line = s[0], s[1], s[2]
    base = 'Stylized 3D animated film, one continuous shot, no cuts, no text, no subtitles. '
    if w == '-': p = base + MOVE[sid]; d = 5
    else:
        p = base + f'{WHO[w]}: "{line}" Natural expressive acting, the others react. Characters keep their relative heights. Gentle camera.'
        d = 10 if dur(f'vo/{sid}.wav') > 4.4 else 5
    e = a.get(sid, {})
    if not e.get('asset'):
        r = requests.post('https://api.elevenlabs.io/v1/assets', headers=H, files={'asset': (sid + '.png', open(f'sf/{sid}.png', 'rb'), 'image/png')}, data={'name': 'hen2_' + sid}, timeout=300)
        j = r.json(); e['asset'] = j.get('asset_id') or j.get('id')
    e.update(dur=d, prompt=p); a[sid] = e; print(sid, e['asset'], d, flush=True)
json.dump(a, open('assets.json', 'w'), indent=0, ensure_ascii=False)
