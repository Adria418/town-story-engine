"""the picture feels the hits in hits.json: a short shake with a small zoom kick (strength squared, gone in half a second) and a
   few-hundredths freeze on the biggest ones. Runs before the captions, so they stay still."""
import json,os,math,cv2,numpy as np
H=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/hits.json'))
def when(t):
    for h,s,f in H:
        if f and h<=t<h+f: return h
        if f and h+f<=t<h+f+.25: return h+(t-h-f)*(.25+f)/.25
    return t
def shake(im,t):
    dx=dy=rot=0.; z=1.
    for i,(h,s,f) in enumerate(H):
        u=t-h; d=.22+.38*s
        if 0<=u<d:
            a=s*s*(1-u/d)**2; dx+=17*a*math.sin(u*71+i*2.1); dy+=26*a*math.cos(u*58+i); rot+=1.1*a*math.sin(u*47+i*1.3); z+=.055*a
    if z<1.0008: return im
    hh,w=im.shape[:2]; z+=2*max(abs(dx)/w,abs(dy)/hh)+abs(rot)*.03; M=cv2.getRotationMatrix2D((w/2,hh/2),rot,z); M[0,2]+=dx; M[1,2]+=dy
    return cv2.warpAffine(im,M,(w,hh),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
