from lightprobes import *
name='daycubesc'
capture(name,['scene_arena','scene_stage','scene_eat','scene_class','scene_entry','scene_read','scene_0','rz_cube','scene_2','pool_21','pool_22','pool_25','pool_26'])
f=HERE/(name+'.json')
spec=js(f)
presets={}
aa=(.764,.864,.918,0)
bb=(.51,.66,.73,0)
cc=(.284,.434,.55,0)
dd=(.764,.864,.918,1)
q=V(*spec['points']['rz_cube'][1])
z=V(*spec['points']['scene_0'][1])
views.clear()
for n,(angle,p) in enumerate([(0,q),(90,z),(90,q),(48,q),(-49,q),(180,q)]):
 for j,settings in enumerate([aa,bb,cc,dd,aa]):
  k=f'lake{n}_v{j}'
  presets[k]=[1,*settings]
  view(k,p,8.15 if n!=1 else 14.7,angle,.993)
# Normal views for comparison, then the six-face variant with conventional
# water. Isolate a possible stale target in the offscreen capture pass.
for j,settings in enumerate([aa,dd,bb,cc,aa]):
 for i,(a,y)in enumerate(ANGLES[:4]):
  k=f'try{j}_{i}'
  presets[k]=[0,*settings]
  view(k,q,a,y,.82)
for v in spec['views']:
 if int(v[0].split('_')[0][1:]) in (0,2,11):
  presets[v[0]]=[0,*dd]
 else:presets[v[0]]=[0,*aa]
spec.update(width=1136,height=640,views=views+spec['views'],compare=presets)
writejs(f,spec)
print('water shots',len(views),'total',len(spec['views']))
