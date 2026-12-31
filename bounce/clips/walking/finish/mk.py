import numpy as np,json,wave,glob,os,subprocess
R='/home/user/cocajolaoffical/town-story-engine/';L=R+'assets/sfx/';SR=48000;r=np.random.RandomState(5)
def band(x,lo,hi):
    F=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/SR);return np.fft.irfft(F/(1+(f/hi)**6)*(1-1/(1+(f/lo)**4)),len(x))
def save(n,x):
    x=x/np.abs(x).max()*.9;w=wave.open(L+n+'_0.wav','w');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x*32767).astype('<i2').tobytes());w.close()
def load(n):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',L+n,'-ar',str(SR),'-ac','1','-f','f32le','-'],capture_output=True).stdout,np.float32)
T=lambda d:np.arange(int(d*SR))/SR
t=T(1.7);save('wind',band(r.randn(len(t)),180,900)*np.sin(np.pi*t/1.7)**1.5*(1+.4*np.sin(2*np.pi*1.7*t)))
t=T(1.1);save('rumble',(band(r.randn(len(t)),35,160)*(1+.5*np.sin(2*np.pi*11*t)))*np.minimum(1,t/.08)*np.minimum(1,(1.1-t)/.5))
t=T(1.0);h=lambda s,g:g*np.where(t>s,np.sin(2*np.pi*(62*(t-s)+7*(1-np.exp(-(t-s)*30))))*np.exp(-np.maximum(t-s,0)*17)*np.minimum(1,np.maximum(t-s,0)/.006),0);save('heartbeat',h(0,1)+h(.24,.7))
x=np.zeros(int(.9*SR));k=[load(f'wood_knock_{i}.wav') for i in range(5)]
for i,(s,g) in enumerate(((0,1),(.05,.6),(.11,.9),(.2,.5),(.27,.8),(.38,.4))):
    y=k[i%5];a=int(s*SR);m=min(len(y),len(x)-a);x[a:a+m]+=y[:m]*g*(1+.6*band(r.randn(m),800,5000)/1.)
save('wood_break',x*np.minimum(1,(.9-np.arange(len(x))/SR)/.2))
s=json.load(open('/dev/shm/wv/sfx.json'));out=[];last={}
quiet=[(0,1.73),(7.9,9.2)]
for e in s:
    t,n,g=e[0],e[1],e[2]
    if n=='step_concrete':
        own=abs(g-round(g,2))<1e-9 and g>=.2
        if own and not any(a<=t<b for a,b in quiet) and t<62.8: continue
        g=min(.42,g*(1 if own else 3.6))
        if t-last.get(n,-9)<.11: continue
    elif n=='whoosh' and t-last.get(n,-9)<.35: continue
    last[n]=t;out.append([t,n,round(g*.75,3) if n in('boom','ui_error','growl') else g]+e[3:])
for q in (8.0,8.25,8.5,8.75,9.0): out.append([q,'step_concrete',.3])
out.sort(key=lambda e:e[0]);json.dump(out,open('/dev/shm/wv/sfx.json','w'));print(len(out))
