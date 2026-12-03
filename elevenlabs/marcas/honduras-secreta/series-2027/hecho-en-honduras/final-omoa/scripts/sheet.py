import sys,subprocess,os
from PIL import Image,ImageDraw
ids=sys.argv[2:]; out=sys.argv[1]; N=6; w,h=150,267
S=Image.new('RGB',(N*w+60,len(ids)*h),'white'); d=ImageDraw.Draw(S)
for r,i in enumerate(ids):
    f=f'clips/{i}.mp4'; D=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]))
    d.text((5,r*h+120),i,fill='black')
    for k in range(N):
        t=D*(k+.5)/N; subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',f,'-frames:v','1','-vf',f'scale={w}:{h}','/tmp/_f.png'])
        S.paste(Image.open('/tmp/_f.png'),(60+k*w,r*h))
S.save(out,quality=85)
