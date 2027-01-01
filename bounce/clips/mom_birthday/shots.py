"""the 60-second plan: shots, lengths, bubbles, dark edges"""
# id, seconds, (who, words, from, to) bubbles, dark side (0 = left edge stays bright .. 1), drawn pictures a second
L=[('1a',2.5,('mom','Make a wish!',.45,2.35),.5,8),('1b',2.4,('milo','Same wish as always.',.25,2.25),.62,8),('1c',2.1,None,.5,12),
('2a',2.5,('milo','Be here next year?',.45,2.35),.4,8),('2b',2.5,('mom','Save me a seat.',.3,2.2),.65,8),
('3a',2.7,('milo',"It's tonight, Mom!",.75,2.55),.5,12),('3b',2.3,('mom','I know, baby.',.3,2.1),.35,8),
('4a',2.0,None,.35,8),('4b',1.9,('kid',"Don't go yet.",.2,1.75),.6,8),('4c',1.6,None,.45,12),
('5a',2.9,('milo','You always pick them.',.6,2.7),.38,8),('5b',2.0,('mom','Milo, wait...',.2,1.85),.5,8),('5c',3.1,None,.6,8),
('6a',2.6,None,.4,8),('6b',1.9,None,.5,24),
('7a',2.5,None,.6,12),('7b',2.5,('mom',"Please. It's his birthday.",.35,2.4),.5,8),
('8a',2.6,None,.5,24),('8b',1.5,None,.5,12),('8c',1.9,None,.5,8),
('9a',1.1,None,.4,12),('9b',1.4,('milo','Mom!',.25,1.35),.5,24),('9c',3.3,('officer','She was on her way home to you.',.9,3.2),.55,8),('9d',2.2,None,.38,8),
('10a',2.3,None,.5,8),('10b',3.7,None,.5,8)]
LEN={a[0]:a[1] for a in L};SAY={a[0]:a[2] for a in L};DARK={a[0]:a[3] for a in L};FPS={a[0]:a[4] for a in L};ORDER=[a[0] for a in L];START={};b=0
for a in ORDER: START[a]=b;b+=round(LEN[a]*24)
TOTAL=b
def frames(s):
    n=round(LEN[s]*24);st=24//FPS[s];return sorted(set(range(0,n,st))|{n-1})
if __name__=='__main__': print('pictures',TOTAL,'seconds',TOTAL/24,'drawn',sum(len(frames(s)) for s in ORDER))
