#!/bin/bash
# version liviana de un tramo para vid/ruta_n (mismos ajustes que los demas). uso: liviana.sh id
V=$(cd "$(dirname "$0")/../../../../../borrador/vid"; pwd); L=$(mktemp -u)
C="-vf scale=576:1312:flags=lanczos,format=yuv420p -c:v libx264 -profile:v high -preset veryslow -b:v 1270k -maxrate 2300k -bufsize 3200k -g 24 -bf 2 -an -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv"
ffmpeg -v error -y -i $V/ruta_real/$1_a.mp4 $C -pass 1 -passlogfile $L -f null /dev/null && ffmpeg -v error -y -i $V/ruta_real/$1_a.mp4 $C -pass 2 -passlogfile $L -movflags +faststart $V/ruta_n/$1.n.mp4 && mv $V/ruta_n/$1.n.mp4 $V/ruta_n/$1.mp4; r=$?; rm -f $L*; [ $r = 0 ] || { echo "FALLO $1"; exit 1; }; stat -c '%n %s' $V/ruta_n/$1.mp4
