# Genera los cuadros iniciales de cada toma. uso: python3 frames.py [ids...]
import sys, os, subprocess
from concurrent.futures import ThreadPoolExecutor
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D); from spec import *
EL = '/home/user/Nicole-projects/elevenlabs/el.py'; os.makedirs(f'{D}/sf', exist_ok=True)
DESC = {
 'K': 'Kevin: Honduran boy about 9 with dark brown skin, spiky black hair, royal blue long-sleeve sweater, denim shorts, colorful sneakers (exactly as in his reference)',
 'V': 'Valentina: 9-year-old girl, taller and older than Antonella, long wavy brown hair, yellow-tinted round glasses, cream long-sleeve shirt with small prints, blue denim overalls, white sneakers (exactly as in her reference)',
 'G': 'the guara: 3D scarlet macaw with red feathers, blue and yellow wings, exactly two wings, beak with no teeth, wearing a beige bucket hat with the Honduras Secreta logo patch (exactly as in its reference)',
 'N': 'Antonella: a little 5-year-old girl, clearly much smaller and younger than Valentina and Kevin (her head reaches only about their shoulder), toddler-like round face and short chubby limbs, with very curly voluminous dark hair (colocha), black round glasses, warm brown skin, yellow t-shirt, light denim shorts, white sneakers (exactly as in her reference)',
 'A': 'the grandmother: kind Honduran abuela about 70, gray hair in a low bun, flowered dress, light blue apron, sandals (exactly as in her reference)',
}
REF = {'N': 'ref/anto.jpg', 'K': 'ref/kevin.jpg', 'V': 'ref/vale.jpg', 'G': 'ref/guara.jpg', 'A': 'ref/abuela.png'}
def who(scene):
    s = scene.lower(); w = ''
    if 'kevin' in s: w += 'K'
    if 'valentina' in s: w += 'V'
    if 'antonella' in s: w += 'N'
    if 'guara' in s: w += 'G'
    if 'grandmother' in s: w += 'A'
    if 'kids' in s: w += ('K' if 'K' not in w else '') + ('V' if 'V' not in w else '')
    return w
def run(s):
    sid, scene = s[0], s[4]
    if IDS and sid not in IDS: return
    w = who(scene)
    chars = ' '.join(DESC[c] + '.' for c in w)
    p = (f'Vertical 9:16 still frame from a 3D animated feature film (Pixar-like, warm cinematic lighting), set in the town of Yoro, Honduras. {scene} '
         f'{chars} Keep the top 12% of the frame free of faces (sky, roof or background) for subtitles. '
         + ('' if 'G' in w else 'No birds, no parrots, no macaws. ') + 'Full-bleed image edge to edge, no black bars, no borders. Kevin holds nothing in his hands (no flashlight). No text, no letters, no watermarks.')
    args = ['python3', EL, 'image', p, '-o', f'{D}/sf/{sid}.png', '--ar', '9:16']
    for c in w: args += ['--ref', f'{D}/{REF[c]}']
    r = subprocess.run(args, capture_output=True, text=True)
    print(sid, w, 'ok' if os.path.exists(f'{D}/sf/{sid}.png') else r.stdout[-200:] + r.stderr[-200:], flush=True)
IDS = sys.argv[1:]
with ThreadPoolExecutor(6) as ex: list(ex.map(run, P1 + P2))
