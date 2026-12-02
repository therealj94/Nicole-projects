# Sube cuadros a ElevenLabs y arma prompts de animación -> assets.json
import os, sys, json, subprocess, requests
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D); os.chdir(D); from spec import *
H = {'xi-api-key': os.environ['ELEVEN_API_KEY']}
WHO = {'G': 'The macaw (guara) speaks in Spanish, beak moving, beak with no teeth, wings only (no hands)',
       'K': 'Kevin, the boy in the blue sweater, speaks in Spanish, lips moving naturally',
       'C': 'Camila, the 9-year-old girl with yellow glasses, speaks in Spanish, lips moving naturally',
       'L': 'Lucía, the little curly-haired girl with black glasses, speaks in Spanish, lips moving naturally'}
MOVE = {'c5': 'Slow cinematic aerial drift over the cloud-wrapped green mountains, white clouds roll slowly over the peaks, the river sparkles as it flows down toward the little town. No people, no birds.',
        'c7': 'Gentle slow camera push in through the misty cloud forest, fog drifts between the mossy trees, the quetzal turns its head and its long green tail feathers sway softly in the breeze. No people, no parrots.',
        'd8': 'Camila walks confidently toward the camera down the runway, soft white mist flows from her tulle skirt and drifts across the floor, her sheer veil floats, spotlights sweep, audience cheers. She keeps her child proportions. No birds.',
        'd9': 'The cartoon character walks forward along the stage toward the camera with small happy steps, smiling and waving at the cheering audience; the shiny drops on the dress sparkle, light mist drifts on the floor. Slow camera dolly back. No birds.'}
EXTRA = {'d10': ' Only these two girls; no birds, no parrots, no new characters enter the frame.', 'd11': ' No birds enter the frame.',
         'c2': ' Camila points at the cloudy mountain while Lucía looks.', 'c6': ' She points at the picture in the book.', 'd6': ' Soft white mist flows gently around the costumes.',
         'c1': ' A little white mist curls around it. No people enter the frame.', 'c11': ' No people enter the frame.', 'c4': ' No other people enter the frame.', 'c10': ' No other people enter the frame.',
         'd4': ' He waves the tulle around like fog.', 'd5': ' No other people enter the frame.', 'c9': ' No other people enter the frame.', 'd3': ' No birds, no other people enter the frame.'}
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
        r = requests.post('https://api.elevenlabs.io/v1/assets', headers=H, files={'asset': (sid + '.png', open(f'sf/{sid}.png', 'rb'), 'image/png')}, data={'name': 'hen4_' + sid}, timeout=300)
        j = r.json(); e['asset'] = j.get('asset_id') or j.get('id')
    e.update(dur=d, prompt=p); a[sid] = e; print(sid, e['asset'], d, flush=True)
json.dump(a, open('assets.json', 'w'), indent=0, ensure_ascii=False)
