"""python overview.py FRAMES n,n,n : finish the frames and put them all in one picture"""
import sys,os,glob,shutil,subprocess as S;from PIL import Image
d,N=sys.argv[1],sys.argv[2].split(',');h='/dev/shm/kl/h';shutil.rmtree(h,ignore_errors=True);[p.wait() for p in [S.Popen([sys.executable,'post.py',d,h,','.join(N[i::4])]) for i in range(4)]]
os.makedirs('frames',exist_ok=True);F=sorted(glob.glob(h+'/*.png'))
for i,f in enumerate(F,1): Image.open(f).save(f'frames/{i:02d}.jpg',quality=93)
c,w,g=6,540,960;r=-(-len(F)//c);o=Image.new('RGB',(c*w+(c+1)*12,r*g+(r+1)*12),(12,14,20))
for i,f in enumerate(F): o.paste(Image.open(f).resize((w,g),Image.LANCZOS),(12+i%c*(w+12),12+i//c*(g+12)))
o.save('frames/KEEP_THE_LIGHT_ON_all_frames.jpg',quality=90);print(len(F))
