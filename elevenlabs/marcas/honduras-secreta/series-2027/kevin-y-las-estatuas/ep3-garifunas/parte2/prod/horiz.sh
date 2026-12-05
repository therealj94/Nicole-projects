# Versión horizontal: fondo desenfocado + vertical centrado + paneles laterales
P=/home/user/Nicole-projects/elevenlabs/marcas/honduras-secreta/series-2027/kevin-y-las-estatuas/ep3-garifunas/parte2/h_panels.png
V=out/Garifunas_Parte2_vertical.mp4; O=out/Garifunas_Parte2_horizontal.mp4
ffmpeg -v error -y -i $V -i $P -filter_complex "[0:v]split[a][b];[a]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,boxblur=30:3,eq=brightness=-0.18[bg];[b]scale=-2:1080[fg];[bg][fg]overlay=(W-w)/2:0[m];[m][1:v]overlay=0:0,format=yuv420p[v]" -map "[v]" -map 0:a -c:v libx264 -crf 18 -preset medium -c:a aac -b:a 192k -movflags +faststart $O
ffmpeg -v error -y -i $O -vf scale=1280:720 -c:v libx264 -b:v 1000k -maxrate 1300k -bufsize 2000k -c:a aac -b:a 128k -movflags +faststart ${O%.mp4}_movil.mp4
