# Referencias Omoa: fuerte, muralla, taller, detalles de trajes, música y efectos
import os, subprocess
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.abspath(__file__)))
EL = '/home/user/Nicole-projects/elevenlabs/el.py'
ST = '3D animated feature film style (Pixar-like), warm cinematic lighting. Full-bleed image, no black bars. No text, no letters.'
def img(j):
    out, p, ar, refs = j
    a = ['python3', EL, 'image', p, '-o', out, '--ar', ar]
    for r in refs: a += ['--ref', r]
    subprocess.run(a, capture_output=True); print(out, os.path.exists(out), flush=True)
FORT = ('ref/fort.png', f"Vertical 9:16 aerial view of a massive low Spanish colonial bastioned stone fortress on the Caribbean coast of Honduras (inspired by the real Fortaleza de San Fernando de Omoa): thick sloped walls of weathered pale coral stone and reddish brick, triangular bastions with small round stone sentry boxes (garitas) on the corners, a grassy inner courtyard, old stone buildings inside, tall coconut palms around it, the turquoise Caribbean sea right next to it and green mountains behind, bright sunny day, small white clouds. Completely empty, no people. {ST}", '9:16', [])
J = [
 ('ref/muralla.png', f"Vertical 9:16 view on top of the wide rampart walkway of the same colonial stone fortress as the reference: weathered pale coral-stone and brick parapet, a small round stone sentry box (garita) at the corner, the turquoise Caribbean sea and coconut palms behind, golden sunset light. Completely empty, no people. {ST}", '9:16', ['ref/fort.png']),
 ('ref/taller.png', f"Vertical 9:16 wide shot of a bright colorful children's craft workshop with no people: two dress forms, a tall one with a half-finished gown with a coral-stone and brick fortress bodice made of painted cardboard and a huge turquoise and sapphire tulle wave skirt, and a small child-size one with a little pirate costume: ruffled white blouse, navy vest, striped layered skirt trimmed with shiny silver bottle caps, a cardboard tricorn hat on top. Big wooden table with painted cardboard brick pieces, piles of turquoise and blue tulle from old curtains, a big glass jar full of shiny silver bottle caps, scissors, glue, paint, sunny window. {ST}", '9:16', ['ref/cos_c.png', 'ref/cos_l.png']),
 ('det_c_body.png', f"Close-up of a child gown on a dress form: long-sleeve fitted bodice with a high closed neckline sculpted like a fortress wall of coral stone and brick (painted recycled cardboard) with tiny glowing windows and recycled-glass gems, a golden rampart belt, a sea-foam cape and the top of a huge turquoise to sapphire tulle wave skirt with recycled sequins, warm studio light. {ST}", '1:1', ['ref/cos_c.png']),
 ('det_c_head.png', f"Close-up product shot of a fantasy child crown shaped like the battlements of a coral-stone fortress, with a tiny watchtower holding a small glowing lantern, on a velvet cushion. {ST}", '1:1', ['ref/cos_c.png']),
 ('det_l.png', f"Close-up detail of a little child pirate costume on a small dress form: cardboard tricorn hat with a colorful plastic-strip feather, ruffled white blouse, navy vest with bottle-cap buttons, a compass belt, striped sail-like layered skirt cascading with shiny silver bottle-cap coins, a sea-blue cape with a silver compass rose; a little shoebox treasure chest with silver coins and pearls on the table. No weapons. {ST}", '1:1', ['ref/cos_l.png']),
]
def mus(n):
    subprocess.run(['python3', EL, 'music', "Bright adventurous instrumental for a children's animated series, Caribbean coast feel, steel drums, marimba, light percussion, acoustic guitar, accordion and sparkling chimes, sea breeze, " + ('curious treasure-hunt mood' if n == 1 else 'joyful grand finale celebration mood'), '-o', f'au/m{n}.mp3', '--ms', '60000', '--instrumental'], capture_output=True)
    print('music', n, os.path.exists(f'au/m{n}.mp3'), flush=True)
def sfx(n, t):
    subprocess.run(['python3', EL, 'sfx', t, '-o', f'au/{n}.mp3'], capture_output=True); print('sfx', n, os.path.exists(f'au/{n}.mp3'), flush=True)
with ThreadPoolExecutor(10) as ex:
    side = [ex.submit(mus, 1), ex.submit(mus, 2),
            ex.submit(sfx, 'waves', 'gentle Caribbean sea waves on the shore, light breeze, outdoor ambience'),
            ex.submit(sfx, 'coins', 'many small metal bottle caps pouring and clinking like coins, cartoon'),
            ex.submit(sfx, 'spyglass', 'cartoon telescope extending, playful pop'),
            ex.submit(sfx, 'paint', 'brush painting on cardboard, short')]
    img(FORT)
    fs = [ex.submit(img, j) for j in J]
    [f.result() for f in fs + side]
