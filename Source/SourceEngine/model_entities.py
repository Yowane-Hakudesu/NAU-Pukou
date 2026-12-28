from build_config import *
def packs():
 for k in os.getenv('NAU_PACKS','core campus sign props grove border sky detail garden wateredge').split():
  f=DEV/f'set_{k}.json'
  if not f.is_file():
   if os.getenv('NAU_PARTIAL'):continue
   raise FileNotFoundError(f)
  yield json.loads(f.read_text(encoding='utf8'))
def place(m):
 count=0
 for pack in packs():
  for r in pack['instances']:
   name=r['model'];fade=int(r['fade']*HU)
   assert (MODELS/(name+'.mdl')).is_file()
   # Large surfaces can supply their own per-texel irradiance. Other groups use native static prop lighting.
   lit=pack['pack'] in os.getenv('NAU_LIT_PACKS','').split()
   disable='0' if lit else '1'
   opts={'angles':vec((r.get('pitch',0),r['yaw'],r.get('roll',0))),'model':f'models/nau/{name}.mdl','skin':'0','solid':'0',
        'fadescale':'1','fademindist':round(.76*fade) if fade else -1,'fademaxdist':fade if fade else 0,
        'disableshadows':disable,'disablevertexlighting':disable,'disableselfshadowing':disable,'ignorenormals':'0',
        'rendercolor':'255 255 255','renderamt':'255','screenspacefade':'0','disableflashlight':'0'}
   m.entity('prop_static',r['origin'],**opts);count+=1
 print('Prop placements',count,flush=True)

