# Une los segmentos de seg/ (en el orden de render.SEGS), mezcla voz+efectos con la música (baja, con ducking) y saca las versiones finales.
import subprocess, json, os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import render
OUT = sys.argv[1] if len(sys.argv) > 1 else 'out'
os.makedirs(OUT, exist_ok=True)
segs = [f'seg/{i:02d}_{S["name"]}' for i, S in enumerate(render.SEGS)]
for s in segs: assert os.path.exists(s + '.mp4'), s
open('seg/list.txt', 'w').write(''.join(f"file '{os.path.basename(s)}.mp4'\n" for s in segs))
open('seg/alist.txt', 'w').write(''.join(f"file '{os.path.basename(s)}.wav'\n" for s in segs))
run = lambda a: subprocess.run(a, check=True)
run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', 'seg/list.txt', '-c', 'copy', 'seg/all_v.mp4'])
run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', 'seg/alist.txt', '-c', 'pcm_s16le', 'seg/all_vo.wav'])
T = sum(json.load(open(s + '.json'))['T'] for s in segs)
fc = (f"[1]aresample=48000,aformat=channel_layouts=mono,volume=0.30,afade=t=in:d=0.4,afade=t=out:st={T-2.2:.2f}:d=2.2,atrim=0:{T:.3f}[mus];"
      "[0]aresample=48000,asplit=2[vo][sc];"
      "[mus][sc]sidechaincompress=threshold=0.03:ratio=6:attack=15:release=350[duck];"
      "[vo][duck]amix=inputs=2:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000[a]")
run(['ffmpeg', '-y', '-v', 'error', '-i', 'seg/all_vo.wav', '-stream_loop', '-1', '-i', 'au/music.mp3', '-filter_complex', fc, '-map', '[a]', '-ac', '2', '-ar', '48000', 'seg/all_a.wav'])
hq = f'{OUT}/Tutorial_Giveaway_Roatan.mp4'
run(['ffmpeg', '-y', '-v', 'error', '-i', 'seg/all_v.mp4', '-i', 'seg/all_a.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-pix_fmt', 'yuv420p',
     '-profile:v', 'high', '-movflags', '+faststart', '-c:a', 'aac', '-b:a', '192k', '-shortest', hq])
# ligera: 720x1280, 2 pasadas a tasa fija para quedar < 20 MB
lt = f'{OUT}/Tutorial_Giveaway_Roatan_ligero.mp4'; vb = int((18.5 * 8 * 1024) / T - 128)
for ps in (1, 2):
    a = ['ffmpeg', '-y', '-v', 'error', '-i', hq, '-vf', 'scale=720:1280:flags=lanczos', '-c:v', 'libx264', '-preset', 'slow', '-b:v', f'{vb}k', '-pass', str(ps), '-passlogfile', 'seg/x264', '-pix_fmt', 'yuv420p']
    run(a + (['-an', '-f', 'mp4', '/dev/null'] if ps == 1 else ['-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', lt]))
print('T', round(T, 2), 'vb', vb)
