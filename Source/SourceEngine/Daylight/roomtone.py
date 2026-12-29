"""Apply sky, artificial and bounce contributions to clean architectural finishes."""
from indoor import *
from pathlib import Path
FINAL=OUT/'finished'
FINAL.mkdir(exist_ok=True)
VIEWS={'scene_read':(1668.58,745.67,349.43),'scene_lib':(2912.634,-525.409,335.84),
 'scene_arena':(10399.504,-8123.579,354.12),'scene_gymhall':(11949.206,-8810.05,322.355),
 'scene_stage':(11679.547,-9951.669,363.591),'scene_eat':(-4002.442,9277.893,189.224),
 'scene_run':(-12674.028,12868.621,694.15),'scene_entry':(-11855.443,12763.89,343.009),
 'scene_class':(621.738,-5469.602,279.758),'scene_volley':(5979.762,12342.273,306.262)}
def recipe(name,chart):
 w,h=np.linalg.norm(chart[:2],axis=1)
 rect=(-w/2,-h/2,w/2,h/2)
 kind='terrazzo';probe='scene_class';power=.028;env='room'
 if name=='n2_game':kind,probe,power,env='gym','scene_arena',.046,'sport'
 if name=='n2_show':kind,probe,power,env='pine','scene_stage',.039,'sport'
 if name=='n2_event_mat':kind,probe,power,env='assembly','scene_stage',.016,'mat'
 if name=='n2_badminton':kind,probe,power,env='badminton','scene_gymhall',.015,'mat'
 if name=='n2_volley':kind,probe,power,env='volleyball','scene_volley',.025,'mat'
 if name=='n2_gym_hall':
  probe,power,env='scene_gymhall',.044,'wide'
 if name.startswith('n2_jx_room') or name=='n2_jx_lab':probe='scene_class'
 if name.startswith('n2_jx_jn_space'):
  if name[-1]!='r':kind='pine'
 if name=='n2_jx_aud':kind,probe,power,env='pine','scene_stage',.028,'room'
 if name.startswith('lx_floor'):
  import library
  n=int(name[-1])
  rect=np.array(library.sh.geometry.shape(library.FLOORS[n]['plan']).bounds)+[-.64,-.64,.64,.64]
  kind,probe,power,env='marble',('scene_read'if n else 'scene_lib'),.045,'lib'
 if name.startswith('n2_food'):
  rect=(-26.,-28.1,26.6,29.)
  kind,probe,power,env='dining','scene_eat',.038,'dine'
 if name.startswith('ry_north'):
  rect=(-22.,-5.635,22.,6.061)
  kind,probe,power,env='dorm','scene_run',.044,'dorm'
 if name.startswith('ry_turn'):
  kind,probe,power,env='dorm','scene_run',.031,'dorm'
 if name=='ry_cross':
  rect=(7.471,-14.816,11.936,-5.184)
  kind,probe,power,env='frontdesk','scene_entry',.045,'wide'
 if name=='n2_jx_cafe':
  rect=(-5.73+2.42,-6.405,5.73,6.405)
  kind,probe,power,env='pine','scene_inside',.033,'cafe'
 if name.startswith('jn_'):
  kind,probe,power,env='paving','scene_hall',.025,'hall'
  if 'floor'in name:
   rect=(-w/2,-.031,w/2,h-.031)
   kind,power,env='dorm',.044,'link'
  elif name.endswith('centre3'):probe,power,env='scene_jx',.011,'air'
 if name=='n2_jx_entry':kind,probe,power,env='paving','scene_jx',.014,'porch'
 if name=='lx_portico':kind,probe,power,env='paving','scene_0',.011,'porch'
 if name=='n2_ngtop':kind,probe,power,env='paving','scene_lane',.009,'air'
 if name.startswith('n2_ct'):probe,power,env='scene_4',.012,'court'
 return np.array(rect,dtype='d'),kind,probe,power,env
def lighting(field,env):
 occ,sky,sun,art=np.moveaxis(field.astype('f')/255.,2,0)
 col={
  'air':(.371,.452,.102,.39),'porch':(.385,.433,.16,.384),'court':(.403,.431,.18,.39),
  'room':(.512,.352,.454,.409),'dine':(.493,.362,.421,.366),'sport':(.58,.278,.584,.31),
  'mat':(.569,.319,.446,.341),'lib':(.491,.309,.379,.38),'cafe':(.493,.358,.484,.373),
  'hall':(.476,.355,.346,.381),'link':(.597,.421,.351,.412),
  'dorm':(.433,.441,.283,.564),'wide':(.5,.352,.434,.348)}
 base,blue,light,warm=col[env]
 # Unseen indirect light uses a large filter. Direct illumination and AO
 # retain the edges of the furniture and the individual stair treads.
 fill=np.minimum(1.,.635*sky+.365*cv2.GaussianBlur(sky,(0,0),8.3))
 bulbs=.73*art+.27*cv2.GaussianBlur(art,(0,0),6.93)
 body=1.-np.minimum(.693,.679*occ**.854)
 diffuse=np.empty((*occ.shape,3),'f')
 amber=[1.137,1.,.774]if env in ['dine','cafe','lib']else[1.042,1.,.938]
 indirect=[1.016,1.,.975]if env in ['dine','cafe','lib','room','sport','mat']else[.952,.989,1.016]
 for i in range(3):
  val=base*indirect[i]+blue*fill*[.783,1.,1.321][i]
  val+=bulbs*light*amber[i]
  val+=sun*warm*[1.24,1.009,.738][i]
  diffuse[:,:,i]=np.sqrt(np.maximum(.09,val))*body
 return diffuse
def draw(name,mats):
 w,h=options(name)
 rect,kind,probe,power,env=recipe(name,mats[0])
 field=np.load(OUT/(name+'.npy'))
 d=lighting(field,env)
 art=newfloor.bakefloor(None,name,0.,rect,kind,w,h)
 # Resize in strips to avoid two 200 MiB intermediates for the arena.
 for j in range(0,h,128):
  sl=slice(j,j+128)
  u=(np.arange(w,dtype='f')+.5)*(d.shape[1]/w)-.5
  v=(np.arange(h,dtype='f')[sl]+.5)*(d.shape[0]/h)-.5
  rgb=cv2.remap(d,*np.meshgrid(u,v),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
  q=art[sl]*rgb
  high=np.maximum(0.,q-221.)
  q=np.minimum(q,221.)+high/(1.+high*.016)
  art[sl]=np.clip(q+.5,2,255).astype('B')
 im=Image.fromarray(art);im.thumbnail((1300,1300));im.save(FINAL/(name+'.jpg'),quality=95)
 vtf(FINAL/name,art,True,True)
 width=rect[2]-rect[0]
 vmt(FINAL/name,'UnlitGeneric',{'$model':1,'$nocull':1,'$basetexture':'nau/'+name,'$surfaceprop':'wood'if kind in ['gym','pine']else'tile','$detail':'nau/grain','$detailscale':round(width/3.2,2),'$detailblendfactor':'.104','$detailblendmode':0,'$envmap':'nau/'+probe,'$envmaptint':f'[{power} {power} {power}]','$envmapsaturation':'[.73 .79 .87]'})
 print(name,kind,env,'range',np.round(np.percentile(d[:,:,1],[2,50,98]),2),years(),flush=True)
def deploy():
 names=read()
 for k in names:
  for ext in ('.vtf','.vmt'):
   f=FINAL/(k+ext)
   assert f.is_file(),f
   dst=ASSET/f.name
   if ext=='.vtf':assert dst.stat().st_size==f.stat().st_size,(dst,f.stat().st_size)
 for k in VIEWS:
  if not (ASSET/(k+'.vtf')).exists():shutil.copy2(ASSET/'scene_0.vtf',ASSET/(k+'.vtf'))
 for k in names:
  for ext in ('.vtf','.vmt'):shutil.copy2(FINAL/(k+ext),ASSET/(k+ext))
 print('Installed room charts',len(names))
if __name__=='__main__':
 if '--install'in sys.argv:deploy()
 else:
  for n,(_,mats) in read().items():
   if '--only'in sys.argv and n not in sys.argv:continue
   if '--available'in sys.argv and not (OUT/(n+'.npy')).is_file():continue
   if '--skip'in sys.argv and (FINAL/(n+'.vmt')).is_file():continue
   draw(n,mats)
