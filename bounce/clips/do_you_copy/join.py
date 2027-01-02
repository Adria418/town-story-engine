"""python join.py DRAWN OUT.mp4 SIZE   rough draft of the crash: glow, flash, film look and crash sounds"""
import sys,os,subprocess as U,numpy as np,cv2,soundfile as sf
from multiprocessing import Pool
from scipy.signal import butter,sosfilt,resample_poly
D,O,S=sys.argv[1],sys.argv[2],int(sys.argv[3]);NF=dict(A=42,E=42,B=48,C=42,D=72);ORDER='AEBCD';START={};n=0
for s in ORDER: START[s]=n;n+=NF[s]
TOTAL=n;BOOM=START['D']/24+(4.42-4.14)/2.3*3
def one(n):
    s=[x for x in ORDER if n>=START[x]][-1];k=n-START[s];k2=max(j for j in range(0,k+1) if os.path.exists(f'{D}/{s}_{j:03d}.jpg'));x=cv2.resize(cv2.imread(f'{D}/{s}_{k2:03d}.jpg'),(S,S),interpolation=cv2.INTER_CUBIC).astype(np.float32).clip(0,255)/255
    g=np.clip(x-.72,0,1);b=sum(cv2.GaussianBlur(g,(0,0),S*r)*w for r,w in ((.008,.5),(.03,.55),(.08,.5)));x=1-(1-x)*(1-np.clip(b,0,1)*.85)          # glow
    l=x.mean(2,keepdims=True);x=l+(x-l)*1.14;x=x*(1+.10*(x-.5));Y,X=np.mgrid[0:S,0:S]/S-.5;x=x*(1-.55*(X*X+Y*Y))[...,None]
    a=n/24-BOOM
    if 0<=a<.5: f=.9*np.exp(-a/.085);x=x+(np.array([.72,.90,1.])-x)*f
    if n>TOTAL-8: x=x*(TOTAL-1-n)/8
    return (x.clip(0,1)*255).astype(np.uint8)[:,:,::-1].tobytes()
def sound(w):
    SR=48000;N=int(TOTAL/24*SR);A=os.path.dirname(os.path.abspath(__file__))+'/../../../assets/sfx/';m=np.zeros((N,2));tt=np.arange(N)/SR;lp=lambda x,f:sosfilt(butter(2,f,'low',fs=SR,output='sos'),x,axis=0);bp=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x,axis=0);rn=lambda k,n:np.random.RandomState(k).randn(n,2);nz=lambda x:x/(np.sqrt((x**2).mean())+1e-9)
    def load(f): x,s=sf.read(A+f+'.wav',always_2d=True);x=x[:,[0,-1]];x=resample_poly(x,SR,s,axis=0) if s!=SR else x;return x/np.abs(x).max()
    def put(x,t,g,p=0.): i=int(t*SR);x=x[:max(0,N-i)];m[i:i+len(x)]+=x*g*np.array([1-max(0,p),1+min(0,p)])
    at=lambda s,ct,t0,sp:START[s]/24+(ct-t0)/sp
    def smash(t,g,f=2600,k=0):
        put(lp(load('boom_0'),260),t,g*.9);put(lp(load(f'metal_heavy_{k%4}'),f),t,g*.55);put(lp(load('hit_soft_1'),f),t,g*.6)
        for i,d in enumerate((.03,.11,.2,.33)): put(lp(load(f'plate_{i%5}'),f*1.6),t+d,g*.13,(-1)**i*.5)
    for i,h in enumerate((.80,1.17)): smash(at('A',h,.06,1.2/1.75),.5,1500,i)
    for i,h in enumerate((.80,1.17,1.60)): smash(at('E',h,.22,1.5/1.75),.42,3200,i+1)
    for i,h in enumerate((1.9,2.68)): smash(at('B',h,1.72,.55),.40,900,i)
    smash(at('C',2.68,2.55,1.55/1.75),.6,1800,2);e=np.arange(int(1.6*SR))/SR;put(nz(bp(rn(4,len(e)),400,3200))*np.exp(-e/.9)[:,None]*np.minimum(1,e/.05)[:,None],at('C',2.8,2.55,1.55/1.75),.05)                     # scraping along the road
    k=np.interp(tt,[0,START['B']/24-.05,START['B']/24,START['C']/24,START['C']/24+.05,BOOM,BOOM+.1,TOTAL/24],[1,1,.35,.35,.7,.15,.0,.0]);m[:]+=(nz(lp(rn(5,N),120))*.045+nz(bp(rn(6,N),90,520))*.03)*k[:,None]                     # engine and wind
    n=int(3*SR);e=np.arange(n)/SR;put(nz(lp(rn(7,n),150))*np.exp(-e/.55)[:,None],BOOM,.30);put(nz(bp(rn(8,n),80,1400))*(np.exp(-e/.35)+.16*np.exp(-e/2.5))[:,None],BOOM,.16);put(lp(load('boom_0'),900),BOOM,.8)
    for i in range(9): put(lp(load(f'plate_{i%5}'),3000),BOOM+.7+i*.19,.05,(-1)**i*.6)
    m*=np.minimum(1,(TOTAL/24-tt)/.35)[:,None];m=np.tanh(m*1.1);m*=.8/np.abs(m).max();sf.write(w,m.astype(np.float32),SR)
if __name__=='__main__':
    w='/dev/shm/kl/draft.wav';sound(w);ff=U.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{S}x{S}','-r','24','-i','-','-i',w,'-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest',O],stdin=U.PIPE)
    with Pool(2) as p:
        for b in p.imap(one,range(TOTAL),chunksize=4): ff.stdin.write(b)
    ff.stdin.close();print('done',ff.wait(),TOTAL/24)
