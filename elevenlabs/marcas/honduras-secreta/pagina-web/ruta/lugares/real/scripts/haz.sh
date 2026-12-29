# haz.sh carpeta "color" kbps_a kbps_b : ritmo + datos + videos
cd $(dirname $(realpath $0)); (cd $1; rm -rf ../${1}2; python3 ../ritmo.py ../${1}2); cp g_$1.json ${1}2/cfg.json; ln -sfn ../modelo ${1}2/modelo; bash arma.sh ${1}2 "$2" $3 $4
