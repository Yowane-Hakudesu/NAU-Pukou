"""Low detail context outside the 2.4 km scene.
Road, land use and water features from OpenStreetMap contributors, ODbL.
Off-site building shapes are representative masses within mapped areas.
The colour raster is regenerated from the included vector extract, no photo tiles.
"""
from terrain import *
from shapely.geometry import box
import gzip
rng=random.Random(41019)
g=np.random.default_rng(2254)
U=rng.uniform
sel=rng.choice
M=4096
def xy(a):return ((a['lon']-118.6029269)*94409+3.04,(a['lat']-32.0650091)*110890+13.16)
def cells(P):
 return np.rint(np.asarray(P)*(.5,-.5)+M/2).astype('i')
def raw():
 path=ROOT/'Source/region.osm.json.gz'
 return json.loads(gzip.decompress(path.read_bytes()))['elements']
def image():
 # 2 metres per texel; only used for the distant urban floor
 cover=np.zeros((M,M),'uint8')
 bounds=box(-4030,-3920,4020,4020)
 near=box(-1165,-1165,1165,1165)
 polygons=[]
 rings={k:[] for k in range(1,7)}
 lines=[];blue=[]
 for i in raw():
  info=i.get('tags',{});pts=[xy(a)for a in i.get('geometry',()) if a]
  if len(pts)<2:continue
  land=info.get('landuse')
  if info.get('highway'):
   typ=info['highway']
   w={'primary':13.,'secondary':11.,'trunk':14.6,'tertiary':7.1,'motorway':15}.get(typ,5.5)
   try:w=max(w,float(info.get('lanes','1'))*3.43)
   except ValueError:pass
   lines.append((cells(pts),round((w+3.1)*.5)))
   continue
  if info.get('waterway')=='river':
   blue.append(cells(pts));continue
  if len(pts)<3:continue
  if info.get('natural')=='water':k=5
  elif info.get('natural')=='wood' or land=='forest':k=1
  elif land in ['residential','industrial','commercial','retail']:
   k=2 if land=='residential' else 3
   shape=Polygon(pts).buffer(0).intersection(bounds).difference(near)
   if not shape.is_empty and shape.area>1300.:polygons.append((shape,info.get('name',''),k))
  elif info.get('leisure')=='park':k=4
  else:continue
  rings[k].append(cells(pts))
 for k,items in rings.items():
  for p in items:cv2.fillPoly(cover,[p],k)
 for p in blue:cv2.polylines(cover,[p],False,5,9)
 for p,w in lines:cv2.polylines(cover,[p],False,6,w)
 # Simplified trees, stone, road and water chroma. Keep seamless transitions
 # across the internal DEM edge. Prime site materials take over within the grounds.
 cmap=np.array([[76,90,58],[40,62,40],[106,108,92],[116,110,98],[57,92,52],[48,76,78],[81,81,78]],'uint8')
 A=cmap[cover]
 for size,scale in [(42,12),(191,13),(652,16),(1744,16)]:
  shift=cv2.resize(g.normal(0,scale,(size,size)).astype('f'),(M,M),interpolation=cv2.INTER_CUBIC)
  shift=np.clip(shift,-34,34).astype('int16')
  shift[cover==5]//=5;shift[cover==6]//=6
  for ch in range(3):A[:,:,ch]=np.clip(A[:,:,ch]+shift,6,180).astype('uint8')
 D=ROOT/'Textures'/'Site';D.mkdir(exist_ok=True)
 cv2.imwrite(str(D/'Regional_Colour_4K.png'),A[:,:,::-1],[cv2.IMWRITE_PNG_COMPRESSION,5])
 return cover,polygons
def farz(x,y):
 # Interpolate the background grid exactly as used by the surrounding hills.
 t=G.extentgrid
 ix=np.clip(np.searchsorted(t,x)-1,0,len(t)-2)
 iy=np.clip(np.searchsorted(t,y)-1,0,len(t)-2)
 u=(x-t[ix])/(t[ix+1]-t[ix]);v=(y-t[iy])/(t[iy+1]-t[iy])
 a=G.extentheight
 return (a[iy,ix]*(1-u)+a[iy,ix+1]*u)*(1-v)+(a[iy+1,ix]*(1-u)+a[iy+1,ix+1]*u)*v
def neighbourhoods(cover,shapes):
 N=0
 for i,l in enumerate([5,7,9,12,15,19,23,28,3]):
  with Mesh('district'+str(i),'proto') as m:
   wall=['CityRed','CityA','CityB','CityC','CityA','CityB','CityC','CityA','CityEdge'][i]
   h=l*3.19
   m.box(0,0,-8,49,16,h+8,wall)
   m.box(0,0,h,50.3,16.91,.56,'CityEdge')
   if l<10:m.roof(0,0,h+.56,50.4,17.34,2.31,'CityRoof' if i else 'CityClay')
   else:
    m.box(0,0,h+.56,49.4,15.64,.42,'CityRoof')
    for k in [-12,12]:m.box(k,2.,h+1.,8.,6.,2.4,'ServiceGrey')
   for j in range(l):m.box(0.,0.,.89+j*3.19,48.04,16.32,1.59,'CityGlass' if (i+j)%10 else 'CityWindow')
   for xx in range(-22,23,4):m.box(xx,0,.15,1.12,16.86,h-.24,wall)
   for xx in [-14.,12.]:
    m.box(xx,6.6,-.31,5.56,6.59,h+1.84,'CityEdge')
    m.box(xx,-8.,-.31,6.12,2.8,h+.36,wall)
 occ=np.zeros_like(cover)
 for shape,name,k in shapes:
  if shape.area<1750:continue
  for s in (shape.geoms if hasattr(shape,'geoms') else [shape]):
   if s.geom_type!='Polygon' or s.area<1700:continue
   rx,ry=s.centroid.coords[0]
   if max(abs(rx),abs(ry))>3920:continue
   e=list(s.minimum_rotated_rectangle.exterior.coords)
   a=degrees(atan2(e[1][1]-e[0][1],e[1][0]-e[0][0]));a=(a+45)%90-45
   b=a if abs(a)<19 else a*.41
   styles=[0,1,2,3,3] if ry>800 or '山' in name else [1,2,3,4,5]
   if abs(ry)<1800 and rx<1300:styles=[0,0,1,2]
   if ry<-1590 or (rx>2640 and ry<1000):styles=[3,4,5,5,6,7]
   if k==3:styles=[0,2,5,8,8]
   middle=sel(styles)
   x0,y0,x1,y1=s.bounds
   r=math.hypot(x1-x0,y1-y0)*.81
   for jj in range(-round(r/37.),round(r/37.)+1):
    for ii in range(-round(r/61.),round(r/61.)+1):
     x,y=at(rx,ry,b,ii*61.+U(-1.9,1.94),jj*37.+U(-2.1,2.1))
     lim=max(abs(x),abs(y))
     if lim<1188 or lim>4010:continue
     A=b+U(-1.5,1.5);ss=U(.86,1.068)
     p=rect(x,y,50*ss,19.76,A)
     if not s.buffer(.5).contains(Polygon(p)):continue
     slice_=cells(p+[(x,y)])
     if any(cover[v,u] in (5,6) or occ[v,u] for u,v in slice_):continue
     cv2.fillConvexPoly(occ,cells(rect(x,y,55*ss,24.57,A)),1)
     zz=farz(x,y)
     ki=middle if U(0,1)<.64 else sel(styles)
     instance('district'+str(ki),x,y,zz-.81,(ss,U(.81,1.14),U(.93,1.05)),A,'back/浦口 · 远景街区')
     N+=1
 log('context blocks',N)
 return occ
def woods(cover,occ):
 # Low-cost clusters in a graded band. The outer ridgeline is kept clear of a
 # geometric frame at 1,200 m by continuing planting over the DEM.
 N=0
 for lod,minL,maxL,pitch in [(0,1125,1490,9.73),(1,1490,2510,17.84),(2,2510,3760,25.81)]:
  y,x=np.mgrid[-maxL:maxL:pitch,-maxL:maxL:pitch].reshape(2,-1)
  x+=g.uniform(-.44,.44,x.shape)*pitch;y+=g.uniform(-.44,.44,y.shape)*pitch
  d=np.maximum(np.abs(x),np.abs(y));sel=(d>minL)&(d<maxL)
  x,y,d=x[sel],y[sel],d[sel]
  j=np.rint(-y*.5+M/2).astype('i');i=np.rint(x*.5+M/2).astype('i')
  z=farz(x,y);t=cover[j,i]
  p=np.array([.13,.77,.018,.009,.4,.0,.0])[t]
  p=np.where((t==0)&(z>20),.58,p)
  p=np.where(((x<0)&(y>0))&(t==0),.37,p)
  p*=np.clip((3820-d)/660,0.,1.)
  sel=(g.random(len(x))<p)&(occ[j,i]==0)
  K=np.where(d<1200)[0]
  sel[K]&=G.mask[np.rint(y[K]+1200).astype('i'),np.rint(x[K]+1200).astype('i')]==0
  for j in np.flatnonzero(sel):
   H=U(8.,15.6);w=(1.31+lod*.61)*H
   Z=z[j] if d[j]>1200 else G.sample(x[j],y[j])
   instance('ridge'+str(rng.randrange(6)),x[j],y[j],Z-1.19,(w,w*U(.77,1.21),H),U(0,360),'back/浦口 · 老山林冠')
   N+=1
 log('context forest',N)
def build():
 st=random.getstate()
 cover,shapes=image();occ=neighbourhoods(cover,shapes)
 woods(cover,occ)
 random.setstate(st)
