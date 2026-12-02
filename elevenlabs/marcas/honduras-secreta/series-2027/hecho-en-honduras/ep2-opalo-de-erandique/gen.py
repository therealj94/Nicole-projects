# Voces y cuadros. uso: python3 gen.py vo|sf [ids...]
import sys, os, subprocess, json
from concurrent.futures import ThreadPoolExecutor
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D); os.chdir(D); from spec import *
EL = '/home/user/Nicole-projects/elevenlabs/el.py'
MODE = sys.argv[1]; IDS = sys.argv[2:]
DESC = {
 'K': 'Kevin: Honduran boy about 9 with dark brown skin, spiky black hair, royal blue sweater, denim shorts, colorful sneakers (exactly as in his reference)',
 'C': 'Camila: 9-year-old girl with child proportions, taller and older than Lucía, long wavy brown hair, yellow-tinted round glasses (exactly as in her reference); at home she wears a cream long-sleeve shirt and blue denim overalls',
 'L': 'Lucía: a little 5-year-old girl, clearly much smaller and younger than Camila and Kevin (her head reaches only about their shoulder), round toddler face, very curly voluminous dark hair, black round glasses, warm brown skin (exactly as in her reference); at home she wears a yellow t-shirt and denim shorts',
 'G': 'the guara: the Honduras Secreta mascot exactly as in its reference — 3D scarlet macaw with red feathers, blue and yellow wings, white face, exactly two wings and no hands, beak with no teeth, wearing a beige bucket hat with the colorful Honduras Secreta logo patch on the front',
}
REF = {'K': 'ref/kevin.jpg', 'C': 'ref/vale.jpg', 'L': 'ref/anto.jpg', 'G': 'ref/guara.jpg', 'A': 'ref/cos_c.png', 'B': 'ref/cos_l.png',
       'D': 'ref/cos_l.png', 'S': 'ref/sketch.png', 'O': 'ref/opalo.png', 'T': 'ref/taller.png', 'P': 'ref/pasarela.png'}
def vo(s):
    sid, w, line = s[0], s[1], s[2]
    if w == '-': return
    raw = f'vo/{sid}_raw.mp3'; out = f'vo/{sid}.wav'
    subprocess.run(['python3', EL, 'tts', line, '-o', raw, '--voice', VOICE[w]], capture_output=True)
    af = f'rubberband=pitch={PITCH[w]}' if w in PITCH else 'anull'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-af', af + ',aresample=48000', '-ac', '1', out])
    subprocess.run(['python3', EL, 'stt', out, '-o', f'vo/{sid}.json'], capture_output=True)
    print(sid, w, '|', json.load(open(f'vo/{sid}.json')).get('text'), flush=True)
def sf(s):
    sid, w, line, en, scene, typ, refs = s
    chars = ' '.join(DESC[c] + '.' for c in refs if c in DESC)
    p = (f'Vertical 9:16 still frame from a 3D animated feature film (Pixar-like, warm cinematic lighting). {scene} {chars} '
         'All children have child proportions; keep relative heights (Lucía smallest). Keep the top 12% of the frame free of faces for subtitles. '
         + ('' if 'G' in refs else 'No parrots or birds. ') + 'Full-bleed image, no black bars. No text, no letters, no watermarks.')
    args = ['python3', EL, 'image', p, '-o', f'sf/{sid}.png', '--ar', '9:16'] + (['--model', os.environ['IMGM']] if os.environ.get('IMGM') else [])
    for c in refs: args += ['--ref', REF[c]]
    r = subprocess.run(args, capture_output=True, text=True)
    print(sid, 'ok' if os.path.exists(f'sf/{sid}.png') else r.stdout[-300:], flush=True)
fn = vo if MODE == 'vo' else sf
with ThreadPoolExecutor(6) as ex: list(ex.map(fn, [s for s in P1 + P2 if not IDS or s[0] in IDS]))
