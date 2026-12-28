from compile_models import *
def reduced(scene):
 dest=DEV/'reduce';dest.mkdir(exist_ok=True)
 spec=[]
 for k in list(scene.ids):
  if k.startswith('car'):mode=[.122,.039]
  elif k.startswith('walker'):mode=[.178,.023]
  elif k in ['streetpole','campusvan','nauPole','walkPole','lampBanner','bike','cover','hoops','hoops_blue','tennis']:mode=[.45,.012]
  else:continue
  T,K,_=scene.base(k)
  np.column_stack([T.reshape(-1,9),K]).astype('<f4').tofile(dest/(k+'.bin'))
  spec.append((k,mode))
 (dest/'list.json').write_text(json.dumps(spec))
 lib=Path(os.getenv('MESHOPT',WORK/'studio'/'node_modules'/'meshoptimizer'))
 subprocess.run(['node',SRC/'simplify.mjs',dest,lib],cwd=dest,check=True)
 print('Simplified props',[(k,(dest/(k+'.out')).stat().st_size//40)for k,_ in spec if k in ['car0','car3','streetpole','walker0','bike','nauPole']],flush=True)
def copykit(scene,name):
 f=DEV/'reduce'/(name+'.out')
 if not f.is_file():return scene.base(name)
 T=np.fromfile(f,'<f4').reshape(-1,10)
 return T[:,:9].reshape(-1,3,3),T[:,9].astype('u2'),np.zeros((len(T),3,2),'f')
def street():
 scene=World();reduced(scene)
 pool=Pool('props')
 shared={}
 # Render street furniture and parked vehicles, omitting transient pedestrians.
 groups=defaultdict(list)
 for k,g,pts in scene.scene['instances']:
  if k.startswith('walker') or k.startswith('litter'):continue
  if g.startswith('back/') and k!='streetpole':continue
  if k not in ['streetpole','pathpole','campusvan','rail','bench','nauPole','walkPole','cover','lampBanner','bollard','hoops','hoops_blue','tennis','bin','life','skySeat','foodtable','bike']and not k.startswith('car'):continue
  for p in pts:
   if scene.around(p):groups[(k,g)].append(p)
 for (k,g),items in groups.items():
  T,K,U=copykit(scene,k)
  if k in PITCH:
   keep=~(FLOOR_IDS[K]&(T[:,:,2].mean(1)<.22))
   T,K,U=T[keep],K[keep],U[keep]
  if k in ('skySeat','rail','bollard','life','foodtable','cover')or k in PITCH:
   # These props have designed support elevations. Batch them by location.
   if k=='skySeat':
    # Row supports and two faces per chair. Render the complete tall backrest.
    n,A=raw_norm(T)
    use=((K==KEYS.index('SeatBlue'))&(A>.008)&(n[:,2]>-.1))|((K==KEYS.index('Zinc'))&(n[:,2]>.0))
    T,K,U=T[use],K[use],U[use]
   for l in range(0,len(items),164):
    part=items[l:l+164]
    if not part:continue
    V=np.concatenate([scene.transform(T,p,correct=k=='cover')for p in part])
    pool.add(V,np.tile(K,len(part)),np.tile(U,(len(part),1,1)),kind='street',fade=192 if k in ('skySeat','cover','foodtable')else 323,cell=148,label=k)
   continue
  # Most Source builds do not support per-instance scale for prop_static.
  # Repeated props are binned by size and keep the full pitch, yaw and roll.
  if k in ('streetpole','pathpole','bench','bin','nauPole','walkPole','bike','campusvan'):
   step=.10 if k not in ['nauPole','walkPole'] else .02
  else:step=.085
  for p in items:
   x,y,z,sx,sy,sz,a,*tilt=p
   scale=round(1.+round((float(sx)-1.)/step)*step,4)
   if k.startswith('car'):scale=1.
   name='prop_'+k.lower()+'_'+str(round(scale*1000))
   if name not in shared:
    W=T*scale;N,A=raw_norm(W)
    sel=(A>.000009)
    W,Kp,Uv,N,A=W[sel],K[sel],U[sel],N[sel],A[sel]
    Wuv,M=materialize(W,Kp,Uv,N,A,'kit')
    assert len(W)<18000,(k,len(W))
    pool.send(name,W*HU,np.repeat(N[:,None,:],3,axis=1),Wuv,M)
    shared[name]=True
   floor=float(scene.surface(x,y))
   if k!='lampBanner' and abs(z-floor)<.67:z=floor+.004
   fade=240 if k.startswith('car')or k=='campusvan'else 210 if k in ['bench','bike','bin']else 341
   if g.startswith('back/'):fade=254
   pool.instance(name,xyz([x,y,z]),math.degrees(a),fade,src=k)
   if tilt:
    pool.instances[-1].update(pitch=round(math.degrees(tilt[1]),3),roll=round(math.degrees(tilt[0]),3))
 pool.done()
if __name__=='__main__':init();street()

