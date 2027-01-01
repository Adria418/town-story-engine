"""the 60-second cut: which part of every scene is kept (seconds inside the scene). Exactly 1440 pictures = 60.000 s"""
import story as S
KEEP={1:(0,2.2),2:(.4,4.15),3:(.2,7.0),4:(.2,2.1),5:(.35,3.5),6:(.3,4.35),7:(.3,3.0),8:(.7,4.1),9:(.3,2.8),10:(.2,3.6),11:(.5,5.25),12:(0,2.2),13:(0,4.3),14:(.6,4.2),15:(.4,5.0),16:(.3,7.45)}
CARD=40                                                  # '25 years later' plays a touch quicker
A={};L={}
for i,(a,b) in KEEP.items(): A[i]=round(a*24);L[i]=CARD if i==12 else min(round(b*24),S.STARTS[i]-S.STARTS[i-1])-A[i]
d=1440-sum(L.values());print('spare pictures given to the boat:',d)
L[7]+=d;assert 2.3*24<=L[7] and A[7]+L[7]<=96
OUT={};MAP=[]                                            # OUT: where each scene starts now; MAP: new picture -> old moment
for i in range(1,17):
    OUT[i]=len(MAP)/24;k=52/CARD if i==12 else 1;MAP+=[S.STARTS[i-1]+A[i]+j*k for j in range(L[i])]
assert len(MAP)==1440
for i,q in S.SAY.items():
    for w,t,a,b in q: a2=max(a,A[i]/24);b2=min(b,(A[i]+L[i])/24);print(i,t,'on screen',round(b2-a2,2),'s');assert a2==a and b2-a2>1.1
def at(i,t): return OUT[i]+t-A[i]/24                      # a moment inside a scene -> seconds in the new video
