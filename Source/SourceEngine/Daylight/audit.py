from campusmap import *
views=[]
traces=[]
exp={}
def view(k,p,pitch,yaw,delay=1.,walk=0):
 views.append([k,np.round(p,3).tolist(),pitch,yaw,delay,walk])
def aim(k,p,q,delay=1.):
 x,y,z=q-p
 view(k,p,-degrees(math.atan2(z,math.hypot(x,y))),degrees(math.atan2(y,x)),delay)
def line(k,p,q,result='hit',size=None):
 t=[k,p,q]
 if size:t.extend(size)
 traces.append(t);exp[k]=result
def probe(k,base,check=True,box=True,alt=False):
 line(k,base+V(0,0,6),base-V(0,0,15),('floor',float(base[2])) if check else 'floor',([[-16,-16,0],[16,16,72]]if box else None))
def outside():
 w=world()
 u=rot(45)
 def at(x,y,z):
  return xyz(V(x+3.25,-y,z)@u)
 for j in [0,1,2]:
  q=at(-8+j*.04,278.2,1.54)
  aim('road'+str(j),q,q+at(3,288,-1.04)-at(-8,278.2,1.54),1.2 if not j else .38)
 aim('roadsky',at(11,244,32),at(0,296,0))
 aim('flag',at(8,270,2.73),at(0,298,13.75))
 aim('badge',at(2,291.5,14.23),at(2,297.48,14.12))
 aim('gate',xyz([294,-273,19.]),xyz([339,-343,2.2]))
 aim('plaza',at(8,197,4.3),at(1,238,2.3))
 aim('field',xyz([163,267,5.8]),xyz([198,406,2.24]))
 aim('field2',xyz([149,318,14.8]),xyz([240,334,6.4]))
 aim('court',xyz([223,410,74.]),xyz([151,451,1.9]))
 aim('bridge',xyz([102,10,5.3]),xyz([81,-7,1.4]))
 aim('qinyuan',xyz([399,190,11.4]),xyz([446,82,6.]))
 aim('teaching',xyz([132,95,10.7]),xyz([88,151,10]))
 aim('zeyuan',xyz([-306,160,17.44]),xyz([-285.36,173.8,16.9]))
 aim('cul',xyz([-205,402,26.14]),xyz([-232,488,33.4]))
 for j,base in enumerate(spawn()):probe('spawn'+str(j),base-[0,0,10.787])
 for x in [-1,0,1]:
  for y in range(25):
   probe(f'walk_{x}_{y}',xyz([96+y*.79, .2+min(5,y*.67),1.17]),False)
 for j,(name,loc,ang)in enumerate(js(BUILDS/'fixtures.json')['qa']):
  if name in ['streetpole','pathpole','walkPole','nauPole','bin','bench','bike','car0','campusvan','bollard','rail']:
   h={'bench':.409,'rail':.723,'bollard':.28,'bike':.51}.get(name,.67)
   p=np.array(loc)+[0,0,h*M]
   line(name+str(j),p+[0,-34,0],p+[0,34,0])
 for k in ('hoops','hoops_blue'):
  for l,item in enumerate(w.ids[k]):
   x,y,z,*_=item
   if not w.around(item) or k=='hoops' and 153<x<199 and 419<y<461.2:continue
   for side in (1,-1):
    def pt(a,b):
     v=np.array([[a,side*12.43+b,3.05]],'d')
     return equipment(w.transform(v,item),hoopbase(item,side))[0]
    lab=f'{k}_{l}_{side}'
    v=pt(0,0)
    line('ringair'+lab,v+[0,0,22],v-[0,0,22],'empty',([[-4.7]*3,[4.7]*3]))
    for s in range(24):
     a=s*pi/12
     v=pt(.224*cos(a),.224*sin(a))
     line(f'ringmetal{lab}_{s}',v+[0,0,22],v-[0,0,22])
def save(name,gameplay=False,w=1440,h=810):
 writejs(HERE/(name+'.json'),dict(width=w,height=h,gameplay=gameplay,views=views,traces=traces,expect=exp))
 print('QA specification',name,len(views),'positions',len(traces),'rays')
def read(name):
 d=js(HERE/(name+'.json'))
 rows=js(HERE/('qa'+name)/'traces.txt')
 e=d.get('expect',{});bad=[]
 for r in rows:
  label,hit,start,full,frac,x,y,z,nx,ny,nz,*more=r
  goal=e.get(label)
  if goal=='empty':ok=not hit and not start
  elif goal=='hit':ok=hit
  elif goal=='floor':ok=hit and not start and nz>.7
  elif type(goal)==list and goal[0]=='floor':ok=hit and not start and nz>.7 and abs(z-goal[1])<2.
  elif type(goal)==list and goal[0]=='z':ok=hit and not start and abs(z-goal[1])<goal[2]
  else:ok=True
  if not ok:bad.append([label,goal,hit,start,np.round([x,y,z,nz],2).tolist(),more])
 print(name,'traces',len(rows),'disagree',len(bad))
 for r in bad[:22]:print(r)
 writejs(HERE/('qa'+name)/'failed.json',bad)
if __name__=='__main__':
 name=sys.argv[1]
 if '--read' in sys.argv:read(name)
 else:outside();save(name,True)
