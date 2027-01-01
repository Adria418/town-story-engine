# draws what is missing in small parts, N at a time (arg 1), skipping shots another program is on (arg 2...)
N=$1;shift
/opt/tse/bin/python - "$@" <<'P' > /dev/shm/kl/jobs
import shots as S,os,sys
J=[]
for s in S.ORDER:
    if s in sys.argv[1:]: continue
    F=[k for k in S.frames(s) if not os.path.exists(f'draw/{s}_{k:03d}.jpg')]
    for i in range(0,len(F),9): J.append((s!='8a',s+':'+','.join(map(str,F[i:i+9]))))
print(*[j for _,j in sorted(J)],sep='\n')
P
TH=1 xargs -P $N -I{} sh -c '/opt/tse/bin/python draw.py draw 900x900 8 {} >> draw/log 2>&1 || true' < /dev/shm/kl/jobs
echo finished
