"""Garry's Mod, local single-player target. Build only into the staging folder."""
import os,sys,csv,json,math,time,subprocess,struct,shutil
from pathlib import Path
import numpy as np
import cv2
from PIL import Image
SRC=Path(__file__).resolve().parent
sys.path.insert(0,str(SRC.parent))
ROOT=SRC.parent.parent
NAV=ROOT/'Game'/'Navigation'
META=ROOT/'Game'/'Metadata'
WORK=Path(os.getenv('NAU_WORK',ROOT.parent/'NAU_Work')).resolve()
GAME=Path(os.getenv('NAU_STAGING',WORK/'sourcegame')).resolve()
GROOT=Path(os.getenv('GMOD',r'C:\Program Files (x86)\Steam\steamapps\common\GarrysMod')).resolve()
TOOLS=GROOT/'bin'/'win64'
DEV=WORK/'mapdev'
LOG=DEV/'log'
PKG=ROOT/'GMod'
TEXTURES=GAME/'materials'/'nau'
MODELS=GAME/'models'/'nau'
SMD=DEV/'smd'
MAP='gm_nau_pukou'
HU=16
E0=112
N0=128
R=14208
NWALK=4097
ORIENT=np.array([E0,N0,0])
def init():
 assert GAME!=GROOT and GAME!=GROOT/'garrysmod'
 for d in [GAME/'maps',GAME/'cfg',GAME/'materials'/'skybox',GAME/'lua'/'autorun',TEXTURES,MODELS,DEV,SMD,LOG,PKG]:
  d.mkdir(exist_ok=True,parents=True)
 (GAME/'lights.rad').write_text('\n',encoding='ascii')
 (GAME/'cfg'/'mount.cfg').write_text('"mountcfg" {}',encoding='ascii')
 (GAME/'gameinfo.txt').write_text(f"""
"GameInfo"
{{
 game "NAU Pukou local build"
 title "NAU Pukou"
 type multiplayer_only
 GameData "garrysmod.fgd"
 FileSystem
 {{
  SteamAppId 4000
  ToolsAppId 211
  SearchPaths
  {{
   Game+Mod+Mod_Write+Default_Write_Path "|gameinfo_path|."
   Game+Game_Write "|gameinfo_path|."
   Game "{GROOT}/garrysmod/garrysmod.vpk"
   Game "{GROOT}/sourceengine/hl2_textures.vpk"
   Game "{GROOT}/sourceengine/hl2_misc.vpk"
   Game "{GROOT}/garrysmod"
   GameBin "{GROOT}/garrysmod/bin"
   Game "{GROOT}/sourceengine"
   Platform "{GROOT}/platform/platform_misc.vpk"
   Platform "{GROOT}/platform"
  }}
 }}
}}
""".lstrip(),encoding='utf8')
def call(tool,*args,log=None,cwd=DEV,timeout=2700,must=True):
 exe=TOOLS/(tool+'.exe')
 if not exe.is_file():exe=GROOT/'bin'/(tool+'.exe')
 file=LOG/((log or tool)+'.txt')
 t=time.monotonic()
 with file.open('wb') as out:
  env=os.environ.copy();env['VPROJECT']=str(GAME)
  cmd=[str(exe),'-game',str(GAME),*map(str,args)]
  p=subprocess.run(cmd,stdout=out,stderr=subprocess.STDOUT,env=env,cwd=cwd,stdin=subprocess.DEVNULL,timeout=timeout,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
 data=file.read_text(encoding='utf8',errors='replace')
 if p.returncode and must:
  print(data[-1700:],flush=True)
  raise RuntimeError(f'{tool} failed ({p.returncode}). See {file}')
 return data,p.returncode,time.monotonic()-t
def xyz(v):return (np.asarray(v)-ORIENT)*HU
def vec(s):
 return ' '.join(str(round(float(x),5)).rstrip('0').rstrip('.') if abs(x)>1.e-6 else '0' for x in s)
def rows(file):
 with file.open(encoding='utf-8-sig')as f:return list(csv.DictReader(f))
if __name__=='__main__':
 init();print(TOOLS,GAME)

