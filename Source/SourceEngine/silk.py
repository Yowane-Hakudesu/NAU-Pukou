"""One draw group, three independently pinned cloths.

The same strip coordinates drive both badges, both faces of the gold stars,
the pale border and red cloth. Studio skeletal animation is compiled into the
model. No clientside hooks, downloads or per-frame Lua vertex streaming.
"""
from model_materials import *
from math import sin,cos,tau,sqrt
D=math.sqrt(.5)
ANCHOR=xyz([(3.25+297.48)*D,(3.25-297.48)*D,14.4])
NAME='runze_banners'
COLUMNS=18
cache=[]
def extract(pos,normals,uv,materials):
 m=pos.mean(1)
 q=(m-ANCHOR)/HU
 x=(q[:,0]+q[:,1])*D
 y=(q[:,1]-q[:,0])*D
 valid=(np.abs(x)<6.15)&(np.abs(y)<.54)&(q[:,2]>-1.6)&(q[:,2]<1.64)
 if not valid.any():return None
 badges=np.isin(materials,[NAMES.index(k)for k in ('seal_red','seal_blue','seal_red_back','seal_blue_back')])
 palette=np.floor((1.-uv[:,0,1])*SLOTS).astype('i')
 cloth=(materials==0)&np.isin(palette,[KEYS.index(k)for k in ['Flag','PetalGold','Snow']])
 take=valid&(badges|cloth)
 if not take.any():return None
 cache.append((pos[take],uv[take],normals[take],materials[take]))
 return ~take
def frame(f,index,row,time):
 # The visible cloth already has its relaxed cutting pattern. Lateral movement,
 # slight tension toward the pole, and flutter are phase-linked to the wind.
 q=index-1
 shift=q*.58
 flow=tau*time
 k=8.33*f+row*.643+shift
 ripple=13.95*f+row*1.37-shift
 sway=sin(flow-k)
 tip=sin(3*flow-10.82*f+row*.757+shift)
 a=f**1.23
 dx=f*f*(.047-.044*cos(2*flow-k))+.018*f*sin(3*flow-ripple)
 dy=a*(.161*sin(2*flow-k)+.071*sway+.043*sin(4*flow-ripple)+.023*sin(5*flow-22.17*f+row*2.28))
 dz=a*(.069*tip+.027*sin(flow-k*.523)+.015*row*sin(5*flow-ripple))
 return (dx+dy)*HU*D,(-dx+dy)*HU*D,dz*HU
def nodes():
 yield 'version 1'
 yield 'nodes'
 yield '0 "root" -1'
 for i in range(3):
  for j in range(COLUMNS):
   for row in range(2):
    idx=i*2*COLUMNS+2*j+row+1
    yield f'{idx} "weft_{i}_{j}_{row}" 0'
 yield 'end'
 yield 'skeleton'
def pose(t,total=0):
 yield 'time '+str(t)
 yield '0 0 0 0 0 0 0'
 for i in range(3):
  for j in range(COLUMNS):
   for row in range(2):
    index=i*2*COLUMNS+2*j+row+1
    offset=frame(j/(COLUMNS-1),i,row,t/total) if total else (0.,0.,0.)
    yield f'{index} %.6f %.6f %.6f 0 0 0'%offset
def links(v,i):
 x=(v[0]+v[1])*D/HU
 z=v[2]/HU+14.4
 if i==1:
  a=-x/3.11
  b=(15.93-z-.24*a*a+.056*sin(12.*a)*a)/2.07
 else:
  a=(3.34*(i-1)-x)/2.574
  b=(15.02-z-.169*a*a)/1.77
 a=min(.999999,max(0.,a))*(COLUMNS-1)
 b=min(1.,max(.0,b));j=int(a);s=a-j
 h=1+2*(i*COLUMNS+j)
 if s+b<=1:weights=[(h,1.-s-b),(h+2,s),(h+1,b)]
 else:weights=[(h+3,s+b-1.),(h+2,1.-b),(h+1,1.-s)]
 weights=sorted([(float(w),k)for k,w in weights if w>.000001],reverse=True)
 return weights[0][1],str(len(weights))+' '+ ' '.join(f'{bone} {weight:.7f}'for weight,bone in weights)
def encode(P,U,N,M):
 xyz0=P-ANCHOR
 yield from nodes()
 yield from pose(0)
 yield 'end'
 yield 'triangles'
 labels=Counter()
 for j in np.argsort(M,kind='stable'):
  key=NAMES[M[j]]
  i=0 if 'red' in key else 2 if 'blue' in key else 1
  if key=='ramp' and int((1.-U[j,0,1])*SLOTS)==KEYS.index('Snow'):
   i=0 if xyz0[j,0,0]+xyz0[j,0,1]<0. else 2
  labels[i]+=1
  yield key
  nx,ny,nz=N[j]
  for v,pair in zip(xyz0[j,::-1],U[j,::-1]):
   master,blend=links(v,i)
   yield ('%d %.6f %.6f %.6f %.6f %.6f %.6f %.7f %.7f %s'%(master,v[1],-v[0],v[2],ny,-nx,nz,pair[0],pair[1],blend))
 yield 'end'
 print('Runze fabric',labels,flush=True)
 assert labels[0]==labels[2]and labels[0]>=6800 and labels[1]>=696,labels
def build():
 P,U,N,M=(np.concatenate(q)for q in zip(*cache))
 np.savez(DEV/'runze_skin.npz',P=P,U=U,N=N,M=M)
 with (SMD/(NAME+'.smd')).open('w',encoding='ascii')as f:
  for line in encode(P,U,N,M):f.write(line+'\n')
 with (SMD/(NAME+'_loop.smd')).open('w',encoding='ascii')as f:
  for line in nodes():f.write(line+'\n')
  for i in range(169):
   for line in pose(i,168):f.write(line+'\n')
  f.write('end\n')
 qc=SMD/(NAME+'.qc')
 qc.write_text(f'''$modelname "nau/{NAME}.mdl"
$body "main" "{NAME}.smd"
$surfaceprop "cloth"
$cdmaterials "nau/"
$sequence breeze "{NAME}_loop.smd" fps 30 loop
''',encoding='ascii')
 call('studiomdl',qc,cwd=SMD,log='compile_'+NAME)
 for ext in ('.mdl','.dx90.vtx','.vvd'):assert (MODELS/(NAME+ext)).is_file()
 print('Animated flag studio',len(M),'triangles',flush=True)
def add(m):
 assert (MODELS/(NAME+'.mdl')).is_file()
 m.entity('prop_dynamic',ANCHOR,angles='0 0 0',model='models/nau/'+NAME+'.mdl',targetname='nau_runze_breeze',DefaultAnim='breeze',solid='0',disableshadows='1',disablebonefollowers='1',rendercolor='255 255 255',renderamt='255',mindxlevel='0',fademindist='-1',fademaxdist='0')
if __name__=='__main__':
 from day_materials import init_names
 init();init_names()
 a=np.load(DEV/'runze_skin.npz')
 cache.append(tuple(a[k]for k in ('P','U','N','M')))
 build()

