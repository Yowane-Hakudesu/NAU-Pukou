"""Numerical terrain, road and instance audit for geometry.nau.
Run after generate.py. Water tests use the actual rendered outlines. Grade
tests are diagnostics for walks in the game, not a civil engineering survey.
"""
from nau_io import *
import shapely as shp
from shapely.geometry import Polygon
import sys,csv
def waterlevel(xy,lakes):
 out=np.full(xy.shape[:-1],-1e4)
 for r in lakes:
  poly=Polygon(r['shore']).buffer(1.9,quad_segs=3).simplify(.078)
  a,b,c,d=poly.bounds
  k=np.where((xy[...,0]>=a)&(xy[...,0]<=c)&(xy[...,1]>=b)&(xy[...,1]<=d))
  t=xy[k]
  if len(t):
   idx=shp.contains_xy(poly,t[:,0],t[:,1])
   out[k]=np.where(idx,np.maximum(out[k],r['z']),out[k])
 return out
def main(out,archive='geometry.nau',mesh='ground.npz'):
 a=Archive(archive)
 z=Height(mesh)
 lakes=a.read('lakes.json')
 roads=a.read('roads.json')
 allq=[]
 refs=[]
 for h in a.objects:
  if h['group'] not in ('site/慢行系统','site/车行路网','back/外围交通') or not h['name'][:3].isdigit():continue
  i=int(h['name'][:3])-1
  r=roads[i]
  assert h['name'][6:]==r['name'],(h,r['name'])
  v,s,c,m,uv=a.mesh(h)
  # Main road strips precede any curb and paint faces
  first=np.flatnonzero(m!=0)
  n=first[0] if len(first) else len(s)
  assert np.all(s[:n]==4)
  quads=v[c[:n*4].reshape(-1,4)]
  allq.append(quads)
  refs.extend([i]*n)
 refs=np.asarray(refs)
 P=np.concatenate(allq)
 U=P.mean(axis=1)
 edges=(P+np.roll(P,-1,axis=1))*.5
 test=np.concatenate([U[:,None,:],edges,P],axis=1)
 tz=z(test[:,:,:2])
 rise=test[:,:,2]-tz
 above=test[:,:,2]-waterlevel(test[:,:,:2],lakes)
 left=(P[:,1]+P[:,2])*.5;right=(P[:,0]+P[:,3])*.5
 v=left-right
 grade=np.abs(v[:,2])/np.maximum(.01,np.linalg.norm(v[:,:2],axis=1))
 w=edges[:,2]-edges[:,0]
 cross=np.abs(w[:,2])/np.maximum(.01,np.linalg.norm(w[:,:2],axis=1))
 assert np.isfinite(rise).all()
 for key,q in [('点位',rise),('纵坡',grade),('横坡',cross)]:
  print(key,len(q),np.round(np.percentile(q,[0,.5,1,5,50,95,99,99.5,100]),3))
 print('路面单元',len(U),'九点检查',rise.size,'淹水',np.sum(above.min(axis=1)<0),'破土',np.sum(rise.min(axis=1)<-.01),'过高',np.sum(rise.max(axis=1)>.21),'坡度>30%',np.sum(grade>.3),'横坡>20%',np.sum(cross>.2))
 results=[]
 for i in np.unique(refs):
  k=np.flatnonzero(refs==i)
  def worst(m,op=np.argmax):
   j=k[op(m[k])]
   return [round(float(m[j]),4),*np.round(U[j,:2],2).tolist()]
  below=above.min(axis=1)
  results.append([i+1,roads[i]['name'],roads[i]['kind'],len(k),int(np.sum(below[k]<0)),int(np.sum(rise[k].min(axis=1)<-.01)),int(np.sum(rise[k].max(axis=1)>.21)),*worst(grade),*worst(cross),*worst(rise.min(axis=1),np.argmin),*worst(rise.max(axis=1)),*worst(np.minimum(below,99),np.argmin)])
 with open(out/'road_test.csv','w',encoding='utf-8-sig',newline='') as f:
  csv.writer(f).writerows([['序号','路名','分类','路面四边形数','低于水面','穿地逾1cm','离地逾21cm','最大纵坡','X','Y','最大横坡','X','Y','最小离地','X','Y','最大离地','X','Y','最小离水(99为不适用)','X','Y']]+results)
 for i,rev,name in [(19,False,'水'),(13,False,'穿'),(16,True,'飘'),(7,True,'坡'),(10,True,'侧')]:
  items=sorted(results,key=lambda a:a[i],reverse=rev)[:6]
  print(name,' '.join(f'{r[0]} {r[1][:9]} {r[i]:.2f} ({r[i+1]:.0f},{r[i+2]:.0f})' for r in items))
 results=[]
 for r in lakes:
  bank=Polygon(r['shore']).buffer(1.9,quad_segs=3).simplify(.078)
  test=np.array(bank.segmentize(.35).exterior.coords)
  margin=z(test)-r['z'];low=int(np.nanargmin(margin))
  results.append([r['name'],r['z'],len(test),int(np.sum(margin<.0)),*np.round([margin[low],*test[low]],4)])
 with open(out/'shore_test.csv','w',encoding='utf-8-sig',newline='') as f:
  csv.writer(f).writerows([['水体名','标高','外缘采样数','露边点','埋岸最小值','X','Y']]+results)
 print('水面外缘',sum(p[2] for p in results),'露边点',sum(p[3]for p in results),'最小埋深',min(p[4]for p in results))
 # Instances compared to bare ground; platforms or bridge decks are a legitimate support.
 rows=[]
 for name,grp,ps in a.scene['instances']:
  if grp.startswith('back') or name.startswith(('skySeat','rail','life','litter')):continue
  rows.extend([[name,grp,*p[:3]] for p in ps])
 xy=np.array([p[2:4] for p in rows]);base=np.array([p[4] for p in rows])
 elev=z(xy);delta=base-elev
 wl=waterlevel(xy,lakes)
 with open(out/'support_test.csv','w',encoding='utf-8-sig',newline='')as f:
  wr=csv.writer(f)
  wr.writerow(['原型','组','X','Y','Z','地面','相对地面','水面'])
  for i,r in enumerate(rows):
   if abs(delta[i])>.19 or base[i]<wl[i]:
    wr.writerow(r[:2]+[round(q,3) for q in r[2:]+[elev[i],delta[i],wl[i]]])
 print('实例',len(rows),'偏离地面 >0.19m（含平台、地下根部和水生植物）',np.sum(abs(delta)>.19))
if __name__=='__main__':main(Path(sys.argv[1]) if len(sys.argv)>1 else Path.cwd())

