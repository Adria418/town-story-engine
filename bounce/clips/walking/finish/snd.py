"""sfx.json for the walking video straight from the built scenes (no pictures needed)"""
import sys,os,json,importlib.util
from multiprocessing import Pool
R='/home/user/cocajolaoffical/town-story-engine/';C=R+'bounce/clips/walking/'
sys.path[:0]=[R+'bounce/core',R+'bounce/moves',R+'bounce/tools',R+'bounce']
def one(i):
    os.environ['SEG']=str(i)
    sp=importlib.util.spec_from_file_location('story',C+'story.py');st=importlib.util.module_from_spec(sp);sp.loader.exec_module(st)
    import foley;p='/dev/shm/wv/b%d.json'%i;json.dump(st.build(i).bake(24),open(p,"w"))
    b=json.load(open(p));os.remove(p);s=st.SEGMENTS[i];base=st.frames_of(s[1],s[2])[0]/24
    fx,_=foley.segment(b,base,s[3],s[3]);own=[[round(base+e['t'],3),e['name'],e.get('gain',1.),e.get('dur')] for e in b.get('effects',[]) if e['kind']=='sfx']
    return i,[list(x) for x in fx],own
if __name__=='__main__':
    out=[]
    for i,f,o in Pool(2).map(one,range(53),chunksize=1):
        print(i,'auto',[(round(x[0],2),x[1],round(x[2],2)) for x in f][:8],len(f),'| own',[(x[0],x[1],x[2]) for x in o]);out+=f+o
    json.dump(sorted(out,key=lambda z:z[0]),open('/dev/shm/wv/sfx.json','w'));json.dump([],open('/dev/shm/wv/amb.json','w'))
