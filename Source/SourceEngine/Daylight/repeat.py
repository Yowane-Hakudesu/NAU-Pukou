"""Use one copy of both the geometry and exact solid parts of repeating bays."""
from kit import *
def contactsets(g):
 bins=defaultdict(list)
 for kind,items in g.coll.items():
  for q in items:
   layer=('wood'if kind in ['wood','desk','seat','chair']else'metal'if kind in ['metal','rail']else'glass'if kind=='glass'else'concrete')
   shape=q*M
   ids={tuple(row)for row in np.rint(shape*2).astype(int).tolist()}
   for b,seen in bins[layer]:
    if len(b)>=MAXCOL or ids&seen:continue
    b.append(shape);seen.update(ids);break
   else:bins[layer].append(([shape],ids))
 for layer,blocks in bins.items():
  for b,_ in blocks:yield layer,b
def instantiate(g,p,spots,ao=8,fade=0,limit=11350,solid=True):
 if not spots:return
 if g.chunks or g.special or g.stickers:
  t,u,m=g.bake(ao=ao)
  sendtemplates(p,g.tag,t,u,m,spots,fade,limit)
 if solid:
  for i,(layer,hull)in enumerate(contactsets(g)):
   pts=np.concatenate(hull)
   lo=pts.min(0);hi=pts.max(0);o=.5*(lo+hi)
   # Avoid a degenerate zero initial direction in the engine's convex
   # test when tracing from the midpoint of the middle support. The
   # world points remain identical because the pose is offset as well.
   if g.tag.startswith('gym_ch') and layer=='metal' and len(hull)%2:
    o+=V(.706,-.412,.817)
   mesh=np.empty((0,3,3),'f')
   name='h2_'+g.tag+'_'+str(i).zfill(3)
   p.submit(name,mesh,mesh,mesh[:,:,:2],np.array([],dtype='S1'),[q-o for q in hull],layer,(lo-o,hi-o))
   for anchor,yaw in spots:
    mat=rot(yaw)
    p.place(name,o@mat+anchor,yaw,solid=True,src=g.tag)
    p.volumes.extend((g.tag,q@mat+anchor)for q in hull)
 print('Repeated',g.tag,'placements',len(spots),'contact bodies',sum(len(a) for a in g.coll.values()),flush=True)
