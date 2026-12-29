# E.sh clip ini fin carpeta primer_cuadro
ffmpeg -v error -y -i cl/$1.mp4 -vf "trim=start_frame=$2:end_frame=$3,scale=864:1536:flags=lanczos" -vsync 0 -start_number $5 -q:v 2 $4/f/%04d.jpg
