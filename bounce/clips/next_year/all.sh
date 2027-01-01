# all.sh   draws every picture of the final square video (4 at once). Safe to start again: it skips what is already drawn
D=/dev/shm/kl/final; mkdir -p $D; cp -n drawn/*.j* $D/ 2>/dev/null   # carry on from what was saved
/opt/tse/bin/python - > /dev/shm/kl/jobs.final 2>/dev/null <<'P'
import cut as X
J=[]
for s in X.ORDER:
    F=X.shots(s);n=max(1,round(len(F)/24))
    for k in range(n): J.append((len(F)//n,f"{s}:{','.join(map(str,F[k::n]))}"))
for _,j in sorted(J,reverse=True): print(j)
P
TH=1 xargs -P4 -I{} sh -c '/opt/tse/bin/python roll.py /dev/shm/kl/final 720x720 9 {} 2>&1 | grep -A4 "Trace\|Error" | tail -4' < /dev/shm/kl/jobs.final
echo ALLDONE
