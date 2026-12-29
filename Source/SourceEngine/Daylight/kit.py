"""Metric architectural authoring and baked local daylight. In this file z on boxes
is the bottom. Label positions are the centre. All interiors use the same metre."""
from parts import *
from model_materials import ramp_uv
from PIL import ImageFont,ImageDraw
import daylight,hashlib
from math import atan2,sqrt
FONTS=Path('C:/Windows/Fonts')
MATS={k:i for i,k in enumerate(KEYS)}
PALETTE={k:rgb(k)for k in KEYS}
TRANSPARENT={'ClearStudy','GlassClear','GlazeAtrium','GymGlass','Frost'}
EMISSIVE={'ExitLight','ColdWhite','DeskLum','CeilingPanel','WhiteLED','RedLED','Lantern','GlowSign','ColdLamp','LightWall','Lamp','ShopGlow','Display','BrightStrip','PaperLamp'}
from functools import lru_cache
@lru_cache(1)
def clear2():
 for i,color,alpha,gloss in [('inner',(100,152,163),.202,.12),('door',(88,134,146),.255,.18),('window',(64,108,129),.488,.33),('roof',(100,148,170),.47,.39)]:
  f='cg_'+i
  vtf(ASSET/f,Image.new('RGBA',(32,32),(*color,round(255*alpha))),compression=False)
  vmt(ASSET/f,'UnlitGeneric',{'$basetexture':'nau/'+f,'$model':1,'$nocull':1,'$surfaceprop':'glass','$translucent':1,'$envmap':'nau/rz_cube','$envmaptint':f'[{gloss} {gloss} {gloss}]','$envmapsaturation':'[.63 .82 .94]'})
 from polish import glazing
 glazing()
def T4(p):
 return np.asarray(p)[[0,1,2,2,3,0]].reshape(2,3,-1)
UV4=T4([[0,0],[1,0],[1,1],[0,1]])
def linebox(p,q,w,h=None):
 p=np.asanyarray(p,dtype='d');q=np.asanyarray(q,dtype='d')
 e=q-p;e/=np.linalg.norm(e)
 if abs(e[2])>.999999:a=V(1,0,0)
 else:a=V(-e[1],e[0],0)/np.linalg.norm(e[:2])
 b=np.cross(e,a)
 return CORNERS@np.array([a*w,b*(h or w),q-p])+(p+q)*.5
def label_size(s):
 return sum(1. if ord(c)>255 else .32 if c==' ' else .57 for c in s)
def transforms(delta,a=0,scale=1):
 Q=rot(a)*scale
 return lambda p:np.asarray(p)@Q+delta
def match(n):return (n.encode() if isinstance(n,str) else n)
class Lettering:
 def __init__(self,tag):
  self.name='tx2_'+tag
  self.labels={}
 def add(self,s,fg='Snow',bg=None,font='bold',h=66):
  key=(s,str(fg),str(bg),font,h)
  if key not in self.labels:
   style={'bold':'msyhbd.ttc','ink':'STXINGKA.TTF','kai':'simkai.ttf','serif':'STZHONGS.TTF','latin':'arialbd.ttf','regular':'msyh.ttc','cond':'Dengb.ttf'}.get(font,font)
   f=ImageFont.truetype(str(FONTS/style),h*2)
   stroke=round(h*.041) if font in ['ink','kai'] else 0
   x,y,w,d=f.getbbox(s,stroke_width=stroke);w-=x;d-=y
   w0=max(w,32);d0=max(d,28)
   sc=min(1.,3800/w0)
   wh=(int(math.ceil(sc*.5*w0)),int(math.ceil(sc*.5*d0)))
   def color(tag):
    if isinstance(tag,str):return (*PALETTE[tag],255)
    if tag is None:return (0,0,0,0)
    return tuple(tag)+( (255,)if len(tag)==3 else () )
   pic=Image.new('RGBA',(w0,d0),color(bg))
   g=ImageDraw.Draw(pic)
   g.text((-x,-y),s,font=f,fill=color(fg),stroke_width=stroke,stroke_fill=color(fg))
   pic=pic.resize(wh,Image.Resampling.LANCZOS)
   self.labels[key]=[pic,wh,None]
  return key
 def make(self):
  if not self.labels:return
  sizes=[v[1]for v in self.labels.values()]
  need=sum((a+12)*(b+12)for a,b in sizes)
  W=2048 if need>810000 or max(a for a,b in sizes)+12>1024 else 1024
  if need<99000 and max(a for a,b in sizes)<479:W=512
  rows=[];total=0
  for v in sorted(self.labels.values(),key=lambda kv:-kv[1][1]):
   a,b=v[1]
   for row in rows:
    if row[2]+a+10<=W and row[1]>=b:break
   else:
    row=[total,b,0];rows.append(row);total+=b+10
   v[2]=(row[2]+5,row[0]+5)
   row[2]+=a+10
  H=2**int(math.ceil(math.log2(total)))
  assert H<=4096,(W,H,need)
  img=Image.new('RGBA',(W,H),(0,0,0,0))
  for item in self.labels.values():
   pic,(a,b),(x,y)=item
   img.paste(pic,(x,y))
   item[2]=T4([[x/W,1.-(y+b)/H],[(x+a)/W,1.-(y+b)/H],[(x+a)/W,1.-y/H],[x/W,1.-y/H]])
  px=np.array(img)
  m=px[:,:,3]<36
  xx=cv2.dilate(px[:,:,:3],np.ones((5,5),'B'))
  px[:,:,:3][m]=xx[m]
  vtf(ASSET/self.name,px,False,True)
  vmt(ASSET/self.name,'UnlitGeneric',{'$basetexture':'nau/'+self.name,'$model':1,'$nocull':1,'$alphatest':1,'$alphatestreference':'.365','$allowalphatocoverage':1})
  print(self.name,len(self.labels),'signs',W,H,flush=True)
@lru_cache(None)
def art(name):
 ar=Archive(name+'.nau')
 w=World.__new__(World);w.a=ar;w.scene=ar.scene
 w.proto={o['name']:o for o in ar.objects}
 w.ids=defaultdict(list)
 for k,g,pts in ar.scene['instances']:w.ids[k].extend(pts)
 return w
class Shade(daylight.Sun):
 def __init__(self,tri,sun):
  self.s=daylight.rtcore_scene.EmbreeScene()
  self.keep=[daylight.TriangleMesh(self.s,np.ascontiguousarray(tri,'f'))]
  self.sun=sun.astype('f')
  vv=np.zeros((1,3),'f')
  self.distance(vv,self.sun)
 def visible(self,points,reach=155):
  return self.distance(points,self.sun,reach)>reach-.05
 def light(self,points,n,ao=10):
  c=np.maximum(0.,np.sum(n*self.sun,axis=1))
  use=c>.001
  if use.any():c[use]*=self.visible(points[use])
  a=self.ambient(points,n,steps=ao,reach=6.2)
  # Closest geometry occludes diffuse fill, glazing admits direct sunlight.
  return np.sqrt(np.maximum(.09,(.343+.074*n[:,2])+(.379+.098*n[:,2])*a+.659*c))
 def shade(self,T,n,ao=10):
  p=T.mean(1)[:,None,:]-T
  tangent=np.minimum(.16,.077/np.maximum(.01,np.linalg.norm(p,axis=2,keepdims=True)))
  q=T+p*tangent+n[:,None,:]*.0185
  fact=np.empty((len(T),3),'f')
  for i in range(0,len(T),28000):
   qq=q[i:i+28000].reshape(-1,3)
   nn=np.repeat(n[i:i+28000],3,axis=0)
   fact[i:i+28000]=self.light(qq,nn,ao).reshape(-1,3)
  return fact

class Geo:
 def __init__(self,tag,anchor=V(0,0,0),yaw=A,scale=M):
  self.tag=tag
  self.chunks=[];self.special=[];self.stickers=[]
  self.letters=Lettering(tag)
  self.coll=defaultdict(list);self.counter=Counter()
  self.occluders=[]
  self.anchor=np.array(anchor);self.yaw=yaw;self.factor=scale;self.matrix=rot(yaw)*scale
  self.emitters=[];self.marks=[]
 def where(self,p):return np.asarray(p)@self.matrix+self.anchor
 def add(self,t,k,lux=1):
  if k is None or not len(t):return
  if isinstance(k,str):k=np.full(len(t),MATS[k],'u2')
  self.chunks.append((np.asarray(t,'f'),np.asarray(k,'u2'),np.broadcast_to(lux,(len(t),)).astype('f')))
 def exact(self,t,uv,material):
  if not len(t):return
  if isinstance(material,(str,bytes)):material=np.array([match(material)]*len(t))
  self.special.append((np.asarray(t,'f'),np.asarray(uv,'f'),np.asarray(material)))
 def hull(self,q,group='arch'):
  if not group:return
  if group==True:group='arch'
  if len(q)==8:
   q=thicken(np.asarray(q),.031)
   if q is None:return
  self.coll[group].append(np.asarray(q,'d'))
 def block(self,q,k,solid=True,lux=1):
  if k is not None:self.add(q[TRI],k,lux)
  if solid:self.hull(q,solid)
  return q
 def box(self,x,y,z,w,d,h,k,yaw=0,solid=True,lux=1):
  if min(w,d,h)<=.0001:return None
  return self.block(boxpts(x,y,z,w,d,h,yaw),k,solid,lux)
 def beam(self,p,q,w,d,k,solid=True,lux=1):
  if np.linalg.norm(np.asarray(p)-q)<.0001:return
  return self.block(linebox(p,q,w,d),k,solid,lux)
 def rod(self,p,q,r,k,n=12,solid=True,r2=None,lux=1):
  d=np.array(q)-p
  length=np.linalg.norm(d)
  if length<.0001:return
  u=d/length
  a=V(1.,0,0)if abs(u[2])>.9999 else V(-u[1],u[0],0)/np.linalg.norm(u[:2])
  b=np.cross(u,a)
  t=np.arange(n)*2*pi/n
  nrm=np.cos(t)[:,None]*a+np.sin(t)[:,None]*b
  v=p+nrm*r;w=q+nrm*(r2 or r)
  rr=np.roll(v,-1,axis=0);ss=np.roll(w,-1,axis=0)
  self.add(np.vstack([np.stack(s,1)for s in [(v,rr,w),(w,rr,ss),(v,np.tile(p,(n,1)),rr),(w,ss,np.tile(q,(n,1)))]]),k,lux)
  if solid:
   ix=np.arange(n)if n<=10 else np.arange(10)*n//10
   self.hull(np.vstack([v[ix],w[ix]]),solid)
 def pole(self,x,y,z,r,h,k,n=12,solid=True,r2=None,lux=1):
  self.rod([x,y,z],[x,y,z+h],r,k,n,solid,r2,lux)
 def face(self,v,k,solid=False,lux=1):
  self.add(T4(v),k,lux)
  if solid:self.hull(prism3(v),solid)
 def pane(self,x,y,z,w,h,yaw=0,solid='glass',mat='cg_window'):
  v=boxpts(x,y,z,w,.045,h,yaw)
  self.exact(T4(v[[0,1,5,4]]),UV4,mat)
  if solid:self.hull(v,solid)
 def poly(self,pg,z,h,k,solid=True,lux=1):
  for loop in decompose(pg):
   q=extrusion(loop,z,z+h)
   n=len(loop)
   if k:
    T=[]
    for i in range(1,n-1):T.extend([(0,i+1,i),(n,i+n,i+n+1)])
    for j in range(n):
     i=(j+1)%n
     T.extend([(j,i,j+n),(j+n,i,i+n)])
    self.add(q[np.array(T)],k,lux)
   if solid:self.hull(q,solid)
 def arc(self,x,y,r,z,d,h,a,b,k,n=24,solid=True,lux=1):
  t=np.linspace(radians(a),radians(b),n+1)
  v=np.stack((np.cos(t),np.sin(t)),1)
  for i in range(n):
   loop=v[[i,i+1,i+1,i]]*np.array([[r+d/2],[r+d/2],[r-d/2],[r-d/2]])+[x,y]
   self.block(extrusion(loop,z,z+h),k,solid,lux)
 def sign(self,centre,txt,width,height,yaw=0,fg='Snow',bg=None,font='bold',size=67,vertical=False):
  if vertical:
   for j,s in enumerate(txt):
    t=height/len(txt)
    self.sign(np.array(centre)+[0,0,height*.5-t*(j+.5)],s,min(width,t)*.91,t*.82,yaw,fg,bg,font,size)
   return
  if not width:width=height*label_size(txt)
  key=self.letters.add(txt,fg,bg,font,size)
  self.stickers.append((T4(np.array([[-width/2,0,-height/2],[width/2,0,-height/2],[width/2,0,height/2],[-width/2,0,height/2]])@rot(yaw)+centre),key))
 def signs(self,w,allow=lambda s:True):
  for lab in w.scene['texts']:
   if not allow(lab):continue
   text=lab['body'].strip()
   if not text:continue
   z=lab['h'];vert=lab['vertical']
   x=z*lab['stretch']*label_size(text)
   if vert:x,z=z,z*len(text)
   self.sign(np.asarray(lab['p'])+V(0,-.014,0)@rot(lab['a']),text,x,z,lab['a'],fg=lab['mat'],font='ink' if lab['script'] else 'bold',vertical=vert)
 def light(self,x,y,z,power=86,color=(255,235,214),reach=385):
  self.emitters.append(dict(origin=self.where(V(x,y,z)),value=bc.vec([*color,power]),distance=reach))
 def pin(self,title,p,angle=0):
  self.marks.append([title,self.where(p),angle+self.yaw])
 def rail(self,p,q,h=1.055,k='Railing',n=0,glass=False):
  a=np.array(p);b=np.array(q);d=b-a
  count=n or max(1,round(np.linalg.norm(d)/1.51))
  self.beam(a+[0,0,h-.042],b+[0,0,h-.042],.075,.081,k,'rail')
  if glass:
   f=[a+[0,0,.115],b+[0,0,.115],b+[0,0,h-.098],a+[0,0,h-.098]]
   self.exact(T4(f),UV4,'cg_inner')
   self.hull(prism3(f),'glass')
  else:
   for i,z in enumerate([.235,.477,.736]):
    self.beam(a+[0,0,z],b+[0,0,z],.03,.032,k,False)
   self.hull(prism3([a+[0,0,.16],b+[0,0,.16],b+[0,0,h-.082],a+[0,0,h-.082]],.039),'rail')
  for i in range(count+1):
   x,y,z=a+d*(i/count)
   self.box(x,y,z,.055,.055,h-.035,k,solid='rail')
 def steps(self,x,y,z,w,d,h,n,yaw=0,k='Granite',solid='stairs',edge='Steel',sides=False):
  # Start at the bottom centre. Climb along local +Y.
  p=V(x,y,z)
  for i in range(n):
   c=p+V(0,d*(i+.5),i*h)@rot(yaw)
   self.box(*c,w,d+.002,h,k,yaw,solid)
   if edge:self.box(*(c+V(0.,-d*.5,h-.022)@rot(yaw)),w,.032,.025,edge,yaw,False)
   self.box(*(c-[0,0,.267]),w,d-.003,.269,k,yaw,solid)
  if sides:
   for s in (-1.,1.):
    q=p+V(s*(w/2-.076),0,h)@rot(yaw)
    self.rail(q,q+V(0,n*d,(n-1)*h)@rot(yaw))
 def door(self,x,y,z,w,h,yaw=0,k='Zinc',opening=1.,glass=True):
  """A double doorway. The opening has real empty space. Leaves park by the jambs."""
  o=V(x,y,z)
  def at(u,v,d):return o+V(u,v,d)@rot(yaw)
  for s in [-1,1]:
   self.box(*at(s*(w/2+.051),0,0),.105,.205,h+.098,k,yaw,'frame')
  self.box(*at(0,0,h),w+.208,.21,.105,k,yaw,'frame')
  for s in [-1,1]:
   angle=yaw+s*opening*90
   d=w/2-.052
   o1=at(s*(w/2-.046),0,.026)
   def leaf(t,a,z):return o1+V(-s*t,a,z)@rot(angle)
   for u in [0,d]:self.box(*leaf(u,0,0),.058,.074,h-.048,k,angle,False)
   for a,t in [(.03,.102),(.755,.087),(h-.111,.074)]:
    self.box(*leaf(d/2,0,a),d,.067,t,k,angle,False)
   if glass:self.pane(*leaf(d/2,0,.069),d,h-.164,angle,False,'cg_door')
   else:self.box(*leaf(d/2,0,.028),d-.034,.045,h-.079,'BeigeWood',angle,False)
   self.box(*leaf(d/2,0,0),d+.042,.067,h-.058,None,angle,'glass' if glass else 'frame')
   for a in [-.071,.071]:
    self.pole(*leaf(d-.161,a,.78),.017,.49,'Silver',7,False)
 def floorlight(self,name,z,rect,kind='marble',width=1024,height=None,density=9,tone=1.,key=None):
  if not hasattr(self,'floormaps'):self.floormaps=[]
  self.floormaps.append((name,z,rect,kind,width,height or width,density,tone,key))
 def mesh(self,w,i,filter=None,lux=1):
  t,k,u=w.tris(w.a.objects[i],False)
  if filter is not None:
   m=filter(t,k)
   t,k=t[m],k[m]
  self.add(t,k,lux)
 def bake(self,ao=12,light=True):
  import model_materials as mt
  clear2()
  draw=[]
  if self.chunks:
   t,k,lux=(np.concatenate(g)for g in zip(*self.chunks))
   n,area=raw_norm(t)
   ok=(area>1.e-8)&np.isfinite(area)
   n=n[ok];area=area[ok];t=t[ok];k=k[ok];lux=lux[ok]
   transparent=np.array([a in TRANSPARENT for a in KEYS])[k]
   lit=np.array([a in EMISSIVE for a in KEYS])[k]
   if ao>0 or hasattr(self,'floormaps'):
    tr=Shade(np.concatenate([t[(~transparent)&(~lit)&(area>.00018)],*self.occluders]),daylight.SUN@rot(A-self.yaw))
   if ao>0:
    L=tr.shade(t,n,ao)*lux[:,None]
   else:
    L=(.849+.133*n[:,2]+.09*(n[:,0]*.45-n[:,1]*.33))[:,None]*np.ones((1,3),'f')*lux[:,None]
   L[lit]=1.057*lux[lit,None]
   uv=ramp_uv(k,L)
   m=np.full(len(t),b'ramp',dtype='S46')
   # Share the exterior masonry library, projecting along the dominant face.
   use=np.flatnonzero((mt.WGROUP[k]>=0)&(area>.16))
   if len(use):
    q=t[use]
    normal=n[use]
    v=np.where((np.abs(normal[:,2])>.69)[:,None],q[:,:,1],q[:,:,2])
    u=np.where((np.abs(normal[:,2])>.69)[:,None],q[:,:,0],np.sum(q[:,:,:2]*np.stack([normal[:,1],-normal[:,0]],1)[:,None,:],axis=2))
    uv[use]=np.stack([u,v],2)/mt.SCALE[k[use],None,None]
    styles=np.array([f'wall{i}{j}'.encode()for i in range(7)for j in range(3)])
    m[use]=styles[3*mt.WGROUP[k[use]]+np.digitize(L[use].mean(axis=1),[.706,.922])]
   if transparent.any():
    m[transparent]=b'cg_inner'
    m[k==MATS['GlazeAtrium']]=b'cg_roof'
    m[(k==MATS['GlassClear'])|(k==MATS['GymGlass'])]=b'cg_window'
    uv[transparent]=t[transparent,:,:2]*.25
   for name,z,rect,kind,width,height,density,tone,key in getattr(self,'floormaps',[]):
    from newfloor import bakefloor
    a,b,c,d=rect
    test=(np.max(np.abs(t[:,:,2]-z),axis=1)<.0019)&(n[:,2]>.9)
    if key is not None:test&=np.isin(k,[MATS[s]for s in key.split()])
    if not test.any():
     raise ValueError((name,z,rect,'no face at floor height'))
    tile=(t[test,:,:2]-[a,b])/[c-a,d-b]
    if tile.min()<-.003 or tile.max()>1.003:print('floor UV warning',name,tile.min(),tile.max())
    bakefloor(tr,name,z,rect,kind,width,height,density,tone)
    uv[test]=tile
    m[test]=name.encode()
   draw.append((t,uv,m))
  draw.extend(self.special)
  if self.stickers:
   self.letters.make()
   fg=self.letters
   draw.append((np.concatenate([t for t,x in self.stickers]),np.concatenate([fg.labels[x][2] for t,x in self.stickers]),np.full(len(self.stickers)*2,fg.name.encode())))
  return tuple(np.concatenate(a)for a in zip(*draw))if draw else ()
 def finish(self,p,ao=12,fade=0,limit=11600,instances=None,step=3600,emit=True,solid=True):
  mesh=self.bake(ao)
  if mesh:
   t,u,m=mesh
   if self.tag.startswith("jn_"):
    from polish import jx_glazing
    m=jx_glazing(m)
   if instances is not None:sendtemplates(p,self.tag,t,u,m,instances,fade,limit)
   else:sendmesh(p,self.tag,self.where(t),u,m,fade,limit)
  if solid and self.coll:
   if instances is not None:
    a=[(i[0],rot(i[1])*M)for i in instances]
   else:a=[(self.anchor,self.matrix)]
   groups=defaultdict(list)
   for g,items in self.coll.items():
    name='glass' if g=='glass'and len(items)>14 else 'wood' if g in ['wood','shelf','chair','desk'] else 'metal' if g in ['metal','rail','net']and len(items)>25 else 'base'
    groups[name].extend(q@B+L for L,B in a for q in items)
   for label,shapes in groups.items():
    p.collisions(shapes,self.tag+'_'+label,'concrete'if label=='base'else label,step=step)
  if emit:
   p.lights.extend(self.emitters);p.qa.extend(self.marks)
def chunks(t,m,limit):
 # Partition by spatial neighbourhood, equalising batch size. Keep transparent
 # meshes outside the opaque batches so the engine can sort depth independently.
 trans=np.char.startswith(m,b'cg_')
 v=t.mean(1)
 def cut(ix):
  if not len(ix):return
  if len(ix)<=limit and len(np.unique(m[ix]))<58:
   yield ix;return
  d=np.argmax(np.ptp(v[ix],axis=0))
  count=max(2,math.ceil(len(ix)/limit))
  a=ix[np.argsort(v[ix,d],kind='stable')]
  pos=round(len(ix)*(count//2)/count)
  yield from cut(a[:pos])
  yield from cut(a[pos:])
 for test in [~trans,trans]:
  yield from cut(np.flatnonzero(test))
def sendmesh(p,tag,t,u,m,fade=0,limit=11600):
 for i,ix in enumerate(chunks(t,m,limit)):
  q=t[ix]
  p.addworld(tag+'_%03d'%i,q,xyz_normals(q),u[ix],m[ix],fade=fade,src=tag)
def sendtemplates(p,tag,t,u,m,spots,fade=0,limit=11600,physics=None,kind='concrete'):
 for i,ix in enumerate(chunks(t,m,limit)):
  q=t[ix]*M
  h=physics if not i and physics else ()
  pts=np.concatenate([q.reshape(-1,3),*h])
  center=(pts.max(0)+pts.min(0))*.5
  name=tag+'_%03d'%i
  p.submit(name,q-center,xyz_normals(q),u[ix],m[ix],[a-center for a in h],kind,(pts.min(0)-center,pts.max(0)-center))
  for anchor,yaw,*_ in spots:
   p.place(name,anchor+center@rot(yaw),yaw,fade=fade,solid=bool(h),src=tag)
