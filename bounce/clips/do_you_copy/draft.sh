# draft.sh   rough draft of the crash: 12 pictures a second, small and quick. Skips what is already drawn
D=/dev/shm/kl/draft; mkdir -p $D
/opt/tse/bin/python - > /dev/shm/kl/jobs.draft <<'P'
T=dict(A=42,E=42,B=48,C=42,D=72)
for s,n in T.items():
    F=list(range(0,n,2));k=max(2,round(len(F)/10))
    for i in range(k): print(f"{s}:{','.join(map(str,F[i::k]))}")
P
SM=2 TH=1 xargs -P4 -I{} sh -c '/opt/tse/bin/python shots.py /dev/shm/kl/draft 480x480 6 {} 2>&1 | grep -A4 "Trace\|Error" | tail -4' < /dev/shm/kl/jobs.draft
echo ALLDONE
