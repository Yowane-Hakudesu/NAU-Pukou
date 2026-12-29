"""Compare like-for-like measured hold intervals. No frame cap changes."""
from audit import *
import re
FRAMES={
'field1':'road0 field field2 gate flag bridge',
'lib2':'doors lobby reading desk5 outside1 overview',
'teach2':'s0_rearview s2_hero s3_board s1_hero',
'gym2':'g_player g_sky g_hall g_upper',
'food1':'f_inside f_stair f_face',
'north4':'ng_01 ng_08'}
def populate(sample=2.36):
 for f,sites in FRAMES.items():
  a={v[0]:v for v in js(HERE/(f+'.json'))['views']}
  for name in sites.split():
   v=a[name]
   assert not v[5],name
   view(name,v[1],v[2],v[3],sample)
def physical():
 from extras import field
 from gymfront import context
 from food import SITE,ANGLE
 from kit import Geo
 g=field();b=context()[1];f=Geo('c',xyz(SITE),ANGLE)
 health=[]
 for k,q in [('ballroom',b.where([0.,0.,0.])),('track',g.where([.0,-8.1,.0])),('counter',f.where([-.366,-10.,0.]))]:
  health.extend([[k+'prop',q+[0,0,79],'prop_physics','models/props_c17/oildrum001.mdl'],[k+'citizen',q+[63.,0.,9.],'npc_citizen','models/humans/group01/male_07.mdl']])
 for i in (145,150):
  g=field(i);L=(52.5*25.1 if i==145 else 40.5*25.)/M
  for s in [-1,1]:
   q=g.where([.05,s*(L-.96),1.33])
   speed=V(0,242.*s,64.)@rot(g.yaw)
   health.append(['kick'+str(i)+str(s),q,'prop_physics','models/props_junk/PopCan01a.mdl',speed])
 return health
def create(name,extra=False,focus=False):
 populate()
 if extra:
  from extraqa import extras,flighttest
  extras();flighttest()
  names='r_full r_open r_mid r_high r_back e_centre e_logo z_side v_hall v_mid v_net'.split()
  if focus:views[:]=views[len(' '.join(FRAMES.values()).split()):]
  views[:]=[v for v in views if v[0]in names or v[5] or v[4]>2.]
 return writejs(HERE/(name+'.json'),dict(width=1440,height=810,gameplay=False,views=views,traces=traces,expect=exp,health=physical(),probe='bodies' if extra else None))
def read(n):
 p=HERE/('qa'+n)/'client.txt'
 if not p.is_file():p=bc.GROOT/'garrysmod/data/nau_temp_check_1229/client.txt'
 return {k:[float(avg),float(mid),float(slow)] for k,count,avg,mid,slow in re.findall(r'timing (\S+) (\d+) frames ([\d.]+) fps ([\d.]+) mid ([\d.]+) p90',p.read_text('utf8'))}
def summary(names):
 tests=[read(n)for n in names]
 print(' '.join(names),'time per frame (ms)')
 av=[]
 for f,sites in FRAMES.items():
  for name in sites.split():
   if all(name in sc for sc in tests):
    arr=np.array([t[name] for t in tests])
    print(name,' '.join(str(round(s,2))for s in arr[:,1]))
    av.append(arr)
 if av:
  ar=np.array(av)
  print('μ duration',np.round(np.mean(1000/ar[:,:,0],axis=0),2))
  print('geometric fps',np.round(np.exp(np.log(ar[:,:,0]).mean(0)),2))
  print('median',np.round(np.median(ar[:,:,1],axis=0),2))
  print('mean p90',np.round(ar[:,:,2].mean(0),2))
if __name__=='__main__':
 if '--read'in sys.argv:summary([x for x in sys.argv[1:]if x[0]!='-'])
 else:create(sys.argv[1],'--field'in sys.argv,'--focus'in sys.argv)
