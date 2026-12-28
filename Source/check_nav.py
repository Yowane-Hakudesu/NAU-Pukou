"""Validate the outdoor heightfield and export reachable viewpoints.
No network and no proprietary game libraries. Uses a 4-connected graph
with edge nodes to enforce the height threshold. Coordinates are ENU.
"""
from navigation import *
from nau_io import Height
POINTS={
3:'润泽广场',5:'南门校名石',7:'校园中轴',31:'润泽湖东岸',107:'图书馆北路',
26:'白帆',29:'竞慧路',36:'竞慧楼',37:'竞秀楼',52:'中和楼',125:'位育楼',
54:'廉园莲桥',97:'廉园莲池',62:'水上音乐台',64:'润园旧校名石',67:'润园驿站',
98:'润园餐厅',93:'小黄鸟',74:'润园操场',70:'沁园餐厅',72:'泽园餐厅',
79:'泽园书院',81:'澄园书院',82:'沁园书院',76:'研修楼',105:'柳岸小路',110:'门前池塘'}
EXTRA={
 201:('得一楼东侧',63.,-12.5,0.,0.),
 202:('体育健身中心',102.,-441.,123.,-505.),
 203:('沁园操场',408.,102.,430.,176.),
 204:('敏达楼',-112.,-141.,-105.,-106.),
 205:('半霞池',-66.,296.,-84.,323.),
 206:('南门内侧',320.,-297.,3.,5.),
 207:('润泽湖栈桥',109.,4.5,0.,0.),
 208:('润泽书局',402.,-104.,405.,-74.),
 209:('澄园美食街',-441.,-191.,-469.,-212.),
 210:('大学生活动中心',-228.,454.,-236.,487.),
 211:('审计博物馆',-81.,65.,-46.,55.),
 212:('润园公寓',-90.,699.,-93.,678.),
 213:('润园篮球场',155.,462.,169.,449.),
 214:('文心小剧场',34.,224.,4.,242.),
 215:('敏行楼',-45.,-208.,-46.,-172.),
 216:('敏知楼',48.,-222.,47.,-190.),
 217:('致远楼',558.,88.,582.,120.),
 218:('莲桥北岸',483.,203.,495.,187.)
}
# Walking viewpoints checked from a 1.64 m eye level in the live map.
# Leave clear ground on front approaches and aim into courtyards.
WALK={
 3:(133.,-129.,3.7,.28),
 54:(486.5,176.5,497.5,187.2),97:(489.,194.,490.76,195.596),
 98:(6.,461.,37.,440.),125:(335.,-36.,357.,-10.),
 93:(46.,483.5,46.29,486.34),
 202:(114.,-408.,121.,-457.),204:(-132.,-157.,-105.,-120.),
 209:(-454.,-185.,-474.,-213.),210:(-211.,460.,-244.5,495.),
 211:(-81.,81.,-47.,56.),212:(-53.,701.,-100.,677.),
 215:(-18.,-205.,-54.,-177.),216:(72.,-231.,39.,-203.),
 217:(550.,83.,582.,113.),218:(506.5,191.5,493.5,185.5),
}
PITCH={3:-4,5:-3,7:-2,31:-3,26:-15,36:-9,37:-15,52:-7,125:-17,54:-3,
 97:28,62:10,64:5,67:-4,98:-8,93:7,70:-7,72:-9,79:-8,81:-9,82:-5,76:-12,105:-2,
 201:-9,202:-12,204:-12,205:2,208:-5,209:-7,210:-14,211:-12,212:-11,
 214:-10,215:-13,216:-12,217:-11,218:0}
def read():
 G=np.fromfile(OUTPUT/'Ground.r16',dtype='<u2').reshape(W,W)
 H=np.array(Image.open(OUTPUT/'WalkHeight.png'),dtype='<u2')
 M=np.array(Image.open(OUTPUT/'Surface.png'))
 return G,H,M
def connection(H,M,seed=(133,-129),limit=412):
 # Even indices are sample positions, odd indices are intervening edges.
 good=((M>0)&(M<7)).astype('B')
 graph=np.zeros((W*2-1,W*2-1),'B')
 graph[::2,::2]=good
 graph[::2,1::2]=(cv2.absdiff(H[:,1:],H[:,:-1])<=limit)&(good[:,1:]&good[:,:-1])
 graph[1::2,::2]=(cv2.absdiff(H[1:],H[:-1])<=limit)&(good[1:]&good[:-1])
 start=np.rint(to_grid(np.asarray(seed))).astype(int)
 assert good[start[1],start[0]]
 cv2.floodFill(graph,None,tuple(map(int,start*2)),2,flags=4|cv2.FLOODFILL_FIXED_RANGE)
 return (graph[::2,::2]==2).astype('B')
def camera_inputs():
 F=ROOT/'Game'/'Metadata'/'cameras.csv'
 with F.open(encoding='utf-8-sig')as file:
  cams={int(r['frame']):r for r in csv.DictReader(file)if r['blend']=='NAU_Pukou.blend'}
 for frame,name in POINTS.items():
  m=cams[frame];yield frame,name,*[float(m[k])for k in ['eye_E','eye_N','target_E','target_N']]
 for k,p in EXTRA.items():yield k,*p
def landings(H,M,reachable):
 # 1.5 m clear window, robust to interpolation error. Prefer a nearby path.
 room=cv2.erode(reachable,np.ones((3,3),'B'))
 delta=cv2.dilate(H,None)-cv2.erode(H,None)
 for frame,name,x,y,tx,ty in camera_inputs():
  x,y,tx,ty=WALK.get(frame,(x,y,tx,ty))
  i,j=map(int,np.rint(to_grid(np.array([x,y]))))
  radius=136
  Y,X=np.mgrid[j-radius:j+radius+1,i-radius:i+radius+1]
  h=H[Y,X];s=M[Y,X];v=delta[Y,X]
  r=room[Y,X]&(v<311)
  penalty=(s==1)*2.1+(v/65)**2*.52
  q=((Y-j)**2+(X-i)**2)*.25+penalty+(1-r)*1e8
  index=np.unravel_index(np.argmin(q),q.shape)
  pX,pY=X[index],Y[index]
  assert r[index]>0,(frame,name)
  E,N_=from_grid(np.array([pX,pY]))
  Z=H_ZERO+H_UNIT*int(h[index]);yaw=math.degrees(math.atan2(ty-N_,tx-E))
  yield dict(id=frame,name=name,x=float(E),y=float(N_),z=round(Z,3),yaw=round(yaw,2),pitch=PITCH.get(frame,0),heading_deg=round((90-yaw)%360,2),surface=int(s[index]),snap_m=round(math.hypot(E-x,N_-y),3),range_1m_m=round(v[index]*H_UNIT,3))
def validate():
 G,H,M=read()
 doc=json.loads((OUTPUT/'grid.json').read_text(encoding='utf8'))
 assert G.shape==H.shape==M.shape==(4097,4097)
 R=np.random.default_rng(1010)
 # Avoid exact shared TIN seams for sampling stability.
 samples=R.integers(1,W-1,(50000,2));X,Y=samples.T
 T=Height()(from_grid(samples))
 error=abs(G[Y,X]*H_UNIT+H_ZERO-T)
 print('height',np.nanpercentile(error,[0,50,95,100]),np.sum(~np.isfinite(error)))
 assert np.isfinite(error).all() and np.max(error)<.0061
 reach=connection(H,M)
 mask=np.zeros_like(M)
 fill(mask,doc['boundary_approx'],1)
 counts=np.bincount(M[mask>0],minlength=12)
 totals=np.bincount(M[(mask>0)&(reach>0)],minlength=12)
 print('connected',int(sum(totals)),int(sum(counts[1:7])),np.round(100*totals[1:7]/counts[1:7],2))
 result=[dict(id=k,category=BAND[k],connected=int(totals[k]),total=int(counts[k]),percent=round(100*int(totals[k])/max(1,int(counts[k])),3))for k in range(1,7)]
 p=list(landings(H,M,reach))
 print('landing offsets',[(i['name'],i['snap_m'])for i in p if i['snap_m']>1.5])
 with (OUTPUT/'spawnpoints.csv').open('w',encoding='utf-8-sig',newline='')as f:
  w=csv.DictWriter(f,p[0].keys());w.writeheader();w.writerows(p)
 Image.fromarray(reach*255).save(OUTPUT/'Reachable.png',optimize=True)
 a=Archive()
 for key in ('roads.json','lakes.json'):
  (OUTPUT/key).write_text(json.dumps(a.read(key),ensure_ascii=False,separators=(',',':')),encoding='utf8')
 a.file.close()
 out=dict(samples=len(T),max_abs_ground_error_m=round(float(np.max(error)),6),reference='Tessellated terrain, not field measurements.',start_enu_m=[133,-129],max_step_m=.412,algorithm='4-connected with height-limited edges. Inside the approximate boundary is reported; routes may use exterior cells.',area_by_type=result,spawn_count=len(p),all_reachable=True,reachable_png='Reachable.png',spawnpoints_csv='spawnpoints.csv',yaw='degrees CCW from East. z is feet height, not eye level.')
 (OUTPUT/'coverage.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
if __name__=='__main__':validate()

