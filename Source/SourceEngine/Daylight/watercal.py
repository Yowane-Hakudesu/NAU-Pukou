"""Measure HDR fallback exposure and compare the normal water material."""
from lightprobes import *
name='daycubesd'
capture(name,['scene_0','rz_cube','scene_2'])
f=HERE/(name+'.json')
spec=js(f)
presets={}
wet=(.713,.827,.878,0)
cheap=lambda a:(a*.83,a*.97,a,1)
q=V(*spec['points']['rz_cube'][1])
z=V(*spec['points']['scene_0'][1])
views.clear()
for j,settings in enumerate([wet,cheap(.014),cheap(.024),cheap(.047),cheap(.069),cheap(.096),cheap(.14),cheap(.218),cheap(.34),wet]):
 for n,(a,p) in enumerate([(0,q),(90,z),(90,q),(180,q)]):
  k=f'lake{n}_v{j}'
  presets[k]=[1,*settings]
  view(k,p,8.15 if n!=1 else 14.7,a,.731)
for v in spec['views']:
 presets[v[0]]=[0,*wet]
 v[4]=.903
spec.update(width=1136,height=640,views=views+spec['views'],compare=presets)
writejs(f,spec)
print('water shots',len(views),'total',len(spec['views']))
