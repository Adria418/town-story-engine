"""the 60-second plan: shots, lengths in 1/24 s, bubbles, dark edges, lightning"""
# id, pictures long, (who, words, from, to) bubble, dark side (0 left edge stays bright .. 1 right), drawn pictures a second, lightning times
L=[('1a',60,('mom','Make a wish!',.45,2.35),.5,8,(.05,)),('1b',58,('milo','Same wish as always.',.25,2.25),.62,8,()),('1c',50,None,.5,12,()),
('2a',60,('milo','Be here next year?',.45,2.35),.4,8,()),('2b',60,('mom','Save me a seat.',.3,2.2),.65,8,(2.0,)),
('3a',64,('milo',"It's tonight, Mom!",.75,2.5),.5,12,(.15,)),('3b',56,('mom','I know, baby.',.3,2.1),.35,8,()),
('4a',42,None,.35,8,()),('4b',44,('kid',"Don't go yet.",.15,1.7),.6,8,()),('4c',40,None,.45,12,()),
('5a',70,('milo','You always pick them.',.6,2.7),.38,8,(.1,)),('5b',48,('mom','Milo, wait...',.2,1.85),.5,8,()),('5c',68,None,.6,8,(1.5,)),
('6a',58,None,.4,8,()),('6b',45,None,.5,24,()),
('7a',58,None,.6,12,(.2,)),('7b',60,('mom',"Please. It's his birthday.",.2,1.84),.5,8,(1.9,)),
('8a',54,None,.5,24,(1.55,)),('8b',14,None,.5,24,()),('8c',10,None,.5,24,()),('8d',52,None,.5,12,()),('8e',14,None,.5,24,()),('8f',36,None,.5,12,(.75,)),
('9a',24,None,.4,12,()),('9b',32,('milo','Mom!',.15,1.25),.5,24,()),('9c',76,('officer','She was on her way home to you.',.8,3.1),.55,8,(.25,)),('9d',50,None,.38,8,()),
('10a',52,None,.5,8,()),('10b',85,None,.5,8,(1.9,))]
ORDER=[a[0] for a in L];NF={a[0]:a[1] for a in L};LEN={a[0]:a[1]/24 for a in L};SAY={a[0]:a[2] for a in L};DARK={a[0]:a[3] for a in L};FPS={a[0]:a[4] for a in L};FLASH={a[0]:a[5] for a in L};START={};b=0
MBLUR={'8b','8c'};OUTSIDE={'3a','3b','7a','7b','8a','8b','8c','8d','8e','8f'}
for a in ORDER: START[a]=b;b+=NF[a]
TOTAL=b
import json,os
_x=os.path.join(os.path.dirname(os.path.abspath(__file__)),'extra.json');EXTRA=json.load(open(_x)) if os.path.exists(_x) else {}
def frames(s): n=NF[s];return sorted(set(EXTRA.get(s,[]))|set(range(0,n,24//FPS[s]))|{n-1}|{min(n-1,max(0,round(t*24)+k)) for t in FLASH[s] for k in (0,1,2,3,4,6,9)})
def flash(s,t):
    """a double flicker of lightning that fades softly"""
    return min(1.,sum(0 if t<a-1e-6 else (.75*2.718**(-(t-a)/.05)+(0 if t<a+.11 else 1.*2.718**(-(t-a-.11)/.16))) for a in FLASH[s]))
if __name__=='__main__': print('pictures',TOTAL,'seconds',TOTAL/24,'drawn',sum(len(frames(s)) for s in ORDER));assert TOTAL==1440
