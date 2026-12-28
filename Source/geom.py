"""Metric campus construction kit. Coordinates are E, N, up in metres; headings in degrees CCW.
Use generate.py to bake a portable neutral mesh cache, then assemble.py in Blender.
"""
import os, sys, io, json, math, random, zipfile, time
from collections import defaultdict
from pathlib import Path
from math import sin,cos,radians,degrees,pi,atan2,hypot,sqrt
import numpy as np
import mapbox_earcut as ear
ROOT=Path(__file__).resolve().parents[1]
S=1.01213
# Local reference grid, origin near the centre of the Deyi roof, north up
def pos(u,v): return ((u-1023)*S,(1177-v)*S)
def pix(x,y): return (x/S+1023,1177-y/S)
def rot(x,y,a):
 c=cos(radians(a));s=sin(radians(a))
 return (x*c-y*s,x*s+y*c)
def at(x,y,a,u,v):
 i,j=rot(u,v,a);return (x+i,y+j)
def pol(r,a,x=0,y=0):return (x+r*cos(radians(a)),y+r*sin(radians(a)))
def ring(r,a=0,b=360,n=48,x=0,y=0):
 return [pol(r,a+(b-a)*i/n,x,y) for i in range(n+1)]
def rect(x,y,w,d,a=0):
 return [at(x,y,a,i*w/2,j*d/2) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
def evenly(a,b,n):return [a+(b-a)*i/n for i in range(n+1)]
def uvbox(x,y,w,d):
 return [(x,y),(x+w,y),(x+w,y+d),(x,y+d)]
groups={'library':'01  得一图书馆','class':'02  教学组团','admin':'03  行政与科研','dorm':'04  书院与宿舍','food':'05  食堂与服务','sport':'06  体育设施','gate':'07  校门与礼仪轴','cultural':'08  文博与活动','site':'09  场地与交通','water':'10  湖泊与桥梁','street':'11  街具与标识','plants':'12  园林植被','back':'13  校外环境','light':'14  夜景灯光','cam':'15  相机与太阳','future':'16  规划示意 · 默认隐藏','proxy':'17  游戏碰撞体 · 默认隐藏','proto':'18  植被原型 · 引用'}
objects=[];instances=defaultdict(list);lights=[];texts=[];manifest=[];footprints=[];colliders=[];ground=[];mergelist=[]
file=None
timer=time.time()
def log(*s):print(f'{time.time()-timer:7.1f}',*s,flush=True)
def frame(m,x,y,z,ang=0,parent=None):
 if parent:
  x,y=at(parent[0],parent[1],parent[3],x,y)
  z+=parent[2];ang+=parent[3]
 return (x,y,z,ang)
def instance(k,x,y,z,sz=1.,a=None,group="plants",parent=None,tilt=(0.,0.)):
 if a is None:a=random.random()*360.
 x,y,z,a=frame(None,x,y,z,a,parent)
 if isinstance(sz,(int,float,np.floating)):sz=(sz,)*3
 zyx=[math.radians(a)]
 if k.startswith("car"):zyx+=list(tilt)
 instances[(k,group)].append([x,y,z,*sz,*zyx])
def lamp(name,x,y,z,power,color=(1,.49,.19),r=.32,direction=None,size=0,parent=None):
 x,y,z,a=frame(None,x,y,z,0,parent)
 if direction:
  i,j=rot(*direction[:2],a);direction=(i,j,direction[2])
 lights.append(dict(name=name,p=[x,y,z],power=power,color=color,r=r,direction=direction,size=size))
def label(body,x,y,z,h,mat,a=0,vertical=False,parent=None,script=False,group='street',stretch=1):
 x,y,z,a=frame(None,x,y,z,a,parent)
 texts.append(dict(body=body,p=(x,y,z),a=a,h=h,mat=mat,vertical=vertical,group=group,script=script,stretch=stretch))
def blocker(name,x,y,z,w,d,h,a=0,parent=None):
 x,y,z,a=frame(None,x,y,z,a,parent)
 colliders.append([name,x,y,z,w,d,h,a])
def catalog(code,name,category,u,v,z,width,depth,height,ang,floors,quality='B',note=''):
 x,y=pos(u,v)
 manifest.append(dict(code=code,label=name,group=category,x=round(x,2),y=round(y,2),z=round(z,2),angle=ang,width=round(width,2),depth=round(depth,2),height=round(height,2),levels=floors,evidence=quality,note=note))
 return (x,y,z,ang)
def start(filename='geometry.nau'):
 global file,target
 target=ROOT/'Source'/filename
 file=zipfile.ZipFile(target.with_suffix(target.suffix+'.part'),'w',zipfile.ZIP_DEFLATED,compresslevel=2)
def write_json(name,data):
 file.writestr(name,json.dumps(data,ensure_ascii=False,separators=(',',':'),default=lambda a:a.tolist()).encode('utf8'))
def done(index='sites.json'):
 data=dict(groups=groups,objects=objects,lights=lights,texts=texts,colliders=colliders,manifest=manifest,instances=[(k,g,points) for (k,g),points in instances.items() if points])
 write_json('scene.json',data);file.close()
 Path(file.filename).replace(target)
 log('meshes',len(objects),'faces',sum(k['nf'] for k in objects),'instances',sum(map(len,instances.values())),'sites',len(manifest),'lights',len(lights),'texts',len(texts),'collisions',len(colliders))
 (ROOT/'Source'/index).write_text(json.dumps(manifest,ensure_ascii=False,indent=1),encoding='utf8')
def emit(name,group,trans,verts,counts,indices,matids,mats,bevel=0,smooth=False,uv=None,code=None):
 assert all(isinstance(key,str) for key in mats),(name,mats)
 v=np.ascontiguousarray(verts,np.float32).reshape(-1,3)
 sizes=np.ascontiguousarray(counts,np.uint8)
 if not len(sizes):return
 ids=np.ascontiguousarray(indices,np.int32).reshape(-1)
 mi=np.ascontiguousarray(matids,np.uint8)
 assert len(v)>0 and np.isfinite(v).all() and min(sizes)>=3 and len(mi)==len(sizes) and np.sum(sizes)==len(ids) and ids.min()>=0 and ids.max()<len(v) and mi.max()<len(mats) and len(mats)<256,name
 if uv is None:
  # Orthonormal local plane projection for the roof, pavement and each facade.
  first=np.cumsum(sizes,dtype=np.int32)-sizes
  a,b,c=v[ids[first]],v[ids[first+1]],v[ids[first+2]]
  normals=np.cross(b-a,c-a);axis=np.abs(normals).argmax(axis=1)
  row=np.repeat(axis,sizes);pts=v[ids]
  U=np.choose(row,[pts[:,1],pts[:,0],pts[:,0]])
  V=np.choose(row,[pts[:,2],pts[:,2],pts[:,1]])
  U*=np.where(np.repeat(np.where(axis==0,normals[:,0],np.where(axis==1,-normals[:,1],1)),sizes)<0,-1,1)
  uv=np.column_stack([U,V])
 uv=np.ascontiguousarray(uv,np.float32).reshape(-1,2)
 # For selected glass quads use the room-data atlas in place of tiled metre UVs.
 glass=np.array([q in ('Glass','Window','RoomGrey','RoomPale','RoomBlue','RoomDark','RoomWarm','CityWindow') for q in mats])
 if glass.any():
  faces=np.flatnonzero(glass[mi]&(sizes==4))
  if len(faces):
   first=np.cumsum(sizes,dtype=np.int32)-sizes
   corners=first[faces,None]+np.arange(4)
   p=v[ids[corners]]
   norm=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
   axis=np.abs(norm).argmax(axis=1)
   U=np.where((axis==0)[:,None],p[:,:,1],p[:,:,0])
   U*=np.where(np.where(axis==0,norm[:,0],-norm[:,1])>0,1,-1)[:,None]
   V=p[:,:,2]
   norm01=lambda u:(u-u.min(axis=1)[:,None])/np.maximum(.001,np.ptp(u,axis=1))[:,None]
   s=np.stack([norm01(U),norm01(V)],axis=-1)
   unit=(faces.astype('int64')*19661+len(objects)*127+np.rint(np.sum(p[:,0,:],axis=1)*421).astype('int64'))%64
   ij=np.column_stack([unit%8,unit//8])
   uv[corners]=(s*.915+.0425+ij[:,None,:])*.125
 assert len(uv)==len(ids)
 f=f'mesh/{len(objects):04}.bin'
 file.writestr(f,b''.join([o.tobytes() for o in (v,sizes,ids,mi,uv)]))
 objects.append(dict(name=name,group=group,frame=trans,nv=len(v),nf=len(sizes),nc=len(ids),mats=mats,bevel=bevel,smooth=smooth,mesh=f,code=code))
class Mesh:
 def __init__(self,name,group='library',transform=(0,0,0,0),bevel=0,smooth=False,code=None):
  self.name=name;self.group=group;self.frame=transform;self.bevel=bevel;self.smooth=smooth;self.code=code
  self.v=[];self.c=[];self.ind=[];self.m=[];self.mats={};self.override={}
 def save(self):
  uv=None
  if self.override:
   v=np.asarray(self.v,dtype='f');p=v[self.ind]
   first=np.cumsum(self.c)-self.c
   n=np.cross(p[first+1]-p[first],p[first+2]-p[first])
   idx=np.repeat(np.abs(n).argmax(axis=-1),self.c)
   uv=np.stack([np.where(idx==0,p[:,1],p[:,0]),np.where(idx==2,p[:,1],p[:,2])],axis=1)
   for j,u in self.override.items():uv[j:j+len(u)]=u
  emit(self.name,self.group,self.frame,self.v,self.c,self.ind,self.m,list(self.mats),self.bevel,self.smooth,uv,self.code)
  self.v.clear();self.c.clear();self.ind.clear();self.m.clear();self.override.clear()
 def __enter__(self):return self
 def __exit__(self,typ,value,tb):
  if typ is None:self.save()
 def idx(self,mat,*indices,uv=None):
  if uv is not None:self.override[len(self.ind)]=uv
  self.c.append(len(indices));self.ind.extend(indices);self.m.append(self.mats.setdefault(mat,len(self.mats)))
 def face(self,mat,*points,uv=None):
  i=len(self.v);self.v.extend(points);self.idx(mat,*range(i,len(self.v)),uv=uv)
 def box(self,x,y,z,w,d,h,mat,a=0):
  if min(w,d,h)<=0:return
  i=len(self.v);t=z+h;w*=.5;d*=.5
  if not a: xy=[(x-w,y-d),(x+w,y-d),(x+w,y+d),(x-w,y+d)]
  else:xy=rect(x,y,w*2,d*2,a)
  self.v.extend((p,q,k)for k in (z,t)for p,q in xy)
  self.ind.extend((i+3,i+2,i+1,i,i+4,i+5,i+6,i+7,i,i+1,i+5,i+4,i+1,i+2,i+6,i+5,i+2,i+3,i+7,i+6,i+3,i,i+4,i+7))
  self.c.extend([4]*6);self.m.extend([self.mats.setdefault(mat,len(self.mats))]*6)
 def tile(self,x,y,z,w,d,mat,a=0):
  self.face(mat,*[(u,v,z) for u,v in rect(x,y,w,d,a)])
 def prism(self,poly,z,h,mat,cap=None,base=False):
  poly=list(poly)
  if poly[0]==poly[-1]:poly=poly[:-1]
  if len(poly)<3:return
  if sum(p[0]*q[1]-p[1]*q[0] for p,q in zip(poly,poly[1:]+[poly[0]]))<0:poly.reverse()
  n=len(poly);o=len(self.v)
  self.v.extend((x,y,z+h) for x,y in poly)
  for i,j,k in ear.triangulate_float64(np.array(poly,dtype='d'),np.array([n],np.uint32)).reshape(-1,3).tolist():
   self.idx(cap or mat,o+i,o+j,o+k)
   if base and h>0:self.idx(mat,o+k+n,o+j+n,o+i+n)
  if h>0:
   self.v.extend((x,y,z) for x,y in poly)
   for i in range(n):
    j=(i+1)%n;self.idx(mat,o+i+n,o+j+n,o+j,o+i)
 def roof(self,x,y,z,w,d,h,mat='Slate',a=0,ridge=None):
  if d>w:
   w,d=d,w;a+=90
  if ridge is None:ridge=max(0,w-d*.87)
  i=len(self.v);self.v.extend((p,q,z) for p,q in rect(x,y,w,d,a))
  self.v.append((*at(x,y,a,-ridge*.5,0),z+h))
  if ridge<.05:
   for j in range(4):self.idx(mat,i+j,i+(j+1)%4,i+4)
  else:
   self.v.append((*at(x,y,a,ridge*.5,0),z+h))
   self.idx(mat,i,i+1,i+5,i+4);self.idx(mat,i+1,i+2,i+5);self.idx(mat,i+2,i+3,i+4,i+5);self.idx(mat,i+3,i,i+4)
 def pillar(self,x,y,z,r,h,mat,n=12,r2=None,a=0,caps=True):
  if r2 is None:r2=r
  i=len(self.v);ang=radians(a)
  vv=[(cos(ang+2*pi*k/n),sin(ang+2*pi*k/n)) for k in range(n)]
  self.v.extend((x+u*r,y+v*r,z) for u,v in vv);self.v.extend((x+u*r2,y+v*r2,z+h) for u,v in vv)
  for j in range(n):
   k=(j+1)%n;self.idx(mat,i+j,i+k,i+k+n,i+j+n)
  if caps:self.idx(mat,*range(i+n-1,i-1,-1));self.idx(mat,*range(i+n,i+2*n))
 def beam(self,p,q,w,h,mat):
  # Rectangular bar aligned with any 3D segment
  x,y,z=p;X,Y,Z=q;dx=X-x;dy=Y-y;dz=Z-z;d=hypot(dx,dy);l=hypot(d,dz)
  if l<1e-6:return
  u,v=(-dy/d,dx/d) if d else (1,0)
  bx=-v*dz/l;by=u*dz/l;bz=d/l
  i=len(self.v)
  for e in (p,q):
   for aa,bb in [(-1,-1),(1,-1),(1,1),(-1,1)]:
    a=aa*w*.5;b=bb*h*.5
    self.v.append((e[0]+a*u+b*bx,e[1]+a*v+b*by,e[2]+b*bz))
  self.idx(mat,i+3,i+2,i+1,i);self.idx(mat,i+4,i+5,i+6,i+7)
  for j in range(4):
   k=(j+1)%4;self.idx(mat,i+j,i+k,i+4+k,i+4+j)
 def rod(self,p,q,r,mat,n=6,r2=None,caps=False):
  if r2 is None:r2=r
  x,y,z=p;X,Y,Z=q;dx=X-x;dy=Y-y;dz=Z-z;d=hypot(dx,dy);l=hypot(d,dz)
  if l<1e-6:return
  u,v=(-dy/d,dx/d) if d else (1,0)
  bx=-v*dz/l;by=u*dz/l;bz=d/l
  i=len(self.v)
  for j in range(n):
   a=cos(2*pi*j/n);b=sin(2*pi*j/n)
   U,V,W=a*u+b*bx,a*v+b*by,b*bz
   self.v.extend(((x+r*U,y+r*V,z+r*W),(X+r2*U,Y+r2*V,Z+r2*W)))
  for j in range(n):
   k=(j+1)%n;self.idx(mat,i+j*2,i+k*2,i+k*2+1,i+j*2+1)
  if caps:self.idx(mat,*range(i+2*n-2,i-1,-2));self.idx(mat,*range(i+1,i+2*n,2))
 def arc(self,x,y,z,rin,rout,a,b,h,mat,n=48,top=None,slope=0,cap=True,close=True):
  # Annular band, top edge may pitch up toward the inside
  i=len(self.v)
  for angle in evenly(a,b,n):
   out=pol(rout,angle,x,y);inn=pol(rin,angle,x,y)
   self.v.extend([(*out,z),(*out,z+h),(*inn,z+h+slope),(*inn,z)])
  for j in range(i,i+4*n,4):
   self.idx(mat,j,j+4,j+5,j+1)
   self.idx(top or mat,j+1,j+5,j+6,j+2)
   self.idx(mat,j+2,j+6,j+7,j+3)
   if cap:self.idx(mat,j+3,j+7,j+4,j)
  if close and b-a<359.999:
   self.idx(mat,i,i+1,i+2,i+3);k=i+4*n;self.idx(mat,k+3,k+2,k+1,k)
 def line(self,pts,width,height,mat):
  for p,q in zip(pts,pts[1:]):self.beam(p,q,width,height,mat)
 def orb(self,x,y,z,rx,ry,rz,mat,n=9,t=6,noise=0):
  i=len(self.v);self.v.append((x,y,z-rz))
  for j in range(1,t):
   c=sin(pi*j/t);s=-cos(pi*j/t)
   for k in range(n):
    a=2*pi*(k+.3*(j%2))/n;l=1+random.uniform(-noise,noise) if noise else 1
    self.v.append((x+rx*l*c*cos(a),y+ry*l*c*sin(a),z+rz*l*s))
  e=len(self.v);self.v.append((x,y,z+rz))
  for k in range(n):
   u=i+1+k;v=i+1+(k+1)%n;self.idx(mat,i,v,u)
   for j in range(t-2):
    self.idx(mat,u,v,v+n,u+n);u+=n;v+=n
   self.idx(mat,u,v,e)

