# Sube cuadros a ElevenLabs y arma prompts de animación -> assets.json
import os, sys, json, subprocess, requests
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D); os.chdir(D); from spec import *
H = {'xi-api-key': os.environ['ELEVEN_API_KEY']}
WHO = {'G': 'The macaw (guara) speaks in Spanish, beak moving, beak with no teeth, wings only (no hands)',
       'K': 'Kevin, the boy in the blue sweater, speaks in Spanish, lips moving naturally',
       'C': 'Camila, the 9-year-old girl with yellow glasses, speaks in Spanish, lips moving naturally',
       'L': 'Lucía, the little curly-haired girl with black glasses, speaks in Spanish, lips moving naturally'}
MOVE = {'c3': 'Gentle slow camera push in on the storybook scene, warm sunset light glows, leaves of the baobab sway softly in the breeze, a few tiny glowing musical notes rise from the wooden keys. No people, no animals.',
        'c6': 'Slow gentle camera drift across the old-time town fair: the four musicians play the big wooden marimba together with lively mallets, couples dance in the background, string lights twinkle, papel picado sways. No children, no birds.',
        'd8': 'Camila walks confidently toward the camera down the runway, the wooden keys of her skirt sway and click, colorful musical notes float, confetti falls, spotlights sweep, audience cheers. She keeps her child proportions.',
        'd9': 'The cartoon character walks forward along the stage toward the camera with small happy steps, smiling and waving at the cheering audience; the colorful pompoms bounce softly, confetti drifts down. Slow camera dolly back.'}
EXTRA = {'d10': ' Only these two girls; no birds, no parrots, no new characters enter the frame.', 'd11': ' No birds enter the frame.',
         'c2': ' Camila plays a few notes on the marimba while Lucía speaks.', 'c7': ' They all tap the marimba keys together.', 'd5': ' Colorful musical notes float in the air.', 'd6': ' Musical notes float out of the old radio.'}
a = json.load(open('assets.json')) if os.path.exists('assets.json') else {}
def dur(f): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]))
for s in P1 + P2:
    sid, w, line = s[0], s[1], s[2]
    base = 'Stylized 3D animated film, one continuous shot, no cuts, no text, no subtitles. '
    if w == '-': p = base + MOVE[sid]; d = 5
    elif sid in MOVE: p = base + MOVE[sid]; d = 10 if dur(f'vo/{sid}.wav') > 4.4 else 5
    else:
        p = base + f'{WHO[w]}: "{line}" Natural expressive acting, the others react. Characters keep their relative heights. Gentle camera.' + EXTRA.get(sid, '')
        d = 10 if dur(f'vo/{sid}.wav') > 4.4 else 5
    e = a.get(sid, {})
    if not e.get('asset'):
        r = requests.post('https://api.elevenlabs.io/v1/assets', headers=H, files={'asset': (sid + '.png', open(f'sf/{sid}.png', 'rb'), 'image/png')}, data={'name': 'hen3_' + sid}, timeout=300)
        j = r.json(); e['asset'] = j.get('asset_id') or j.get('id')
    e.update(dur=d, prompt=p); a[sid] = e; print(sid, e['asset'], d, flush=True)
json.dump(a, open('assets.json', 'w'), indent=0, ensure_ascii=False)
