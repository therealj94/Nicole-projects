#!/bin/bash
# Une video + mezcla, saca versión ligera, portada y hoja de revisión
cd "$(dirname "$0")"; F=out/final; mkdir -p $F
ffmpeg -y -v error -i out/base.mp4 -i out/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart -shortest $F/Trailer_HondurasSecreta_lanzamiento.mp4
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $F/Trailer_HondurasSecreta_lanzamiento.mp4)
VB=$(python3 -c "print(int((13.5*8*1024*1024/$D - 128000)/1000))")
ffmpeg -y -v error -i $F/Trailer_HondurasSecreta_lanzamiento.mp4 -vf scale=720:1280:flags=lanczos -c:v libx264 -preset slow -b:v ${VB}k -maxrate $((VB*2))k -bufsize $((VB*2))k -pass 1 -an -f mp4 /dev/null && \
ffmpeg -y -v error -i $F/Trailer_HondurasSecreta_lanzamiento.mp4 -vf scale=720:1280:flags=lanczos -c:v libx264 -preset slow -b:v ${VB}k -maxrate $((VB*2))k -bufsize $((VB*2))k -pass 2 -c:a aac -b:a 128k -movflags +faststart $F/Trailer_HondurasSecreta_lanzamiento_ligero.mp4
rm -f ffmpeg2pass*
ffmpeg -y -v error -ss 3.9 -i out/base.mp4 -frames:v 1 -q:v 2 $F/Trailer_lanzamiento_portada.jpg
python3 - <<'PY'
from PIL import Image, ImageDraw, ImageFont
import subprocess
T=[1.0,4.2,10.5,14.0,18.5,22.5,26.0,35.0,45.0,58.0,66.0,82.0]
f=ImageFont.truetype('fonts/nunito900.ttf',30);w,h=360,640
o=Image.new('RGB',(6*w,2*(h+44)),(20,20,30));d=ImageDraw.Draw(o)
for i,t in enumerate(T):
    subprocess.run(['ffmpeg','-y','-v','error','-ss',str(t),'-i','out/final/Trailer_HondurasSecreta_lanzamiento.mp4','-frames:v','1','/tmp/claude-0/-home-user-Nicole-projects/dd5b2fc2-184e-5514-b789-f8432119b327/scratchpad/tr2/chk/rv.jpg'],check=True)
    x,y=(i%6)*w,(i//6)*(h+44)
    o.paste(Image.open('chk/rv.jpg').resize((w,h)),(x,y+44));d.text((x+10,y+6),f'{int(t//60)}:{t%60:04.1f}',font=f,fill=(255,255,255))
o.save('out/final/Trailer_lanzamiento_revision.jpg',quality=88)
PY
ls -la $F
