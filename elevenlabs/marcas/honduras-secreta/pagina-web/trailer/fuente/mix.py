import json, subprocess, sys
sys.argv += []
import importlib.util
END=75.95; TOTAL=82.8; GA0=67.2
vo=json.load(open('vo_plan.json'))
# transiciones (inicio de cada segmento) para whoosh
cuts=[2.6,5.4,8.2,11.0,12.8,14.6,17.0,19.6,22.4,25.0,27.6,30.4,32.6,45.4,50.2,54.4,60.4,63.6,GA0,END]
titles=[0.25,6.0,8.45,11.25,14.85,19.85,25.25,30.7,32.75,34.25,36.85,38.85,40.85,43.25,45.65,50.45,54.6,60.65,63.85,GA0+.2,GA0+.9,GA0+1.2,GA0+1.7,END+0.9,END+2.3]
sfx=[('impact',0.0,0.9),('flash',2.6,0.7),('flash',30.4,0.6),('flash',END,0.7),('coins',8.5,0.8),('coins',13.0,0.6),('tickets',50.3,0.8),('tickets',GA0+3.4,0.7),('impact',GA0+3.55,0.5),('coins',56.2,0.5),('coins',57.0,0.5),('pop',57.8,0.6),('tickets',58.9,0.6),('tap',39.0,0.7),('tap',39.4,0.7),('tap',39.8,0.7),('coins',41.4,0.5)]
for i,c in enumerate(cuts):
    if c in (2.6,30.4,END): continue
    sfx.append(('whoosh1' if i%2 else 'whoosh2',c-0.3,0.55))
for t in titles: sfx.append(('pop',t,0.45))
inp=['-i','au/music.mp3','-i','au/music.mp3']; fc=[]; n=2
fc.append(f"[0]atrim=7.4:{7.4+45.6},asetpts=PTS-STARTPTS,afade=t=out:st=44.8:d=0.8,volume=1.0[m1]")
fc.append(f"[1]atrim=31.8,asetpts=PTS-STARTPTS,afade=t=in:st=0:d=0.8,adelay=44800|44800,volume=1.0[m2]")
fc.append("[m1][m2]amix=inputs=2:normalize=0,atrim=0:%s[mus]"%TOTAL)
vl=[]
for v in vo:
    inp+=['-i',v['f']]; d=int(v['t']*1000); g=1.5 if 'app_' in v['f'] else 1.0
    fc.append(f"[{n}]aresample=48000,aformat=channel_layouts=stereo,volume={g},adelay={d}|{d}[v{n}]"); vl.append(f"[v{n}]"); n+=1
fc.append("".join(vl)+f"amix=inputs={len(vl)}:normalize=0,asplit=2[vo][vsc0]"); fc.append("[vsc0]apad=whole_dur=%s[vsc]"%TOTAL)
sl=[]
for name,t,g in sfx:
    inp+=['-i',f'au/{name}.mp3']; d=max(0,int(t*1000))
    fc.append(f"[{n}]aresample=48000,aformat=channel_layouts=stereo,volume={g*0.55},adelay={d}|{d}[s{n}]"); sl.append(f"[s{n}]"); n+=1
fc.append("".join(sl)+f"amix=inputs={len(sl)}:normalize=0[sfx]")
fc.append("[mus]aresample=48000,aformat=channel_layouts=stereo,volume=0.9[mus2]")
fc.append("[mus2][vsc]sidechaincompress=threshold=0.03:ratio=6:attack=30:release=450:makeup=1[duck]")
fc.append(f"[duck][vo][sfx]amix=inputs=3:normalize=0,atrim=0:{TOTAL},afade=t=out:st={TOTAL-0.8}:d=0.8,loudnorm=I=-14:TP=-1.5:LRA=9[out]")
cmd=['ffmpeg','-y','-v','error']+inp+['-filter_complex',';'.join(fc),'-map','[out]','-ar','48000','-c:a','pcm_s16le','out/mix.wav']
subprocess.run(cmd,check=True)
