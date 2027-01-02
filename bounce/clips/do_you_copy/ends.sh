# ends.sh   small picture of the start and the end of every shot, to check every camera move
D=/dev/shm/kl/ends; rm -rf $D; mkdir -p $D
/opt/tse/bin/python - <<'P' > /dev/shm/kl/jobs.ends 2>/dev/null
import reel as X
for s in X.ORDER: n=X.NF[s];print(f"{s}:1,{n//2 if n>60 else n-2},{n-2}" if n>60 else f"{s}:1,{n-2}")
P
TH=1 xargs -P4 -I{} sh -c '/opt/tse/bin/python roll.py /dev/shm/kl/ends 240x240 4 {} 2>&1 | grep -A9 "Trace\|Error" | tail -4' < /dev/shm/kl/jobs.ends
echo ALLDONE
