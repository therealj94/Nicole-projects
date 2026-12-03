#!/bin/bash
# uso: dl.sh id session gen HH:MM:SS signature
B='https://elevenlabsusercontent.com/database/workspace/97b52797260c40c4937461e1248e7df8/content_generation'
IFS=: read h m s <<< "$4"
T1="${DAY:-2026-12-03}T$h%3A$m%3A$s"; T2="${DAY:-2026-12-03}T$h%253A$m%253A$s"
curl -sf -o "clips/$1.mp4" "$B/$2/$3/content.mp4?response-content-disposition=attachment%3B%20filename%3D%22ElevenLabs_video_kling-4-0_Stylized%203D%20ani_$T1.mp4%22%3B%20filename%2A%3DUTF-8%27%27ElevenLabs_video_kling-4-0_Stylized%25203D%2520ani_$T2.mp4&Expires=${EXP:-1796259600}&KeyName=assets-cdn-key-1&Signature=$5" && echo "$1 ok $(ffprobe -v error -show_entries stream=width,height -of csv=p=0 clips/$1.mp4|head -1)" || echo "$1 FAIL"
