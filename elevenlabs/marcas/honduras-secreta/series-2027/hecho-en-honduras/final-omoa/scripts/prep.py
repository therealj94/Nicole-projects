# Sube cuadros a ElevenLabs y arma prompts de animación -> assets.json
import os, sys, json, subprocess, requests
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D); os.chdir(D); from spec import *
H = {'xi-api-key': os.environ['ELEVEN_API_KEY']}
WHO = {'G': 'The macaw (guara) speaks in Spanish, beak moving, beak with no teeth, wings only (no hands)',
       'K': 'Kevin, the boy in the blue sweater, speaks in Spanish, lips moving naturally',
       'C': 'Camila, the 9-year-old girl with yellow glasses, speaks in Spanish, lips moving naturally',
       'L': 'Lucía, the little curly-haired girl with black glasses, speaks in Spanish, lips moving naturally'}
MOVE = {'c5': 'Slow cinematic aerial drift over the old stone fortress by the sea, palm trees sway in the breeze, gentle turquoise waves roll onto the shore, small clouds move. No people, no birds.',
        'c7': 'Very slow respectful camera glide along the old coral-stone and brick wall, soft morning light, leaves move gently in the breeze, the small bouquet of flowers at the foot of the wall. No people, no birds.',
        'd8': 'Camila walks gracefully and slowly along the stone rampart toward the camera like a queen, her huge turquoise and sapphire wave skirt and sea-foam cape flutter softly in the sea breeze, the little lantern on her crown glows; sparkling silver light rises up from the sea waves behind her and swirls gently. She smiles with joy. She keeps her child proportions. Only Camila, no birds.',
        'd9': 'The little pirate girl lowers her cardboard spyglass, sees Camila and both girls laugh happily; they step toward each other and shake hands warmly on the rampart, silver sparkles rise from the sea behind them. The little girl stays much smaller than Camila. Wholesome and friendly. Only these two girls, no birds.'}
SOLO = {'c1','c3','c4','c6','c8','c9','c10','c11','c12','d2','d3','d4','d5','d7','d12'}
EXTRA = {'c1': ' No people enter the frame.', 'c12': ' She lifts the shiny silver bottle cap like a coin. No people enter the frame.'.replace('She','The macaw'), 'd7': ' No people enter the frame.', 'd12': ' Soft silver sparkles drift over the sea. No people enter the frame.',
         'c2': ' Camila points at the fortress photo in the book while Lucía looks amazed. Only these two girls; nobody else enters.', 'c6': ' She points at the picture of the coral-stone wall in the book.', 'c8': ' He points at the painting of the fortress in the book.',
         'd4': ' Bottle caps slide off his head and shoulders as he laughs.', 'd5': ' The sea-blue cape flutters as she shows it.', 'd3': ' She shows the shiny bottle cap like a treasure coin.',
         'd6': ' Behind him the two girls in their costumes smile and wave. Only these three children; nobody else enters.', 'd1': ' Only these two girls and the guara; nobody else enters.',
         'd10': ' Silver sparkles drift up from the sea. Only these two girls; no birds, no new characters enter the frame.', 'd11': ' Silver sparkles and confetti fall. Only these two girls; no birds enter the frame.'}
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
        r = requests.post('https://api.elevenlabs.io/v1/assets', headers=H, files={'asset': (sid + '.png', open(f'sf/{sid}.png', 'rb'), 'image/png')}, data={'name': 'hen6_' + sid}, timeout=300)
        j = r.json(); e['asset'] = j.get('asset_id') or j.get('id')
    e.update(dur=d, prompt=p); a[sid] = e; print(sid, e['asset'], d, flush=True)
json.dump(a, open('assets.json', 'w'), indent=0, ensure_ascii=False)
