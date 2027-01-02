# crash_first.sh   draws the crash before everything else, then carries on with the rest of the film
D=/dev/shm/kl/film
/opt/tse/bin/python - > /dev/shm/kl/jobs.crash <<'P'
import os
J=[]
for s,F,n in (('E',range(42),2),('C',range(42),3),('A',range(42),3),('D',list(range(22))+list(range(22,71,2))+[71],4),('3c',range(18),1)):
    F=[k for k in F if not os.path.exists(f'/dev/shm/kl/film/{s}_{k:03d}.jpg')]
    for i in range(n):
        if F[i::n]: J.append((len(F[i::n]),f"{s}:{','.join(map(str,F[i::n]))}"))
for _,j in sorted(J,reverse=True): print(j)
P
TH=1 xargs -P4 -I{} sh -c '/opt/tse/bin/python roll.py /dev/shm/kl/film 720x720 6 {} 2>&1 | grep -A4 "Trace\|Error\|TIME" | tail -4' < /dev/shm/kl/jobs.crash
echo CRASHDONE
bash all.sh
