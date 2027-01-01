"""Storm sky photo: 'Overcast Soil (Pure Sky)' HDRI from Poly Haven (CC0, free), turned into a moonlit night and a pale foggy morning -> tex/sky_{night,day}.hdr"""
import os,sys,urllib.request,numpy as np,cv2
D=os.path.dirname(os.path.abspath(__file__))+'/tex/';os.makedirs(D,exist_ok=True);src=sys.argv[1] if len(sys.argv)>1 else '/tmp/overcast_soil.hdr'
if not os.path.exists(src): urllib.request.urlretrieve('https://raw.githubusercontent.com/zuujis-cc0/polyhaven-hdris-pure-skies/main/overcast_soil_puresky/overcast_soil_puresky_2k.hdr',src)
a=cv2.imread(src,-1).astype(np.float32);L=a@np.array([.1,.6,.3],np.float32);L=L/np.percentile(L[:520],92);h=a.shape[0];e=np.linspace(1,-1,h)[:,None]  # up..down
blur=cv2.GaussianBlur(L,(0,0),60);d=np.clip(.5+(L-blur)*1.7+.25*(blur-.6),0,1)                                                                        # even out day light, keep the cloud shapes
c=lambda s:np.array([int(s[i:i+2],16)/255 for i in (5,3,1)],np.float32)**2.2
mix=lambda p,q,m:p*(1-m[...,None])+q*m[...,None]
n=mix(mix(c('#081634'),c('#234a80'),np.clip(d*1.5,0,1)),c('#86abdc'),np.clip(1-np.exp(-np.clip((L-blur)*1.9-.12,0,9)*1.1),0,1)*.75);hz=np.exp(-np.abs(e)/.10)*.75;n=mix(n,np.broadcast_to(c('#1d3c68'),n.shape),np.broadcast_to(hz,d.shape))
m=mix(mix(c('#a9b6c4'),c('#dfe6ec'),d),c('#ffffff'),np.clip(d*1.6-1,0,1));m=mix(m,np.broadcast_to(c('#dbe3ea'),m.shape),np.broadcast_to(hz,d.shape))
cv2.imwrite(D+'sky_night.hdr',n.astype(np.float32));cv2.imwrite(D+'sky_day.hdr',m.astype(np.float32));cv2.imwrite('/dev/shm/kl/sky.jpg',(np.vstack([n,m])[:, :]**(1/2.2)*255).clip(0,255).astype(np.uint8))
