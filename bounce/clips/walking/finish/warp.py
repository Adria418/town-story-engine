"""new second <-> old picture second for the version with breaks. Inside a scene the pictures start near normal speed and ease down
   towards its end, so what people do still lands on the words and the break after a sentence is a calm moment, not a freeze."""
import json,numpy as np
k=json.load(open('/dev/shm/wv/new/knots.json'));B,S=np.array(k['new']),np.array(k['old']);R=np.diff(S)/np.diff(B)
g=np.linspace(0,B[-1],int(B[-1]*1000));o=np.zeros_like(g)
for i in range(len(R)):
    m=(g>=B[i])&(g<=B[i+1]);u=(g[m]-B[i])/(B[i+1]-B[i]);d=min(.22,max(0,1-R[i]),R[i]*.45) if R[i]<1 else 0
    o[m]=S[i]+(B[i+1]-B[i])*((R[i]+d)*u-d*u*u)
def old(t): return float(np.interp(t,g,o))
def to(t): return float(np.interp(t,o,g)) if t<S[-1] else float(B[-1]+t-S[-1])
