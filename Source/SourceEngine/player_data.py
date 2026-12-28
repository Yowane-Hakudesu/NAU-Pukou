"""Generate local, map-scoped control data. No runtime networking external to GMod."""
from build_config import *
def album(folder):
 # Poses are measured in ENU. Source FOV is horizontal at the native 4:3.
 poses=[]
 def add(label,eye,tar,mm):
  x,y,z=[b-a for a,b in zip(eye,tar)]
  a=-math.degrees(math.atan2(z,math.hypot(x,y)))
  b=math.degrees(math.atan2(y,x))
  f=math.degrees(2*math.atan(13.5/float(mm)))
  assert max(abs(xyz(eye)[:2]))<14140,(eye,label)
  name=label.replace('"','')
  poses.append(f' {{title="{name}",p=Vector({vec(xyz(eye)).replace(" ",",")}),a=Angle({a:.4f},{b:.4f},0),fov={f:.3f}}}')
 for r in rows(META/'cameras.csv'):
  if r['blend']=='NAU_Pukou.blend' and 128<=int(r['frame'])<=133:
   add(r['title'],*[tuple(float(r[p+'_'+axis])for axis in 'ENZ')for p in ('eye','target')],r['lens_mm'])
 data=ROOT/'Explorer'/'Campus'/'waterside.json'
 for row in json.loads(data.read_bytes()):
  # Pukou fits inside Source's world bounds, one off-campus reservoir does not.
  # Use the landmark pedestrian bridge for this slot in the Source album.
  if row.get('body')==15:
   # The southern seam is outside the playable square. Face the campus
   # from the waterline to keep the returning side of the inlet in view.
   add(row['label'],(-463.,-741.,9.86),(-444.,-710.,7.45),23.8)
   continue
  if row.get('body')==20:
   r=next(r for r in rows(META/'cameras.csv') if r['blend']=='NAU_Pukou.blend' and int(r['frame'])==4)
   add(r['title'],*[tuple(float(r[p+'_'+axis])for axis in 'ENZ')for p in ('eye','target')],r['lens_mm'])
   continue
  title={'雨落润泽湖':'润泽湖 · 迎风','得一夜读':'得一 · 远眺','莲桥 · 暮色':'莲桥 · 近景'}.get(row['label'],row['label'])
  add(title,row['eye'],row['target'],row['lens'])
 assert len(poses)==36
 (folder/'album.lua').write_text('return {\n'+',\n'.join(poses)+'\n}\n',encoding='utf8')
def export():
 points=[]
 for item in rows(NAV/'spawnpoints.csv'):
  v=[float(item[k])for k in ('x','y','z')]
  index=int(item['id'])
  points.append(dict(id=index,name=item['name'],xyz=v,hu=xyz(v).tolist(),yaw=float(item['yaw']),pitch=float(item.get('pitch',0))))
 groups=[('湖畔与校门',[3,5,206,7,31,207,201,107,110,105]),
         ('教学与行政',[36,37,29,52,125,204,215,216,214,217,76]),
         ('山林与人文',[26,205,62,210,211,208,54,97,218]),
         ('书院与餐厅',[64,98,67,93,212,72,79,70,82,209,81]),
         ('运动场馆',[74,213,203,202])]
 names={p['id']:p for p in points}
 assert len(names)==sum(len(t)for label,t in groups)
 out=[]
 folder=GAME/'lua'/'nau_pukou';folder.mkdir(exist_ok=True)
 album(folder)
 for label,g in groups:
  for i in g:
   p=names[i]
   out.append(f'  {{id={i}, title="{p["name"]}", group="{label}", p=Vector({vec(p["hu"]).replace(" ",",")}), yaw={p["yaw"]}, pitch={p["pitch"]}}}')
   p['group']=label
 (folder/'places.lua').write_text('return {\n'+',\n'.join(out)+'\n}\n',encoding='utf8')
 (NAV/'places.json').write_text(json.dumps([names[j]for _,idx in groups for j in idx],ensure_ascii=False,indent=1),encoding='utf8')
 # Run-length intervals at 1 m sampling. Server-side bounds test before landing.
 # Intervals use six hexadecimal digits for two unsigned 12-bit cell indices.
 M=np.array(Image.open(NAV/'Surface.png'))[::2,::2]
 H=np.array(Image.open(NAV/'WalkHeight.png'),dtype=np.int32)[::2,::2]
 reach=np.array(Image.open(NAV/'Reachable.png'))[::2,::2]>0
 lines=['local land = {']
 for layer in (reach,M==7):
  for row in layer:
   pairs=np.where(np.diff(np.r_[False,row,False]))[0]
   lines.append('"'+''.join('%03x'%a for a in pairs)+'",')
  lines.append('}\nlocal wet = {' if layer is reach else '}\nreturn {ground=land,water=wet}')
 (folder/'mask.lua').write_text('\n'.join(lines),encoding='ascii')
 for k in ['nau_pukou.lua','flight.lua','guide.lua','nau_reservoirs.lua']:
  q=SRC/k
  if q.is_file():shutil.copy2(q,(GAME/'lua'/'autorun' if k in ('nau_pukou.lua','nau_reservoirs.lua')else folder)/k)
 print('Landing map KB',round((folder/'mask.lua').stat().st_size/1024),'coordinates',len(out))
if __name__=='__main__':init();export()

