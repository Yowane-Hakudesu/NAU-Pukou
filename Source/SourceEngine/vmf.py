"""Build local Source world brushes, terrain displacements, static props and lights."""
from build_config import *
NODRAW='TOOLS/TOOLSNODRAW'
SKY='TOOLS/TOOLSSKYBOX'
INVIS='TOOLS/TOOLSINVISIBLE'
def defs(d):return ''.join(f'"{k}" "{v}"\n' for k,v in d.items())
def info(name,v):return name+'\n{\n'+defs(v)+'}\n'
def disp(rows,start):
 n=len(rows)
 assert n in (9,17) and rows.shape==(n,n)
 def part(key,strings):
  return info(key,{'row%d'%j:s for j,s in enumerate(strings)})
 text='dispinfo\n{\n'+defs(dict(power=3 if n==9 else 4,startposition='['+vec(start)+']',flags=0,elevation=0,subdiv=0))
 text+=part('normals',[' '.join(['0 0 1']*n)]*n)
 text+=part('distances',[vec(row) for row in rows])
 text+=part('offsets',[' '.join(['0 0 0']*n)]*n)
 text+=part('offset_normals',[' '.join(['0 0 1']*n)]*n)
 text+=part('alphas',[' '.join(['0']*n)]*n)
 text+=part('triangle_tags',[' '.join(['0']*(n-1)*2)]*(n-1))
 text+=info("allowed_verts",{"10":"-1 -1 -1 -1 -1 -1 -1 -1 -1 -1"})+'}\n'
 return text
class Map:
 def __init__(self,path):
  self.i=0;self.s=0;self.n=1;self.path=path
  self.f=path.open('w',encoding='ascii',newline='\n')
  self.f.write(info('versioninfo',dict(editorversion=400,editorbuild=9552,mapversion=1,formatversion=100,prefab=0)))
  self.f.write(info('viewsettings',dict(bSnapToGrid=1,bShowGrid=1,bShowLogicalGrid=0,nGridSpacing=16,bShow3DGrid=0)))
  self.f.write('world\n{\n'+defs(dict(id=1,mapversion=1,classname='worldspawn',skyname=os.getenv('NAU_SKY','nau_lao'),maxpropscreenwidth=-1,detailmaterial='detail/detailsprites',detailvbsp='detail.vbsp',comment='NAU Pukou')))
 def begin(self,kind,**kw):
  self.n+=1
  self.f.write('entity\n{\n'+defs(dict(id=self.n,classname=kind,**kw)))
 def start_batch(self,name):
  self.begin(name)
 def end(self):self.f.write('}\n')
 def entity(self,kind,position,**kw):
  self.begin(kind,origin=vec(position),**kw);self.end()
 def solid(self,base,z0,z1,mat=NODRAW,top=None,dispgrid=None,uv=None,lux=64):
  # xy perimeter is CCW as seen from above. The VMF plane uses reversed winding.
  self.n+=1;self.s+=1
  text='solid\n{\n"id" "%d"\n'%self.n
  if np.ndim(z1)==0:z1=[z1]*len(base)
  D=[(*xy,z0) for xy in base]
  U=[(*xy,z) for xy,z in zip(base,z1)]
  assert min(z1)>z0
  def side(a,b,c,material,axis,extra=''):
   self.i+=1
   u,v=axis
   return 'side\n{\n'+defs(dict(id=self.i,plane=f'({vec(a)}) ({vec(b)}) ({vec(c)})',material=material,uaxis=u,vaxis=v,rotation='0',lightmapscale=lux,smoothing_groups=0))+extra+'}\n'
  for j in range(len(base)):
   k=(j+1)%len(base)
   u='[1 0 0 0] 0.5' if abs(base[j][0]-base[k][0])>abs(base[j][1]-base[k][1]) else '[0 1 0 0] 0.5'
   text+=side(U[j],U[k],D[k],mat,(u,'[0 0 -1 0] 0.5'))
  axis=('[1 0 0 0] 0.5','[0 -1 0 0] 0.5')
  text+=side(*D[:3],mat,axis)
  text+=side(*U[:3][::-1],top or mat,uv or axis,disp(dispgrid,U[0]) if dispgrid is not None else '')
  self.f.write(text+'}\n')
 def rect(self,x0,y0,z0,x1,y1,z1,mat=NODRAW,**opts):
  self.solid([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],z0,z1,mat,**opts)
 def box(self,x,y,z,w,d,h,ang=0,mat=NODRAW):
  co=math.cos(math.radians(ang))*.5;si=math.sin(math.radians(ang))*.5
  self.solid([(x+c*w*co-s*d*si,y+c*w*si+s*d*co) for c,s in ((-1,-1),(1,-1),(1,1),(-1,1))],z,z+h,mat)
 def sky(self,r=R,b=-416,t=14400,mini=False):
  SKY='TOOLS/TOOLSSKYBOX2D' if mini else 'TOOLS/TOOLSSKYBOX'
  self.rect(-r-128,-r-128,b-128,r+128,r+128,b,SKY,lux=256)
  self.rect(-r-128,-r-128,t,r+128,r+128,t+128,SKY,lux=256)
  for ab,cd in [(r,r+128),(-r-128,-r)]:
   self.rect(ab,-r-128,b,cd,r+128,t,SKY,lux=256)
   self.rect(-r,ab,b,r,cd,t,SKY,lux=256)
 def finish(self):
  self.f.write('cameras\n{\n"activecamera" "-1"\n}\ncordons\n{\n"active" "0"\n}\n');self.f.close()
  print(self.path.name,'brushes',self.s,'sides',self.i,'entities',self.n-self.s,'MiB',round(self.path.stat().st_size/1048576,2),flush=True)
def tiles():
 return int(os.getenv('NAU_TILES','48'))
def power_step(n):return 8 if n>=48 else 16
def field(n=None):
 # Leave man-made bridge decks and steps to separate solids.
 n=n or tiles()
 raw=np.fromfile(NAV/'Ground.r16',dtype='<u2').reshape(NWALK,NWALK)
 walk=np.array(Image.open(NAV/'WalkHeight.png'),dtype='<u2')
 area=np.array(Image.open(NAV/'Surface.png'))
 use=(area>1)&(area<6)&(cv2.absdiff(walk,raw)<254)
 raw[use]=walk[use]
 # Square, west to east, south to north. Native displacement lattice.
 gx=np.linspace(-R,R,n*power_step(n)+1,dtype='f')/HU
 xmap,ymap=np.meshgrid((gx+E0+1024)*2,(1024-N0-gx)*2)
 v=cv2.remap(raw,xmap,ymap,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
 return ((v.astype('d')*.001-16)*HU)
def ground(m,dev=False):
 n=tiles();V=field(n)
 # Keep the coarse displacement triangles beneath the courtyard paving.
 # The slab is rotated 45 degrees. Lower the support grid one diagonal
 # past its edges so interpolated lawn peaks cannot pierce the joints.
 a=np.linspace(-R,R,len(V))
 x,y=np.meshgrid(a-871.586,a+4638.047)
 margin=2*R/(len(V)-1)*math.sqrt(2)
 along=np.abs(x-y)/math.sqrt(2)
 across=np.abs(x+y)/math.sqrt(2)
 courtyard=(along<606.49+margin)&(across<664.09+margin)
 V[courtyard]=np.minimum(V[courtyard],18.59)
 np.save(DEV/'height_hu.npy',V)
 for j in range(n):
  for i in range(n):
   x,y=-R+i*R*2/n,-R+j*R*2/n
   w=R*2/n
   q=power_step(n);v=V[q*j:q*j+q+1,q*i:q*i+q+1]
   mat='DEV/DEV_MEASUREGENERIC01'
   uv=None
   if not dev:
    a,b=i*4//n,j*4//n
    mat=f'nau/ground{a}{b}'
    unit=R*.5/4096
    uv=(f'[1 0 0 {int((R-a*R*.5)/unit)}] {unit}',f'[0 -1 0 {int((-R+(b+1)*R*.5)/unit)}] {unit}')
   m.rect(x,y,-288,x+w,y+w,-256,NODRAW,top=mat,dispgrid=v+256.,uv=uv,lux=64)
def structure(m):
 b=rows(META/'geometry_boxes.csv')
 for j,r in enumerate(b):
  if j%85==0:m.begin('func_detail')
  x,y,z,w,d,h,a=[float(r[k]) for k in ['x_E','y_N','base_z','width_x','depth_y','height','yaw_deg']]
  p=xyz([x,y,z])
  if abs(p[0])+w*HU*.5<R and abs(p[1])+d*HU*.5<R:
   # Extend tall building proxies into the ground, leaving steps alone.
   pad=2*HU if h>3.26 and z<25.5 else 0
   m.box(p[0],p[1],p[2]-pad,max(2,w*HU),max(2,d*HU),max(2,h*HU+pad),a)
  if j%85==84 or j==len(b)-1:m.end()
def tonemap(m,p):
 # Compile local tonemapping. Never touch the sandbox user's global video settings.
 m.entity('env_tonemap_controller',p+[30,0,0],targetname='nau_campus_ev',spawnflags='1')
 m.begin('logic_auto',origin=vec(p+[36,0,0]),spawnflags='1')
 m.f.write('connections\n{\n')
 for k,v in [('SetAutoExposureMin','1.10'),('SetAutoExposureMax','1.245'),('SetBloomScale','.128')]:
  m.f.write(f'"OnMapSpawn" "nau_campus_ev,{k},{v},0,-1"\n')
 m.f.write('}\n');m.end()
def lighting(m):
 p=xyz((133,-129,20))
 tonemap(m,p)
 m.entity('light_environment',p,angles='0 171.41 0',pitch=-38.17,_light='255 241 221 401',_ambient='185 212 244 190',_lightHDR='-1 -1 -1 1',_ambientHDR='-1 -1 -1 1',_lightscaleHDR=1,_AmbientScaleHDR=1,SunSpreadAngle='2')
 m.entity('env_fog_controller',p+[0,24,0],angles='0 0 0',fogenable='1',fogblend='0',fogcolor='181 212 241',fogcolor2='174 204 233',fogstart=3620,fogend=50300,fogmaxdensity='.8',farz=52500,spawnflags=1)
 m.entity('shadow_control',p+[0,0,55],angles='38.17 171.41 0',color='126 144 154',distance=88,disableallshadows=0)
 # Two rows along the waterfront. Allow ample separation even with stock-sized hulls.
 for row in (0,1):
  for col in (0,-1,1,-2,2):
   m.entity('info_player_start',xyz([133,-129,1.194])+[48*(col+row),48*(col-row),8],angles='0 135 0')
def write(name,dev=False):
 m=Map(DEV/(name+'.vmf'))
 m.sky();ground(m,dev)
 if not dev:
  from scenery import add_room,camera
  add_room(m)
  import hydro
  hydro.volumes(m)
 m.end()
 if not dev:
  camera(m);hydro.control(m)
 structure(m);lighting(m)
 from map_support import support,World
 support(m,World())
 if not dev:
  from model_entities import place
  place(m)
  if os.getenv('NAU_USE_SUN')=='1' and not os.getenv('NAU_PARTIAL'):
   import silk
   silk.add(m)
 m.finish()
def compile_map(name,stage='bsp',args=()):
 tasks={'bsp':('vbsp','-low','-threads','4','-blocksize','4096',*args,DEV/(name+'.vmf')),
 'vis':('vvis','-low','-fast','-threads','4',*args,DEV/(name+'.bsp')),
 'rad':('vrad','-low','-threads',os.getenv('NAU_RAD_THREADS','4'),'-bounce',os.getenv('NAU_BOUNCE','1'),'-both',*os.getenv('NAU_RAD_OPTIONS','').split(),*args,DEV/(name+'.bsp'))}
 exe,*params=tasks[stage]
 log,status,dur=call(exe,*params,log=name+'_'+stage,must=False)
 print(name,stage,'exit',status,'duration',round(dur,1),flush=True)
 if status:
  print(log[-1240:]);sys.exit(status)
 print(log[-215:])
if __name__=='__main__':
 init()
 dev='--dev' in sys.argv
 name='nau_dev' if dev else os.getenv('NAU_TEST_WORLD',MAP)
 if not any(f'--{k}' in sys.argv for k in ('bsp','vis','rad')) or '--write' in sys.argv:write(name,dev)
 for k in ('bsp','vis','rad'):
  if '--'+k in sys.argv:compile_map(name,k)

