# all.sh   draws every picture of the film (4 at once). Safe to start again: it skips what is already drawn2
D=/dev/shm/kl/film2; mkdir -p $D drawn2; cp -n drawn2/*.j* $D/ 2>/dev/null
/opt/tse/bin/python - > /dev/shm/kl/jobs.film 2>/dev/null <<'P'
import reel as X
J=[]
for s in X.ORDER:
    F=[k for k in X.shots(s) if not __import__('os').path.exists(f'/dev/shm/kl/film2/{s}_{k:03d}.jpg')];n=max(1,round(len(F)/20))
    if not F: continue
    for k in range(n): J.append((len(F)//n+100*(s in ('3c','A','E','B','C','D')),f"{s}:{','.join(map(str,F[k::n]))}"))
for _,j in sorted(J,reverse=True): print(j)
P
TH=1 xargs -P4 -I{} sh -c '/opt/tse/bin/python roll.py /dev/shm/kl/film2 720x720 6 {} 2>&1 | grep -A4 "Trace\|Error\|TIME" | tail -4' < /dev/shm/kl/jobs.film
echo ALLDONE
