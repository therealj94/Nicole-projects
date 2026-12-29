# armar.sh : cuando un tramo ya tiene profundidad y movimiento, lo arma (ritmo, color, datos, videos). armar.txt: carpeta|color|kbps_a|kbps_b
cd $(dirname $(realpath $0)); while ! grep -q FIN ba3.log; do sleep 3; done
while :; do s=0; while IFS='|' read -r X C A B; do grep -qx $X armado.txt && continue; grep -qx $X hecho.txt || continue; bash haz.sh $X "$C" $A $B > $X/h.log 2>&1; echo $X >> armado.txt; s=1; break; done < armar.txt; [ $s = 0 ] && { [ -f fin.cola ] && exit; sleep 4; }; done
