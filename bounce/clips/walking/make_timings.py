"""word times for the one-go voice (writes timings.json)"""
import sys,json,subprocess,os,numpy as np
C=os.path.dirname(os.path.abspath(__file__))+'/';E=C+'../../../'
sys.path[:0]=[E+'audio_tools',E+'bounce/tools',E]
import narrate as N
a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',C+'audio/vo.wav','-ar',str(N.SR),'-ac','1','-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
toks=open(C+'script.txt',encoding='utf8').read().split();dur=len(a)/N.SR
T0=N.aligner()(a,toks);print('not lined up',[toks[i] for i,x in enumerate(T0) if x is None])
T=[[float(s),float(e)] for s,e in N.fill(T0,toks,dur)]
h=int(N.SR*.01);e=20*np.log10(np.sqrt((a[:len(a)//h*h].reshape(-1,h)**2).mean(1))+1e-7);q=e<-40
for i in range(1,len(T)):
    if toks[i-1].rstrip('"')[-1] in '.!?,':
        lo=max(0,int(T[i-1][0]*100)+5);hi=min(len(q),int(T[i][1]*100));best=None;j=lo
        while j<hi:
            if q[j]:
                m=j
                while m<len(q) and q[m]:m+=1
                if m-j>=10 and (best is None or m-j>best[1]-best[0]):best=(j,m)
                j=m
            else:j+=1
        if best and best[1]/100<T[i][1]:T[i-1][1]=best[0]/100;T[i][0]=max(best[1]/100-.02,T[i-1][1])
json.dump(dict(words=toks,times=[[round(x,3) for x in t] for t in T],duration=round(dur,3)),open(C+'timings.json','w'))
w=0
for l in open(C+'script.txt'):
    k=len(l.split())
    if k:print('%5.2f-%5.2f %s'%(T[w][0],T[w+k-1][1],l.strip()));w+=k
print(dur)
