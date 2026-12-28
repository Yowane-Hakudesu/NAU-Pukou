"""Batch small twigs into opaque hedges, using plants from the master scene."""
import os,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
os.environ['TREESET']='topiary garden brush2 shrubB shrubC shrubL brush1'
import tree_studio as b
from tree_studio import bpy,Vector,s,cam,c,DIR,meta
import random
random.seed(4101)
def clump(key,base):
 slot=meta[key]
 center=Vector(slot['center'])
 low=Vector(slot['low']);high=Vector(slot['high'])
 span=slot['span']
 H=high.z-low.z
 W=min(.954*span,(high.x-low.x)*1.11)
 D=min(span*.924,(high.y-low.y)*1.24)
 clones=[]
 def place(src,offset,w,d,h,angle):
  o=bpy.data.objects[src].copy()
  bb=meta[src]
  q=Vector(bb['high'])-Vector(bb['low'])
  o.location=center+Vector(offset)
  o.scale=(w/q.x,d/q.y,h/q.z)
  o.rotation_euler[2]=angle
  o.hide_render=False
  s.collection.objects.link(o)
  clones.append(o)
 place(base,(0.,0.,-.457*H),W*.78,D*.77,H*.945,random.random()*.42)
 for i in range(7):
  t=i*6.283185/7.
  import math
  s0=random.uniform(.325,.51)
  w=min(W,D)*s0
  place('garden' if i%2==0 else 'topiary',(.249*W*math.cos(t),.249*D*math.sin(t),-.467*H),w,w*.977,random.uniform(.65,.927)*H,t)
 for i in range(4):
  t=i*1.5708+.378
  k='brush2' if i%2==0 else 'shrubL'
  place(k,(.239*W*math.cos(t),.239*D*math.sin(t),-.411*H),W*.424,D*.419,.873*H,t)
 c.ortho_scale=span
 for label,axis in [('side',(0,-1,0)),('top',(0,0,1))]:
  q=Vector(axis)
  cam.location=center+q*(span+3.)
  cam.rotation_euler=q.to_track_quat('Z','Y').to_euler() if label=='side'else (0,0,0)
  out=DIR/(key+'_hedge_'+label+'.png')
  s.render.filepath=str(out)
  print('HEDGE',key,label,flush=True)
  bpy.ops.render.render(write_still=True)
 for o in clones:bpy.data.objects.remove(o,do_unlink=True)
s.view_settings.exposure=-.39
for k,a in [('shrubB','topiary'),('shrubC','garden'),('shrubL','topiary'),('brush1','topiary')]:
 clump(k,a)

