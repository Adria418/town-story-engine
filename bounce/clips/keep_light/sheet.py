import sys,glob;from PIL import Image,ImageDraw
d,o,w,c=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);F=sorted(glob.glob(d+'/[0-9]*.png'));F=[f for f in F if '_t' not in f];I=[Image.open(f).convert('RGB') for f in F];h=int(w*I[0].height/I[0].width);r=-(-len(I)//c);S=Image.new('RGB',(c*w,r*h))
for i,(f,m) in enumerate(zip(F,I)): m=m.resize((w,h));ImageDraw.Draw(m).text((5,3),f[-8:-4],fill='red');S.paste(m,(i%c*w,i//c*h))
S.save(o)
