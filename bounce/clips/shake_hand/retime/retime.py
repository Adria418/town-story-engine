import sys,os,json,subprocess,wave,numpy as np,importlib.util
E='/home/user/cocajolaoffical/town-story-engine/';C=E+'bounce/clips/shake_hand/';N_='/dev/shm/nv/'
sys.path[:0]=[E+'audio_tools',E+'bounce/tools',E]
import narrate as N
a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',N_+'audio/vo.wav','-ar',str(N.SR),'-ac','1','-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
toks=open(C+'script.txt',encoding='utf8').read().split();dur=len(a)/N.SR
al=N.aligner();T0=al(a,toks);print('not lined up',[toks[i] for i,x in enumerate(T0) if x is None])
T=[[float(s),float(e)] for s,e in N.fill(T0,toks,dur)]
# a word never starts inside a silence
h=int(N.SR*.01);e=20*np.log10(np.sqrt((a[:len(a)//h*h].reshape(-1,h)**2).mean(1))+1e-7);q=e<-40
for i in range(1,len(T)):
    if toks[i-1].rstrip('"')[-1] in '.!?,':
        k=int(T[i][0]*100)
        lo=max(0,int(T[i-1][0]*100)+5);hi=min(len(q),int(T[i][1]*100))
        best=None;j=lo
        while j<hi:
            if q[j]:
                m=j
                while m<len(q) and q[m]:m+=1
                if m-j>=10 and (best is None or m-j>best[1]-best[0]):best=(j,m)
                j=m
            else:j+=1
        if best and best[1]/100<T[i][1]: T[i-1][1]=best[0]/100;T[i][0]=max(best[1]/100-.02,T[i-1][1])
json.dump(dict(words=toks,times=[[round(x,3) for x in t] for t in T],duration=round(dur,3)),open(N_+'timings.json','w'))
O=json.load(open(C+'timings.json'));assert O['words']==toks
sp=importlib.util.spec_from_file_location('story',C+'story.py');st=importlib.util.module_from_spec(sp);sp.loader.exec_module(st)
plan=json.load(open(C+'plan.json'))['beats'];S=st.SEGMENTS
first=[];w=0
for b in plan: first.append(w);w+=len(b['text'].split())
K=[(0.,0.)]
for s in range(len(S)):
    f0=st.frames_of(S[s][1],S[s][2])[0]/24;i=first[s]
    if s:
        lead=max(0,O['times'][i][0]-f0);K.append((max(T[i-1][1]*.5+T[i][0]*.5 if T[i-1][1]>T[i][0]-lead else 0,T[i][0]-lead),f0))
K.append((dur,st.frames_of(S[-1][1],S[-1][2])[1]/24))
R=[];
for (n0,o0),(n1,o1) in zip(K,K[1:]):
    assert n1>n0 and o1>o0,(n0,n1,o0,o1);R.append((round(n0,2),round((o1-o0)/(n1-n0),2)))
print('speed of pictures per sentence',R);json.dump(K,open(N_+'knots.json','w'))
inv=lambda t:float(np.interp(t,[k[1] for k in K],[k[0] for k in K]))
sfx=json.load(open(C+'sfx.json'));soft=0
for e_ in sfx:
    e_[0]=round(inv(e_[0]),3)
    for i,x in enumerate(toks):
        if x.strip('".,').lower() in('poof','quacks','knocked','owned') and T[i][0]-.12<e_[0]<T[i][1]:e_[2]*=.5;soft+=1
json.dump(sorted(sfx,key=lambda z:z[0]),open(N_+'sfx.json','w'));json.dump([],open(N_+'amb.json','w'));print('sounds',len(sfx),'softened',soft,'length',dur)

fw=lambda t:float(np.interp(t,[k[0] for k in K],[k[1] for k in K]))
d=sorted(((abs(fw(T[i][0])-O['times'][i][0]),toks[i],round(T[i][0],2),i) for i in range(len(toks))),reverse=True)[:12];print('picture vs word, worst',[(round(x[0],2),)+x[1:] for x in d])
print('last words',[(toks[i],T[i]) for i in range(-9,0)])
print('banners',[ (i,e) for i in range(39) for e in json.load(open(C+f'segs/{i}/bake.json')).get('effects',[]) if e['kind']=='banner'])
