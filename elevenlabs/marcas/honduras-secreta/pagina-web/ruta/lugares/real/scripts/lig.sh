#!/bin/bash
# lig.sh id bytes : version liviana 576x1312 con peso tope
V=/home/user/Nicole-projects/elevenlabs/marcas/honduras-secreta/pagina-web/borrador/vid; L=$(mktemp -u); n=$(ffprobe -v error -count_packets -show_entries stream=nb_read_packets -of csv=p=0 $V/ruta_real/$1_a.mp4 | tr -d ,)
K=$(( $2 * 8 * 24 / n / 1000 * 975 / 1000 ))
C="-vf scale=576:1312:flags=lanczos,format=yuv420p -c:v libx264 -profile:v high -preset slower -b:v ${K}k -maxrate $((K*18/10))k -bufsize $((K*25/10))k -g 24 -bf 2 -an -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv"
ffmpeg -v error -y -i $V/ruta_real/$1_a.mp4 $C -pass 1 -passlogfile $L -f null /dev/null && ffmpeg -v error -y -i $V/ruta_real/$1_a.mp4 $C -pass 2 -passlogfile $L -movflags +faststart $V/ruta_n/$1.tmp.mp4 && [ "$(ffprobe -v error -count_packets -show_entries stream=nb_read_packets -of csv=p=0 $V/ruta_n/$1.tmp.mp4 | tr -d ,)" = "$n" ] && mv $V/ruta_n/$1.tmp.mp4 $V/ruta_n/$1.mp4; rm -f $L*; stat -c '%n %s' $V/ruta_n/$1.mp4
