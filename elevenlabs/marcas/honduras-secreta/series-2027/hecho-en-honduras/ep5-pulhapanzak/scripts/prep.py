# Sube cuadros a ElevenLabs y arma prompts de animación -> assets.json
import os, sys, json, subprocess, requests
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D); os.chdir(D); from spec import *
H = {'xi-api-key': os.environ['ELEVEN_API_KEY']}
WHO = {'G': 'The macaw (guara) speaks in Spanish, beak moving, beak with no teeth, wings only (no hands)',
       'K': 'Kevin, the boy in the blue sweater, speaks in Spanish, lips moving naturally',
       'C': 'Camila, the 9-year-old girl with yellow glasses, speaks in Spanish, lips moving naturally',
       'L': 'Lucía, the little curly-haired girl with black glasses, speaks in Spanish, lips moving naturally'}
MOVE = {'c5': 'Slow cinematic drift toward the tall waterfall, white water falls and foams into the pool, spray drifts, the rainbow shimmers, the river flows away through the jungle. No people, no birds.',
        'c7': 'Camera slowly glides along the wet rocky ledge behind the waterfall curtain, water pours down in front, sunlight sparkles through the falling water. No people, no birds.',
        'd8': 'Camila glides smoothly along the zipline cable across the frame in front of the waterfall, her white and silver strip cape and turquoise skirt flutter in the wind, she smiles with arms open; sparkling golden and silver glitter rises up from the waterfall spray and swirls around her. She keeps her child proportions. Only Camila, no birds.',
        'd9': 'The two cartoon characters glide gently along the zipline cable in front of the waterfall, the little girl waves happily at the camera while the boy behind holds her safely; sunlight hits the shiny pieces of her rainbow skirt making little rainbow sparkles, colorful glitter rises from the spray. Only these two, no birds.'}
SOLO = {'c1','c3','c4','c6','c8','c9','c10','c11','c12','d2','d3','d4','d7','d12'}
EXTRA = {'c1': ' No people enter the frame.', 'c12': ' The CD reflects little rainbow spots. No people enter the frame.', 'd7': ' No people enter the frame.', 'd12': ' Golden glitter drifts softly. No people enter the frame.',
         'c2': ' Camila points at the waterfall photo while Lucía looks. Only these two girls; nobody else enters.', 'c6': ' She points at the picture in the book.', 'c8': ' He swings the toy figure along the string like a zipline.',
         'd4': ' He shakes the plastic strips off like a waterfall.', 'd5': ' Little rainbow light spots dance around the room. Only these two children; nobody else enters.',
         'd6': ' He holds up the helmets proudly. Only these three children; nobody else enters.', 'd1': ' Only these two girls and the guara; nobody else enters.',
         'd10': ' Golden glitter falls softly. Only these two girls; no birds, no new characters enter the frame.', 'd11': ' Colorful glitter falls. Only these two girls; no birds enter the frame.'}
a = json.load(open('assets.json')) if os.path.exists('assets.json') else {}
def dur(f): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]))
for s in P1 + P2:
    sid, w, line = s[0], s[1], s[2]
    base = 'Stylized 3D animated film, one continuous shot, no cuts, no text, no subtitles. '
    if w == '-': p = base + MOVE[sid]; d = 5
    elif sid in MOVE: p = base + MOVE[sid]; d = 10 if dur(f'vo/{sid}.wav') > 4.4 else 5
    else:
        p = base + (f'{WHO[w]}, completely alone in the frame for the whole shot, speaks to the camera: "{line}" Natural expressive acting. Static camera. Nobody else appears at any moment: no children, no adults enter the frame.' if sid in SOLO else f'{WHO[w]}: "{line}" Natural expressive acting, characters keep their relative heights. Gentle camera.') + EXTRA.get(sid, '')
        d = 10 if dur(f'vo/{sid}.wav') > 4.4 else 5
    e = a.get(sid, {})
    if not e.get('asset'):
        r = requests.post('https://api.elevenlabs.io/v1/assets', headers=H, files={'asset': (sid + '.png', open(f'sf/{sid}.png', 'rb'), 'image/png')}, data={'name': 'hen5_' + sid}, timeout=300)
        j = r.json(); e['asset'] = j.get('asset_id') or j.get('id')
    e.update(dur=d, prompt=p); a[sid] = e; print(sid, e['asset'], d, flush=True)
json.dump(a, open('assets.json', 'w'), indent=0, ensure_ascii=False)
