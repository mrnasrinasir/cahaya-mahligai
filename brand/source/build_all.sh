set -e
cd /tmp/logo
OUT=/home/claude/cahaya-mahligai/brand
mkdir -p $OUT
setvb(){ python3 -c "
import json,sys;P=json.load(open('params.json'));P['viewbox']=json.loads(sys.argv[1]);P['out_scale']=float(sys.argv[2]);json.dump(P,open('params.json','w'),indent=1)" "$1" "$2"; }
setvb '[-73,7,528,341]' 1
python3 gen.py $OUT/cahaya-mahligai-logo.svg >/dev/null
python3 gen.py $OUT/cahaya-mahligai-logo-navy.svg "#0F2A3D" >/dev/null
r(){ NODE_PATH=$(npm root -g) node render.js "$1" "$2" "$3" "$4" "$5"; }
for w in 512 1024 2048; do h=$(python3 -c "print(round($w*341/528))"); r $OUT/cahaya-mahligai-logo.svg $OUT/cahaya-mahligai-logo-$w.png $w $h; done
r $OUT/cahaya-mahligai-logo.svg $OUT/cahaya-mahligai-logo-white-1024.png 1024 661 "#ffffff"
r $OUT/cahaya-mahligai-logo-navy.svg $OUT/cahaya-mahligai-logo-navy-1024.png 1024 661
setvb '[-118.75,-132.75,620,620]' 1
python3 gen.py $OUT/cahaya-mahligai-logo-square.svg >/dev/null
python3 gen.py $OUT/cahaya-mahligai-logo-square-navy.svg "#0F2A3D" >/dev/null
for w in 512 1024; do r $OUT/cahaya-mahligai-logo-square.svg $OUT/cahaya-mahligai-logo-square-$w.png $w $w; r $OUT/cahaya-mahligai-logo-square-navy.svg $OUT/cahaya-mahligai-logo-square-navy-$w.png $w $w; done
