import requests, concurrent.futures,sys,hashlib, json, time
from pathlib import Path
out=Path('../NAU_Pukou/Textures')
tmp=Path('assets')
tmp.mkdir(exist_ok=True)
s=requests.Session()
s.headers.update({'User-Agent':'NAU Campus Art / 1.0 (Blender local asset study)'})
def get(path,url,md5=None):
 if path.exists() and (not md5 or hashlib.md5(path.read_bytes()).hexdigest()==md5):return True
 path.parent.mkdir(exist_ok=True,parents=True)
 for i in range(3):
  try:
   r=s.get(url,timeout=60)
   r.raise_for_status()
   if md5 and hashlib.md5(r.content).hexdigest()!=md5: raise ValueError('Checksum')
   path.write_bytes(r.content);print(path,len(r.content),flush=True);return True
  except Exception as e: print('retry',i,e,flush=True);time.sleep(1+i)
 return False
def fileinfo(k):
 f=tmp/(k+'.json')
 if get(f,'https://api.polyhaven.com/files/'+k):return json.loads(f.read_bytes())
 return {}
def fetch(k):
 name,res,kind=k.split()
 r=fileinfo(name)
 if not r:return
 if kind=='hdr':
  t=r['hdri'][res]['hdr'];get(out/'Sky'/(name+'_'+res+'.hdr'),t['url'],t.get('md5'))
 if kind=='model':
  print(name,{a:list(b.keys()) for a,b in r.items()})
  if 'blend' in r:
   t=r['blend'][res]['blend']
   print(name,round(t['size']*1e-6,2),round(sum(i['size'] for i in t.get('include',{}).values())*1e-6,2),flush=True)
   if t['size']>120000000: return
   if not get(tmp/name/(name+'.blend'),t['url'],t.get('md5')):return
   for j,u in t.get('include',{}).items():
    if '..' not in j and not Path(j).is_absolute():get(tmp/name/j,u['url'],u.get('md5'))
 if kind=='tex':
  for chan in ['Diffuse','nor_gl','Rough','Displacement','AO']:
   if chan not in r or res not in r[chan]:continue
   if 'jpg' in r[chan][res]:
    u=r[chan][res]['jpg']
    get(tmp/name/(chan+'.jpg'),u['url'],u.get('md5'))
def multi(items):
 with concurrent.futures.ThreadPoolExecutor(4) as ex: list(ex.map(fetch,items))
if __name__=='__main__':
 multi([x+' 4k hdr' for x in ['kloofendal_38d_partly_cloudy_puresky','qwantani_dusk_2_puresky','qwantani_sunset_puresky','qwantani_moon_noon_puresky']]+[x+' 1k model' for x in ['jacaranda_tree','island_tree_01','tree_small_02','pine_tree_01','shrub_02','shrub_01']]+[x+' 2k tex' for x in ['grass_ground','concrete_wall_004','worn_asphalt','grey_roof_tiles','plastered_wall_03','concrete_floor_worn_02','tree_bark_03','rusty_metal_03','granular_concrete','leafy_grass','rock_face_02','brushed_concrete_03','wood_table_001']])
