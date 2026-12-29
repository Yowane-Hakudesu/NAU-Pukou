"""Build for a stock player and stock Sandbox. Only the water shader uses Lua."""
from city import *
from visibility import budget
import vmf,banners,scenery,hydro
import shapely as sh
MAP=bc.MAP
PACKS='campus sign detail fixtures props garden grove border sky wateredge shell deyi library north food academy gym gymwing rain volley extra runyuan jingxiu fieldside brook'.split()
def resources(partial=False,only=None):
 for k in only or PACKS:
  f=BUILDS/(k+'.json')
  if not f.is_file() and partial:
   print('  WIP -',k);continue
  yield js(f)
def place(m,partial):
 instances=Counter();names=set();n=0
 for pack in resources(partial):
  key=pack['name']
  for r in pack['instances']:
   name=r['model'];fade=int(r['fade'])
   # Collision carriers have only eight transparent registration triangles.
   if name.startswith('h2_'):fade=4
   elif name.startswith('lx_furn'):fade=2170 if name.startswith('lx_furn1') else 2040
   elif name.startswith(('a2_desk','a2_lec','jn_desk','jn_lec')):fade=min(fade,1550)
   elif name.startswith('n2_prop_streetpole_'):fade=min(fade,5610)
   elif name.startswith('gym_ch'):fade=min(fade,3180)
   elif name.startswith('c2_table'):fade=1990
   fade=budget(name,fade)
   assert (MODEL/(name+'.mdl')).is_file(),name
   if r['solid']:assert (MODEL/(name+'.phy')).is_file()
   opts={'angles':bc.vec((r.get('pitch',0),r['yaw'],r.get('roll',0))),'model':f'models/nau/{name}.mdl','skin':'0','solid':str(r['solid']),
        'fadescale':'1','fademindist':round(.775*fade) if fade else -1,'fademaxdist':fade if fade else 0,
        'disableshadows':'1','disablevertexlighting':'1','disableselfshadowing':'1','ignorenormals':'0',
        'rendercolor':'255 255 255','renderamt':'255','screenspacefade':'0','disableflashlight':'0'}
   m.entity('prop_static',r['origin'],**opts);instances[key]+=1;names.add(name);n+=1
  for r in pack['lights']:
   m.entity('light',r['origin'],_light=r['value'],_lightHDR=r['value'],_lightscaleHDR=1,_distance=r.get('distance',370),_quadratic_attn=1,_linear_attn=0,_constant_attn=0)
  for r in pack['extra']:
   m.entity(r['type'],r['origin'],**r['values'])
 print('Prop placements',n,'unique',len(names),'packs',instances,flush=True)
 return names
def spawn():
 # Cast towards Deyi over the lake. Leave the I-heart-NAU plinth to one side.
 for row in [0,1]:
  for col in [0,-1,1,-2,2]:
   q=boxpts(3.25+col*2.22,-186.5-row*2.42,1.276,.32,.32,.32).mean(0)@rot(45)
   yield frame(521,q)+[0,0,4.6]
def lighting(m):
 p=xyz([132,-127,22])
 vmf.tonemap(m,p)
 yaw=171.41+A
 m.entity('light_environment',p,angles=f'0 {yaw} 0',pitch=-38.17,_light='255 241 221 385',_ambient='185 212 244 201',_lightHDR='-1 -1 -1 1',_ambientHDR='-1 -1 -1 1',_lightscaleHDR=1,_AmbientScaleHDR=1,SunSpreadAngle='2')
 m.entity('env_fog_controller',p+[0,24,0],angles='0 0 0',fogenable='1',fogblend='0',fogcolor='181 212 241',fogcolor2='174 204 233',fogstart=5210,fogend=58020,fogmaxdensity='.8',farz=56900,spawnflags=1)
 m.entity('shadow_control',p+[0,0,55],angles=f'38.17 {yaw} 0',color='126 144 154',distance=152,disableallshadows=0)
 for i,q in enumerate(spawn()):
  m.entity('info_player_start',q,angles=f'0 {135+A:g} 0')
  if i==0:print('spawn',q)
 m.entity('water_lod_control',p+[0,-26,0],cheapwaterstartdistance=2740,cheapwaterenddistance=4700)
def water(m):
 row=js(bc.NAV/'lakes.json')[0]
 k=8.*27./256.
 g=sh.Polygon(row['shore']).buffer(.59,join_style='mitre').simplify(.55)
 g=sh.set_precision(sh.transform(g,xy),1.)
 n=0
 for a in hydro.convex(g):
  assert sh.Polygon(a).is_valid
  z=round(row['z']*M)
  m.solid(a,z-184,z,top='nau/surface',uv=(f'[1 0 0 0] {k}',f'[0 -1 0 0] {k}'),lux=60)
  n+=1
 print(row['name'],n,'volumes')
def water_script():
 wd=STAGE/'lua/nau_pukou/water_data.lua'
 wd.parent.mkdir(parents=True,exist_ok=True)
 old=(ORIGINAL/'lua/nau_pukou/water_data.lua').read_text()
 rec=[]
 for line in old.splitlines():
  if not line.startswith('['):
   rec.append(line);continue
  i=int(line.split(']')[0][1:])
  if i==23:continue
  def get(k):return line.split(k+'=',1)[1].split(',')[0]
  coords=np.fromstring(line.split('points={')[1].split('}')[0],sep=',',dtype='d').reshape(-1,2)
  z=float(get('z'));span=float(get('span'))
  pos=np.c_[coords,[z]*len(coords)]/16.+OLD
  owner={22:16,23:125,24:126,25:379,26:477}.get(i,-1)
  if owner==16:loc=xyz([0,0,0])+pos@rot(A)*M
  else:loc=frame(owner,pos)
  if not inside(loc).any():continue
  pt=loc[:,:2]
  def fmt(vals):return ','.join(str(round(float(v),3)) for v in vals)
  b=fmt(np.r_[pt.min(0),pt.max(0)])
  tri=line.split('tris={')[1]
  rec.append(f'[{i}]={{id={i},z={loc[0,2]:.3f},span={span*1.705:.2f},kind={get("kind")},box={{{b}}},points={{{fmt(pt.ravel())}}},tris={{'+tri)
 # Sparse edge and interior points for the main BSP water. Keep probes
 # off the dry bank and the hidden volume under the bridge abutments.
 lake=js(bc.NAV/'lakes.json')[0]
 shore=sh.transform(sh.Polygon(lake['shore']),xy).buffer(-38)
 pts=np.array([v for v in np.stack(np.meshgrid(np.arange(1070.,6630.,440.),np.arange(-2950.,4190.,440.)),-1).reshape(-1,2) if shore.contains(sh.Point(v))])
 line=sh.line_interpolate_point(shore.boundary,np.arange(0,shore.length,360.))
 pts=np.r_[pts,sh.get_coordinates(line)]
 z=round(lake['z']*M)
 rec.insert(2,'[0]={id=0,z='+str(z)+',samples={'+','.join(f'Vector({round(x)},{round(y)},{z+2})' for x,y in pts)+'}},')
 wd.write_text('\n'.join(rec)+'\n',encoding='ascii')
 source=(HERE/'nau_reservoirs.lua').read_text(encoding='utf8')
 # Use the map water LOD control to stop scene recursion in remote classrooms.
 water=(ORIGINAL/'materials/nau/surface.vmt').read_text('utf8')
 water=water.replace('"$forceexpensive" "1"','"$forceexpensive" "0"\n    "$forcecheap" "0"').replace('"8300"','"2740"').replace('"10400"','"4700"')
 water=water.replace('[.764 .864 .918]','[.713 .827 .878]')
 (ASSET/'surface.vmt').write_text(water,encoding='utf8')
 (STAGE/'lua/autorun/nau_reservoirs.lua').write_text(source,encoding='utf8')
def write(partial=False):
 m=vmf.Map(HERE/(MAP+'.vmf'))
 if '--no-occlusion'not in sys.argv:m.f.write(vmf.defs({'minoccluderarea':2,'maxoccludeearea':12}))
 m.sky(r=R,b=-900,t=14592)
 terrain2.write_map(m);scenery.add_room(m);water(m)
 m.end()
 if '--no-occlusion'not in sys.argv:
  import occlude
  occlude.write(m)
 import horizon
 scenery.SKY_SCALE=horizon.SKY
 scenery.camera(m)
 lighting(m)
 names=place(m,partial)
 banners.add(m)
 m.finish()
 water_script()
 writejs(TMP/'inmap.json',sorted(names|{'runze_banners'}))
def compile(stage,fast=False):
 tasks={'bsp':('vbsp','-low','-threads','5','-blocksize','4096',HERE/(MAP+'.vmf')),
 'vis':('vvis','-low','-fast','-threads','5',HERE/(MAP+'.bsp')),
 'rad':('vrad','-low','-threads','6','-bounce','0' if fast else '4','-ldr' if fast else '-both',HERE/(MAP+'.bsp'))}
 exe,*args=tasks[stage]
 data,status,dur=bc.call(exe,*args,cwd=HERE,log='map_'+stage,must=False)
 print(years(),stage,'exit',status,'duration',round(dur,1),flush=True)
 bad=[s[:168]for s in data.splitlines()if any(k in s.lower()for k in ['leaked','too many','failed','invalid','outside of the map','error','overflow','out of range','missing material','max_map_','not found','unmatched','bad surface','too big'])]
 if bad:print(len(bad),bad[:6],flush=True)
 if status or '**** leaked ****' in data.lower():
  print(data[-1250:]);raise SystemExit(status or 1)
 print(data[-247:],flush=True)
if __name__=='__main__':
 if '--stage' not in sys.argv:write('--partial'in sys.argv)
 for t in ['bsp','vis','rad']:
  if '--'+t in sys.argv or '--run' in sys.argv:compile(t,'--low'in sys.argv)
