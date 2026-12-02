# Genera hero de Camila, hero de Lucía e imagen de inspiración para los episodios 3-7
import os, subprocess
from concurrent.futures import ThreadPoolExecutor
D = os.path.dirname(os.path.abspath(__file__)); os.chdir(D); os.makedirs('img', exist_ok=True)
EL = '/home/user/Nicole-projects/elevenlabs/el.py'
STY = '3D animated feature film style (Pixar-like), cinematic lighting, family-friendly children\'s animation'
CAM = 'Camila, a 9-year-old girl with child proportions exactly like her reference (long wavy brown hair, yellow-tinted round glasses, round child face)'
LUC = 'Lucía, a cheerful little girl exactly like her reference (very curly voluminous dark hair, black round glasses, warm brown skin, round face), smaller and younger than a 9-year-old'
MOD = 'Modest, child-appropriate: long sleeves or covered shoulders, ankle-length closed skirt.'
EP = {
 'e3': dict(
  c="a magical fantasy gown called 'Marimba Real': the full ankle-length skirt is built from rows of polished wooden marimba keys of graduated sizes in warm honey and dark mahogany tones that click like music, a bodice of woven rainbow ribbons like the Honduran festival marimba fringes, gold musical-note embroidery, a crown shaped like little mallets with colorful round tips",
  l="an adorable costume called 'Baquetita': a puffy dress whose skirt is covered with dozens of soft colorful pompom balls like marimba mallet tips, a little wooden-bead belt, a headband with two tiny mallets",
  bg='a joyful outdoor stage at a small-town Honduran fair at dusk with papel picado and string lights',
  insp='Close-up of a beautiful traditional wooden marimba with long rows of polished keys and mallets resting on top, at a colorful Central American village fiesta with string lights at dusk. Photorealistic. No people, no text.'),
 'e4': dict(
  c="an ethereal fantasy gown called 'Dama de la Neblina': layers of soft grey-white and pale green tulle that look like drifting cloud, the bodice embroidered with tiny green moss, ferns and miniature pink and white orchids, a crown of silver branches with hanging dewdrops, a long misty cape",
  l="a sweet costume called 'Gotita de Rocío': a pale aqua puffy dress covered with hundreds of clear crystal droplets that sparkle, a little leaf collar, a headband with one big glass dewdrop",
  bg='a magical misty cloud forest with mossy trees and soft fog',
  insp='A misty cloud forest in the mountains of western Honduras: tall trees covered in moss, ferns and bromeliads, soft fog drifting between the branches, morning light rays. Photorealistic. No people, no text.'),
 'e5': dict(
  c="a spectacular fantasy gown called 'Cascada Eterna': a fitted bodice of shimmering silver-blue sequins, and an extremely long flowing train of layered translucent blue, white and turquoise chiffon that cascades like falling water, with sparkling crystal droplets and soft white foam ruffles at the hem, a crown like a small arc of mist",
  l="a cheerful costume called 'Arcoíris de Cascada': a puffy dress in soft rainbow stripes like the rainbow formed in waterfall mist, a little cape of clear sparkly droplets, a rainbow arc headband",
  bg='a lush tropical riverside with a big waterfall softly blurred behind',
  insp='The Pulhapanzak waterfall in Honduras: a powerful white waterfall about forty meters high pouring over rocks into a river surrounded by green tropical jungle, a rainbow in the mist. Photorealistic. No people, no text.'),
 'e6': dict(
  c="an elegant fantasy gown called 'Reina del Junco': a corset bodice and a full ankle-length skirt entirely hand-woven from natural golden reed (junco) in intricate patterns with bands of dyed red, blue and green fibers, and a giant woven wide-brim hat worn like a crown decorated with painted flowers",
  l="an adorable costume called 'Canastita': a round puffy dress woven from natural reed like a little basket with colorful woven flowers, and a tiny woven sun hat",
  bg='a warm artisan workshop full of woven hats and baskets',
  insp='Honduran artisan women\'s hands weaving a natural golden reed (junco) hat, with finished woven hats and colorful dyed fibers on a wooden table, warm light. Photorealistic. No faces, no text.'),
 'e7': dict(
  c="a magical night fantasy gown called 'Guardiana de la Noche': deep midnight-blue velvet covered with tiny glowing stars and constellations, a long starry cape, a soft white faux-fur collar and two little glowing paw-print brooches, a silver crescent crown",
  l="an adorable cuddly costume called 'Cadejito Blanco': a soft fluffy white faux-fur hooded cape with tiny floppy dog ears and gentle glowing eyes embroidered on the hood, over a long white dress, little white paw mittens",
  bg='a gentle moonlit village street at night with warm lanterns',
  insp='Storybook illustration of a kind fluffy white guardian dog with gentle glowing eyes walking beside a lantern-lit path in a quiet Central American village at night under the moon, cozy and not scary. No text.'),
}
def run(job):
    name, p, ar, refs = job
    if os.path.exists(f'img/{name}.png'): return print(name, 'skip')
    args = ['python3', EL, 'image', p, '-o', f'img/{name}.png', '--ar', ar]
    for r in refs: args += ['--ref', r]
    r = subprocess.run(args, capture_output=True, text=True)
    print(name, 'ok' if os.path.exists(f'img/{name}.png') else (r.stdout + r.stderr)[-200:], flush=True)
jobs = []
for k, e in EP.items():
    jobs.append((f'{k}_c', f'Vertical full-body hero shot, {STY}. {CAM} proudly stands in {e["bg"]}, wearing {e["c"]}. {MOD} Joyful proud smile. No text.', '9:16', ['../vale.jpg']))
    jobs.append((f'{k}_l', f'Vertical full-body hero shot, {STY}. {LUC} happily twirls in {e["bg"]}, wearing {e["l"]}. {MOD} No text.', '9:16', ['../anto.jpg']))
    jobs.append((f'{k}_i', e['insp'], '1:1', []))
with ThreadPoolExecutor(6) as ex: list(ex.map(run, jobs))
