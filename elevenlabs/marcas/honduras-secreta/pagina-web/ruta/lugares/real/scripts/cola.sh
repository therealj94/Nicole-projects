# cola.sh : profundidad y movimiento de cada carpeta lista (cola.txt), una por una
cd $(dirname $(realpath $0)); while [ ! -f vu/mov.npy ]; do sleep 4; done
while :; do X=$(grep -v -x -F -f hecho.txt cola.txt | head -1); [ -z "$X" ] && { [ -f fin.cola ] && exit; sleep 4; continue; }
 (cd $X; python3 ../prof_rapido.py 4 252 448 && python3 ../geo1.py) > $X/g.log 2>&1; echo $X >> hecho.txt; done
