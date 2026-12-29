"""One visible ground layer. Paint lane markings, inlays and small drains into the
displacement albedo instead of drawing a second skin in front of it."""
from cfg import *
from functools import lru_cache
import gc,northline,cafesite,jxsite,fieldlane,bankplan
N=48
STEP=2*R//(N*8)
FINE={(i,j)for i in range(7,11) for j in range(6,10)}
FINE.update({(i,j)for i in [12,13]for j in [6,7,8]})
FINE.update({(5,11),(5,12),(6,11),(6,12)})
FINE.update({(9,10),(10,10),(11,8),(11,9),(11,10)})
FINE.update({(0,15),(0,14),(1,14),(1,13)})
FINE.update({(6,13),(7,11),(7,12),(7,13)})
def caxis(x,y):
 return (x+y)*.70710678118655-3.25,(x-y)*.70710678118655
def grade():
 # Navigation volumes refer to surveyed ENU positions. Sample directly at the
 # transformed collision vertices instead of resampling another displacement.
 r=np.linspace(-R,R,N*8+1)
 I,J=np.meshgrid(r,r)
 X,Y=invxy(I,J)
 raw=np.fromfile(bc.NAV/'Ground.r16',dtype='<u2').reshape(4097,4097)
 walk=np.asarray(Image.open(bc.NAV/'WalkHeight.png'),dtype='<u2')
 area=np.asarray(Image.open(bc.NAV/'Surface.png'))
 use=(area>1)&(area<6)&(cv2.absdiff(walk,raw)<254)
 raw[use]=walk[use]
 z=cv2.remap(raw,((X+1024)*2).astype('f'),((1024-Y)*2).astype('f'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)*.001-16
 U,H=caxis(X,Y)
 # Thresholds and the approach are measured against the same surface grid.
 z[(np.abs(U)<43.8)&(H>=277.)&(H<=305.1)]=-.3031
 z[(np.abs(U)<45.)&(H>276.)&(H<281.3)]=-.153
 z[(np.abs(U)<12.)&(H>291.5)&(H<302.1)]=-.206
 mask=(np.abs(U)<42.+4.3)&(H>194.-4.5)&(H<270.+4.2)
 z[mask]=np.minimum(z[mask],1.064)
 mask=(np.abs(U)<44.85)&(H>=266.)&(H<279.4)
 z[mask]=np.minimum(z[mask],np.clip(1.0-(H[mask]-266)*.17,-.235,1.))
 mask=(np.abs(U)<12.85)&(H>=301.1)&(H<425.)
 z[mask]=np.minimum(z[mask],-.303)
 # Overlook, pier and bridge are supported independently over water.
 rad=np.hypot(X,Y);ang=np.degrees(np.arctan2(Y,X))
 apron=(rad<56.05)&(rad>=30.)&(ang>-138.)&(ang<106.)
 z[apron]=5.59
 z[(rad<41)&(ang>-95)&(ang<4.)]=5.59
 z[(np.abs(X-1.89)<22.)&(Y>50.)&(Y<65.)]=5.27
 z[(X>-64.8)&(X<44.7)&(Y>-43.7)&(Y<45.5)]=np.minimum(z[(X>-64.8)&(X<44.7)&(Y>-43.7)&(Y<45.5)],5.59)
 # Keep the retaining ring on the water side of the curved library paths.
 z[(rad>57.)&(rad<80.8)&(ang>-3.7)&(ang<63.4)]-=.43
 # Teaching blocks & public facilities. Position the outdoor approaches below
 # the polished interior slab so that a single step reaches the threshold.
 codes={r['code']:r for r in js(INPUT/'sites.json')}
 for k,w,d,dz in [('T-01',38,25,.25),('T-02',38,25,.25),('T-03',33,25,.25),('A-09',23,41,.26),('F-01',39,35,.40),('S-12',53,81,.30)]:
  a=codes[k];cs=cos(radians(a['angle']));sn=sin(radians(a['angle']))
  x,y=X-a['x'],Y-a['y']
  s=np.maximum(np.abs(x*cs+y*sn)-w,np.abs(y*cs-x*sn)-d)
  f=np.clip(1.-s/5.8,0.,1.)
  z=z+(a['z']-dz-z)*f
 # Entry at Runyuan and the steps to the public front of the sports hall.
 inside=(X>-4.8)&(X<10)&(np.abs(Y-439.87)<13.3)
 z[inside]=2.41
 lawn=(X>156)&(X<184)&(Y>-524)&(Y<-443)
 z[lawn]=6.03
 # Replace the old east road cut with the terraced approach to Qinyuan.
 mask=(X>255.)&(X<293.)&(np.abs(Y-54.)<8.7)
 z[mask]=1.73+np.clip((X[mask]-257.)/32.,0.,1.)*6.99-.29
 for k,w,d,z0 in [('S-01',48.8,89.,1.198),('S-02',35.,70.,3.098)]:
  a=codes[k];cs=cos(radians(a['angle']));sn=sin(radians(a['angle']))
  x,y=X-a['x'],Y-a['y']
  dist=np.hypot(x*cs+y*sn,np.maximum(0,np.abs(y*cs-x*sn)-(d-w)))
  z+=np.clip((w+3.-dist)/3.,0,1)*(z0-z)
 import siteplans
 siteplans.grade(z,I,J,X,Y)
 northline.grade(z,X,Y)
 northline.ry_ground(z,I,J)
 cafesite.level(z,I,J)
 jxsite.level(z,I,J)
 fieldlane.level(z,X,Y)
 bankplan.level(z,X,Y)
 z=np.maximum(-12.,z)
 np.save(TMP/'field.npy',(z*M).astype('f'))
 print('Grid',X.shape,'xy',X.min(),X.max(),Y.min(),Y.max(),'height',z.min(),z.max())
 return z*M
@lru_cache(None)
def field():return np.load(TMP/'field.npy')
def ground(p):
 p=np.asarray(p)
 i=np.clip((p[...,0]+R)/STEP,.00001,384.-.0001);j=np.clip((p[...,1]+R)/STEP,.00001,384.-.0001)
 x=i.astype('i');y=j.astype('i');u=i-x;v=j-y;F=field()
 a,b,c,d=F[y,x],F[y,x+1],F[y+1,x],F[y+1,x+1]
 return a+u*(b-a)+v*(c-a)+np.where((x+y)%2==0,np.minimum(u,v),np.maximum(0.,u+v-1.))*(a-b-c+d)
def elevation(p):
 return ground(xy(p))/M
def create_atlas():
 p=TMP/'street.rgb'
 if not p.exists() or p.stat().st_size!=16384**2*3:
  pic=np.memmap(p,dtype='B',mode='w+',shape=(16384,16384,3))
  for i in range(4):
   for j in range(4):
    data=(ORIGINAL/'materials/nau'/f'ground{i}{3-j}.vtf').read_bytes()
    im=Image.frombytes('RGBA',(4096,4096),data[-8388608:],'bcn',1).convert('RGB')
    pic[j*4096:(j+1)*4096,i*4096:(i+1)*4096]=np.asarray(im)
  pic.flush()
 return np.memmap(p,dtype='B',mode='r',shape=(16384,16384,3))
def inverse_map():
 # Evaluate the inverse once per ~0.35 m, interpolate for individual texels.
 q=TMP/'inverse.npz'
 if not q.is_file() or q.stat().st_mtime<(TMP/'coordinates.npz').stat().st_mtime:
  a=np.linspace(-R,R,3073)
  x=np.empty((3073,3073),'f');y=x.copy()
  for j in range(0,len(a),96):
   p=np.meshgrid(a,a[j:j+96])
   x[j:j+96],y[j:j+96]=invxy(*p,iters=14)
  np.savez(q,x=x,y=y)
 with np.load(q)as data:return data['x'],data['y']
def choices():
 for i in range(4):
  for j in range(4):yield (i*12,j*12,12,4096,f'ground{i}{j}')
 for i,j in sorted(FINE):yield (i*3,j*3,3,2048,f'walk{i:02}{j:02}')
def paint(x0,y0,cells,size,name,atlas,coords,cache=None):
 per=672*cells
 grid=size/per
 left=x0*672-R
 top=(y0+cells)*672-R
 result=np.empty((size,size,3),'B')
 a=((left+R+(np.arange(size,dtype='f')+.5)/grid)/10.5)
 for i in range(0,size,224):
  b=((top+R-(np.arange(i,min(size,i+224),dtype='f')+.5)/grid)/10.5)
  p=np.meshgrid(a,b)
  X,Y=(cv2.remap(k,*p,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE) for k in coords)
  # Fill the narrow margins outside the original authored rectangle with
  # woodland albedo, never a stretched row of street or water pixels.
  u=(X+776.)*(4096./444.)-.5;v=(1016.-Y)*(4096./444.)-.5
  layer=cv2.remap(atlas,u,v,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
  floorwork(layer,X,Y,name.startswith('walk'))
  result[i:i+len(b)]=layer
 if cache is not None:
  np.save(cache/(name+'.npy'),result)
  return
 vtf(ASSET/name,result,clamp=True,extra=18)
 vmt(ASSET/name,'LightmappedGeneric',{'$basetexture':'nau/'+name,'$detail':'nau/grain','$detailscale':str(round(per/(7.6*26.),4)),'$detailblendfactor':'.286','$detailblendmode':0,'$surfaceprop':'concrete' if name.startswith('walk') else 'grass'})
 im=Image.fromarray(result)
 im.thumbnail((1024 if name.startswith('walk') else 1536,1024 if name.startswith('walk')else 1536))
 im.save(TMP/(name+'.jpg'),quality=95)
 print('Painted',name,years(),flush=True)
def write_map(m):
 import vmf
 V=field()
 for j in range(N):
  for i in range(N):
   x,y=-R+i*672,-R+j*672
   data=V[j*8:j*8+9,i*8:i*8+9]
   fine=(i//3,j//3)in FINE
   n,size=(3,2048)if fine else(12,4096)
   a,b=i//n,j//n
   name=f'walk{a:02}{b:02}' if fine else f'ground{a}{b}'
   step=672*n/size
   uv=(f'[1 0 0 {round((R-a*672*n)/step,5)}] {step}',f'[0 -1 0 {round(((b+1)*672*n-R)/step,5)}] {step}')
   m.rect(x,y,-640,x+672,y+672,-576,vmf.NODRAW,top='nau/'+name,dispgrid=data+576.,uv=uv,lux=64)
def material(key,sz):
 return np.asarray(Image.open(ROOT/'Textures'/key/(key+'_BaseColor.png')).convert('RGB').resize((sz,sz),Image.Resampling.LANCZOS))
@lru_cache(None)
def road_material(k):return material(k,512)
def region(layer,x,y,k,width=6.0):
 # OpenCV's internal fixed-point remap can saturate in distant districts.
 u=np.remainder(x*(512./width),512.).astype('f')
 v=np.remainder(-y*(512./width),512.).astype('f')
 return cv2.remap(road_material(k),u,v,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
def overlaps(box,x,y):
 return not(box[0]>x.max()or box[1]>y.max()or box[2]<x.min()or box[3]<y.min())

# Short connectors digitized from the campus plan and the six north-up
# references. Coordinates are campus ENU, never latitude or phone location.
PATHS=[
 # Canteen colonnade, student court, track access & basketball sideline
 (6.,[(-18,446),(6,446),(13,440)]),(4.3,[(39,408),(39,396)]),
 (4.1,[(76,441),(113,437),(120,434),(122,413)]),
 (4.2,[(88,405),(97,397),(115,398),(121,409)]),
 (3.6,[(85,465),(99,472),(116,473)]),
 (3.1,[(117,497),(118,431),(171,429),(210,428),(234,423)]),
 (3.2,[(199,495),(197,465),(199,453),(232,437),(249,413)]),
 (4.6,[(238,425),(250,401),(250,346),(251,289),(243,246),(249,213)]),
 (3.2,[(123,407),(128,380),(128,303),(124,274),(137,249),(162,235)]),
 (3.8,[(117,264),(124,260),(134,238),(158,225),(176,201)]),
 (4.1,[(87,120),(86,131),(86,145)]),(4.1,[(91,186),(89,177)]),
 # Qinyuan, climbing from Jingxiu back to the dining hall and stadium
 (3.85,[(239,53),(259,54),(292,54),(303,68),(352,68),(374,75)]),
 (4.,[(355,70),(352,122),(359,164),(365,196),(361,238)]),
 (4.9,[(376,79),(389,73),(461,84),(474,104),(469,168),(460,228)]),
 (4.5,[(393,83),(401,79),(428,76),(458,82)]),
 (4.1,[(481,154),(512,150),(537,136),(562,98),(586,80),(609,86)]),
 (4.5,[(515,193),(538,191),(566,174),(602,151),(648,121)]),
 (3.5,[(559,87),(578,82),(600,80),(618,96)]),
 (3.1,[(594,164),(625,145),(661,120)]),
 # Courtyard accesses around Minxing / Minzhi and the eastern library shore
 (5.6,[(-101,-77),(-99,-68),(-82,-61),(-65,-53),(-55,-47)]),
 (5.3,[(-46,-145),(-46,-134),(8,-134),(54,-136),(80,-126)]),
 (4.4,[(-7,-228),(-7,-141),(6,-105),(32,-74),(40,-50)]),
 (3.9,[(-144,-140),(-149,-98),(-141,-73),(-104,-71),(-74,-72)]),
 (4.2,[(48,-164),(47,-151),(70,-145),(96,-138)]),
 (4.0,[(162,-81),(159,-48),(158,-6),(159,62),(160,112)]),
 (3.6,[(162,-47),(190,-47)]),(3.8,[(160,50),(183,50)]),
 # New sports centre north stair, east promenade and south return
 (5.8,[(125,-427),(125,-403),(114,-393),(91,-388),(52,-389)]),
 (4.7,[(175,-443),(176,-479),(176,-555),(165,-581),(127,-589),(76,-589),(65,-568),(65,-469),(75,-431),(126,-425)]),
 (6.2,[(162,-478),(199,-478)]),(4.2,[(162,-556),(192,-555)]),
 (5.3,[(59,-488),(72,-488),(87,-474)]),
 # Zeyuan courts, college, student centre and north gate
 (4.1,[(-386,249),(-417,209),(-437,169),(-414,132),(-373,106),(-338,87),(-317,75)]),
 (3.3,[(-314,206),(-305,181),(-294,150),(-279,110),(-243,66),(-212,44)]),
 (4.3,[(-260,471),(-296,499),(-352,521),(-396,514)]),
 (3.6,[(-201,463),(-173,454),(-161,429),(-155,363),(-176,316)]),

]
def smoothpath(p):
 return np.asarray(p)
def floorwork(layer,X,Y,fine):
 bounds=(X.min(),Y.min(),X.max(),Y.max())
 def hit(x,y,u,v):return x<bounds[2]and y<bounds[3]and u>bounds[0]and v>bounds[1]
 def noise(a,b):return np.sin(1.331*a+2.27*b+np.sin(3.31*b))*np.sin(.832*a-1.85*b)
 def tint(sel,k,exposure=.96,s=5.2,axis=None):
  if not sel.any():return
  x,y=(X[sel],Y[sel])if axis is None else(axis[0][sel],axis[1][sel])
  vt=lambda xy:np.pad(xy,(0,-len(xy)%1024)).reshape(-1,1024)
  pix=region(None,vt(x),vt(y),k,s).reshape(-1,3)[:len(x)]
  layer[sel]=np.clip(pix*exposure,0,255)
 # Lay paving directly into the grass areas. Asphalt linework takes priority.
 if hit(-464,-610,670,935):
  path=np.zeros(X.shape,bool);rim=path.copy()
  for w,pts in PATHS:
   for (a,b),(u,v) in zip(pts,pts[1:]):
    if not hit(min(a,u)-w,min(b,v)-w,max(a,u)+w,max(b,v)+w):continue
    low=(X>=min(a,u)-w)&(X<=max(a,u)+w)&(Y>=min(b,v)-w)&(Y<=max(b,v)+w)
    if not low.any():continue
    p=X[low]-a;q=Y[low]-b
    f=np.clip((p*(u-a)+q*(v-b))/((u-a)**2+(v-b)**2),0,1)
    k=(p-f*(u-a))**2+(q-f*(v-b))**2
    path[low]|=k<(w/2)**2;rim[low]|=k<(w/2+.21)**2
  if rim.any():
   allow=(layer[:,:,1].astype('i')-layer[:,:,0]>2)&(layer[:,:,0]>18)&(layer[:,:,2]<layer[:,:,1]*.87)
   tint(allow&rim&~path,'Granite',.81)
   tint(allow&path,'Paver',.976)
 if hit(148,421,207,471):
  # 4 north + 2 south outdoor courts in the current survey.
  x=X-155.26;y=Y-462.45
  u=x*.999848-y*.017452;v=y*.999848+x*.017452
  lawn=(u>-.45)&(u<39.5)&(v<-.1)&(v>-34.7)
  tint(lawn,'Grass',.84,9.)
  tint(lawn&(v>-31.3)&(v<-18.4)&(u>4.)&(u<33.1),'Paver',.82)
 if hit(368,61,485,234):
  x=X-428.94;y=Y-148.1;u=x*.996493+y*.08368;v=-x*.08368+y*.996493
  dist=np.hypot(u,np.maximum(np.abs(v)-33.68,0.))
  track=(dist>25.78)&(dist<34.43)
  r,g,b=layer.transpose(2,0,1)
  ok=track&(r.astype('f')>g*1.15)
  if ok.any():
   raw=layer[ok].astype('f')
   layer[ok]=np.clip(raw.mean(1)[:,None]*[.383,.39,.54]+[11,11,13],0,255)
 if hit(-23,393,115,485):
  apron=(X>-6)&(X<14)&(Y>423)&(Y<459)
  tint(apron,'Paver',.945)
 if hit(48,-612,198,-399):
  apron=(X>65)&(X<179)&(Y>-588)&(Y<-425)
  tint(apron,'Paver',.955)
  curb=apron&(X>170.3)&(X<171.3)
  tint(curb,'Granite',.71)
 if hit(141,-272,275,-121):
  # The T-junction and its markings share one depth sample with the terrain.
  u,h=caxis(X,Y);x=np.abs(u)
  band=(x<47.05)&(h>=281.38)&(h<290.72)
  street=(x>=12.31)&(x<=23.27)&(h>=290.50)&(h<=303.0)
  arcs=(h>=290.6)&(h<295.9)&(((x>23.1)&(x<28.37)&(np.hypot(x-28.37,h-295.74)>5.09))|((x>6.4)&(x<12.5)&(np.hypot(x-6.46,h-296.59)>5.95)))
  curb=(h>=276.58)&(h<281.44)&(x<41.59)
  sidewalk=(h>290.58)&(h<302.44)&(x<46.)&~(street|arcs)
  tint(curb|sidewalk,'Paver',1.01,4.5,(u,h))
  turf=(h>293.08)&(h<301.9)&(x>27.68)&(x<44.)&((x>30.7)|(h>=296.15)|(np.hypot(x-30.7,h-296.15)<3.03))
  tint(turf,'Grass',1.,8.)
  tint(band|street|arcs,'Road',1.17,6.8,(u,h))
  cross=(np.abs(x-32.23)<3.58)&(h>=281.76)&(h<290.43)&(np.abs(((h-281.985+.5115)%1.023)-.5115)<.231)
  bar=((np.abs(x-28.66)<.079)|(np.abs(x-35.8)<.079))&(h>281.745)&(h<290.42)
  stop=(np.abs(x-38.08)<.107)&(np.abs(h-np.where(u<0.,288.18,283.78))<2.09)
  bar|=(x>37.96)&(x<47.1)&(np.abs(h-286.)<.093)
  paint=(cross|bar|stop)
  layer[paint]=np.clip(layer[paint].astype('f')*.21+[157.,156.,147.],0,255)
  # Manhole bevels, concentric rings and cast tread, flattened into the host lane.
  for a,b in [(10.91,284.57),(18.08,288.637),(26.56,282.43),(18.75,299.77)]:
   dist=np.hypot(x-a,h-b)
   ok=dist<.427;layer[ok]=[57,62,62];layer[(dist>.372)&(dist<.4)]=[144,146,142]
   ok=dist<.344
   tread=np.sin(x[ok]*107)*np.cos(h[ok]*107)
   layer[ok]=(np.array([71.,76.,78.])+tread[:,None]*19).astype('B')
  for a,b in [(8.17,281.78),(23.22,281.78),(36.64,281.78),(11.97,296.49),(12.01,301.31),(23.66,296.37),(24.05,300.32)]:
   ok=(np.abs(x-a)<.41)&(np.abs(h-b)<.216)
   layer[ok]=[86,90,89];layer[ok&(((x-a+.025)% .096)<.044)]=[35,40,43]
 if hit(-63,-61,61,69):
  r=np.hypot(X,Y);a=np.arctan2(Y,X)*57.2957795
  ring=(r>40.69)&(r<55.24)&(a>-136.1)&(a<104.1)
  # Merge the fan and ring analytically, paint the limestone inlay, and
  # preserve a continuous penumbra instead of overlapping triangular slabs.
  fan=(r>30.8)&(r<47.6)&(a>=-80.1)&(a<=-8.96)
  corner=(X>-19.3)&(X<23.06)&(Y>=47.07)&(Y<64.33)
  apron=ring|fan|corner
  if apron.any():
   ref=layer[apron].mean(axis=1)
   green=layer[:,:,1].astype('f')[apron]-layer[:,:,0][apron]
   shade=np.where(green>4,.83,np.clip(.52+ref/370.,.595,1.045))
   tint(apron,'Paver',1.,4.8)
   tx=X[apron];ty=Y[apron];off=np.floor(tx*.91)*.039
   hi=np.abs(((tx+.59)%1.18)-.59)<.014
   vi=np.abs(((ty+.335+off)%.67)-.335)<.014
   grain=((np.sin(tx*41.52+ty*35.4)+np.sin(tx*79.1-ty*43.12))*.035+1.)
   color=layer[apron].astype('f')*.79+np.array([28.,28.,29.])
   layer[apron]=np.clip(color*(shade*grain*np.where(hi|vi,.79,1.))[:,None],0,249)
   stripe=(((r>54.9)&(r<55.24))|((r>49.)&(r<49.44)))&(a>-113)&(a<82)
   for rad in (39.4,41.,44.1,47.2,50.1,53.2):stripe|=(np.abs(r-rad)<.047)&(a>-70.05)&(a<-12.94)
   light=stripe&apron
   layer[light]=np.clip(layer[light].astype('f')*.52+[91.,89.,81.],0,246)
 if hit(-270,750,-138,959):northline.paint(layer,X,Y,tint)
 if hit(-225,725,-91,884):northline.ry_paint(layer,X,Y,tint)
 if hit(127,-131,277,144):jxsite.paving(layer,X,Y,tint)
 if hit(-27,394,22,466):cafesite.apron(layer,X,Y,tint)
 if hit(-265,450,11,814):bankplan.paving(layer,X,Y,tint)
 if hit(31,250,201,509):fieldlane.paving(layer,X,Y,tint)
def main():
 if '--grade'in sys.argv or not(TMP/'field.npy').exists():grade()
 if '--paint' in sys.argv:
  atlas=create_atlas();co=inverse_map()
  for args in choices():
   if '--only' in sys.argv and args[-1] not in sys.argv:continue
   if '--skip' in sys.argv and (ASSET/(args[-1]+'.vtf')).exists():continue
   paint(*args,atlas,co);gc.collect()
if __name__=='__main__':main()
