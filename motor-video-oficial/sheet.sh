# uso: sheet.sh nombre cols t1 t2 ...
n=$1;c=$2;shift 2;rm -rf out/$n;mkdir -p out/$n;i=0;L=("" "" "" "")
for t in "$@";do L[$((i%4))]+=" $t";i=$((i+1));done
for k in 0 1 2 3;do [ -n "${L[$k]}" ]&&(timeout 110 node run.js s $n ${L[$k]} 2>&1 | grep -vE ' ms$' )& done;wait
ffmpeg -v error -y -pattern_type glob -i "out/$n/*.jpg" -vf "scale=300:-1,tile=${c}x$(( ($#+c-1)/c )):padding=4" -frames:v 1 out/$n.jpg
