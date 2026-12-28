"""NAU Pukou | synthesise tileable metric PBR material sets with CC0 microrelief.
Run with Python + NumPy + OpenCV. The raw CC0 scans can be retrieved with assets.py.
BaseColor is sRGB, all data maps are linear. ORM is R=occlusion G=roughness B=metallic.
"""
from pathlib import Path
import cv2 as cv, numpy as np, json, sys, time, gc, os
from math import pi
ROOT=Path(__file__).resolve().parents[1]
RAW=Path(os.getenv('NAU_SCANS',ROOT.parent/'NAU_Work'/'assets'))
OUT=ROOT/'Textures'
cv.setNumThreads(4)
# ID, use, reference scan, side (m), pixels, sRGB tint, rough, relief coefficient, nx,ny, material family
specs=[
('Deyi','得一楼 · 暖灰粉花岗岩干挂','granular_concrete',7.2,4096,(202,186,169),.55,.16,9,12,'tile'),
('Academy','教学 · 象牙白真石漆','plastered_wall_03',6,2048,(216,211,197),.72,.22,0,5,'stucco'),
('Council','行政 · 米黄砂岩','brushed_concrete_03',6.4,2048,(185,172,151),.65,.25,8,16,'tile'),
('College','宿舍 · 浅灰砖带粉刷','plastered_wall_03',4.8,2048,(204,202,190),.79,.28,0,4,'stucco'),
('Refec','食堂 · 釉面小方砖','concrete_floor_worn_02',3.2,2048,(185,181,164),.39,.12,16,16,'tile'),
('Arena','体育 · 银灰折边铝板','brushed_concrete_03',8,2048,(151,159,164),.36,.055,8,4,'panel'),
('Portal','校门 · 芝麻白花岗石','granular_concrete',4.8,2048,(178,171,161),.48,.21,6,8,'tile'),
('Slate','屋面 · 石青灰覆瓦','grey_roof_tiles',5.2,2048,(68,76,89),.65,.6,0,0,'roof'),
('Paver','亲水平台 · 旧青石板','concrete_floor_worn_02',4.8,4096,(154,148,139),.67,.4,6,8,'pave'),
('Road','车道 · 磨损沥青与补缝','worn_asphalt',8,2048,(78,78,80),.83,.65,0,0,'road'),
('Bronze','步道灯与栏杆 · 局部氧化铁','rusty_metal_03',2.8,2048,(65,58,52),.42,.16,0,0,'rust'),
('Track','运动场 · 细粒红色 EPDM','granular_concrete',5,2048,(167,72,60),.81,.5,0,0,'epdm'),
('Grass','情人坡 · 手修草皮','grass_ground',5,2048,(101,120,57),.87,.75,0,0,'grass'),
('Clover','林下 · 野草混合层','leafy_grass',5,2048,(84,103,49),.89,.77,0,0,'grass'),
('Deck','木栈桥 · 湿热老化防腐木','wood_table_001',3.6,2048,(137,100,75),.58,.29,20,1,'wood'),
('Bark','行道树 · 细裂树皮','tree_bark_03',2.6,2048,(84,72,59),.84,.68,0,0,'bark'),
('Granite','校名石与驳岸 · 深色片麻岩','rock_face_02',6,2048,(101,99,93),.66,.62,0,0,'rock'),
('Concrete','台阶与基座 · 细石混凝土','brushed_concrete_03',4,2048,(146,145,140),.77,.52,5,0,'cast'),
('InkMarble','得一楼 · 深色抛光大理石','granular_concrete',3.2,2048,(42,44,43),.184,.027,4,4,'inkstone'),
('PearlFloor','得一楼 · 阅览区米色瓷砖','concrete_floor_worn_02',4,2048,(187,176,159),.273,.041,5,5,'polished'),
('Maple','得一楼 · 浅色木饰面','wood_table_001',2.4,2048,(180,125,73),.41,.1,5,1,'veneer'),
('OldGranite','润园 · 旧校名石与水痕','granular_concrete',7.2,4096,(162,159,150),.518,.372,0,0,'monument'),
('RoofZinc','驿站 · 氧化压型板','brushed_concrete_03',5.4,2048,(197,194,183),.427,.137,0,0,'sheet'),
('Mosaic','水上音乐台 · 湖蓝马赛克','brushed_concrete_03',2.4,2048,(127,163,194),.289,.11,48,48,'mosaic'),
('MusicStone','水上音乐台 · 旧石砖','granular_concrete',4.8,2048,(170,160,147),.514,.364,6,8,'oldtile'),
('WetSlate','水上音乐台 · 雨后石板','concrete_floor_worn_02',4.8,2048,(104,98,90),.437,.12,6,8,'wet'),
('MossPaver','水上音乐台 · 苔藓人字砖','concrete_floor_worn_02',3.2,2048,(123,114,99),.639,.21,0,0,'zigzag'),
('SportOak','新体育馆 · 运动木地板','wood_table_001',4.32,4096,(203,159,108),.292,.044,0,0,'sportfloor'),
('Acoustic','新体育馆 · 灰色吸声板','brushed_concrete_03',3.6,2048,(133,134,137),.776,.045,3,1,'acoustic'),
('CourtMat','新体育馆 · 蓝色活动地垫','granular_concrete',3.84,2048,(71,145,184),.413,.061,2,1,'rubber'),
('ClothRed','新体育馆 · 舞台幕布','plastered_wall_03',1.64,2048,(178,26,43),.764,.039,0,0,'weave'),
('Chalk','教室 · 擦拭绿板','plastered_wall_03',2.48,2048,(33,65,57),.712,.026,0,0,'chalk'),
('PaintedTube','教室 · 磕碰钢管椅架','rusty_metal_03',1.4,2048,(155,145,116),.499,.026,0,0,'powder'),
('Terrazzo','教室 · 抛光灰地砖','granular_concrete',2.4,2048,(177,173,167),.251,.031,4,4,'stoneware'),
('IvoryRoof','润园 · 浅色斜屋面','grey_roof_tiles',5.2,2048,(211,207,195),.498,.516,0,0,'roofivory'),
('RedTile','沁园 · 低饱和陶瓦','grey_roof_tiles',5.2,2048,(144,100,83),.651,.578,0,0,'roofred'),
('QinAsh','沁园 · 浅木纹多层板','wood_table_001',1.86,2048,(207,172,131),.399,.044,0,0,'veneer'),
('WashedLinen','沁园 · 蓝灰水洗棉','plastered_wall_03',1.03,2048,(117,145,166),.854,.027,0,0,'weave'),
('OatLinen','沁园 · 燕麦色水洗棉','plastered_wall_03',1.13,2048,(203,188,164),.814,.029,0,0,'weave'),
('QinFloor','沁园 · 北侧拼木地面','wood_table_001',4.32,2048,(163,112,82),.395,.053,0,0,'sportfloor')]
def sat(a):return np.clip(a,0.,1.)
def signnoise(n,rng,w,h=None):
 h=h or w
 z=rng.standard_normal((h,w),dtype=np.float32)
 pad=np.pad(z,((2,2),(2,2)),mode='wrap')
 # periodic bicubic field with uniform spacing in both axes
 xx=np.broadcast_to(np.arange(n,dtype='f')*w/n+2,(n,n))
 yy=np.broadcast_to((np.arange(n,dtype='f')*h/n+2)[:,None],(n,n))
 return cv.remap(pad,xx,yy,cv.INTER_CUBIC)
def write(f,img):
 if img.ndim==3: img=img[:,:,::-1]
 assert cv.imwrite(str(f),img,[cv.IMWRITE_PNG_COMPRESSION,3])
def create(index,s):
 key,title,src,scale,n,tint,rough,amplitude,nx,ny,fam=s
 folder=OUT/key
 folder.mkdir(exist_ok=True,parents=True)
 def path(k):return folder/(key+'_'+k+'.png')
 if 'force' not in sys.argv and all(path(k).exists() for k in ['BaseColor','NormalGL','ORM','Height']):return
 print(key,n,'begin',flush=True)
 rng=np.random.default_rng(3806+index)
 def scan(ch,channels=False):
  p=RAW/src/(ch+'.jpg')
  if not p.is_file():return np.full((n,n),.5,'f')
  a=cv.imread(str(p),cv.IMREAD_COLOR if channels else cv.IMREAD_GRAYSCALE)
  if len(a)!=n:a=cv.resize(a,(n,n),interpolation=cv.INTER_CUBIC)
  if channels: a=a[:,:,::-1]
  return a.astype(np.float32)*(1/255.)
 def nf(w,h=None):return signnoise(n,rng,w,h)
 x=(np.arange(n,dtype='f')[None,:]+.5)/n
 y=(np.arange(n,dtype='f')[:,None]+.5)/n
 fine=rng.standard_normal((n,n),dtype=np.float32)
 cloud=.58*nf(5)+.27*nf(13)+.16*nf(40)+.12*nf(126)+.055*nf(426)
 source=scan('Diffuse')
 residual=source-source.mean()
 rain=0.; wear=0.; ox=0.; joint=0.;border=0.;shift=0.
 metal=0.;dirt=.01; grain=1.
 if nx+ny:
  ax=np.floor(x*nx).astype(int) if nx else np.zeros_like(x,dtype=int)
  ay=np.floor(y*ny).astype(int) if ny else np.zeros_like(y,dtype=int)
  diff=np.minimum((.5-np.abs((x*nx)%1-.5))*(scale/nx) if nx else np.ones_like(x)*10,(.5-np.abs((y*ny)%1-.5))*(scale/ny) if ny else np.ones_like(y)*10)
  shift=rng.normal(0,1,(ny or 1,nx or 1)).astype('f')[ay,ax]
  width={'pave':.004,'wood':.0035,'cast':.0035,'panel':.0055,'tile':.0029}.get(fam,.002)
  diff=diff+(.00023 if fam in ('panel','tile') else .00075)*(fine+cloud)
  joint=sat(1.22-diff/width)
  border=sat(1.-diff/(width*3.5))
  if fam in ['tile','stucco','panel','cast']:
   streak=.6*nf(96,3)+.22*nf(254,6)+.28*nf(35,4)+.18*cloud
   rain=sat(streak-.48)*sat(1.12-np.mod(y*max(2,ny//3),1)*1.35+.22*cloud)
   dirt+=.15*rain+.065*sat(-cloud-0.55)
   if fam=='stucco':joint*=.28;border*=.38
   if fam=='panel':metal=.64
  if fam=='pave':
   dirt+=.21*sat(cloud-.24+residual*4)+.14*sat(nf(18,8)-.7)
   wear=.1*sat(-cloud+nf(5)-.4)
  if fam=='wood':
   dirt+=.075*nf(90,4)+.07*sat(cloud)
   grain=1.4
 if fam in ['inkstone','polished','veneer']:
  ox=0.
  if fam=='inkstone':
   veins=abs(nf(4)+nf(7)*.44+nf(17)*.22+nf(43)*.124+nf(107)*.047+nf(216)*.022+nf(556)*.012)
   natural=np.exp(-veins*26)*np.clip(1.+.94*cloud,0,1.52)+np.exp(-veins*6)*.41
   wear=natural*1.1+nf(8)*.088+nf(47)*.072+nf(399)*.11
   grain=.18
  elif fam=='polished':
   wear=.012*nf(147)+.011*nf(11)
   grain=.164
  else:
   wear=.047*nf(4,117)+.014*nf(4,333)
   grain=.74
 if fam=='sportfloor':
  # 54 rows of 80 mm boards per tile, displaced butt joints and clear polyurethane.
  rows=32 if key=='QinFloor' else 54
  cy=y*rows;j=np.floor(cy).astype('i');phase=rng.uniform(0,1,(rows,)).astype('f')[j]
  xx=x*3+phase;i=np.floor(xx).astype('i')%3
  tone=rng.normal(0,1,(rows,3)).astype('f')[j,i]
  seam=np.minimum((4.32/rows)*(.5-abs(cy%1-.5)),1.44*(.5-abs(xx%1-.5)))
  joint=.68*sat(1.1-seam/.00134);border=.33*sat(1-seam/.0031)
  wear=.046*tone+.027*nf(7,378)+.013*nf(33,1597)+.012*nf(5,113)
  if key=='QinFloor':wear+=.042*tone
  grain=.314;cloud*=.186
  del j,i,xx,cy,seam,tone
 if fam=='chalk':
  ghost=.039*nf(5,52)+.044*nf(6,21)+.087*nf(5)+.027*nf(66,8)+.015*nf(12,390)
  arc=abs(nf(4)+nf(7)*.511+.086*nf(34)+.005*fine)
  wear=.017+.146*sat(.21+ghost*3.58)+.089*sat(1-arc*6.43)*sat(nf(4)+.286)
  grain=.151
 if fam=='powder':
  scar=sat((.303-source-.139*nf(63,36)-.127*cloud-.431)*8.838)
  dirt=.618*scar;metal=.223+.452*scar;grain=.148;cloud*=.29
 if fam=='stoneware':
  stone=sat(abs(nf(187)+nf(383)*.746+nf(843)*.62)-1.23)
  wear=.134*stone-.046
  grain=.319;cloud*=.381;joint*=.677;border*=.331
 if fam=='weave':
  seam=np.sin(2*pi*x*774)+np.cos(2*pi*y*960)
  wear=.024*seam+.038*nf(32,5)+.013*fine
  grain=.164;cloud*=.143
 if fam=='acoustic':
  u=x*174.;v=y*174.
  perforation=sat((.0377-(u%1-.5)**2-(v%1-.5)**2)*68.)
  wear=-.264*perforation-.044*sat(.25+nf(76,4))
  grain=.246;cloud*=.27
 if fam=='rubber':
  wear=.037*nf(170,19)+.012*nf(166,196)
  grain=.29;cloud*=.47;joint*=.419;border*=.618
 if fam=='rust':
  ox=sat((.39-source)*4.4+.47*cloud+.12*nf(60)-.87)
  ox=sat((ox-.04)*2.3)
  metal=.83*(1-ox)
 if fam=='road':
  wear=sum(.08*np.exp(-((x-c)/.048)**2) for c in [.147,.355,.647,.855])*(.7+.34*cloud)
  seam=abs(nf(6,5)+.12*nf(20)+.051*nf(60)+.014*nf(220))
  joint=sat(1-seam*28)*sat((cloud-.28)*3)
  dirt+=.1*sat(-cloud-.5)
 if fam=='monument':
  # Drips fan out over granite grains. Both the displacement and the
  # underlying channels repeat at the tile boundary, with no constant bars.
  warp=.00366*nf(12,5)+.00142*nf(25,18)+.00074*nf(66,55)+.00033*fine
  major=.466*nf(58,3)+.262*nf(148,5)+.174*nf(363,9)+.217*nf(26,5)+.087*nf(13,3)
  water=sat((major+.089*cloud-.126)*1.265)
  soften=.171*nf(17,6)+.093*nf(52,21)+.094*nf(115,42)+.032*fine
  for mid,size in [(.058,.046),(.251,.033),(.407,.021),(.482,.027),(.648,.032),(.871,.017),(.955,.023)]:
   along=np.minimum(np.abs(x-mid),1-np.abs(x-mid))
   water=np.maximum(water,sat((.69-(along/size)**2+.278*major+soften)*1.55))
  streak=cv.remap(water,(x+warp)*n-.5,np.broadcast_to(y*n-.5,(n,n)),cv.INTER_CUBIC,borderMode=cv.BORDER_WRAP)
  decay=sat(.763+.204*nf(15,5)+.127*nf(47,12)+.059*nf(166,94)+.063*cloud)
  dirt=.57*sat(streak+soften*.449)*decay+.134*sat(nf(15,4)+.16)+.030*cloud+.019
  del water,soften,warp,major,decay,streak
  wear=.014*fine+.027*nf(650)
  grain=.96
 if fam=='zigzag':
  X=x*32;Y=y*32;A=np.floor(X).astype('i');B=np.floor(Y).astype('i')
  horizontal=((A+B)%4)<2
  nxpos=np.where(horizontal,(X+B)%4,X%1)
  nypos=np.where(horizontal,Y%1,(Y+A-2)%4)
  dx=np.minimum(nxpos,np.where(horizontal,2.,1.).astype('f')-nxpos)
  dy=np.minimum(nypos,np.where(horizontal,1.,2.).astype('f')-nypos)
  D=np.minimum(dx,dy)*.1+.00062*fine
  joint=sat(1.164-D/.0042);border=sat(1.-D/.0104)
  colors=rng.normal(0,.96,(32,32)).astype('f')
  shift=colors[(B-np.where(horizontal,0,(A+B-2)%4))%32,(A-np.where(horizontal,(A+B)%4,0))%32]*6.
  moss=sat(.34+nf(13)*.4+cloud*.62+nf(68)*.18+.68*border-.25)
  dirt=.106+.22*moss+.185*cloud+.051*nf(124)
  wear=.083*nf(98)
 if fam=='sheet':
  # Longitudinal zinc corrosion following roll seams and the direction of runoff.
  corr=.5+.5*np.cos(x*18*2*pi)
  rib=sat((corr-.83)*8.)
  bands=.38*nf(72,3)+.28*nf(286,7)+.154*nf(41,5)+.24*nf(15,3)+.11*nf(943,33)
  ox=sat((bands+.28*corr+.19*cloud+.064*fine-.23)*1.39)
  metal=.43*(1-ox)
  dirt=.047+.08*bands+.074*sat(nf(6,3))
  joint=.48*rib
  wear=.058*corr+.041*nf(344,6)
 if fam=='mosaic':
  grain=.17
  dirt+=.14*sat(cloud*.8-.26+nf(25,4)*.517)+.28*joint
  wear=.097*shift
 if fam in ('oldtile','wet'):
  grain=.78
  stain=.51*nf(83,8)+.366*nf(17,5)+.39*cloud+.48*nf(7)
  dirt=.043+.31*sat(stain-.117)+.186*sat(nf(12,3)-.69)+.096*border
  if fam=='wet':
   water=sat((nf(5)+.46*nf(13)+.136*nf(61)+.063*nf(83)-.363)*6.7)
   rough=rough-.348*water
   dirt+=.24*water
 if fam=='roof':grain=.75
 if fam in ('roofivory','roofred'):
  grain=.44 if fam=='roofivory' else .56
  dirt=.049*sat(nf(71,8)+cloud)+.051*sat(-cloud-.395)
 if fam in ('grass','rock','bark'):grain=1.04
 if fam=='grass':dirt=.075*cloud
 amp={'epdm':.8,'stucco':.38,'panel':.19,'tile':.41,'rust':.26,'pave':.77,'wood':1.04,'road':1.05,'cast':.59}.get(fam,1.)
 oxcol=(145,75,36) if fam!='sheet' else (173,108,55)
 b=1.-dirt+.033*cloud+wear+(.036 if fam in ('pave','wood') else .016)*shift-.29*joint-.072*border
 b+=.012*fine if fam not in ['rock','road','epdm','grass'] else .028*fine
 rgb=np.empty((n,n,3),'uint8')
 raw=scan('Diffuse',True) if fam in ['grass','bark','rock','wood','cast','road'] else None
 for c in range(3):
  total=b*tint[c]+amp*grain*residual*(128 if fam in ['roof','bark','rock'] else 208)
  if raw is not None:
   chroma=raw[:,:,c]-source
   total+=96*(chroma-chroma.mean())
  if fam in ('rust','sheet'):total=total*(1-ox)+ox*(oxcol[c]+18*fine+24*cloud)
  if fam=='zigzag':total+=moss*(3 if c==0 else -23 if c==2 else 17)
  if fam=='grass':total+=cloud*(6 if c==0 else -7 if c==2 else 2)
  rgb[:,:,c]=np.uint8(np.clip(total,4,248))
 write(path('BaseColor'),rgb)
 del rgb,raw,b,source,total
 rel=scan('Displacement')
 relief=(rel-rel.mean())*amplitude
 hgt=sat(.56+relief+.015*cloud+.009*fine-.255*joint-.155*border+.025*shift+.035*ox)
 if fam=='acoustic':hgt=hgt-.066*perforation
 if fam=='sportfloor':hgt=.5+(hgt-.5)*.139
 if fam=='wet':hgt=hgt*(1-water*.85)+water*.545
 if fam=='sheet':hgt=sat(hgt+.364*rib+.094*corr)
 write(path('Height'),np.uint16(hgt*65535))
 occ=scan('AO')
 gloss=scan('Rough')
 orm=np.empty((n,n,3),'uint8')
 orm[:,:,0]=np.uint8(sat(.74+.26*occ-.24*joint-.1*border)*255)
 orm[:,:,1]=np.uint8(sat(rough+(gloss-gloss.mean())*.5+.042*cloud+.027*fine+.09*joint+.18*ox+.12*dirt-(.016 if fam=='inkstone' else .32)*wear)*255)
 orm[:,:,2]=np.uint8(sat(metal)*255)
 write(path('ORM'),orm)
 del rel,orm,occ,gloss,cloud,fine,relief,dirt,rain,wear,ox,joint,border
 t=scan('nor_gl',True)*2-1
 for c,axis,sg in [(0,1,-1),(1,0,1)]:
  t[:,:,c]=t[:,:,c]*amplitude+sg*(np.roll(hgt,-1,axis)-np.roll(hgt,1,axis))*(.012*n/(2*scale))
 t[:,:,2]=np.maximum(.8,t[:,:,2])
 inv=1/np.sqrt(np.sum(t*t,axis=2))
 for i in range(3):t[:,:,i]*=inv
 write(path('NormalGL'),np.uint8(sat(t*.5+.5)*255+.5))
 print(key,'complete',flush=True)
if __name__=='__main__':
 OUT.mkdir(exist_ok=True)
 (OUT/'materials.json').write_text(json.dumps({x[0]:dict(label=x[1],scan='https://polyhaven.com/a/'+x[2],metres=x[3],pixels=x[4],roughness=x[6],tint=x[5],relief_metres=.012) for x in specs},indent=2,ensure_ascii=False),encoding='utf8')
 import karst
 karst.material(OUT)
 for i,s in enumerate(specs):
  if len(sys.argv)<2 or 'all' in sys.argv or s[0] in sys.argv:
   create(i,s)
   gc.collect()
