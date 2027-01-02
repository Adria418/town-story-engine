"""One clock for the whole crash, used by the pictures and by the sound"""
import os,numpy as np
HD=os.path.dirname(os.path.abspath(__file__))
X0=150.;HT=dict(np.load(HD+'/hit.npz'));TE,TH=float(HT['te']),float(HT['th']);LEN={'3c':36,'A':28,'E':46,'B':50,'C':36,'D':72};BOOM2=5.775;DIP=(2.85,.35,1.737,.76)
def clock(s,T):
    """film time -> crash time. Real speed everywhere, easing down into slow motion for shot B and back up again, never jumping"""
    o='3c A E B C D'.split();tau=sum(LEN[k] for k in o[1:o.index(s)])/24+T if s!='3c' else T-1.5
    a,r,fl,k=DIP
    def area_(x):                                                                 # how much time the slow motion has eaten so far
        u=max(0,min(r,x-a));A=u*u/(2*r)+max(0,min(fl,x-a-r));v=max(0,min(r,x-a-r-fl));return A+v-v*v/(2*r)
    return 1.5-TE+tau-k*area_(tau)
def film(t):
    """crash time -> (shot, seconds into that shot)"""
    for s in '3c A E B C D'.split():
        if t<clock(s,LEN[s]/24):
            a,b=0.,LEN[s]/24
            for _ in range(40): m=(a+b)/2;a,b=(m,b) if clock(s,m)<t else (a,m)
            return s,a
