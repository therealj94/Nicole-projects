#!/bin/bash
# Cierre real de Copán: segunda grabación de Rosa, sin música. Nunca los retratos generados.
# Uso: cierre_rosa.sh video_original.mp4 carpeta_temporal [voz_limpia.wav, alineada con el original]
# Rosa dio permiso para la app: no usar en anuncios ni en otros productos sin volver a preguntar.
# El recorte (380x675 en x=196) deja fuera al niño que está a su lado: no moverlo sin revisar cada cuadro.
set -e
V=$1; T=$2; A=${3:-$V}; O=$(dirname "$0")/../../../borrador/vid/ruta; TOTAL=11.6
F=/usr/share/fonts/opentype/inter/Inter
for l in es en; do
 if [ $l = es ]; then t1="La voz del jade es de Rosa"; t2="Himno Nacional en maya ch'orti' · La Pintada, Copán"
 else t1="The voice of the jade is Rosa's"; t2="Honduran national anthem in Maya Ch'orti' · La Pintada, Copán"; fi
 convert -size 720x1280 xc:none \( -size 720x460 gradient:'rgba(8,14,16,0)-rgba(8,14,16,0.9)' \) -geometry +0+820 -composite "$T/velo.png"
 convert -size 720x1280 xc:none -gravity north -font $F-SemiBold.otf -pointsize 44 -fill '#F6F0E2' -annotate +0+1072 "$t1" -font $F-Medium.otf -pointsize 25 -fill '#E8BA5C' -annotate +0+1140 "$t2" "$T/cred_$l.png"
 ffmpeg -y -v error -i "$V" -loop 1 -t $TOTAL -i "$T/velo.png" -loop 1 -t $TOTAL -i "$T/cred_$l.png" -i "$A" -filter_complex \
 "[0:v]crop=380:675:196:0,scale=720:1280:flags=lanczos,unsharp=5:5:0.5,setsar=1,fps=24[r];[r][1:v]overlay=shortest=1,fade=t=in:d=0.4,fade=t=out:st=9.7:d=0.6,tpad=stop_duration=3:color=black[a];[2:v]format=rgba,fade=t=in:st=0.8:d=0.8:alpha=1,fade=t=out:st=10.9:d=0.6:alpha=1[c];[a][c]overlay,trim=0:$TOTAL,format=yuv420p[v];[3:a]highpass=f=110,afade=t=in:d=0.08,afade=t=out:st=9.8:d=0.4,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000,aformat=channel_layouts=stereo,apad=whole_dur=$TOTAL,atrim=0:$TOTAL[s]" \
 -map '[v]' -map '[s]' -map_metadata -1 -c:v libx264 -preset slow -crf 24 -maxrate 1900k -bufsize 4M -r 24 -profile:v high -c:a aac -b:a 160k -movflags +faststart "$O/cop_cierre_$l.mp4"
done
ffmpeg -y -v error -ss 4 -i "$O/cop_cierre_es.mp4" -frames:v 1 -q:v 4 "$O/cop_cierre.jpg"
